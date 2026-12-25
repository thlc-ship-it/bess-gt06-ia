"""v3: vários casos além do caso único entregue - perfis de carga, Tarifa Branca, varredura kWh x kW,
LCOS, degradação por ciclo, sensibilidade ampla e mapa de viabilidade. Estratégias: E1 (regra) e E3 (teto, previsão perfeita).

Uso:  python -m src.casos        (alguns minutos; antes: dados e base)
Saída: docs/resultados/v3/ (varredura.csv, mapa_viabilidade.csv, sensibilidade_ampla.csv, resumo.md e figuras)

Todas as curvas de carga são SINTÉTICAS (declarado). O caso entregue (A4 Verde, comercial, potência = energia / 3 h,
degradação só por calendário) continua sendo o de src.estudo; aqui ele aparece como uma linha entre outras.
"""
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from src import otimizacao  # noqa: E402
from src.economia import avaliar, premissas  # noqa: E402
from src.simulador import carregar_caso, custo_anual, regra_simples, simular  # noqa: E402

SAIDA = Path(__file__).resolve().parent.parent / "docs" / "resultados" / "v3"
PERFIS = ["comercial", "industrial_diurno", "noturno"]
# Grupo B tem carga instalada até 75 kW: o caso Branca usa carga e FV em 1/6 (50 kWp, pico ~24 kW).
MODALIDADES = {"verde": {"escala": 1.0, "energias": [25, 50, 100, 200, 300, 400]},
               "branca": {"escala": 1 / 6, "energias": [5, 10, 15, 25, 35, 50]},
               "acl_contrato": {"escala": 1.0, "energias": [25, 50, 100, 200, 300, 400]},
               "acl_pld": {"escala": 1.0, "energias": [25, 50, 100, 200, 300, 400]}}
NOMES = {"verde": "A4 Verde", "branca": "B3 Branca", "acl_contrato": "Livre, contrato", "acl_pld": "Livre, PLD horário"}
DURACOES_H = [1, 2, 3, 4]                 # potência = energia / duração; C-rate máximo 1 (duração >= 1 h)
FATOR_BATERIA = [0.5, 0.6, 0.7, 0.8, 0.9, 1.0, 1.1, 1.2]   # faixa do plano: -50% a +20%
FATOR_TARIFA = [0.8, 0.9, 1.0, 1.1, 1.2, 1.3, 1.4]


def rodar(caso, e, p, estrategia):
    """Economia do 1º ano, ciclos equivalentes e kWh descarregados de uma estratégia ("E1" ou "E3")."""
    base = custo_anual(caso, simular(caso, None, 0, 0))
    r = simular(caso, regra_simples(caso), e, p) if estrategia == "E1" else otimizacao.resolver(caso, e, p)
    desc = float(r.descarga_kwh.sum())
    return base - custo_anual(caso, r), desc / ((caso["soc_max"] - caso["soc_min"]) * e), desc


def linha(caso, e, p, estrategia, pr):
    eco, ciclos, desc = rodar(caso, e, p, estrategia)
    a = avaliar(eco, e, p, pr, ciclos, desc)
    return {"energia_kwh": e, "potencia_kw": round(p, 2), "estrategia": estrategia, "economia_ano1_rs": round(eco),
            "ciclos_ano": round(ciclos), "descarga_mwh": round(desc / 1000, 1), "investimento_rs": round(a["capex_rs"]),
            "vpl_rs": round(a["vpl_rs"]), "tir_pct": None if a["tir"] is None else round(100 * a["tir"], 1),
            "payback_desc_anos": None if a["payback_desc_anos"] is None else round(a["payback_desc_anos"], 1),
            "lcos_rs_kwh": round(a["lcos_rs_kwh"], 3), "degradacao_ano_pct": round(100 * a["degradacao_ano"], 2)}


def varredura(caso, energias, pr):
    """Malha kWh x kW (grossa) e refino em volta do melhor VPL de cada estratégia."""
    linhas = [linha(caso, e, e / d, s, pr) for e in energias for d in DURACOES_H for s in ("E1", "E3")]
    df = pd.DataFrame(linhas)
    for s in ("E1", "E3"):
        m = df[df.estrategia == s].sort_values("vpl_rs").iloc[-1]
        for e in {m.energia_kwh * f for f in (0.75, 1.25)}:
            for d in (m.energia_kwh / m.potencia_kw * f for f in (0.75, 1.0, 1.25)):
                if d >= 1:
                    linhas.append(linha(caso, round(e, 1), e / d, s, pr))
    return pd.DataFrame(linhas).drop_duplicates(["energia_kwh", "potencia_kw", "estrategia"])


def mapa(caso, energias, pr):
    """Melhor VPL (entre tamanhos, duração 3 h) para cada combinação de custo da bateria x nível de tarifa.
    shortcut: escalar todas as tarifas por k multiplica a economia por k (exato na E1, cuja operação não depende do
    preço; na E3 o desgaste fica no valor base). Trocar a curva ou a modalidade exige simular de novo."""
    base = {(e, s): rodar(caso, e, e / 3, s) for e in energias for s in ("E1", "E3")}
    linhas = []
    for kb in FATOR_BATERIA:
        for kt in FATOR_TARIFA:
            prk = {**pr, "bateria_rs_kwh": kb * pr["bateria_rs_kwh"]}
            for s in ("E1", "E3"):
                vpls = {e: avaliar(kt * base[e, s][0], e, e / 3, prk, base[e, s][1])["vpl_rs"] for e in energias}
                e_best = max(vpls, key=vpls.get)
                linhas.append({"fator_bateria": kb, "fator_tarifa": kt, "estrategia": s,
                               "melhor_kwh": e_best, "vpl_rs": round(vpls[e_best])})
    return pd.DataFrame(linhas)


def sensibilidade(pr, e=50):
    """VPL da bateria de 50 kWh (A4 Verde, comercial, 3 h) variando um fator de cada vez, E1 e E3."""
    cenarios = [("Base", {}, {}), ("Bateria -50%", {"bateria_rs_kwh": 0.5 * pr["bateria_rs_kwh"]}, {}),
                ("Bateria +20%", {"bateria_rs_kwh": 1.2 * pr["bateria_rs_kwh"]}, {}),
                ("TMA 12%", {"tma": 0.12}, {}), ("TMA 20%", {"tma": 0.20}, {}),
                ("Reajuste 0%", {"reajuste": 0.0}, {}), ("Reajuste 8%", {"reajuste": 0.08}, {}),
                ("Degradação por ciclo", {"usar_ciclos": True}, {}),
                ("FV -20%", {}, {"fator_fv": 0.8}), ("FV +20%", {}, {"fator_fv": 1.2}),
                ("Perfil industrial diurno", {}, {"perfil": "industrial_diurno"}), ("Perfil noturno", {}, {"perfil": "noturno"})]
    casos, linhas = {}, []
    for nome, mud_pr, mud_caso in cenarios:
        chave = tuple(sorted(mud_caso.items()))
        casos.setdefault(chave, carregar_caso(**mud_caso))
        lin = {"cenario": nome}
        for s in ("E1", "E3"):
            eco, ciclos, desc = rodar(casos[chave], e, e / 3, s)
            lin[f"vpl_{s}_rs"] = round(avaliar(eco, e, e / 3, {**pr, **mud_pr}, ciclos, desc)["vpl_rs"])
        linhas.append(lin)
    return pd.DataFrame(linhas)


def tabela_md(df):
    return ("| " + " | ".join(df.columns) + " |\n|" + "---|" * len(df.columns) + "\n"
            + "\n".join("| " + " | ".join("—" if pd.isna(v) else str(v) for v in r) + " |" for r in df.itertuples(index=False)))


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    SAIDA.mkdir(parents=True, exist_ok=True)
    pr = premissas()
    var, mapas = [], []
    for mod, cfg in MODALIDADES.items():
        for perfil in PERFIS:
            caso = carregar_caso(perfil=perfil, tarifa=mod, escala=cfg["escala"])
            v = varredura(caso, cfg["energias"], pr).assign(modalidade=mod, perfil=perfil)
            m = mapa(caso, cfg["energias"], pr).assign(modalidade=mod, perfil=perfil)
            var.append(v)
            mapas.append(m)
            melhor = v.sort_values("vpl_rs").iloc[-1]
            print(f"{mod:12} {perfil:18} melhor: {melhor.energia_kwh} kWh / {melhor.potencia_kw} kW {melhor.estrategia} VPL {melhor.vpl_rs:,}")
    var, mapas = pd.concat(var), pd.concat(mapas)
    sens = sensibilidade(pr)
    var.to_csv(SAIDA / "varredura.csv", index=False, encoding="utf-8-sig")
    mapas.to_csv(SAIDA / "mapa_viabilidade.csv", index=False, encoding="utf-8-sig")
    sens.to_csv(SAIDA / "sensibilidade_ampla.csv", index=False, encoding="utf-8-sig")
    figuras(var, mapas, sens)
    resumo(var, mapas, sens)


def figuras(var, mapas, sens):
    for s in ("E1", "E3"):
        fig, axs = plt.subplots(len(MODALIDADES), 3, figsize=(12, 3.3 * len(MODALIDADES)), sharex=True, sharey=True)
        for i, mod in enumerate(MODALIDADES):
            for j, perfil in enumerate(PERFIS):
                d = mapas[(mapas.modalidade == mod) & (mapas.perfil == perfil) & (mapas.estrategia == s)]
                z = d.pivot(index="fator_tarifa", columns="fator_bateria", values="vpl_rs") / 1000
                ax = axs[i, j]
                lim = max(abs(z.values).max(), 1)
                im = ax.pcolormesh(z.columns, z.index, z.values, cmap="RdYlGn", vmin=-lim, vmax=lim, shading="nearest")
                ax.contour(z.columns, z.index, z.values, levels=[0], colors="k", linewidths=1.2)
                ax.set_title(f"{NOMES[mod]} · {perfil.replace('_', ' ')}", fontsize=9)
                fig.colorbar(im, ax=ax, label="melhor VPL (mil R$)")
        for ax in axs[-1]:
            ax.set_xlabel("Custo da bateria (× referência)")
        for ax in axs[:, 0]:
            ax.set_ylabel("Nível da tarifa (× atual)")
        fig.suptitle(f"Mapa de viabilidade ({s}): verde = VPL > 0; linha preta = VPL zero", fontsize=11)
        fig.tight_layout()
        fig.savefig(SAIDA / f"fig_mapa_viabilidade_{s}.png", dpi=150)
        plt.close(fig)

    fig, ax = plt.subplots(figsize=(8, 5))
    base = sens.iloc[0]
    d = sens.iloc[1:].assign(delta=lambda x: x.vpl_E1_rs - base.vpl_E1_rs).sort_values("delta")
    ax.barh(d.cenario, d.delta / 1000, color=["tab:red" if v < 0 else "tab:green" for v in d.delta])
    ax.axvline(0, color="k", lw=0.8)
    ax.set(xlabel=f"Variação do VPL contra a base (mil R$; base E1 = {base.vpl_E1_rs / 1000:.1f} mil)",
           title="Sensibilidade ampla, bateria de 50 kWh (E1 regra simples)")
    fig.tight_layout()
    fig.savefig(SAIDA / "fig_sensibilidade_ampla.png", dpi=150)
    plt.close(fig)


def resumo(var, mapas, sens):
    melhores = (var.sort_values("vpl_rs").groupby(["modalidade", "perfil", "estrategia"]).tail(1)
                .sort_values(["modalidade", "perfil", "estrategia"])
                [["modalidade", "perfil", "estrategia", "energia_kwh", "potencia_kw", "vpl_rs", "tir_pct", "lcos_rs_kwh"]])
    viaveis = (mapas[mapas.fator_tarifa == 1.0].query("vpl_rs > 0").groupby(["modalidade", "perfil", "estrategia"])
               .fator_bateria.max().rename("maior_custo_viavel").reset_index())
    (SAIDA / "resumo.md").write_text(
        "# v3: vários casos (curvas de carga sintéticas)\n\n## Melhor tamanho por caso (varredura kWh x kW)\n\n"
        + tabela_md(melhores) + "\n\n## Mapa de viabilidade: maior custo de bateria (× referência) com VPL > 0, tarifa atual\n\n"
        + (tabela_md(viaveis) if len(viaveis) else "Nenhum caso viável na tarifa atual.") + "\n\n"
        + "## Sensibilidade ampla (50 kWh, A4 Verde, comercial)\n\n" + tabela_md(sens) + "\n", encoding="utf-8")
    print(melhores.to_string(index=False))
    print(sens.to_string(index=False))


if __name__ == "__main__":
    main()
