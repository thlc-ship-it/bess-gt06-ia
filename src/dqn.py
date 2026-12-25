"""E4: operação da bateria por DQN (rede neural no lugar da tabela), escrito em numpy: não precisa de PyTorch.

Uma única rede serve para qualquer tamanho de 25 a 400 kWh, porque o tamanho da bateria é uma das entradas.
Mesmas ações, mesma recompensa e mesma informação em tempo real do Q-learning (E2), mas com valores contínuos
(a tabela só vê faixas): hora, dia útil, estado de carga, carga líquida, pico do mês e tamanho.
Double DQN com memória de repetição, rede-alvo e Adam; 64 baterias de tamanhos sorteados são simuladas ao mesmo tempo.
Potência = energia / 3 h, como no estudo.

Uso:  python -m src.dqn      (alguns minutos)
       python -c "from src.dqn import comparar; comparar()"      (só refaz as tabelas, sem treinar)
Saída: data/processed/dqn_pesos.npz, docs/resultados/v3/dqn.csv (E1, E2, E4 e teto E3, por tamanho) e
dqn_anos_reais.csv (sol de 2015 a 2020)
"""
import numpy as np

from src.simulador import CARREGAR_REDE, DESCARREGAR, PROC

ARQUIVO = PROC / "dqn_pesos.npz"
TAMANHOS = (25, 50, 100, 200, 300, 400)
N_ENTRADAS, OCULTA = 11, 64


def entradas(caso, h, soc, pico, e_nom):
    """Vetor de estado. h, soc, pico e e_nom podem ser escalares ou vetores (uma bateria por posição)."""
    liq, p = caso["liquido"][h], e_nom / 3
    a = 2 * np.pi * caso["hora"][h] / 24
    um = np.ones_like(soc)
    return np.stack([np.sin(a) * um, np.cos(a) * um, np.sin(2 * a) * um, np.cos(2 * a) * um, caso["util"][h] * um,
                     caso["ponta"][h] * um, 2 * soc - 1, liq / 100 * um, np.clip((liq - pico) / p, -3, 3),
                     np.clip(liq / p, -3, 3) * um, np.log2(e_nom / 100) / 2 * um], axis=-1)


def passo_vetor(caso, h, e, acao, e_nom, pico):
    """simulador.passo para várias baterias de uma vez (igualdade conferida em tests/test_dqn.py)."""
    eta, p = caso["eficiencia"] ** 0.5, e_nom / 3
    e_min, e_max = caso["soc_min"] * e_nom, caso["soc_max"] * e_nom
    liq = caso["liquido"][h]
    sol = np.minimum(np.minimum(max(-liq, 0.0), p), (e_max - e) / eta)
    e, liq = e + sol * eta, liq + sol
    c = np.minimum(np.minimum(p - sol, (e_max - e) / eta), np.maximum(pico - liq, 0.0)) * (acao == CARREGAR_REDE)
    d = np.minimum(np.minimum(p, (e - e_min) * eta), np.maximum(liq, 0.0)) * (acao == DESCARREGAR)
    return e + c * eta - d / eta, liq + c - d, d


def iniciar(rng):
    d = [N_ENTRADAS, OCULTA, OCULTA, 3]
    w = []
    for i, o in zip(d, d[1:]):
        w += [rng.normal(0, np.sqrt(2 / i), (i, o)).astype(np.float32), np.zeros(o, np.float32)]
    return w


def prever(w, x):
    h1 = np.maximum(x @ w[0] + w[1], 0)
    h2 = np.maximum(h1 @ w[2] + w[3], 0)
    return h2 @ w[4] + w[5], h1, h2


def gradiente(w, x, a, alvo):
    """Gradiente da perda de Huber entre Q(x, a) e o alvo."""
    q, h1, h2 = prever(w, x)
    n = len(x)
    g = np.zeros_like(q)
    g[np.arange(n), a] = np.clip(q[np.arange(n), a] - alvo, -1, 1) / n
    d2 = (g @ w[4].T) * (h2 > 0)
    d1 = (d2 @ w[2].T) * (h1 > 0)
    return [x.T @ d1, d1.sum(0), h1.T @ d2, d2.sum(0), h2.T @ g, g.sum(0)]


def politica(caso, w, e_nom):
    """Política gulosa da rede, na mesma forma que o simulador usa."""
    return lambda h, soc, pico: int(np.argmax(prever(w, entradas(caso, h, soc, pico, e_nom))[0]))


def carregar_pesos():
    with np.load(ARQUIVO) as z:
        return [z[f"w{i}"] for i in range(6)]


def simular_vetor(caso, w, tamanhos):
    """Ano inteiro com a política gulosa, todos os tamanhos juntos. Retorna o objetivo (R$): custo + desgaste."""
    e_nom = np.asarray(tamanhos, float)
    e, pico, mes, total = caso["soc_min"] * e_nom, np.zeros(len(e_nom)), None, np.zeros(len(e_nom))
    for h in range(len(caso["liquido"])):
        if caso["mes"][h] != mes:
            total += pico * caso["tarifa_demanda"]
            mes, pico = caso["mes"][h], np.zeros(len(e_nom))
        a = prever(w, entradas(caso, h, e / e_nom, pico, e_nom))[0].argmax(1)
        e, compra, d = passo_vetor(caso, h, e, a, e_nom, pico)
        pico = np.maximum(pico, compra)
        total += compra * np.where(compra > 0, caso["preco"][h], caso["credito"][h]) + d * caso["desgaste"]
    return total + pico * caso["tarifa_demanda"]


def treinar(caso, anos=40, n_env=64, lote=512, gama=0.99, semente=0, avisar=None):
    """Retorna (pesos, histórico). Guarda os pesos do melhor ano, medido pela economia média por kWh de bateria."""
    rng = np.random.default_rng(semente)
    n = len(caso["liquido"])
    w = iniciar(rng)
    alvo = [x.copy() for x in w]
    m, v, t = [np.zeros_like(x) for x in w], [np.zeros_like(x) for x in w], 0
    cap = 400_000 // n_env * n_env
    mem = {k: np.zeros(f, np.float32) for k, f in (("s", (cap, N_ENTRADAS)), ("s2", (cap, N_ENTRADAS)), ("r", cap))}
    mem["a"] = np.zeros(cap, np.int64)
    k = cheio = 0
    base = simular_vetor(caso, w, [1e-6])[0]          # bateria desprezível = conta sem bateria
    melhor, w_melhor, hist = -np.inf, None, []
    for ano in range(anos):
        eps = max(0.02, 0.5 * (1 - ano / (0.6 * anos)))
        lr = 1e-3 * (1 - 0.95 * ano / anos)
        e_nom = 25 * 2 ** rng.uniform(0, 4, n_env)     # 25 a 400 kWh, uniforme em escala logarítmica
        e = rng.uniform(caso["soc_min"], caso["soc_max"], n_env) * e_nom
        mes, pico_sem, pico = None, 0.0, np.zeros(n_env)
        s = entradas(caso, 0, e / e_nom, pico, e_nom)
        for h in range(n):
            if caso["mes"][h] != mes:
                mes, pico_sem, pico = caso["mes"][h], 0.0, np.zeros(n_env)
                s = entradas(caso, h, e / e_nom, pico, e_nom)
            a = prever(w, s)[0].argmax(1)
            sorteio = rng.random(n_env) < eps
            a[sorteio] = rng.integers(3, size=sorteio.sum())
            e, compra, d = passo_vetor(caso, h, e, a, e_nom, pico)
            liq = caso["liquido"][h]
            sobe_sem, sobe = max(0.0, liq - pico_sem), np.maximum(0.0, compra - pico)
            pico_sem, pico = pico_sem + sobe_sem, pico + sobe
            custo = compra * np.where(compra > 0, caso["preco"][h], caso["credito"][h])
            sem = liq * (caso["preco"][h] if liq > 0 else caso["credito"][h])
            r = sem - custo - d * caso["desgaste"] + caso["tarifa_demanda"] * (sobe_sem - sobe)
            h2 = (h + 1) % n
            s2 = entradas(caso, h2, e / e_nom, pico if caso["mes"][h2] == mes else np.zeros(n_env), e_nom)
            i = slice(k, k + n_env)
            mem["s"][i], mem["s2"][i], mem["a"][i], mem["r"][i] = s, s2, a, r / e_nom      # recompensa por kWh de bateria
            k, cheio, s = (k + n_env) % cap, min(cap, cheio + n_env), s2
            if cheio < 20_000 or h % 2:
                continue
            j = rng.integers(cheio, size=lote)
            x2 = mem["s2"][j]
            y = mem["r"][j] + gama * prever(alvo, x2)[0][np.arange(lote), prever(w, x2)[0].argmax(1)]
            t += 1
            for p, (x, g) in enumerate(zip(w, gradiente(w, mem["s"][j], mem["a"][j], y))):
                m[p] += 0.1 * (g - m[p])
                v[p] += 0.001 * (g * g - v[p])
                x -= (lr * (m[p] / (1 - 0.9 ** t)) / (np.sqrt(v[p] / (1 - 0.999 ** t)) + 1e-8)).astype(np.float32)
                alvo[p] += 0.005 * (x - alvo[p])
        nota = float(((base - simular_vetor(caso, w, TAMANHOS)) / TAMANHOS).mean())
        hist.append(nota)
        if nota > melhor:
            melhor, w_melhor = nota, [x.copy() for x in w]
        if avisar:
            avisar(ano, nota)
    return w_melhor, hist


def main():
    from src.simulador import carregar_caso
    w, _ = treinar(carregar_caso(), avisar=lambda a, n: print(f"ano {a + 1}: R$ {n:.1f}/kWh de bateria", flush=True))
    np.savez_compressed(ARQUIVO, **{f"w{i}": x for i, x in enumerate(w)})
    comparar()


def comparar():
    import pandas as pd

    from src import otimizacao, qlearning as ql
    from src.casos import SAIDA
    from src.dados import carregar_config, fv_multiano
    from src.economia import avaliar, premissas
    from src.fora_da_amostra import fv_por_ano
    from src.pretreino import ARQUIVO as TABELAS
    from src.simulador import carregar_caso, custo_anual, regra_simples, simular
    caso, pr = carregar_caso(), premissas()
    w, reais = carregar_pesos(), []
    base, linhas = custo_anual(caso, simular(caso, None, 0, 0)), []
    with np.load(TABELAS) as q:
        for e in TAMANHOS:
            rs = {"E1 regra simples": simular(caso, regra_simples(caso), e, e / 3),
                  "E2 Q-learning": simular(caso, ql.politica(caso, q[str(e)]), e, e / 3),
                  "E4 DQN": simular(caso, politica(caso, w, e), e, e / 3), "E3 teto (LP)": otimizacao.resolver(caso, e, e / 3)}
            # % do teto: economia menos desgaste, que é o que as três estratégias e o teto otimizam
            ganho = {n: base - custo_anual(caso, r) - r.descarga_kwh.sum() * caso["desgaste"] for n, r in rs.items()}
            for n, r in rs.items():
                eco = base - custo_anual(caso, r)
                linhas.append({"energia_kwh": e, "estrategia": n, "economia_ano1_rs": round(eco),
                               "vpl_rs": round(avaliar(eco, e, e / 3, pr)["vpl_rs"]),
                               "pct_do_teto": round(100 * ganho[n] / ganho["E3 teto (LP)"], 1)})
        for ano, fv in fv_por_ano(fv_multiano(carregar_config())).items():
            c = carregar_caso(fv)
            b = custo_anual(c, simular(c, None, 0, 0))
            for e in (50, 200):
                pols = {"E1_rs": regra_simples(c), "E2_rs": ql.politica(c, q[str(e)]), "E4_rs": politica(c, w, e)}
                reais.append({"ano": ano, "energia_kwh": e,
                              **{n: round(b - custo_anual(c, simular(c, p, e, e / 3))) for n, p in pols.items()}})
    pd.DataFrame(reais).to_csv(SAIDA / "dqn_anos_reais.csv", index=False, encoding="utf-8-sig")
    df = pd.DataFrame(linhas)
    df.to_csv(SAIDA / "dqn.csv", index=False, encoding="utf-8-sig")
    print(df.to_string(index=False))


if __name__ == "__main__":
    main()
