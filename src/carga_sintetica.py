"""Curva de carga SINTÉTICA de um consumidor comercial/serviços do Grupo A4.

ATENÇÃO: é um PLACEHOLDER. Serve para desenvolver e testar o pipeline enquanto o grupo
não obtém uma curva de carga real. Resultados econômicos calculados com ela são
ilustrativos e devem ser declarados como tal no artigo.
"""
import numpy as np
import pandas as pd

# Fração da demanda de pico por hora do dia (0-23)
_PERFIL_DIA_UTIL = np.array([
    0.38, 0.36, 0.35, 0.35, 0.36, 0.42, 0.55, 0.75, 0.90, 0.98, 1.00, 1.00,
    0.96, 0.98, 1.00, 1.00, 0.98, 0.95, 0.92, 0.88, 0.80, 0.65, 0.50, 0.42,
])
_PERFIL_FIM_SEMANA = np.array([
    0.36, 0.34, 0.33, 0.33, 0.34, 0.37, 0.45, 0.55, 0.65, 0.72, 0.76, 0.78,
    0.78, 0.78, 0.76, 0.74, 0.72, 0.70, 0.68, 0.64, 0.58, 0.50, 0.42, 0.38,
])


def gerar_carga(ano, fuso, demanda_pico_kw=250, semente=42, ruido_pct=5, variacao_sazonal_pct=8):
    """Série horária (kW) de 1º/jan a 31/dez do `ano`, sem 29/02 (8760 pontos)."""
    idx = pd.date_range(f"{ano}-01-01", f"{ano}-12-31 23:00", freq="h", tz=fuso)
    idx = idx[~((idx.month == 2) & (idx.day == 29))]

    fim_semana = idx.dayofweek >= 5
    base = np.where(fim_semana, _PERFIL_FIM_SEMANA[idx.hour], _PERFIL_DIA_UTIL[idx.hour])

    # Sazonalidade suave: mais carga (ar-condicionado) no verão do hemisfério sul.
    dia_do_ano = idx.dayofyear.to_numpy()
    sazonal = 1 + (variacao_sazonal_pct / 100) * np.cos(2 * np.pi * (dia_do_ano - 20) / 365)

    rng = np.random.default_rng(semente)
    ruido = rng.normal(1.0, ruido_pct / 100, len(idx))

    carga = demanda_pico_kw * base * sazonal * ruido
    return pd.DataFrame({"carga_kw": np.clip(carga, 0, None)}, index=idx.rename("datetime_local"))
