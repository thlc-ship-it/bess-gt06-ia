"""Testes do leitor de PLD com um CSV sintético no formato presumido da CCEE (o formato real deve ser conferido ao baixar)."""
import pandas as pd

from src.pld import carregar, converter, ler_csv


def _csv(tmp_path, nome="pld_2025.csv"):
    linhas = ["MES_REFERENCIA;SUBMERCADO;PERIODO_COMERCIALIZACAO;DIA;HORA;PLD_HORA"]
    for sub in ("NORDESTE", "SUDESTE"):
        for dia in (1, 2):
            for hora in range(24):
                preco = 100 + hora + (0 if sub == "NORDESTE" else 1000)
                linhas.append(f"202501;{sub};1;{dia};{hora};{str(preco).replace('.', ',')},50")
    caminho = tmp_path / nome
    caminho.write_text("\n".join(linhas), encoding="utf-8")
    return caminho


def test_filtra_nordeste_e_converte(tmp_path):
    df = converter(ler_csv(_csv(tmp_path)))
    assert len(df) == 48 and set(df["submercado"]) == {"NE"}
    assert df["datahora"].min() == pd.Timestamp("2025-01-01 00:00")
    assert df["datahora"].max() == pd.Timestamp("2025-01-02 23:00")
    assert df["pld_rs_mwh"].max() < 1000  # nenhum preço do Sudeste entrou


def test_preco_com_virgula_decimal(tmp_path):
    df = converter(ler_csv(_csv(tmp_path)))
    assert abs(df.loc[df["datahora"] == pd.Timestamp("2025-01-01 05:00"), "pld_rs_mwh"].iloc[0] - 105.50) < 1e-9


def test_carregar_remove_duplicados(tmp_path):
    a, b = _csv(tmp_path, "a.csv"), _csv(tmp_path, "b.csv")
    df = carregar([a, b])
    assert len(df) == 48 and df["datahora"].is_monotonic_increasing
