"""Geração fotovoltaica horária via PVGIS (pvlib).

Baixa a série horária de potência CA de uma usina de `potencia_kwp` na localização
configurada, converte de UTC para o horário local e devolve kW por hora.
"""
from pathlib import Path

import pandas as pd
from pvlib.iotools import get_pvgis_hourly

RAW = Path(__file__).resolve().parent.parent / "data" / "raw"


def _baixar(cfg, base):
    fv, loc = cfg["fv"], cfg["local"]
    resultado = get_pvgis_hourly(
        latitude=loc["latitude"],
        longitude=loc["longitude"],
        start=fv["anos_inicio"],
        end=fv["anos_fim"],
        raddatabase=base,
        pvcalculation=True,
        peakpower=fv["potencia_kwp"],
        loss=fv["perdas_pct"],
        surface_tilt=fv["inclinacao_graus"],
        surface_azimuth=fv["azimute_pvlib"],
        outputformat="json",
        components=False,
        map_variables=True,
    )
    # A assinatura do retorno mudou entre versões do pvlib: (dados, meta) ou (dados, inputs, meta).
    return resultado[0], resultado[-1]


def baixar_fv(cfg, usar_cache=True):
    """Devolve DataFrame horário (hora local) com a coluna `fv_kw` e registra a base usada."""
    RAW.mkdir(parents=True, exist_ok=True)
    cache = RAW / "pvgis_horario.csv"
    if usar_cache and cache.exists():
        df = pd.read_csv(cache, index_col=0, parse_dates=True)
        return df

    ultimo_erro = None
    for base in (cfg["fv"]["base_radiacao"], "PVGIS-ERA5"):
        try:
            dados, meta = _baixar(cfg, base)
            base_usada = base or "padrão PVGIS"
            break
        except Exception as e:  # noqa: BLE001 - registra e tenta a próxima base
            ultimo_erro = e
    else:
        raise RuntimeError(f"PVGIS indisponível: {ultimo_erro}")

    serie = dados["P"] / 1000.0  # PVGIS devolve a potência em W
    idx = serie.index.tz_convert(cfg["projeto"]["fuso"]).floor("h")
    df = pd.DataFrame({"fv_kw": serie.values}, index=idx)
    df = df[~df.index.duplicated(keep="first")]
    df.index.name = "datetime_local"
    df.attrs["base"] = base_usada
    df.to_csv(cache)
    (RAW / "pvgis_base_usada.txt").write_text(base_usada, encoding="utf-8")
    return df
