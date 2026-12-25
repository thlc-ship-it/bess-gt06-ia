"""Testes do simulador, da economia e do Q-learning. Rodar: python -m pytest -q"""
import numpy as np
import pytest

from src import qlearning as ql
from src.dados import carregar_config, fv_multiano
from src.economia import avaliar
from src.fora_da_amostra import fv_por_ano
from src.simulador import carregar_caso, custo_anual, custo_demanda, regra_simples, simular


@pytest.fixture(scope="module")
def caso():
    return carregar_caso()


def test_sem_bateria_a_compra_e_a_carga_menos_fv(caso):
    r = simular(caso, None, 0, 0)
    assert np.allclose(r.compra_kwh, caso["liquido"])


def test_estado_de_carga_fica_nos_limites_com_acoes_aleatorias(caso):
    rng = np.random.default_rng(1)
    r = simular(caso, lambda h, soc, pico: int(rng.integers(3)), 200, 200 / 3)
    assert r.soc.min() >= caso["soc_min"] - 1e-9 and r.soc.max() <= caso["soc_max"] + 1e-9


def test_bateria_nao_injeta_energia_na_rede(caso):
    r = simular(caso, regra_simples(caso), 200, 200 / 3)
    assert (r.compra_kwh >= np.minimum(caso["liquido"], 0) - 1e-9).all()


def test_regra_simples_economiza(caso):
    sem = simular(caso, None, 0, 0).custo_rs.sum()
    com = simular(caso, regra_simples(caso), 100, 100 / 3).custo_rs.sum()
    assert com < sem


def test_vpl_e_payback_num_caso_de_conta_simples():
    pr = {"bateria_rs_kwh": 1000, "instalacao_rs_kwh": 0, "pcs_rs_kw": 0, "om_pct": 0, "tma": 0.0, "reajuste": 0.0, "degradacao": 0.0, "anos": 10}
    a = avaliar(25_000, 100, 0, pr)          # investe 100 mil, economiza 25 mil por ano
    assert a["capex_rs"] == 100_000 and a["vpl_rs"] == pytest.approx(150_000) and a["payback_anos"] == pytest.approx(4.0)


def test_qlearning_aprende_a_economizar(caso):
    q, hist = ql.treinar(caso, 100, 100 / 3, episodios=60)
    assert hist[-1] > hist[0]                # a economia por episódio sobe com o treino
    sem = simular(caso, None, 0, 0).custo_rs.sum()
    assert simular(caso, ql.politica(caso, q), 100, 100 / 3).custo_rs.sum() < sem


def test_demanda_e_o_maior_pico_de_cada_mes_vezes_a_tarifa():
    caso = {"mes": np.array([1, 1, 2, 2]), "tarifa_demanda": 10.0}
    assert custo_demanda(caso, np.array([50.0, 80.0, -20.0, 30.0])) == pytest.approx((80 + 30) * 10)


def test_carga_pela_rede_nao_passa_o_pico_do_mes(caso):
    r = simular(caso, lambda h, soc, pico: 1, 200, 200 / 3)   # sempre tenta carregar pela rede
    sem = simular(caso, None, 0, 0)
    assert custo_demanda(caso, r.compra_kwh.to_numpy()) <= custo_demanda(caso, sem.compra_kwh.to_numpy()) + 1e-6


def test_caso_com_serie_troca_so_a_fv(caso):
    base = carregar_caso()
    fv = np.full(8760, 10.0)
    novo = carregar_caso(serie=fv)
    assert not np.allclose(novo["liquido"], base["liquido"])
    assert np.array_equal(novo["ponta"], base["ponta"]) and np.array_equal(novo["mes"], base["mes"])
    with pytest.raises(ValueError):
        carregar_caso(serie=np.zeros(100))


def test_fv_de_cada_ano_tem_8760_horas_e_so_2020_e_completado():
    multi = fv_multiano(carregar_config())
    fv = fv_por_ano(multi)
    assert list(fv) == list(range(2015, 2021)) and all(len(v) == 8760 for v in fv.values())
    assert {a: int((multi.index.year == a).sum()) for a in fv} == {**{a: 8760 for a in range(2015, 2020)}, 2020: 8757}
    assert (fv[2020][-3:] == 0).all()        # 21h a 23h de 31/12/2020


def test_degradacao_reduz_a_economia_de_cada_ano():
    pr = {"bateria_rs_kwh": 0, "instalacao_rs_kwh": 0, "pcs_rs_kw": 0, "om_pct": 0, "tma": 0.0, "reajuste": 0.0, "degradacao": 0.10, "anos": 2}
    a = avaliar(100, 0, 0, pr)               # à mão: 100 no ano 1 + 100 x 0,9 no ano 2 = 190
    assert a["vpl_rs"] == pytest.approx(190)


@pytest.mark.parametrize("e_nom", [0, 50])
def test_fatura_mensal_soma_o_custo_anual(caso, e_nom):
    from src.fatura import fatura_mensal
    from src.simulador import custo_anual
    pol = regra_simples(caso) if e_nom else None
    r = simular(caso, pol, e_nom, e_nom / 3)
    f = fatura_mensal(caso, r)
    assert len(f) == 12 and (f.credito_rs <= 0).all()
    assert abs(f.total_rs.sum() - custo_anual(caso, r)) < 1.0


def test_tir_e_payback_descontado_a_mao():
    pr = {"bateria_rs_kwh": 1000, "instalacao_rs_kwh": 0, "pcs_rs_kw": 0, "om_pct": 0, "tma": 0.10, "reajuste": 0.0, "degradacao": 0.0, "anos": 10}
    a = avaliar(25_000, 100, 0, pr)
    # à mão: 25 mil/1,1^t acumulado = 94.769 no ano 5; falta 5.231 de 14.112 no ano 6 -> 5,37 anos
    assert a["payback_desc_anos"] == pytest.approx(5 + 5_231 / 14_112, abs=0.01)
    assert sum(25_000 / (1 + a["tir"]) ** t for t in range(1, 11)) == pytest.approx(100_000, rel=1e-6)
    assert a["tir"] == pytest.approx(0.2141, abs=0.0005)
    ruim = avaliar(1_000, 100, 0, pr)        # não se paga: TIR negativa e sem payback descontado
    assert ruim["tir"] < 0 and ruim["payback_desc_anos"] is None


# ---------- v3: vários casos ----------
def test_teto_otimo_nunca_perde_para_a_regra_e_zero_sem_bateria(caso):
    from src import otimizacao
    base = custo_anual(caso, simular(caso, None, 0, 0))
    assert abs(custo_anual(caso, otimizacao.resolver(caso, 0, 0)) - base) < 1e-6
    for e in (25, 100):
        teto = base - custo_anual(caso, otimizacao.resolver(caso, e, e / 3))
        regra = base - custo_anual(caso, simular(caso, regra_simples(caso), e, e / 3))
        assert teto >= regra - 1


def test_teto_respeita_limites_da_bateria(caso):
    from src import otimizacao
    r = otimizacao.resolver(caso, 50, 50 / 3)
    assert r.soc.min() >= caso["soc_min"] - 1e-6 and r.soc.max() <= caso["soc_max"] + 1e-6
    assert r.descarga_kwh.max() <= 50 / 3 + 1e-6


def test_lcos_e_degradacao_por_ciclo_a_mao():
    pr = {"bateria_rs_kwh": 1000, "instalacao_rs_kwh": 0, "pcs_rs_kw": 0, "om_pct": 0, "tma": 0.0, "reajuste": 0.0,
          "anos": 2, "degradacao": 0.0, "degradacao_ciclo": 0.001, "usar_ciclos": False}
    a = avaliar(500, 10, 0, pr, ciclos_ano=100, descarga_kwh_ano=1000)
    assert abs(a["lcos_rs_kwh"] - 10_000 / 2000) < 1e-9                 # 10 mil / (1000 + 1000) kWh
    b = avaliar(500, 10, 0, {**pr, "usar_ciclos": True}, ciclos_ano=100, descarga_kwh_ano=1000)
    assert abs(b["degradacao_ano"] - 0.1) < 1e-12                         # 100 ciclos x 0,1%
    assert abs(b["lcos_rs_kwh"] - 10_000 / 1900) < 1e-9                  # 2º ano descarrega 90%
    assert b["vpl_rs"] < a["vpl_rs"]


def test_perfil_comercial_reproduz_a_carga_entregue_e_perfis_tem_a_mesma_energia(caso):
    com = carregar_caso(perfil="comercial")
    assert np.allclose(com["liquido"], caso["liquido"], atol=1e-6)
    for p in ("industrial_diurno", "noturno"):
        assert abs(carregar_caso(perfil=p)["liquido"].sum() - caso["liquido"].sum()) < 1e-3


def test_tarifa_branca_da_reh_sem_demanda_e_com_tres_postos(caso):
    from src.simulador import BRANCA, CREDITO_BRANCA_FORA
    br = carregar_caso(tarifa="branca", escala=1 / 6)
    f = caso["preco"].max() / (BRANCA["ponta"] * 0 + 1565.76 / 1000)    # fator de impostos do caso base
    assert br["tarifa_demanda"] == 0
    assert np.allclose(br["credito"], f * CREDITO_BRANCA_FORA / 1000)
    niveis = np.unique(br["preco"] / f * 1000)
    # intermediário 16:30-17:30 e 20:30-21:30: a hora 17 é meia intermediário + meia ponta
    esperados = [BRANCA["fora"], BRANCA["ponta"], (BRANCA["intermediario"] + BRANCA["ponta"]) / 2]
    assert all(np.isclose(niveis, v, atol=0.01).any() for v in esperados)
    assert abs(br["liquido"].sum() - caso["liquido"].sum() / 6) < 1e-3


def test_mercado_livre_troca_so_a_energia(caso):
    fixo, spot = carregar_caso(tarifa="acl_contrato"), carregar_caso(tarifa="acl_pld")
    f = caso["preco"].max() / 1.56576
    assert abs(fixo["preco"].max() - f * (1128.06 + 233) / 1000) < 1e-6      # TUSD de ponta + contrato
    assert abs(fixo["preco"].min() - f * (123.59 + 233) / 1000) < 1e-6
    assert np.allclose(spot["preco"] - fixo["preco"], f * (spot["credito"] - 0.233))   # a diferença é só PLD - contrato
    assert fixo["tarifa_demanda"] == caso["tarifa_demanda"] and np.allclose(fixo["liquido"], caso["liquido"])
