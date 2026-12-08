"""Pipeline de dados: FV (PVGIS) + carga -> série horária de um ano típico.

Uso:  python -m src.dados
Saídas em data/processed/ e relatório de qualidade em docs/relatorio_qualidade.md.
"""
from pathlib import Path

import pandas as pd
import yaml

from src.carga_sintetica import gerar_carga
from src.fv import baixar_fv

RAIZ = Path(__file__).resolve().parent.parent
PROC = RAIZ / "data" / "processed"
DOCS = RAIZ / "docs"


def carregar_config():
    return yaml.safe_load((RAIZ / "config.yaml").read_text(encoding="utf-8"))


def fv_multiano(cfg):
    """Série FV horária de todos os anos baixados, sem 29/02."""
    df = baixar_fv(cfg)
    df.index = pd.DatetimeIndex(df.index).tz_convert(cfg["projeto"]["fuso"])
    df = df[~((df.index.month == 2) & (df.index.day == 29))]
    return df


def fv_ano_tipico(multiano, indice_alvo):
    """Média por (mês, dia, hora) entre os anos; reindexada ao calendário do ano de referência."""
    chave = [multiano.index.month, multiano.index.day, multiano.index.hour]
    media = multiano.groupby(chave)["fv_kw"].mean()
    valores = [media.loc[(m, d, h)] for m, d, h in zip(indice_alvo.month, indice_alvo.day, indice_alvo.hour)]
    return pd.Series(valores, index=indice_alvo, name="fv_kw")


def _minutos(hhmm):
    h, m = hhmm.split(":")
    return int(h) * 60 + int(m)


def fracao_ponta(indice, inicio, fim):
    """Fração de cada hora que cai dentro da ponta [inicio, fim) em dias úteis (0 no fim de semana)."""
    ini, fi = _minutos(inicio), _minutos(fim)
    h0 = pd.Series(indice.hour * 60, index=indice)
    sobreposicao = (h0 + 60).clip(upper=fi) - h0.clip(lower=ini)
    return (sobreposicao.clip(lower=0) / 60).where(indice.dayofweek < 5, 0.0)


def montar_serie(cfg):
    p = cfg["carga_sintetica"]
    carga = gerar_carga(cfg["projeto"]["ano_referencia"], cfg["projeto"]["fuso"],
                        p["demanda_pico_kw"], p["semente"], p["ruido_pct"], p["variacao_sazonal_pct"])
    multi = fv_multiano(cfg)
    fv_tip = fv_ano_tipico(multi, carga.index)

    s = carga.copy()
    s["fv_kw"] = fv_tip
    s["hora"] = s.index.hour
    s["mes"] = s.index.month
    s["dia_semana"] = s.index.dayofweek
    s["fim_de_semana"] = s["dia_semana"] >= 5
    s["ponta_frac"] = fracao_ponta(s.index, cfg["tarifas"]["ponta_inicio"], cfg["tarifas"]["ponta_fim"])
    s["ponta"] = s["ponta_frac"] > 0
    s["excedente_kw"] = (s["fv_kw"] - s["carga_kw"]).clip(lower=0)
    s["deficit_kw"] = (s["carga_kw"] - s["fv_kw"]).clip(lower=0)
    return s, multi


def relatorio(cfg, s, multi):
    kwp = cfg["fv"]["potencia_kwp"]
    base = (RAIZ / "data" / "raw" / "pvgis_base_usada.txt")
    base = base.read_text(encoding="utf-8") if base.exists() else "cache"
    anos = f"{cfg['fv']['anos_inicio']}–{cfg['fv']['anos_fim']}"
    ge = s["fv_kw"].sum()
    ce = s["carga_kw"].sum()
    linhas = [
        "# Relatório de qualidade dos dados",
        "",
        f"Gerado por `python -m src.dados`. Local: {cfg['local']['cidade']} "
        f"({cfg['local']['latitude']}, {cfg['local']['longitude']}).",
        "",
        "> **Atenção:** a curva de carga é **SINTÉTICA** (placeholder). Só a geração FV vem de fonte externa (PVGIS).",
        "",
        "## Fontes e tratamento",
        f"- Geração FV: PVGIS via pvlib, base de radiação `{base}`, anos {anos}, usina de {kwp} kWp, "
        f"inclinação {cfg['fv']['inclinacao_graus']}°, perdas {cfg['fv']['perdas_pct']}%.",
        "- Conversão de UTC para horário local (America/Recife), remoção de 29/02 e média por (mês, dia, hora) "
        "entre os anos para formar o ano típico.",
        "- Carga: perfil comercial paramétrico (dia útil/fim de semana), sazonalidade e ruído com semente fixa. "
        "Ver `src/carga_sintetica.py`.",
        "",
        "## Verificações",
        f"- Pontos na série: {len(s)} (esperado 8760).",
        f"- Valores ausentes: {int(s[['carga_kw', 'fv_kw']].isna().sum().sum())}.",
        f"- FV negativa: {int((s['fv_kw'] < 0).sum())} pontos.",
        f"- Anos de FV usados: {anos} (o ano típico é a média entre eles, o que suaviza a variabilidade interanual).",
        "",
        "## Indicadores do ano típico",
        f"- Consumo anual: {ce / 1000:,.1f} MWh; demanda máxima: {s['carga_kw'].max():.0f} kW.",
        f"- Geração FV anual: {ge / 1000:,.1f} MWh; produtividade: {ge / kwp:,.0f} kWh/kWp.",
        f"- FV / consumo: {100 * ge / ce:.1f}%.",
        f"- Excedente FV (hora a hora, sem bateria): {s['excedente_kw'].sum() / 1000:,.1f} MWh "
        f"({100 * s['excedente_kw'].sum() / ge:.1f}% da geração).",
        f"- Energia consumida na ponta ({cfg['tarifas']['ponta_inicio']} a {cfg['tarifas']['ponta_fim']}, dias úteis, com fração nas horas parciais): "
        f"{(s['carga_kw'] * s['ponta_frac']).sum() / 1000:,.1f} MWh; "
        f"déficit na ponta (o que a bateria poderia atender): {(s['deficit_kw'] * s['ponta_frac']).sum() / 1000:,.1f} MWh.",
        "",
    ]
    DOCS.mkdir(exist_ok=True)
    (DOCS / "relatorio_qualidade.md").write_text("\n".join(linhas), encoding="utf-8")


def main():
    cfg = carregar_config()
    PROC.mkdir(parents=True, exist_ok=True)
    s, multi = montar_serie(cfg)
    s.to_csv(PROC / "serie_horaria.csv")
    multi.to_csv(PROC / "fv_multiano.csv")
    relatorio(cfg, s, multi)
    print(f"serie_horaria.csv: {len(s)} linhas | FV {s['fv_kw'].sum()/1000:,.0f} MWh | carga {s['carga_kw'].sum()/1000:,.0f} MWh")


if __name__ == "__main__":
    main()
