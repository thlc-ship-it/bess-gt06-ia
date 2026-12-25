"""Treina o Q-learning (E2) dos 16 tamanhos do app e grava num arquivo só, para o app abrir sem esperar o treino.

Uso:  python -m src.pretreino      (usa vários núcleos)
Saída: data/processed/qlearning_tabelas.npz (chaves "25" a "400", em kWh). Mesma semente e mesmos 600 episódios do
estudo, então as tabelas são idênticas às que o app treinaria. Rode de novo se mudar carga, FV, tarifa ou bateria.
"""
import os
from concurrent.futures import ProcessPoolExecutor

import numpy as np

from src import qlearning as ql
from src.simulador import PROC, carregar_caso

TAMANHOS_APP = range(25, 401, 25)
ARQUIVO = PROC / "qlearning_tabelas.npz"


def _um(e):
    return str(e), ql.treinar(carregar_caso(), e, e / 3)[0]


def main():
    with ProcessPoolExecutor(max(1, (os.cpu_count() or 2) - 4)) as ex:
        tabelas = dict(ex.map(_um, TAMANHOS_APP))
    np.savez_compressed(ARQUIVO, **tabelas)
    print(f"{ARQUIVO.name}: {len(tabelas)} tamanhos, {ARQUIVO.stat().st_size / 1024:.0f} KB")


if __name__ == "__main__":
    main()
