"""Avaliação econômica de um tamanho de bateria: investimento, fluxo de caixa, VPL, TIR e payback (simples e descontado)."""
import json

from src.simulador import PROC


def premissas():
    par = json.loads((PROC / "parametros_consolidados.json").read_text(encoding="utf-8"))
    c, m, b = par["custos"], par["macro"], par["bateria_base"]
    return {
        "bateria_rs_kwh": c["capex_bateria"]["valor"], "instalacao_rs_kwh": c["instalacao_e_bos"]["valor"],
        "pcs_rs_kw": c["capex_pcs_inversor"]["valor"], "om_pct": c["om_anual"]["valor"],   # O&M já inclui a reposição
        "tma": m["tma_proposta"] / 100, "reajuste": m["reajuste_tarifario_medio"] / 100, "anos": int(m["horizonte_analise"]),
        "degradacao": b["degradacao_por_calendario"] / 100,   # % ao ano -> fração (2,0 -> 0,02)
    }


def avaliar(economia_ano1, e_nom, p_nom, pr):
    """Economia do 1º ano (R$) -> investimento, VPL, TIR (fração) e paybacks simples e descontado (anos; None se não paga)."""
    capex = (pr["bateria_rs_kwh"] + pr["instalacao_rs_kwh"]) * e_nom + pr["pcs_rs_kw"] * p_nom
    om = pr["om_pct"] / 100 * capex
    # Simplificação: a economia cai na mesma proporção que a capacidade da bateria.
    fluxos = [economia_ano1 * (1 + pr["reajuste"]) ** (t - 1) * (1 - pr["degradacao"]) ** (t - 1) - om
              for t in range(1, pr["anos"] + 1)]
    vpl = -capex + sum(f / (1 + pr["tma"]) ** t for t, f in enumerate(fluxos, 1))
    descontados = [f / (1 + pr["tma"]) ** t for t, f in enumerate(fluxos, 1)]
    return {"capex_rs": capex, "om_rs_ano": om, "vpl_rs": vpl, "tir": tir(capex, fluxos),
            "payback_anos": payback(capex, fluxos), "payback_desc_anos": payback(capex, descontados)}


def payback(capex, fluxos):
    """Ano em que o fluxo acumulado zera (interpolado dentro do ano); None se não paga no horizonte."""
    acum = -capex
    for t, f in enumerate(fluxos, 1):
        if acum + f >= 0:
            return t - 1 + (-acum / f)
        acum += f
    return None


def tir(capex, fluxos):
    """Taxa que zera o VPL, por bisseção entre -90% e 100% a.a.; None se o VPL não troca de sinal nesse intervalo."""
    vpl = lambda r: -capex + sum(f / (1 + r) ** t for t, f in enumerate(fluxos, 1))  # noqa: E731
    a, b = -0.9, 1.0
    if vpl(a) * vpl(b) > 0:
        return None
    for _ in range(100):
        m = (a + b) / 2
        a, b = (m, b) if vpl(a) * vpl(m) > 0 else (a, m)
    return (a + b) / 2
