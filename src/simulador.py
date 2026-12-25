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


# Tarifa Branca B3 (comercial), Neoenergia PE, REH 3.583/2026 (vigência 29/04/2026 a 28/04/2027), sem impostos, R$/MWh.
# Tabela 1 (tarifa de aplicação, TUSD + TE): ponta 1.193,91 + 430,88; intermediário 804,96 + 248,45; fora 416,02 + 248,45.
# Crédito da energia compensada no GD II 2026 = tarifa cheia - TUSD x (1 - desconto da Tabela 4; TE com 100% de desconto):
# descontos na TUSD de 59,39% (ponta), 63,86% (intermediário) e 76,69% (fora da ponta).
BRANCA = {"ponta": 1193.91 + 430.88, "intermediario": 804.96 + 248.45, "fora": 416.02 + 248.45}
CREDITO_BRANCA_FORA = BRANCA["fora"] - 416.02 * (1 - 0.7669)
assert abs(CREDITO_BRANCA_FORA - 567.50) < 0.01


def carregar_caso(serie=None, perfil=None, tarifa="verde", fator_fv=1.0, escala=1.0):
    """Série horária do ano típico e parâmetros da base consolidada, já em arrays.
    serie (opcional): geração FV (kW) de 8.760 horas para usar no lugar da do ano típico; a carga e a ponta não mudam.
    perfil (opcional): "comercial", "industrial_diurno", "noturno" ou curvas medidas (src.curvas_medidas); MESMA energia anual da carga base.
    tarifa: "verde" (A4 Verde, o caso entregue), "branca" (B3 Branca: sem demanda, posto intermediário, crédito da Branca),
    "acl_contrato" ou "acl_pld" (mercado livre: mesma TUSD e demanda do A4 Verde, energia a preço fixo ou ao PLD horário do NE).
    fator_fv multiplica só a geração; escala multiplica carga e geração (o Grupo B tem até 75 kW: use escala ~1/6)."""
    s = pd.read_csv(PROC / "serie_horaria.csv")
    if serie is not None:
        serie = np.asarray(serie, dtype=float)
        if len(serie) != len(s):
            raise ValueError(f"serie deve ter {len(s)} horas, recebeu {len(serie)}")
        s["fv_kw"] = serie
    if perfil is not None:
        from src.carga_sintetica import gerar_carga
        from src.dados import carregar_config
        cfg = carregar_config()
        c, pc = cfg["projeto"], cfg["carga_sintetica"]
        nova = gerar_carga(c["ano_referencia"], c["fuso"], pc["demanda_pico_kw"], pc["semente"], pc["ruido_pct"],
                           pc["variacao_sazonal_pct"], perfil=perfil).carga_kw.to_numpy()
        s["carga_kw"] = nova * s.carga_kw.sum() / nova.sum()
    s["fv_kw"] = s.fv_kw * fator_fv * escala
    s["carga_kw"] = s.carga_kw * escala
    par = json.loads((PROC / "parametros_consolidados.json").read_text(encoding="utf-8"))
    d, b = par["derivados"], par["bateria_base"]
    f = d["fator_impostos"]
    if tarifa == "verde":
        preco = f * (d["tarifa_ponta_rs_mwh"] * s.ponta_frac + d["tarifa_fora_ponta_rs_mwh"] * (1 - s.ponta_frac)).to_numpy() / 1000
        credito, tarifa_demanda = f * d["valor_kwh_exportar_fora_ponta_rs"], d["demanda_com_impostos_rs_kw"]
    elif tarifa == "branca":
        from src.dados import fracao_ponta
        idx = pd.DatetimeIndex(pd.to_datetime(s.datetime_local, utc=True)).tz_convert("America/Recife")
        # REH 3.451/2025 e página da Neoenergia PE sobre a Branca: ponta 17:30-20:29, intermediário 1 h antes e 1 h depois.
        inter = (fracao_ponta(idx, "16:30", "17:30") + fracao_ponta(idx, "20:30", "21:30")).to_numpy()
        fora = 1 - s.ponta_frac.to_numpy() - inter
        preco = f * (BRANCA["ponta"] * s.ponta_frac.to_numpy() + BRANCA["intermediario"] * inter + BRANCA["fora"] * fora) / 1000
        credito, tarifa_demanda = f * CREDITO_BRANCA_FORA / 1000, 0.0
    elif tarifa in ("acl_contrato", "acl_pld"):
        # PLD de 2025, o mesmo ano-calendário da série. Simplificações: sem encargos do mercado, perdas nem taxa da
        # comercializadora; a sobra solar é liquidada ao PLD da hora, sem impostos (no mercado livre não há crédito da GD).
        pld = pd.read_csv(PROC / "pld_horario_NE.csv")
        pld = pld[pld.datahora.str[:4] == "2025"].pld_rs_mwh.to_numpy()
        if len(pld) != len(s):
            raise ValueError(f"PLD de 2025 com {len(pld)} horas, esperadas {len(s)}")
        t = par["tarifas"]
        tusd = t["tusd_ponta"] * s.ponta_frac.to_numpy() + t["tusd_fora_ponta"] * (1 - s.ponta_frac.to_numpy())
        energia = pld if tarifa == "acl_pld" else par["macro"]["preco_acl_contrato"]
        preco = f * (tusd + energia) / 1000
        credito, tarifa_demanda = pld / 1000, d["demanda_com_impostos_rs_kw"]
    else:
        raise ValueError(f"tarifa desconhecida: {tarifa}")
    return {
        "liquido": (s.carga_kw - s.fv_kw).to_numpy(),        # kWh por hora: >0 compra, <0 sobra solar
        "hora": s.hora.to_numpy(), "mes": s.mes.to_numpy(), "util": (~s.fim_de_semana).to_numpy().astype(int),
        "ponta": s.ponta_frac.to_numpy() > 0,
        "preco": preco,                                          # R$/kWh comprado em cada hora
        "credito": np.broadcast_to(credito, len(s)),             # R$/kWh injetado em cada hora (na Verde, crédito usado fora da ponta)
        "tarifa_demanda": tarifa_demanda,                        # R$/kW por mês (0 no Grupo B)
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
    return compra * caso["preco"][h] if compra > 0 else compra * caso["credito"][h]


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
