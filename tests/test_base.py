"""Testes da base consolidada (lê as planilhas de entregas/). Rodar: python -m pytest -q"""
import pytest

from src.base import carregar_base, montar_parametros, validar
from src.dados import carregar_config


@pytest.fixture(scope="module")
def base():
    cfg = carregar_config()
    df = carregar_base()
    return df, montar_parametros(df, cfg)


def test_todas_as_validacoes_passam(base):
    df, par = base
    falhas = [r for r in validar(df, par) if not r["ok"]]
    assert not falhas, falhas


def test_quatro_planilhas_lidas(base):
    assert set(base[0].grupo) == {"tarifas", "custos", "bateria", "macro"}


def test_valor_do_kwh_bateria_maior_que_exportar(base):
    d = base[1]["derivados"]
    assert d["valor_kwh_bateria_ponta_rs"] > d["valor_kwh_exportar_ponta_rs"] > d["valor_kwh_exportar_fora_ponta_rs"]


def test_fator_de_impostos_maior_que_um(base):
    assert base[1]["derivados"]["fator_impostos"] > 1


def test_tma_real_positiva_e_menor_que_a_nominal(base):
    d, m = base[1]["derivados"], base[1]["macro"]
    assert 0 < d["tma_real_pct"] < m["tma_proposta"]
