"""Fatura mensal de energia (Tarifa Verde A4) a partir de um ano simulado.

Uso:  python -m src.fatura   (gera docs/resultados/fatura_mensal.csv e fig_fatura_mensal.png, bateria de 50 kWh)

Partes da fatura, todas com impostos (os preços de carregar_caso() já vêm com ICMS, PIS e COFINS em cascata):
- energia na ponta e fora da ponta: kWh comprados em cada hora vezes o preço da hora;
- crédito: kWh injetados (sobra solar) vezes o crédito da Tabela 4 da REH 3.583/2026; entra com sinal negativo;
- demanda: maior compra horária do mês (kW) vezes a tarifa de demanda (Tarifa Verde: demanda única).
Atenção: as horas 17 e 20 são metade ponta (17:30 e 20:29). Elas entram na coluna da ponta com o preço médio da hora,
que já mistura ponta e fora da ponta. Por isso a soma das colunas bate exatamente com custo_anual().
"""
from pathlib import Path

import numpy as np
import pandas as pd

COLUNAS = ["energia_ponta_rs", "energia_fora_ponta_rs", "credito_rs", "demanda_kw", "demanda_rs", "total_rs"]


def fatura_mensal(caso, r):
    """Uma linha por mês (índice = mês 1 a 12) com as colunas de COLUNAS."""
    compra = r.compra_kwh.to_numpy()
    comprado = np.maximum(compra, 0)          # kWh tirados da rede
    injetado = np.minimum(compra, 0)          # kWh mandados para a rede (negativo)
    h = pd.DataFrame({
        "mes": caso["mes"],
        "energia_ponta_rs": np.where(caso["ponta"], comprado * caso["preco"], 0.0),
        "energia_fora_ponta_rs": np.where(caso["ponta"], 0.0, comprado * caso["preco"]),
        "credito_rs": injetado * caso["credito"],
        "compra_kw": comprado,                # 1 hora: kWh comprados na hora = kW médios da hora
    })
    f = h.groupby("mes").agg(energia_ponta_rs=("energia_ponta_rs", "sum"),
                             energia_fora_ponta_rs=("energia_fora_ponta_rs", "sum"),
                             credito_rs=("credito_rs", "sum"),
                             demanda_kw=("compra_kw", "max"))
    f["demanda_rs"] = f.demanda_kw * caso["tarifa_demanda"]
    f["total_rs"] = f.energia_ponta_rs + f.energia_fora_ponta_rs + f.credito_rs + f.demanda_rs
    return f[COLUNAS]


def main(e_nom=50):
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    from src.simulador import carregar_caso, regra_simples, simular

    saida = Path(__file__).resolve().parent.parent / "docs" / "resultados"
    caso = carregar_caso()
    sem = fatura_mensal(caso, simular(caso, None, 0, 0))
    com = fatura_mensal(caso, simular(caso, regra_simples(caso), e_nom, e_nom / 3))
    tab = pd.concat({"sem_bateria": sem, f"com_{e_nom}kWh": com}, axis=1).round(0)
    tab.to_csv(saida / "fatura_mensal.csv", encoding="utf-8-sig")

    meses = ["jan", "fev", "mar", "abr", "mai", "jun", "jul", "ago", "set", "out", "nov", "dez"]
    x = np.arange(12)
    fig, ax = plt.subplots(figsize=(7, 3.6))
    ax.bar(x - 0.2, sem.total_rs / 1000, 0.4, label="Sem bateria", color="#9aa5b1")
    ax.bar(x + 0.2, com.total_rs / 1000, 0.4, label=f"Com bateria de {e_nom} kWh (regra simples)", color="#2b6cb0")
    ax.set(xticks=x, xticklabels=meses, ylabel="Fatura do mês (R$ mil)")
    ax.legend(frameon=False, fontsize=8, ncol=2, loc="lower center", bbox_to_anchor=(0.5, 1.0))
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(saida / "fig_fatura_mensal.png", dpi=200)
    print(tab.to_string())
    print(f"Ano: sem R$ {sem.total_rs.sum():,.0f}; com R$ {com.total_rs.sum():,.0f}")


if __name__ == "__main__":
    main()
