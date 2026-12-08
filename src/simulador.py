"""Simulador hora a hora da bateria no caso único (empresa A4 Verde com FV) e custo de energia de cada hora.

Modelo de energia: a sobra solar carrega a bateria primeiro (o que não cabe é injetado na rede e vira crédito);
a cada hora a estratégia escolhe MANTER, CARREGAR_REDE (carrega pela rede, até a potência da bateria e sem passar
o pico de demanda já registrado no mês)
ou DESCARREGAR (só para atender a carga, sem injetar energia da bateria).
Valores com impostos (ICMS, PIS e COFINS em cascata), aplicados à energia comprada e ao crédito da energia injetada.
Demanda (Tarifa Verde): cobra-se, a cada mês, o maior pico horário de compra da rede (kW) vezes a tarifa de demanda.
"""
import json
from pathlib import Path

import numpy as np
import pandas as pd

PROC = Path(__file__).resolve().parent.parent / "data" / "processed"
MANTER, CARREGAR_REDE, DESCARREGAR = 0, 1, 2


def carregar_caso(serie=None):
    """Série horária do ano típico e parâmetros da base consolidada, já em arrays.
    serie (opcional): geração FV (kW) de 8.760 horas para usar no lugar da do ano típico; a carga e a ponta não mudam."""
    s = pd.read_csv(PROC / "serie_horaria.csv")
    if serie is not None:
        serie = np.asarray(serie, dtype=float)
        if len(serie) != len(s):
            raise ValueError(f"serie deve ter {len(s)} horas, recebeu {len(serie)}")
        s["fv_kw"] = serie
    par = json.loads((PROC / "parametros_consolidados.json").read_text(encoding="utf-8"))
    d, b = par["derivados"], par["bateria_base"]
    f = d["fator_impostos"]
    preco = f * (d["tarifa_ponta_rs_mwh"] * s.ponta_frac + d["tarifa_fora_ponta_rs_mwh"] * (1 - s.ponta_frac)).to_numpy() / 1000
    return {
        "liquido": (s.carga_kw - s.fv_kw).to_numpy(),        # kWh por hora: >0 compra, <0 sobra solar
        "hora": s.hora.to_numpy(), "mes": s.mes.to_numpy(), "util": (~s.fim_de_semana).to_numpy().astype(int),
        "ponta": s.ponta_frac.to_numpy() > 0,
        "preco": preco,                                          # R$/kWh comprado em cada hora
        "credito": f * d["valor_kwh_exportar_fora_ponta_rs"],    # R$/kWh injetado (crédito da Tabela 4, usado fora da ponta)
        "tarifa_demanda": d["demanda_com_impostos_rs_kw"],      # R$/kW por mês
        "eficiencia": b["eficiencia_ida_e_volta"] / 100,
        "soc_min": b["soc_min"] / 100, "soc_max": b["soc_max"] / 100,
        # custo de desgaste por kWh descarregado = preço da bateria / (ciclos x profundidade de descarga)
        "desgaste": par["custos"]["capex_bateria"]["valor"] / (b["ciclos_de_vida"] * b["profundidade_descarga_max"] / 100),
    }


def passo(caso, h, e, acao, e_nom, p_nom, pico=np.inf):
    """Uma hora de operação. pico = maior compra do mês até agora (a carga pela rede não passa dele).
    Retorna (nova energia armazenada, compra líquida da rede em kWh, kWh descarregados)."""
    eta = caso["eficiencia"] ** 0.5                  # metade das perdas na carga, metade na descarga
    e_min, e_max = caso["soc_min"] * e_nom, caso["soc_max"] * e_nom
    liq = caso["liquido"][h]
    carga_sol = min(max(-liq, 0.0), p_nom, (e_max - e) / eta)
    e, liq = e + carga_sol * eta, liq + carga_sol
    descarga = 0.0
    if acao == CARREGAR_REDE:
        c = min(p_nom - carga_sol, (e_max - e) / eta, max(pico - liq, 0.0))
        e, liq = e + c * eta, liq + c
    elif acao == DESCARREGAR:
        descarga = min(p_nom, (e - e_min) * eta, max(liq, 0.0))
        e, liq = e - descarga / eta, liq - descarga
    return e, liq, descarga


def custo_hora(caso, h, compra):
    return compra * caso["preco"][h] if compra > 0 else compra * caso["credito"]


def custo_demanda(caso, compra):
    """Demanda do ano: soma, mês a mês, do maior pico horário de compra (kW) vezes a tarifa de demanda.
    shortcut: supõe demanda contratada igual à medida (sem ultrapassagem nem sobra contratada)."""
    return pd.Series(np.maximum(compra, 0)).groupby(caso["mes"]).max().sum() * caso["tarifa_demanda"]


def custo_anual(caso, r):
    """Energia (com crédito) + demanda de um ano simulado."""
    return r.custo_rs.sum() + custo_demanda(caso, r.compra_kwh.to_numpy())


def simular(caso, politica, e_nom, p_nom):
    """Roda o ano com a política(h, soc, pico) -> ação. Retorna DataFrame hora a hora."""
    n = len(caso["liquido"])
    e, mes, pico = caso["soc_min"] * e_nom, None, 0.0
    soc, compra, custo, desc = (np.zeros(n) for _ in range(4))
    for h in range(n):
        if caso["mes"][h] != mes:
            mes, pico = caso["mes"][h], 0.0
        acao = politica(h, e / e_nom, pico) if e_nom else MANTER
        e, compra[h], desc[h] = passo(caso, h, e, acao, e_nom, p_nom, pico)
        pico = max(pico, compra[h])
        custo[h] = custo_hora(caso, h, compra[h])
        soc[h] = e / e_nom if e_nom else 0.0
    return pd.DataFrame({"soc": soc, "compra_kwh": compra, "custo_rs": custo, "descarga_kwh": desc})


def regra_simples(caso):
    """E1: a sobra solar carrega sozinha; descarrega na ponta; fora disso, mantém."""
    return lambda h, soc, pico: DESCARREGAR if caso["ponta"][h] else MANTER
