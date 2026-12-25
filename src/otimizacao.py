"""E3: teto teórico da operação, por otimização linear com previsão perfeita do ano inteiro (HiGHS, via scipy).

Conhece de antemão a carga, a geração solar e as tarifas das 8.760 horas e escolhe, hora a hora, quanto carregar
e descarregar para minimizar energia + demanda + desgaste. Nenhuma estratégia real (sem conhecer o futuro) pode
fazer melhor; por isso serve de régua: quanto do ganho máximo a regra (E1) e o Q-learning (E2) capturam.

Mesmas regras físicas do simulador: limites de estado de carga e de potência, metade das perdas na carga e metade
na descarga, a bateria não injeta na rede (só a sobra solar é injetada) e a demanda é o maior pico de compra do mês.
Carga e descarga na mesma hora nunca compensam (só perderiam energia), então o problema é linear (LP): não precisa
das variáveis binárias de um MILP. A função `resolver` confere isso na solução.
"""
import numpy as np
import pandas as pd
from scipy import sparse
from scipy.optimize import linprog


def resolver(caso, e_nom, p_nom, desgaste=True):
    """Operação ótima do ano. Retorna DataFrame hora a hora (mesmas colunas do simulador)."""
    liq = caso["liquido"]
    n = len(liq)
    sobra = np.maximum(-liq, 0.0)
    eta = caso["eficiencia"] ** 0.5
    meses = pd.factorize(caso["mes"])[0]
    nm = meses.max() + 1
    # Variáveis: c (carga), d (descarga), e (energia no FIM da hora), compra, injeção, pico de cada mês.
    C, D, E, B, X = (np.arange(n) + k * n for k in range(5))
    P = 5 * n + np.arange(nm)
    nv = 5 * n + nm
    custo = np.zeros(nv)
    custo[B] = caso["preco"]
    custo[X] = -caso["credito"]
    custo[P] = caso["tarifa_demanda"]
    if desgaste:
        custo[D] = caso["desgaste"]

    h = np.arange(n)
    um = np.ones(n)
    # Igualdades. Balanço: compra - injeção - c + d = carga - FV.
    # Energia: e[h] - e[h-1] - eta*c[h] + d[h]/eta = 0 (e[-1] = estado inicial, no mínimo).
    linhas = np.concatenate([h] * 4 + [n + h] * 3 + [n + h[1:]])
    cols = np.concatenate([B, X, C, D, E, C, D, E[:-1]])
    vals = np.concatenate([um, -um, -um, um, um, -eta * um, um / eta, -np.ones(n - 1)])
    a_eq = sparse.csr_matrix((vals, (linhas, cols)), shape=(2 * n, nv))
    e0 = caso["soc_min"] * e_nom
    b_eq = np.concatenate([liq, np.r_[e0, np.zeros(n - 1)]])
    # Desigualdades: compra[h] - pico[mês] <= 0; e o ano termina com pelo menos a energia inicial (-e[n-1] <= -e0).
    a_ub = sparse.vstack([
        sparse.csr_matrix((np.r_[um, -um], (np.r_[h, h], np.r_[B, P[meses]])), shape=(n, nv)),
        sparse.csr_matrix(([-1.0], ([0], [E[-1]])), shape=(1, nv)),
    ])
    b_ub = np.r_[np.zeros(n), -e0]
    lim = np.zeros((nv, 2))
    lim[:, 1] = np.inf
    lim[C, 1] = lim[D, 1] = p_nom
    lim[E] = caso["soc_min"] * e_nom, caso["soc_max"] * e_nom
    lim[X, 1] = sobra                                  # só a sobra solar vai para a rede
    r = linprog(custo, A_ub=a_ub, b_ub=b_ub, A_eq=a_eq, b_eq=b_eq, bounds=lim, method="highs")
    if r.status != 0:
        raise RuntimeError(f"otimização não convergiu: {r.message}")
    x = r.x
    c, d = x[C], x[D]
    # Checagem da linearização: carga e descarga simultâneas desprezíveis.
    assert float(np.minimum(c, d).max(initial=0.0)) < 1e-6 * max(p_nom, 1.0), "carga e descarga na mesma hora"
    compra = x[B] - x[X]
    custo_h = np.where(compra > 0, compra * caso["preco"], compra * caso["credito"])
    return pd.DataFrame({"soc": x[E] / e_nom if e_nom else np.zeros(n), "compra_kwh": compra,
                         "custo_rs": custo_h, "descarga_kwh": d})
