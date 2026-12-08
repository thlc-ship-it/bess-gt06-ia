"""E2: operação da bateria por Q-learning tabular (Sutton & Barto, cap. 6).

Estado: (hora do dia, dia útil ou não, a carga desta hora passa o pico do mês até agora?, estado de carga em 11 faixas).
Ações: MANTER, CARREGAR_REDE, DESCARREGAR.
Recompensa da hora: economia que a bateria deu nela (custo sem bateria - custo com bateria) - desgaste do que foi descarregado.
Inclui a demanda: quando a hora cria um novo pico do mês, o aumento do pico vezes a tarifa de demanda entra na conta.
Usar a economia, e não o custo total, tira da recompensa a parte da conta que a bateria não controla.
Cada episódio é um ano típico inteiro (8.760 horas).
"""
import numpy as np

from src.simulador import MANTER, custo_hora, passo

FAIXAS_SOC = 11


def estado(caso, h, soc, pico):
    novo_pico = int(caso["liquido"][h] > pico)       # visível em tempo real: carga atual x maior pico do mês até agora
    return caso["hora"][h], caso["util"][h], novo_pico, min(int(round(soc * (FAIXAS_SOC - 1))), FAIXAS_SOC - 1)


def treinar(caso, e_nom, p_nom, episodios=600, alfa=0.1, gama=0.99, semente=0):
    """Treina a tabela Q. Retorna (Q, recompensa total de cada episódio)."""
    rng = np.random.default_rng(semente)
    q = np.zeros((24, 2, 2, FAIXAS_SOC, 3))
    historico = []
    n = len(caso["liquido"])
    for ep in range(episodios):
        eps = max(0.05, 1.0 - ep / (0.7 * episodios))      # exploração cai de 100% para 5%
        e = caso["soc_min"] * e_nom
        total, mes, pico_sem, pico_com = 0.0, None, 0.0, 0.0
        for h in range(n):
            if caso["mes"][h] != mes:                        # a demanda é medida por mês
                mes, pico_sem, pico_com = caso["mes"][h], 0.0, 0.0
            s = estado(caso, h, e / e_nom, pico_com)
            a = int(rng.integers(3)) if rng.random() < eps else int(np.argmax(q[s]))
            e, compra, desc = passo(caso, h, e, a, e_nom, p_nom, pico_com)
            sobe_sem = max(0.0, caso["liquido"][h] - pico_sem)   # quanto o pico do mês subiu sem a bateria
            sobe_com = max(0.0, compra - pico_com)                # e com a bateria
            pico_sem, pico_com = pico_sem + sobe_sem, pico_com + sobe_com
            r = (custo_hora(caso, h, caso["liquido"][h]) - custo_hora(caso, h, compra) - desc * caso["desgaste"]
                 + caso["tarifa_demanda"] * (sobe_sem - sobe_com))
            s2 = estado(caso, (h + 1) % n, e / e_nom, pico_com)
            q[s + (a,)] += alfa * (r + gama * q[s2].max() - q[s + (a,)])
            total += r
        historico.append(total)
    return q, historico


def politica(caso, q):
    """Política gulosa da tabela treinada (sem exploração)."""
    return lambda h, soc, pico: int(np.argmax(q[estado(caso, h, soc, pico)])) if q is not None else MANTER
