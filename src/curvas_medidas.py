"""Viabilidade da bateria com curvas de carga MEDIDAS de consumidores A4 de Pernambuco, no lugar da sintética.

Fonte: ANEEL, dados abertos, "CTR - Curva de Carga" (campanha de medidas da revisão tarifária de 2025 da Neoenergia PE,
sigla CELPE, subgrupo A4): 14 consumidores-tipo, dia útil, sábado e domingo.
O que é medido: o FORMATO do dia. O que continua do estudo: energia anual (igual à do caso entregue), sazonalidade de 8%,
ruído de 5% e a usina de 300 kWp. Não é a medição de uma empresa específica.
E2 e E4 usam a política já treinada na curva sintética: aqui elas enfrentam curvas que nunca viram.
"E2 próprio" é o Q-learning treinado de novo em cada curva (25 e 50 kWh, mesma semente e 600 episódios).
custo_zero_rs_kwh: custo instalado (R$/kWh, com inversor e instalação) que zera o VPL; o do estudo é cerca de R$ 1.824/kWh.

Uso:  python -m src.curvas_medidas            (alguns minutos: treina 20 vezes)
      python -m src.curvas_medidas --baixar   (consulta a ANEEL de novo antes)
Saída: docs/resultados/v3/curvas_medidas.csv, curvas_medidas.md e fig_curvas_medidas.png
"""
import json
import os
import sys
import urllib.parse
import urllib.request
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parent.parent
ARQUIVO = RAIZ / "data" / "processed" / "curvas_a4_pe_aneel.csv"
SAIDA = RAIZ / "docs" / "resultados" / "v3"
API = "https://dadosabertos.aneel.gov.br/api/3/action/datastore_search"
RECURSO = "b0418edb-038d-4fde-b624-c318d376a734"
DIAS = ["Dia Útil", "Sábado", "Domingo"]
TAMANHOS = [25, 50, 100]
PORTE_MIN_KW = 10     # abaixo disso (CT-050 a CT-053, até 1,5 kW) o tipo não representa uma empresa A4


def baixar(ano=2025):
    filtro = json.dumps({"SigCcs": "CELPE", "NomSubGrupoTarifario": "A4", "AnoPrcCal": str(ano)})
    url = API + "?" + urllib.parse.urlencode({"resource_id": RECURSO, "filters": filtro, "limit": 32000})
    with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=100) as r:
        res = json.load(r)["result"]
    d = pd.DataFrame(res["records"])
    if len(d) != res["total"] or len(d) != 14 * 3 * 96:
        raise ValueError(f"esperados {14 * 3 * 96} quartos de hora, vieram {len(d)} de {res['total']}")
    d["kw"] = d.VlrDmd.str.replace(".", "").str.replace(",", ".").astype(float)
    d["hora"] = d.HorInicial.str[:2].astype(int)
    (d.groupby(["DscDemandante", "DscTipoDia", "hora"]).kw.mean().round(4).reset_index()
     .set_axis(["tipo", "dia", "hora", "kw"], axis=1).to_csv(ARQUIVO, index=False, encoding="utf-8-sig"))


def curvas():
    """{tipo: (dia útil, sábado, domingo)}, cada um com 24 valores em kW médio."""
    d = pd.read_csv(ARQUIVO).pivot(index=["tipo", "dia"], columns="hora", values="kw")
    return {t: tuple(d.loc[(t, dia)].to_numpy() for dia in DIAS) for t in d.index.levels[0]}


def custo_zero(eco, e, pr):
    """R$/kWh instalado que zera o VPL. O VPL é linear no investimento, porque o O&M é uma fração dele."""
    from src.economia import avaliar
    a, b = avaliar(eco, e, e / 3, pr), avaliar(0, e, e / 3, pr)
    return a["capex_rs"] / e * (a["vpl_rs"] - b["vpl_rs"]) / -b["vpl_rs"]


def avaliar_tipo(item):
    from src import dqn, otimizacao
    from src import qlearning as ql
    from src.economia import avaliar, premissas
    from src.simulador import carregar_caso, custo_anual, regra_simples, simular
    tipo, c, tamanhos, proprio = item
    caso, pr, w = carregar_caso(perfil=c), premissas(), dqn.carregar_pesos()
    base = custo_anual(caso, simular(caso, None, 0, 0))
    porte = max(c[0].max(), c[1].max(), c[2].max()) if c else None
    linhas = []
    with np.load(RAIZ / "data" / "processed" / "qlearning_tabelas.npz") as q:
        for e in tamanhos:
            r = {"E2 próprio": simular(caso, ql.politica(caso, ql.treinar(caso, e, e / 3)[0]), e, e / 3)} if proprio else {"E1": simular(caso, regra_simples(caso), e, e / 3), "E2": simular(caso, ql.politica(caso, q[str(e)]), e, e / 3),
                 "E4": simular(caso, dqn.politica(caso, w, e), e, e / 3), "E3": otimizacao.resolver(caso, e, e / 3)}
            for s, x in r.items():
                eco = base - custo_anual(caso, x)
                linhas.append({"tipo": tipo, "porte_kw": None if porte is None else round(porte, 1), "energia_kwh": e, "estrategia": s,
                               "economia_ano1_rs": round(eco), "vpl_rs": round(avaliar(eco, e, e / 3, pr)["vpl_rs"]),
                               "custo_zero_rs_kwh": round(custo_zero(eco, e, pr))})
    return linhas


def main():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from src.casos import tabela_md
    sys.stdout.reconfigure(encoding="utf-8")
    if "--baixar" in sys.argv or not ARQUIVO.exists():
        baixar()
    cs = curvas()
    tarefas = [(t, c, TAMANHOS, False) for t, c in [("sintética", None), *cs.items()]]
    tarefas += [(t, c, [e], True) for e in (25, 50) for t, c in [("sintética", None), *cs.items()]
                if c is None or max(d.max() for d in c) >= PORTE_MIN_KW]
    with ProcessPoolExecutor(max(1, (os.cpu_count() or 2) - 4)) as ex:
        df = pd.DataFrame([x for ls in ex.map(avaliar_tipo, tarefas) for x in ls])
    df.to_csv(SAIDA / "curvas_medidas.csv", index=False, encoding="utf-8-sig")

    emp = df[df.porte_kw >= PORTE_MIN_KW]
    res = (emp.groupby(["energia_kwh", "estrategia"]).vpl_rs.agg(tipos="size", vpl_positivo=lambda v: (v > 0).sum(),
                                                               pior="min", mediana="median", melhor="max").reset_index())
    res["sintetica"] = [df[(df.tipo == "sintética") & (df.energia_kwh == r.energia_kwh) & (df.estrategia == r.estrategia)].vpl_rs.iloc[0]
                        for r in res.itertuples()]
    res["custo_zero_mediano"] = emp.groupby(["energia_kwh", "estrategia"]).custo_zero_rs_kwh.median().astype(int).to_numpy()
    res = res.astype({"mediana": int})
    por_tipo = df[df.energia_kwh == 50].pivot(index="tipo", columns="estrategia", values="vpl_rs").reset_index()
    (SAIDA / "curvas_medidas.md").write_text(
        "# Curvas de carga medidas (ANEEL, consumidores-tipo A4 de Pernambuco, revisão de 2025)\n\n"
        "Só o formato do dia é medido; energia anual, sazonalidade, ruído e usina são os do caso entregue. "
        "E2 e E4 foram treinados na curva sintética.\n\n"
        f"## VPL (R$) nos {emp.tipo.nunique()} tipos com pico de pelo menos {PORTE_MIN_KW} kW\n\n" + tabela_md(res)
        + "\n\n## VPL (R$) por tipo, 50 kWh\n\n" + tabela_md(por_tipo) + "\n", encoding="utf-8")

    s = pd.read_csv(RAIZ / "data" / "processed" / "serie_horaria.csv")
    sint = s[~s.fim_de_semana].groupby("hora").carga_kw.mean()
    fig, ax = plt.subplots(figsize=(8, 4.5))
    for i, (t, c) in enumerate((t, c) for t, c in cs.items() if t in set(emp.tipo)):
        ax.plot(range(24), 100 * c[0] / c[0].max(), color="#94A3B8", lw=1, label="medidas (ANEEL)" if i == 0 else None)
    ax.plot(range(24), 100 * sint / sint.max(), color="#059669", lw=2.5, label="sintética do estudo")
    ax.axvspan(17.5, 20.5, color="#FBBF24", alpha=0.25, label="ponta")
    ax.set(xlabel="Hora do dia útil", ylabel="Demanda (% do pico)", xlim=(0, 23), ylim=(0, 105),
           title="Curva do estudo e consumidores-tipo A4 medidos em Pernambuco")
    ax.legend(loc="lower center", ncol=3, frameon=False, fontsize=8)
    fig.tight_layout()
    fig.savefig(SAIDA / "fig_curvas_medidas.png", dpi=150)
    print(res.to_string(index=False))
    print(por_tipo.to_string(index=False))


if __name__ == "__main__":
    main()
