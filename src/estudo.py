"""Estudo do caso único: roda a regra simples (E1) e o Q-learning (E2) para alguns tamanhos de bateria.

Uso:  python -m src.estudo      (antes: python -m src.dados e python -m src.base)
Saída: docs/resultados/ (resultados.csv, resultados.md e figuras)
"""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

from src import qlearning as ql  # noqa: E402
from src.economia import avaliar, premissas  # noqa: E402
from src.simulador import carregar_caso, custo_anual, custo_demanda, regra_simples, simular  # noqa: E402

SAIDA = Path(__file__).resolve().parent.parent / "docs" / "resultados"
TAMANHOS_KWH = [25, 50, 100, 200, 300, 400]
DURACAO_H = 3          # potência = energia / 3 h: a ponta dura 3 h (17:30 às 20:29)
TAMANHO_DESTAQUE = 50


def preco_que_zera_vpl(eco, e, p, pr):
    """Preço da bateria (R$/kWh) que zera o VPL; o VPL é linear nesse preço."""
    v1 = avaliar(eco, e, p, pr)["vpl_rs"]
    v2 = avaliar(eco, e, p, {**pr, "bateria_rs_kwh": pr["bateria_rs_kwh"] - 100})["vpl_rs"]
    return pr["bateria_rs_kwh"] - 100 * v1 / (v1 - v2)


def main():
    SAIDA.mkdir(parents=True, exist_ok=True)
    caso, pr = carregar_caso(), premissas()
    sem = simular(caso, None, 0, 0)
    custo_base, demanda_base = custo_anual(caso, sem), custo_demanda(caso, sem.compra_kwh.to_numpy())
    linhas, guardado = [], {}
    for e in TAMANHOS_KWH:
        p = e / DURACAO_H
        q, hist = ql.treinar(caso, e, p)
        for nome, pol in (("E1 regra simples", regra_simples(caso)), ("E2 Q-learning", ql.politica(caso, q))):
            r = simular(caso, pol, e, p)
            eco = custo_base - custo_anual(caso, r)
            a = avaliar(eco, e, p, pr)
            linhas.append({"estrategia": nome, "energia_kwh": e, "potencia_kw": round(p, 1), "economia_ano1_rs": round(eco),
                           "da_demanda_rs": round(demanda_base - custo_demanda(caso, r.compra_kwh.to_numpy())),
                           "ciclos_ano": round(r.descarga_kwh.sum() / (caso["soc_max"] - caso["soc_min"]) / e),
                           "investimento_rs": round(a["capex_rs"]), "vpl_rs": round(a["vpl_rs"]),
                           "tir_pct": None if a["tir"] is None else round(100 * a["tir"], 1),
                           "payback_anos": None if a["payback_anos"] is None else round(a["payback_anos"], 1),
                           "payback_desc_anos": None if a["payback_desc_anos"] is None else round(a["payback_desc_anos"], 1),
                           "preco_bateria_vpl_zero_rs_kwh": round(preco_que_zera_vpl(eco, e, p, pr))})
            if e == TAMANHO_DESTAQUE:
                guardado[nome] = r
        if e == TAMANHO_DESTAQUE:
            guardado["hist"] = hist
        print(f"{e} kWh pronto")
    df = pd.DataFrame(linhas)
    df.to_csv(SAIDA / "resultados.csv", index=False, encoding="utf-8-sig")
    (SAIDA / "resultados.md").write_text(
        f"# Resultados do caso único\n\nCusto anual de energia sem bateria: R$ {custo_base:,.0f} (com impostos).\n\n".replace(",", ".")
        + "| " + " | ".join(df.columns) + " |\n|" + "---|" * len(df.columns) + "\n"
        + "\n".join("| " + " | ".join(str(v) for v in row) + " |" for row in df.itertuples(index=False)) + "\n", encoding="utf-8")
    figuras(caso, df, guardado)
    print(df.to_string(index=False))


def figuras(caso, df, g):
    fig, ax = plt.subplots(figsize=(7, 4))
    for nome, d in df.groupby("estrategia"):
        ax.plot(d.energia_kwh, d.vpl_rs / 1000, "o-", label=nome)
    ax.axhline(0, color="gray", lw=0.8)
    ax.set(xlabel="Capacidade da bateria (kWh)", ylabel="VPL em 10 anos (mil R$)", title="VPL por tamanho de bateria")
    ax.legend(); fig.tight_layout(); fig.savefig(SAIDA / "fig_vpl_por_tamanho.png", dpi=160); plt.close(fig)

    fig, ax = plt.subplots(figsize=(7, 4))
    ax.plot([x / 1000 for x in g["hist"]])
    ax.set(xlabel="Episódio (1 ano simulado)", ylabel="Recompensa no episódio\n(economia − desgaste, mil R$)", title=f"Aprendizado do Q-learning ({TAMANHO_DESTAQUE} kWh)")
    fig.tight_layout(); fig.savefig(SAIDA / "fig_aprendizado.png", dpi=160); plt.close(fig)

    dia = next(h for h in range(24 * 150, len(caso["hora"])) if caso["hora"][h] == 0 and caso["util"][h])  # um dia útil de junho
    hs = range(dia, dia + 24)
    fig, axs = plt.subplots(2, 1, figsize=(7, 6), sharex=True)
    axs[0].plot(range(24), [caso["liquido"][h] for h in hs], "k--", label="Carga menos FV (sem bateria)")
    for nome, r in g.items():
        if nome != "hist":
            axs[0].plot(range(24), r.compra_kwh.iloc[list(hs)], label=f"Compra da rede, {nome}")
            axs[1].plot(range(24), 100 * r.soc.iloc[list(hs)], label=nome)
    for a in axs:
        a.axvspan(17.5, 20.5, color="orange", alpha=0.15)
    axs[0].set(ylabel="kWh na hora", title=f"Dia útil típico com bateria de {TAMANHO_DESTAQUE} kWh (faixa laranja: ponta)")
    axs[1].set(xlabel="Hora", ylabel="Estado de carga (%)")
    axs[0].legend(fontsize=7); axs[1].legend(fontsize=7)
    fig.tight_layout(); fig.savefig(SAIDA / "fig_dia_tipico.png", dpi=160); plt.close(fig)


if __name__ == "__main__":
    main()
