"""Tela de demonstração: bateria numa empresa A4 Verde (Neoenergia PE) com energia solar.

Rodar na raiz do projeto:  streamlit run app.py
Antes, os dados precisam existir (python -m src.dados, python -m src.base e, para a tabela de baixo, python -m src.estudo).
"""
from pathlib import Path

import numpy as np
import pandas as pd
import streamlit as st

from src import qlearning as ql
from src.economia import avaliar, premissas
from src.fatura import fatura_mensal
from src.simulador import carregar_caso, custo_anual, regra_simples, simular

RAIZ = Path(__file__).resolve().parent
MESES = ["jan", "fev", "mar", "abr", "mai", "jun", "jul", "ago", "set", "out", "nov", "dez"]


def reais(v):
    """1234567.8 -> 'R$ 1.234.568' (formato brasileiro, sem centavos)."""
    return "R$ " + f"{v:,.0f}".replace(",", ".")


@st.cache_resource
def dados():
    """Lê o caso e simula o ano sem bateria uma única vez (fica guardado entre os cliques)."""
    caso = carregar_caso()
    return caso, premissas(), simular(caso, None, 0, 0)


@st.cache_resource(show_spinner=False)
def tabela_q(e_nom):
    """Treina o Q-learning para um tamanho de bateria. Guardado: só treina na 1ª vez de cada tamanho."""
    caso, _, _ = dados()
    q, _ = ql.treinar(caso, e_nom, e_nom / 3)
    return q


st.set_page_config(page_title="Bateria + solar (A4 Verde)", layout="wide")
st.title("Bateria numa empresa com energia solar: vale a pena?")
st.caption("Empresa do Grupo A4, Tarifa Verde, Neoenergia PE (REH 3.583/2026), usina solar de 300 kWp em Recife. "
           "Valores com impostos; ponta das 17:30 às 20:29 em dias úteis.")

# ---------- lateral: escolhas do usuário ----------
with st.sidebar:
    st.header("Bateria")
    e_nom = st.slider("Capacidade (kWh)", 25, 400, 50, step=25)
    p_nom = e_nom / 3                       # a ponta dura 3 h: a bateria descarrega em 3 h
    st.write(f"Potência: **{p_nom:.1f} kW** (capacidade ÷ 3 h)")
    estrategia = st.radio("Estratégia de operação", ["Regra simples (E1)", "Q-learning (E2)"])
    if estrategia.startswith("Q"):
        st.info("O Q-learning treina na 1ª vez de cada tamanho (1 a 2 min). Depois fica guardado.")

caso, pr, sem = dados()
if estrategia.startswith("Q"):
    with st.spinner(f"Treinando o Q-learning para {e_nom} kWh (1 a 2 min)..."):
        politica = ql.politica(caso, tabela_q(e_nom))
else:
    politica = regra_simples(caso)

com = simular(caso, politica, e_nom, p_nom)
economia = custo_anual(caso, sem) - custo_anual(caso, com)
a = avaliar(economia, e_nom, p_nom, pr)

# ---------- indicadores ----------
c1, c2, c3, c4 = st.columns(4)
c1.metric("Economia no 1º ano", reais(economia))
c2.metric("Investimento", reais(a["capex_rs"]))
c3.metric(f"VPL ({pr['anos']} anos, TMA {pr['tma']:.0%})", reais(a["vpl_rs"]))
c4.metric("Payback", "não se paga" if a["payback_anos"] is None else f"{a['payback_anos']:.1f} anos")

# ---------- fatura mensal ----------
st.subheader("Fatura mensal, sem e com bateria")
f_sem, f_com = fatura_mensal(caso, sem), fatura_mensal(caso, com)
f_sem.index = f_com.index = MESES
grafico = pd.DataFrame({"Sem bateria": f_sem.total_rs, "Com bateria": f_com.total_rs})
st.bar_chart(grafico, stack=False, sort=False, y_label="R$ por mês")

nomes = {"energia_ponta_rs": "Energia ponta (R$)", "energia_fora_ponta_rs": "Energia fora ponta (R$)",
         "credito_rs": "Crédito injetado (R$)", "demanda_kw": "Demanda (kW)", "demanda_rs": "Demanda (R$)",
         "total_rs": "Total (R$)"}
aba_sem, aba_com = st.tabs(["Sem bateria", "Com bateria"])
for aba, f in ((aba_sem, f_sem), (aba_com, f_com)):
    tab = f.rename(columns=nomes)
    tab.loc["Ano"] = tab.sum()
    tab.loc["Ano", "Demanda (kW)"] = np.nan          # somar kW de meses diferentes não faz sentido
    aba.dataframe(tab.round(0), width="stretch")

# ---------- estado de carga num dia útil ----------
st.subheader("Estado de carga num dia útil")
mes = st.selectbox("Mês", range(1, 13), index=0, format_func=lambda m: MESES[m - 1])
dias_uteis = [h for h in range(0, len(caso["mes"]), 24) if caso["mes"][h] == mes and caso["util"][h]]
h0 = dias_uteis[len(dias_uteis) // 2]                # um dia útil do meio do mês
dia = pd.DataFrame({"Estado de carga (%)": com.soc.to_numpy()[h0:h0 + 24] * 100}, index=range(24))
st.line_chart(dia, x_label="Hora do dia", y_label="%")
st.caption("A faixa das 17:30 às 20:29 é a ponta: é quando a bateria deve descarregar.")

# ---------- todos os tamanhos ----------
st.subheader("Todos os tamanhos (resultado do estudo)")
arq = RAIZ / "docs" / "resultados" / "resultados.csv"
if arq.exists():
    st.dataframe(pd.read_csv(arq), width="stretch", hide_index=True)
    st.caption("Gerado por python -m src.estudo. Para 50 kWh com a regra simples, o VPL da tela é igual ao da tabela.")
else:
    st.warning("Rode python -m src.estudo para gerar docs/resultados/resultados.csv.")

# ---------- v3: vários casos ----------
st.subheader("Vários casos: mapa de viabilidade (v3)")
v3 = RAIZ / "docs" / "resultados" / "v3"
if (v3 / "mapa_viabilidade.csv").exists():
    mp, vr = pd.read_csv(v3 / "mapa_viabilidade.csv"), pd.read_csv(v3 / "varredura.csv")
    c1, c2, c3 = st.columns(3)
    mod = c1.selectbox("Tarifa", ["verde", "branca"], format_func=lambda m: {"verde": "A4 Verde", "branca": "B3 Branca"}[m])
    perfil = c2.selectbox("Perfil de carga", ["comercial", "industrial_diurno", "noturno"], format_func=lambda p: p.replace("_", " "))
    est = c3.selectbox("Estratégia", ["E1", "E3"], format_func=lambda s: {"E1": "Regra simples", "E3": "Teto ótimo (LP)"}[s])
    d = mp[(mp.modalidade == mod) & (mp.perfil == perfil) & (mp.estrategia == est)]
    z = d.pivot(index="fator_tarifa", columns="fator_bateria", values="vpl_rs").sort_index(ascending=False)
    z.index = [f"tarifa ×{t:g}" for t in z.index]
    z.columns = [f"bateria ×{b:g}" for b in z.columns]
    lim = max(abs(z.values).max(), 1)
    st.dataframe(z.style.background_gradient(cmap="RdYlGn", vmin=-lim, vmax=lim).format(reais), width="stretch")
    st.caption("Melhor VPL entre os tamanhos (duração 3 h). Verde = viável. Curvas de carga sintéticas.")
    melhor = vr[(vr.modalidade == mod) & (vr.perfil == perfil) & (vr.estrategia == est)].sort_values("vpl_rs").iloc[-1]
    st.write(f"Melhor tamanho na varredura kWh × kW: **{melhor.energia_kwh:g} kWh / {melhor.potencia_kw:g} kW**, "
             f"VPL {reais(melhor.vpl_rs)}, LCOS R$ {melhor.lcos_rs_kwh:.2f}/kWh.")
else:
    st.info("Rode python -m src.casos para gerar os casos da v3.")
