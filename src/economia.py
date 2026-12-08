"""Avaliação econômica de um tamanho de bateria: investimento, fluxo de caixa, VPL e payback."""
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
    """Economia do 1º ano (R$) -> investimento, VPL e payback simples (anos; None se não paga no horizonte)."""
    capex = (pr["bateria_rs_kwh"] + pr["instalacao_rs_kwh"]) * e_nom + pr["pcs_rs_kw"] * p_nom
    om = pr["om_pct"] / 100 * capex
    # Simplificação: a economia cai na mesma proporção que a capacidade da bateria.
    fluxos = [economia_ano1 * (1 + pr["reajuste"]) ** (t - 1) * (1 - pr["degradacao"]) ** (t - 1) - om
              for t in range(1, pr["anos"] + 1)]
    vpl = -capex + sum(f / (1 + pr["tma"]) ** t for t, f in enumerate(fluxos, 1))
    acum, payback = -capex, None
    for t, f in enumerate(fluxos, 1):
        if acum + f >= 0 and payback is None:
            payback = t - 1 + (-acum / f)       # interpolação dentro do ano
        acum += f
    return {"capex_rs": capex, "om_rs_ano": om, "vpl_rs": vpl, "payback_anos": payback}
