"""Consolida as planilhas da equipe em uma base única de parâmetros, valida e documenta.

Uso:  python -m src.base
Lê:   entregas/D_victor/tarifas.xlsx, entregas/B_julya/custos_bess.xlsx, entregas/B_julya/parametros_bateria.xlsx,
      entregas/C_vinicius/macro.xlsx (e confere data/processed/serie_horaria.csv)
Gera: data/processed/parametros_consolidados.csv e .json, docs/fontes.md e docs/validacao_base.md
"""
import json
import re
from datetime import datetime
from pathlib import Path

import openpyxl
import pandas as pd

from src.dados import carregar_config

RAIZ = Path(__file__).resolve().parent.parent
ENTREGAS = RAIZ / "entregas"
PROC = RAIZ / "data" / "processed"
DOCS = RAIZ / "docs"

ARQUIVOS = [  # (grupo, caminho, coluna-chave, coluna de subgrupo)
    ("tarifas", ENTREGAS / "D_victor" / "tarifas.xlsx", "campo", None),
    ("custos", ENTREGAS / "B_julya" / "custos_bess.xlsx", "item", None),
    ("bateria", ENTREGAS / "B_julya" / "parametros_bateria.xlsx", "parametro", "fabricante_modelo"),
    ("macro", ENTREGAS / "C_vinicius" / "macro.xlsx", "parametro", None),
]
COLUNAS = ["grupo", "subgrupo", "parametro", "valor", "valor_num", "valor_min", "valor_max",
           "unidade", "fonte", "link", "data_acesso", "observacao"]


def _texto(x):
    return "" if x is None else str(x).strip()


def _num(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return float("nan")


def ler_planilha(grupo, caminho, chave, sub):
    ws = openpyxl.load_workbook(caminho, data_only=True)["dados"]
    cab = [c.value for c in ws[1]]
    linhas = []
    for r in ws.iter_rows(min_row=2, values_only=True):
        d = dict(zip(cab, r))
        if not _texto(d.get(chave)):
            continue
        linhas.append({
            "grupo": grupo, "subgrupo": _texto(d.get(sub)) if sub else "", "parametro": _texto(d[chave]),
            "valor": _texto(d.get("valor")), "valor_num": _num(d.get("valor")),
            "valor_min": _num(d.get("valor_min")), "valor_max": _num(d.get("valor_max")),
            "unidade": _texto(d.get("unidade")), "fonte": _texto(d.get("fonte")), "link": _texto(d.get("link")),
            "data_acesso": _texto(d.get("data_acesso")), "observacao": _texto(d.get("observacao")),
        })
    return pd.DataFrame(linhas, columns=COLUNAS)


def carregar_base():
    return pd.concat([ler_planilha(*a) for a in ARQUIVOS], ignore_index=True)


def _v(df, grupo, parametro, sub=""):
    f = df[(df.grupo == grupo) & (df.parametro == parametro) & (df.subgrupo == sub)]
    if f.empty:
        raise KeyError(f"{grupo}/{sub}/{parametro} ausente")
    return f.iloc[0]


def montar_parametros(df, cfg):
    num = lambda g, p, s="": float(_v(df, g, p, s).valor_num)  # noqa: E731
    esc = cfg["escolhas"]

    def bateria(nome):
        f = df[(df.grupo == "bateria") & (df.subgrupo == nome)]
        return {r.parametro: (r.valor_num if pd.notna(r.valor_num) else r.valor) for r in f.itertuples()}

    custos = {}
    for r in df[df.grupo == "custos"].itertuples():
        custos[r.parametro] = {"valor": r.valor_num, "min": r.valor_min, "max": r.valor_max, "unidade": r.unidade}

    tarifas = {r.parametro: (r.valor_num if pd.notna(r.valor_num) else r.valor) for r in df[df.grupo == "tarifas"].itertuples()}
    macro = {r.parametro: (r.valor_num if pd.notna(r.valor_num) else r.valor) for r in df[df.grupo == "macro"].itertuples()}

    icms, pis, cofins = num("tarifas", "impostos_icms_pis_cofins"), num("tarifas", "pis_medio"), num("tarifas", "cofins_medio")
    fator = 1 / ((1 - (pis + cofins) / 100) * (1 - icms / 100))
    t_ponta = num("tarifas", "tusd_ponta") + num("tarifas", "te_ponta")
    t_fp = num("tarifas", "tusd_fora_ponta") + num("tarifas", "te_fora_ponta")
    eta = esc["eficiencia_sistema_pct"] / 100
    fator_posto = num("tarifas", "fator_posto_ponta_fp")
    selic, ipca, tma = num("macro", "selic_atual"), num("macro", "ipca_12_meses"), num("macro", "tma_proposta")
    derivados = {
        "tarifa_ponta_rs_mwh": t_ponta, "tarifa_fora_ponta_rs_mwh": t_fp, "spread_sem_impostos_rs_mwh": t_ponta - t_fp,
        "fator_impostos": fator, "tarifa_ponta_com_impostos_rs_mwh": t_ponta * fator, "tarifa_fora_ponta_com_impostos_rs_mwh": t_fp * fator,
        "spread_com_impostos_rs_mwh": (t_ponta - t_fp) * fator, "demanda_com_impostos_rs_kw": num("tarifas", "tusd_demanda") * fator,
        "selic_real_pct": 100 * ((1 + selic / 100) / (1 + ipca / 100) - 1), "tma_real_pct": 100 * ((1 + tma / 100) / (1 + ipca / 100) - 1),
        "valor_kwh_exportar_fora_ponta_rs": num("tarifas", "valor_credito_fora_ponta_2026") / 1000,
        "valor_kwh_exportar_ponta_rs": num("tarifas", "valor_credito_ponta_2026") / 1000 / fator_posto,
        "valor_kwh_bateria_ponta_rs": eta * t_ponta / 1000, "eficiencia_sistema": eta,
    }
    return {
        "gerado_em": datetime.now().strftime("%Y-%m-%d %H:%M"),
        "escolhas": esc, "tarifas": tarifas, "custos": custos, "macro": macro,
        "bateria_base": bateria(esc["bateria_base"]), "bateria_otimista": bateria(esc["bateria_otimista"]),
        "derivados": derivados,
    }


def validar(df, par):
    res = []

    def ver(id_, desc, ok, det=""):
        res.append({"id": id_, "descricao": desc, "ok": bool(ok), "detalhe": det})

    d, t, m = par["derivados"], par["tarifas"], par["macro"]
    com_valor = df[df.valor != ""]
    ver("R1", "Toda linha com valor tem fonte e data de acesso", ((com_valor.fonte != "") & (com_valor.data_acesso != "")).all(),
        f"{len(com_valor)} linhas com valor")
    link = com_valor.link.str.contains("http", regex=False)
    ver("R2", "Ao menos 90% das linhas com valor têm link", link.mean() >= 0.90, f"{100 * link.mean():.0f}% com link")
    ver("T1", "Tarifa de ponta maior que a de fora ponta", d["tarifa_ponta_rs_mwh"] > d["tarifa_fora_ponta_rs_mwh"],
        f"{d['tarifa_ponta_rs_mwh']:.2f} contra {d['tarifa_fora_ponta_rs_mwh']:.2f} R$/MWh")
    ver("T2", "Tarifa A4 Verde na ponta = 1.565,76 R$/MWh (REH 3.583/2026)", abs(d["tarifa_ponta_rs_mwh"] - 1565.76) < 0.01)
    ver("T3", "Tarifa A4 Verde fora ponta = 378,86 R$/MWh (REH 3.583/2026)", abs(d["tarifa_fora_ponta_rs_mwh"] - 378.86) < 0.01)
    ver("T4", "Valor do crédito na ponta = tarifa cheia menos a cobrança do SCEE",
        abs(t["valor_credito_ponta_2026"] - (d["tarifa_ponta_rs_mwh"] - t["cobranca_scee_ponta_2026"])) < 0.05)
    ver("T5", "Alíquotas entre 0 e 40%", all(0 < t[k] < 40 for k in ("impostos_icms_pis_cofins", "pis_medio", "cofins_medio")))
    c = [(k, v) for k, v in par["custos"].items() if all(pd.notna(v[x]) for x in ("valor", "min", "max"))]
    ruins = [k for k, v in c if not (v["min"] <= v["valor"] <= v["max"])]
    ver("C1", "Custos: mínimo ≤ valor ≤ máximo em todas as linhas", not ruins, f"{len(c)} linhas; fora da faixa: {ruins or 'nenhuma'}")
    for nome in ("bateria_base", "bateria_otimista"):
        b = par[nome]
        ver(f"B-{nome}", f"{nome}: DoD + SOC mínimo = 100% e eficiência entre 50 e 100%",
            abs(b["profundidade_descarga_max"] + b["soc_min"] - 100) < 1e-9 and 50 < b["eficiencia_ida_e_volta"] <= 100,
            f"DoD {b['profundidade_descarga_max']}%, SOC mín. {b['soc_min']}%, eficiência {b['eficiencia_ida_e_volta']}%")
    ver("B3", "Bateria-base com 3.600 ciclos a 90% de DoD (datasheet)", par["bateria_base"]["ciclos_de_vida"] == 3600)
    ver("M1", "TMA acima da Selic", m["tma_proposta"] > m["selic_atual"], f"TMA {m['tma_proposta']}% contra Selic {m['selic_atual']}%")
    ver("M2", "Horizonte de análise entre 5 e 25 anos", 5 <= m["horizonte_analise"] <= 25)
    ver("M3", "Reajuste tarifário entre −5% e 15% ao ano", -5 <= m["reajuste_tarifario_medio"] <= 15)
    serie = pd.read_csv(PROC / "serie_horaria.csv")
    ver("S1", "Série horária de 8.760 pontos sem ausentes", len(serie) == 8760 and not serie[["carga_kw", "fv_kw"]].isna().any().any(),
        f"{len(serie)} linhas")
    return res


def _links(texto):
    return re.findall(r"https?://[^\s|]+", texto)


def gerar_fontes(df):
    linhas = ["# Fontes dos dados", "",
              "Gerado por `python -m src.base`. Cada linha é uma fonte distinta; quando há mais de um link, todos são listados.", "",
              "| Grupo | Fonte | Links | Acesso | Parâmetros |", "|---|---|---|---|---|"]
    chaves = df[df.valor != ""].groupby(["grupo", "fonte", "link", "data_acesso"], sort=False)["parametro"].agg(lambda s: ", ".join(dict.fromkeys(s)))
    for (g, fonte, link, data), params in chaves.items():
        ls = _links(link)
        ltxt = "<br>".join(f"[{i + 1}]({u})" for i, u in enumerate(ls)) if ls else (link or "—")
        corta = params if len(params) < 120 else params[:117] + "..."
        linhas.append(f"| {g} | {fonte[:200]} | {ltxt} | {data} | {corta} |")
    return "\n".join(linhas) + "\n"


def gerar_validacao(res):
    ok = sum(r["ok"] for r in res)
    linhas = ["# Validação automática da base", "", f"Gerado por `python -m src.base`: **{ok} de {len(res)} verificações passaram**.", "",
              "| # | Verificação | Resultado | Detalhe |", "|---|---|---|---|"]
    for r in res:
        linhas.append(f"| {r['id']} | {r['descricao']} | {'passou' if r['ok'] else '**FALHOU**'} | {r['detalhe']} |")
    return "\n".join(linhas) + "\n"


def main():
    cfg = carregar_config()
    df = carregar_base()
    par = montar_parametros(df, cfg)
    res = validar(df, par)
    PROC.mkdir(parents=True, exist_ok=True)
    df.to_csv(PROC / "parametros_consolidados.csv", index=False, encoding="utf-8-sig")
    (PROC / "parametros_consolidados.json").write_text(
        json.dumps(par, ensure_ascii=False, indent=1, default=lambda o: None if o != o else float(o)), encoding="utf-8")
    (DOCS / "fontes.md").write_text(gerar_fontes(df), encoding="utf-8")
    (DOCS / "validacao_base.md").write_text(gerar_validacao(res), encoding="utf-8")
    ok = sum(r["ok"] for r in res)
    print(f"{len(df)} parâmetros consolidados | validações: {ok}/{len(res)}")
    for r in res:
        if not r["ok"]:
            print("  FALHOU:", r["id"], r["descricao"], "|", r["detalhe"])


if __name__ == "__main__":
    main()
