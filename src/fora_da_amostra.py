"""Teste fora da amostra do Q-learning: treina no ano típico e avalia nos anos reais de 2015 a 2020.

Por quê: hoje o agente treina e é avaliado no mesmo ano (típico). Se ele só "decorou" esse ano, a economia
cai quando a geração solar muda. Aqui a tabela Q é treinada UMA vez por tamanho e depois só aplicada (sem
aprender) em cada ano real, onde só a geração FV muda (a carga e a ponta continuam as do caso normal).

Uso:  python -m src.fora_da_amostra
Saída: docs/resultados/fora_da_amostra.csv e fora_da_amostra.md
"""
from pathlib import Path

import numpy as np
import pandas as pd

from src import qlearning as ql
from src.dados import carregar_config, fv_multiano
from src.economia import avaliar, premissas
from src.simulador import carregar_caso, custo_anual, regra_simples, simular

SAIDA = Path(__file__).resolve().parent.parent / "docs" / "resultados"
ANOS = range(2015, 2021)
TAMANHOS_KWH = [50, 400]
DURACAO_H = 3          # potência = energia / 3 h (igual ao estudo principal)
HORAS_ANO = 8760


def fv_por_ano(multiano):
    """Geração FV (kW) de cada ano em 8.760 horas: sem 29/02; horas que faltam no fim do ano viram 0."""
    saida = {}
    for ano in ANOS:
        s = multiano.loc[multiano.index.year == ano, "fv_kw"]
        s = s[~((s.index.month == 2) & (s.index.day == 29))]
        v = s.to_numpy(dtype=float)
        if len(v) > HORAS_ANO:
            raise ValueError(f"{ano}: {len(v)} horas (esperado no máximo {HORAS_ANO})")
        # em 2020 faltam as 3 últimas horas de 31/12 (21h a 23h): é noite, então completa com 0
        saida[ano] = np.concatenate([v, np.zeros(HORAS_ANO - len(v))])
    return saida


def main():
    SAIDA.mkdir(parents=True, exist_ok=True)
    fv = fv_por_ano(fv_multiano(carregar_config()))
    casos = {"tipico": carregar_caso(), **{ano: carregar_caso(serie=v) for ano, v in fv.items()}}
    pr, linhas = premissas(), []
    for e in TAMANHOS_KWH:
        p = e / DURACAO_H
        q, _ = ql.treinar(casos["tipico"], e, p)           # treino UMA vez, no ano típico
        for nome, caso in casos.items():
            custo_sem = custo_anual(caso, simular(caso, None, 0, 0))
            eco1 = custo_sem - custo_anual(caso, simular(caso, regra_simples(caso), e, p))
            eco2 = custo_sem - custo_anual(caso, simular(caso, ql.politica(caso, q), e, p))
            gen = float(fv[nome].sum()) / 1000 if nome != "tipico" else None   # o típico é preenchido depois
            linhas.append({"ano": nome, "fv_mwh": gen, "energia_kwh": e, "potencia_kw": round(p, 1),
                           "economia_e1_rs": round(eco1), "economia_e2_rs": round(eco2),
                           "e2_menos_e1_pct": round(100 * (eco2 / eco1 - 1), 1),
                           # shortcut: VPL supondo que a economia deste ano se repete nos 10 anos (com reajuste e degradação)
                           "vpl_e1_rs": round(avaliar(eco1, e, p, pr)["vpl_rs"]), "vpl_e2_rs": round(avaliar(eco2, e, p, pr)["vpl_rs"])})
        print(f"{e} kWh pronto")
    df = pd.DataFrame(linhas)
    tip = pd.read_csv(Path(__file__).resolve().parent.parent / "data" / "processed" / "serie_horaria.csv").fv_kw.sum() / 1000
    df.loc[df.ano == "tipico", "fv_mwh"] = tip
    df["fv_mwh"] = df.fv_mwh.round(1)
    df.to_csv(SAIDA / "fora_da_amostra.csv", index=False, encoding="utf-8-sig")
    (SAIDA / "fora_da_amostra.md").write_text(
        "# Q-learning treinado no ano típico e testado em 2015-2020\n\n"
        "Economia anual (R$, com impostos e demanda) = custo sem bateria no ano - custo com bateria no ano. "
        "Linha 'tipico' = ano de treino (referência).\n\n"
        "| " + " | ".join(df.columns) + " |\n|" + "---|" * len(df.columns) + "\n"
        + "\n".join("| " + " | ".join(str(v) for v in row) + " |" for row in df.itertuples(index=False)) + "\n",
        encoding="utf-8")
    print(df.to_string(index=False))


if __name__ == "__main__":
    main()
