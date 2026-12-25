"""PLD horário do submercado Nordeste a partir dos CSVs anuais da CCEE (dados abertos, CC-BY 4.0).

Uso: baixe os CSVs de https://dadosabertos.ccee.org.br/dataset/pld_horario, coloque em data/raw/pld/ e rode
    python -m src.pld
Saídas: data/processed/pld_horario_NE.csv (datahora, pld_rs_mwh, submercado) e docs/pld_ne.md.
"""
import unicodedata
from pathlib import Path

import pandas as pd

from src.dados import carregar_config, fracao_ponta

RAIZ = Path(__file__).resolve().parent.parent
RAW = RAIZ / "data" / "raw" / "pld"
PROC = RAIZ / "data" / "processed"
DOCS = RAIZ / "docs"


def _norm(texto):
    s = unicodedata.normalize("NFKD", str(texto)).encode("ascii", "ignore").decode().upper().strip()
    return s.replace(" ", "_")


def _achar(colunas, *prefixos):
    for p in prefixos:
        for c in colunas:
            if c == p or c.startswith(p):
                return c
    return None


def _preco(serie):
    s = serie.astype(str).str.strip()
    com_virgula = s.str.contains(",", regex=False)
    s = s.where(~com_virgula, s.str.replace(".", "", regex=False).str.replace(",", ".", regex=False))
    return pd.to_numeric(s, errors="coerce")


def ler_csv(caminho):
    """Lê um CSV da CCEE (separador ; ou ,) e normaliza os nomes das colunas."""
    for sep in (";", ","):
        df = pd.read_csv(caminho, sep=sep, encoding="utf-8-sig", dtype=str)
        if df.shape[1] > 1:
            break
    df.columns = [_norm(c) for c in df.columns]
    return df


def converter(df, origem=""):
    """Devolve DataFrame com datahora (hora local), pld_rs_mwh e submercado (já filtrado para o Nordeste)."""
    cols = list(df.columns)
    c_sub = _achar(cols, "SUBMERCADO")
    c_pld = _achar(cols, "PLD")
    c_hora = _achar(cols, "HORA")
    c_data = _achar(cols, "DATA")
    c_dia = _achar(cols, "DIA")
    c_mes = _achar(cols, "MES_REFERENCIA", "MES")
    if not (c_sub and c_pld and c_hora and (c_data or c_dia)):
        raise ValueError(f"Colunas não reconhecidas em {origem}: {cols}")

    ne = df[df[c_sub].map(_norm).isin(["NORDESTE", "NE"])].copy()
    if c_data:
        data = pd.to_datetime(ne[c_data], dayfirst=False, errors="coerce")
    elif ne[c_dia].str.contains(r"[-/]", regex=True).any():
        data = pd.to_datetime(ne[c_dia], errors="coerce")
    else:
        ref = ne[c_mes].str.replace(r"\D", "", regex=True)
        data = pd.to_datetime(ref.str[:4] + "-" + ref.str[4:6] + "-" + ne[c_dia].str.zfill(2), errors="coerce")
    hora = pd.to_numeric(ne[c_hora], errors="coerce")
    out = pd.DataFrame({"datahora": data + pd.to_timedelta(hora, unit="h"), "pld_rs_mwh": _preco(ne[c_pld]), "submercado": "NE"})
    return out.dropna(subset=["datahora", "pld_rs_mwh"])


def carregar(caminhos):
    partes = [converter(ler_csv(c), str(c)) for c in caminhos]
    df = pd.concat(partes, ignore_index=True).drop_duplicates(subset="datahora").sort_values("datahora")
    return df.reset_index(drop=True)


def relatorio(df, cfg):
    s = df.set_index("datahora")
    frac = fracao_ponta(s.index, cfg["tarifas"]["ponta_inicio"], cfg["tarifas"]["ponta_fim"])
    linhas = ["# PLD horário do Nordeste (CCEE)", "",
              "Fonte: [CCEE, Dados Abertos, PLD_HORARIO](https://dadosabertos.ccee.org.br/dataset/pld_horario), licença CC-BY 4.0. "
              "Gerado por `python -m src.pld`.", "",
              f"- Período: {df['datahora'].min():%d/%m/%Y %H:%M} a {df['datahora'].max():%d/%m/%Y %H:%M}; {len(df)} horas.", ""]
    esperadas = int((df["datahora"].max() - df["datahora"].min()) / pd.Timedelta(hours=1)) + 1
    linhas.append(f"- Horas esperadas no intervalo: {esperadas}; faltando: {esperadas - len(df)}.")
    def ponta_fora(g):
        f = frac.loc[g.index]
        return (g * f).sum() / f.sum(), (g * (1 - f)).sum() / (1 - f).sum()

    linhas += ["", f"Ponta: {cfg['tarifas']['ponta_inicio']} a {cfg['tarifas']['ponta_fim']} em dias úteis (com fração nas horas parciais). Valores em R$/MWh.", "",
               "| Período | Horas | Média | Mínimo | Máximo | Média na ponta | Média fora da ponta | Diferença |", "|---|---|---|---|---|---|---|---|"]
    periodos = [(str(ano), g) for ano, g in s["pld_rs_mwh"].groupby(s.index.year)]
    periodos.append(("Últimos 12 meses", s["pld_rs_mwh"][s.index > s.index.max() - pd.Timedelta(days=365)]))
    for nome, g in periodos:
        p, o = ponta_fora(g)
        linhas.append(f"| {nome} | {len(g)} | {g.mean():,.2f} | {g.min():,.2f} | {g.max():,.2f} | {p:,.2f} | {o:,.2f} | {p - o:,.2f} |")
    linhas += ["", "- A diferença entre a ponta e o resto do dia cresceu muito: em 2023 e 2024 o preço era baixo e quase plano; em 2025 e 2026 aparece um pico no fim da tarde.",
               "- Os horários dos arquivos da CCEE são de Brasília (UTC-3), o mesmo fuso de Recife."]
    return "\n".join(linhas) + "\n"


def main():
    caminhos = sorted(RAW.glob("*.csv"))
    if not caminhos:
        raise SystemExit(f"Nenhum CSV em {RAW}. Baixe os arquivos em dadosabertos.ccee.org.br/dataset/pld_horario.")
    df = carregar(caminhos)
    PROC.mkdir(parents=True, exist_ok=True)
    df.assign(datahora=df["datahora"].dt.strftime("%Y-%m-%d %H:%M:%S")).to_csv(PROC / "pld_horario_NE.csv", index=False)
    DOCS.mkdir(exist_ok=True)
    (DOCS / "pld_ne.md").write_text(relatorio(df, carregar_config()), encoding="utf-8")
    print(f"pld_horario_NE.csv: {len(df)} horas, {df['datahora'].min()} a {df['datahora'].max()}")


if __name__ == "__main__":
    main()
