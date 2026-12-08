"""Testes de qualidade da série horária. Rodar: python -m pytest -q"""
from pathlib import Path

import pandas as pd
import pytest

CSV = Path(__file__).resolve().parent.parent / "data" / "processed" / "serie_horaria.csv"


@pytest.fixture(scope="module")
def s():
    return pd.read_csv(CSV, index_col=0, parse_dates=True)


def test_tem_8760_pontos(s):
    assert len(s) == 8760


def test_indice_horario_sem_lacunas(s):
    idx = pd.DatetimeIndex(s.index)
    assert idx.is_monotonic_increasing and idx.is_unique
    assert (idx[1:] - idx[:-1] == pd.Timedelta(hours=1)).all()


def test_sem_ausentes(s):
    assert not s[["carga_kw", "fv_kw"]].isna().any().any()


def test_fv_nao_negativa_e_zero_a_noite(s):
    assert (s["fv_kw"] >= 0).all()
    assert s.loc[s["hora"].isin([0, 1, 2, 3, 4, 22, 23]), "fv_kw"].max() < 1e-6


def test_fv_nao_excede_potencia_instalada(s):
    assert s["fv_kw"].max() <= 300 * 1.05


def test_carga_positiva(s):
    assert (s["carga_kw"] >= 0).all() and s["carga_kw"].sum() > 0


def test_conservacao_excedente_deficit(s):
    # fv - carga == excedente - deficit em toda hora
    dif = (s["fv_kw"] - s["carga_kw"]) - (s["excedente_kw"] - s["deficit_kw"])
    assert dif.abs().max() < 1e-9


def test_ponta_17h30_20h29_em_dias_uteis(s):
    # Grupo A, Neoenergia PE: 3 horas de ponta por dia útil e nenhuma no fim de semana
    datas = pd.DatetimeIndex(s.index).date
    por_dia = s.groupby(datas)["ponta_frac"].sum()
    dia_util = ~s.groupby(datas)["fim_de_semana"].first().astype(bool)
    assert (por_dia[dia_util] - 3).abs().max() < 1e-9
    assert por_dia[~dia_util].max() == 0
    h17 = s[(pd.DatetimeIndex(s.index).hour == 17) & ~s["fim_de_semana"]]["ponta_frac"]
    assert (h17 == 0.5).all()
