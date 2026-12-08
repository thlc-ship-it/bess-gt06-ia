"""Robustez do Q-learning (várias sementes) e sensibilidade do VPL da bateria escolhida.

Uso:  python -m src.sensibilidade      (cerca de 10 min; antes: dados e base)
Saída: docs/resultados/robustez.csv, sensibilidade.csv e sensibilidade.md
"""
import sys

import pandas as pd

from src import qlearning as ql
from src.economia import avaliar, premissas
from src.estudo import DURACAO_H, SAIDA
from src.simulador import carregar_caso, custo_anual, regra_simples, simular

SEMENTES = range(5)
TAMANHOS = [50, 400]       # o melhor tamanho e o maior, onde o Q-learning mais se afasta da regra
ESCOLHIDO = 50


def main():
    sys.stdout.reconfigure(encoding="utf-8")       # o console do Windows não imprime o sinal "−"
    caso, pr = carregar_caso(), premissas()
    base = custo_anual(caso, simular(caso, None, 0, 0))
    rob, eco_esc = [], {}
    for e in TAMANHOS:
        p = e / DURACAO_H
        e1 = base - custo_anual(caso, simular(caso, regra_simples(caso), e, p))
        for s in SEMENTES:
            q, _ = ql.treinar(caso, e, p, semente=s)
            e2 = base - custo_anual(caso, simular(caso, ql.politica(caso, q), e, p))
            rob.append({"energia_kwh": e, "semente": s, "economia_E1_rs": round(e1), "economia_E2_rs": round(e2), "ganho_E2_pct": round(100 * (e2 / e1 - 1), 1)})
            print(f"{e} kWh, semente {s}: E2 {e2:,.0f} x E1 {e1:,.0f}")
        if e == ESCOLHIDO:
            eco_esc = {"E1 regra simples": e1, "E2 Q-learning": sum(r["economia_E2_rs"] for r in rob if r["energia_kwh"] == e) / len(SEMENTES)}
    rob = pd.DataFrame(rob)
    rob.to_csv(SAIDA / "robustez.csv", index=False, encoding="utf-8-sig")

    # shortcut: "economia ±20%" representa tarifa ou carga diferentes sem re-treinar a política (a economia é quase proporcional à tarifa)
    casos = [("Base", {}, 1.0), ("TMA 12%", {"tma": 0.12}, 1.0), ("TMA 20%", {"tma": 0.20}, 1.0),
             ("Bateria −30%", {"bateria_rs_kwh": 0.7 * pr["bateria_rs_kwh"]}, 1.0), ("Bateria +30%", {"bateria_rs_kwh": 1.3 * pr["bateria_rs_kwh"]}, 1.0),
             ("Reajuste 0% a.a.", {"reajuste": 0.0}, 1.0), ("Reajuste 8% a.a.", {"reajuste": 0.08}, 1.0),
             ("Economia −20%", {}, 0.8), ("Economia +20%", {}, 1.2)]
    p = ESCOLHIDO / DURACAO_H
    sens = pd.DataFrame([{"cenario": nome, **{f"vpl_{k.split()[0]}_rs": round(avaliar(eco * f, ESCOLHIDO, p, {**pr, **mud})["vpl_rs"]) for k, eco in eco_esc.items()}}
                         for nome, mud, f in casos])
    sens.to_csv(SAIDA / "sensibilidade.csv", index=False, encoding="utf-8-sig")

    resumo = rob.groupby("energia_kwh").agg(E1=("economia_E1_rs", "first"), E2_media=("economia_E2_rs", "mean"),
                                             E2_min=("economia_E2_rs", "min"), E2_max=("economia_E2_rs", "max")).round(0)
    md = lambda df: "| " + " | ".join(df.columns) + " |\n|" + "---|" * len(df.columns) + "\n" + "\n".join(  # noqa: E731
        "| " + " | ".join(str(v) for v in r) + " |" for r in df.itertuples(index=False))
    (SAIDA / "sensibilidade.md").write_text(
        f"# Robustez e sensibilidade\n\n## Robustez do Q-learning ({len(SEMENTES)} sementes)\n\nEconomia no 1º ano (R$):\n\n"
        + md(resumo.reset_index()) + f"\n\n## Sensibilidade do VPL (bateria de {ESCOLHIDO} kWh)\n\n" + md(sens) + "\n", encoding="utf-8")
    print(resumo.to_string(), "\n", sens.to_string(index=False))


if __name__ == "__main__":
    main()
