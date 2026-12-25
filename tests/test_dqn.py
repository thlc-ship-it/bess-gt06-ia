"""Testes do DQN em numpy: física igual à do simulador, gradiente correto e pesos gravados que economizam."""
import numpy as np

from src import dqn
from src.simulador import carregar_caso, custo_anual, passo, simular


def test_passo_vetor_igual_ao_simulador():
    caso, rng = carregar_caso(), np.random.default_rng(0)
    for h in rng.integers(8760, size=300):
        e_nom = rng.uniform(25, 400, 9)
        e, pico, a = rng.uniform(0.1, 1, 9) * e_nom, rng.uniform(0, 150, 9), np.repeat([0, 1, 2], 3)
        vet = dqn.passo_vetor(caso, h, e, a, e_nom, pico)
        esc = np.array([passo(caso, h, e[i], a[i], e_nom[i], e_nom[i] / 3, pico[i]) for i in range(9)]).T
        assert np.allclose(vet, esc)


def test_gradiente_confere_com_diferenca_finita():
    rng = np.random.default_rng(1)
    w = [x.astype(float) for x in dqn.iniciar(rng)]
    x, a = rng.normal(size=(8, dqn.N_ENTRADAS)), rng.integers(3, size=8)
    y = dqn.prever(w, x)[0][np.arange(8), a] + rng.uniform(-0.5, 0.5, 8)      # erro < 1: Huber = quadrática
    perda = lambda: 0.5 * np.mean((dqn.prever(w, x)[0][np.arange(8), a] - y) ** 2)
    for p, g in zip(w, dqn.gradiente(w, x, a, y)):
        i = np.unravel_index(np.abs(g).argmax(), g.shape)
        p[i] += 1e-6; mais = perda(); p[i] -= 2e-6; menos = perda(); p[i] += 1e-6
        assert abs((mais - menos) / 2e-6 - g[i]) < 1e-5


def test_pesos_gravados_economizam():
    caso = carregar_caso()
    base = custo_anual(caso, simular(caso, None, 0, 0))
    assert base - custo_anual(caso, simular(caso, dqn.politica(caso, dqn.carregar_pesos(), 50), 50, 50 / 3)) > 0
