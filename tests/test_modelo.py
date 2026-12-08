"""Testes do simulador, da economia e do Q-learning. Rodar: python -m pytest -q"""
import numpy as np
import pytest

from src import qlearning as ql
from src.dados import carregar_config, fv_multiano
from src.economia import avaliar
from src.fora_da_amostra import fv_por_ano
from src.simulador import carregar_caso, custo_demanda, regra_simples, simular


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
