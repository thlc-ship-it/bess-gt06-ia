import numpy as np
import pandas as pd

from src.curvas_medidas import curvas
from src.simulador import carregar_caso


def test_curva_medida_mantem_energia_e_formato_do_dia():
    cs = curvas()
    assert len(cs) == 14 and all(len(d) == 24 and (d >= 0).all() for c in cs.values() for d in c)
    s = pd.read_csv("data/processed/serie_horaria.csv")
    carga = carregar_caso(perfil=cs["CT-061"])["liquido"] + s.fv_kw.to_numpy()
    assert np.isclose(carga.sum(), s.carga_kw.sum())
    dom = pd.to_datetime(s.datetime_local, utc=True).dt.tz_convert("America/Recife").dt.dayofweek.to_numpy() == 6
    medio = pd.Series(carga[dom]).groupby(s.hora[dom].to_numpy()).mean().to_numpy()
    assert np.corrcoef(medio, cs["CT-061"][2])[0, 1] > 0.99
