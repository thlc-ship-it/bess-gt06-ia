"""Avaliação econômica de um tamanho de bateria: investimento, fluxo de caixa, VPL, TIR, payback (simples e descontado) e LCOS."""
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
        # v3: perda por ciclo equivalente = (1 - capacidade no fim de vida) / ciclos de vida (datasheet: 70% em 3.600 ciclos).
        # Desligada por padrão para manter os resultados entregues; ligue com usar_ciclos=True.
        "degradacao_ciclo": (1 - b["capacidade_fim_de_vida"] / 100) / b["ciclos_de_vida"], "usar_ciclos": False,
    }


def avaliar(economia_ano1, e_nom, p_nom, pr, ciclos_ano=0.0, descarga_kwh_ano=None):
    """Economia do 1º ano (R$) -> investimento, VPL, TIR (fração), paybacks simples e descontado (anos; None se não paga)
    e, se descarga_kwh_ano for dada, LCOS (R$/kWh descarregado). ciclos_ano só conta com pr["usar_ciclos"]."""
    capex = (pr["bateria_rs_kwh"] + pr["instalacao_rs_kwh"]) * e_nom + pr["pcs_rs_kw"] * p_nom
    om = pr["om_pct"] / 100 * capex
    deg = pr["degradacao"] + (pr.get("degradacao_ciclo", 0.0) * ciclos_ano if pr.get("usar_ciclos") else 0.0)
    cap = [(1 - deg) ** (t - 1) for t in range(1, pr["anos"] + 1)]   # capacidade relativa no ano t
    desc = [1 / (1 + pr["tma"]) ** t for t in range(1, pr["anos"] + 1)]
    # Simplificação: a economia cai na mesma proporção que a capacidade da bateria.
    fluxos = [economia_ano1 * (1 + pr["reajuste"]) ** (t - 1) * cap[t - 1] - om for t in range(1, pr["anos"] + 1)]
    vpl = -capex + sum(f * d for f, d in zip(fluxos, desc))
    descontados = [f * d for f, d in zip(fluxos, desc)]
    # LCOS = (investimento + O&M descontado) / energia descarregada descontada (cai com a capacidade).
    lcos = ((capex + om * sum(desc)) / sum(descarga_kwh_ano * c * d for c, d in zip(cap, desc))
            if descarga_kwh_ano else None)
    return {"capex_rs": capex, "om_rs_ano": om, "vpl_rs": vpl, "tir": tir(capex, fluxos),
            "payback_anos": payback(capex, fluxos), "payback_desc_anos": payback(capex, descontados),
            "degradacao_ano": deg, "lcos_rs_kwh": lcos}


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
