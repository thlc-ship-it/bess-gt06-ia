"""BESS GT-06 — aplicativo de janela (PySide6), 100% local: sem navegador e sem servidor; só o botão "Procurar atualização" usa a internet.

Usa as mesmas funções do estudo (src/), então os números são os mesmos da tabela e do artigo.
Rodar na raiz do projeto:  python app_desktop.py
O app.py (Streamlit) continua no projeto como a versão de navegador.
"""
import json
import os
import re
import urllib.request
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from PySide6.QtCore import QObject, QThread, Qt, QUrl, Signal
from PySide6.QtGui import QDesktopServices, QFont, QIcon
from PySide6.QtWidgets import (QApplication, QButtonGroup, QComboBox, QDoubleSpinBox, QFrame, QGridLayout,
                               QHBoxLayout, QHeaderView, QLabel, QMainWindow, QMessageBox, QProgressBar,
                               QPushButton, QRadioButton, QSlider, QTableWidget, QTableWidgetItem, QTabWidget,
                               QVBoxLayout, QWidget)
import matplotlib
matplotlib.use("QtAgg")
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg
from matplotlib.figure import Figure

from src import dqn, qlearning as ql
from src.economia import avaliar, premissas
from src.fatura import fatura_mensal
from src.simulador import carregar_caso, custo_anual, regra_simples, simular

VERSAO = "3.0"
API_RELEASE = "https://api.github.com/repos/thlc-ship-it/bess-gt06-ia/releases/latest"


def versao(texto):
    """'BESS GT-06 2.10 – ...' -> (2, 10); None se não houver número de versão."""
    m = re.search(r"\b(\d+)\.(\d+)\b", texto or "")
    return (int(m.group(1)), int(m.group(2))) if m else None


assert versao("BESS GT-06 2.10 – 4ª Avaliação (08/12/2026)") == (2, 10) > versao("2.9") and versao(VERSAO) and versao("sem versão") is None
RAIZ = Path(__file__).resolve().parent
RESULTADOS = RAIZ / "docs" / "resultados" / "resultados.csv"
CASOS = RAIZ / "docs" / "resultados" / "v3"
TABELAS_Q = RAIZ / "data" / "processed" / "qlearning_tabelas.npz"   # já treinadas (python -m src.pretreino)
TARIFAS = {"A4 Verde (caso do estudo)": "verde", "B3 Branca": "branca", "Mercado livre, contrato": "acl_contrato", "Mercado livre, PLD horário": "acl_pld"}
PERFIS = {"Comercial": "comercial", "Industrial diurno": "industrial_diurno", "Noturno": "noturno"}
OPERACOES = {"Regra simples (E1)": "E1", "Teto ótimo (E3)": "E3"}
CACHE = Path(os.environ.get("LOCALAPPDATA", Path.home())) / "BESS_GT06" / "qlearning"
GITHUB = "https://github.com/thlc-ship-it/bess-gt06-ia"
MESES = ["jan", "fev", "mar", "abr", "mai", "jun", "jul", "ago", "set", "out", "nov", "dez"]
NOITE, VERDE, VERDE2, SOL, CINZA, TEXTO = "#0F172A", "#059669", "#10B981", "#FBBF24", "#94A3B8", "#0F172A"

ESTILO = f"""
QMainWindow, QWidget#centro {{ background: #F1F5F9; }}
QWidget {{ font-family: 'Segoe UI'; font-size: 10pt; color: {TEXTO}; }}
QFrame#lateral {{ background: {NOITE}; }}
QFrame#lateral QLabel {{ color: #E2E8F0; }}
QFrame#lateral QLabel#titulo {{ color: white; font-size: 17pt; font-weight: 700; }}
QFrame#lateral QLabel#sub {{ color: {SOL}; font-size: 9pt; }}
QFrame#lateral QLabel#secao {{ color: {CINZA}; font-size: 8pt; font-weight: 700; letter-spacing: 1px; margin-top: 10px; }}
QFrame#lateral QLabel#valor {{ color: white; font-size: 20pt; font-weight: 700; }}
QFrame#lateral QRadioButton {{ color: #E2E8F0; padding: 4px 0; }}
QFrame#lateral QDoubleSpinBox {{ background: #1E293B; color: white; border: 1px solid #334155; border-radius: 6px; padding: 3px 6px; }}
QSlider::groove:horizontal {{ height: 6px; background: #334155; border-radius: 3px; }}
QSlider::sub-page:horizontal {{ background: {VERDE2}; border-radius: 3px; }}
QSlider::handle:horizontal {{ background: {SOL}; width: 18px; margin: -7px 0; border-radius: 9px; }}
QPushButton#calcular {{ background: {VERDE}; color: white; font-weight: 700; border: none; border-radius: 8px; padding: 10px; font-size: 11pt; }}
QPushButton#calcular:hover {{ background: {VERDE2}; }}
QPushButton#calcular:disabled {{ background: #334155; color: {CINZA}; }}
QPushButton#link {{ background: transparent; color: {CINZA}; border: 1px solid #334155; border-radius: 6px; padding: 6px; }}
QPushButton#link:hover {{ color: white; border-color: {VERDE2}; }}
QFrame#cartao {{ background: white; border: 1px solid #E2E8F0; border-radius: 12px; }}
QLabel#cartao_rotulo {{ color: #64748B; font-size: 9pt; }}
QLabel#cartao_valor {{ font-size: 19pt; font-weight: 700; }}
QLabel#cartao_nota {{ color: #64748B; font-size: 8pt; }}
QTabWidget::pane {{ background: white; border: 1px solid #E2E8F0; border-radius: 10px; top: -1px; }}
QTabBar::tab {{ background: transparent; padding: 8px 16px; color: #64748B; font-weight: 600; }}
QTabBar::tab:selected {{ color: {VERDE}; border-bottom: 3px solid {VERDE}; }}
QTableWidget {{ border: none; gridline-color: #E2E8F0; background: white; alternate-background-color: #F8FAFC; color: {TEXTO}; }}
QTableCornerButton::section {{ background: #F8FAFC; border: none; }}
QHeaderView::section {{ background: #F8FAFC; color: #334155; border: none; border-bottom: 1px solid #E2E8F0; padding: 6px; font-weight: 600; }}
QComboBox {{ background: white; border: 1px solid #CBD5E1; border-radius: 6px; padding: 3px 8px; }}
QProgressBar {{ background: #1E293B; border: none; border-radius: 4px; height: 8px; }}
QProgressBar::chunk {{ background: {SOL}; border-radius: 4px; }}
"""


def reais(v):
    """1234567.8 -> 'R$ 1.234.568' (formato brasileiro, sem centavos)."""
    return ("−" if v < 0 else "") + "R$ " + f"{abs(v):,.0f}".replace(",", ".")


def recurso(nome):
    """Arquivo ao lado do programa (instalado) ou na pasta do projeto."""
    for base in (Path(sys.executable).parent, RAIZ, RAIZ / "instalador" / "imagens"):
        if (base / nome).exists():
            return base / nome
    return None


class Treino(QObject):
    """Treina o Q-learning numa thread, para a janela não travar. A tabela fica gravada para as próximas vezes."""
    pronto = Signal(object)

    def __init__(self, caso, e_nom):
        super().__init__()
        self.caso, self.e_nom = caso, e_nom

    def rodar(self):
        q, _ = ql.treinar(self.caso, self.e_nom, self.e_nom / 3)
        try:
            CACHE.mkdir(parents=True, exist_ok=True)
            np.save(CACHE / f"q_{self.e_nom}kwh.npy", q)
        except OSError:
            pass                                  # sem gravação: treina de novo na próxima vez
        self.pronto.emit(q)


class Cartao(QFrame):
    def __init__(self, rotulo):
        super().__init__(objectName="cartao")
        lay = QVBoxLayout(self); lay.setContentsMargins(16, 12, 16, 12); lay.setSpacing(2)
        self.rotulo = QLabel(rotulo, objectName="cartao_rotulo")
        self.valor = QLabel("—", objectName="cartao_valor")
        self.nota = QLabel("", objectName="cartao_nota")
        for w in (self.rotulo, self.valor, self.nota):
            lay.addWidget(w)

    def mostrar(self, valor, nota="", cor=TEXTO):
        self.valor.setText(valor); self.nota.setText(nota)
        self.valor.setStyleSheet(f"color: {cor};")


class Grafico(FigureCanvasQTAgg):
    def __init__(self):
        self.fig = Figure(figsize=(7, 3.4), dpi=100, facecolor="white")
        super().__init__(self.fig)
        self.ax = self.fig.add_subplot(111)

    def limpar(self):
        self.ax.clear()
        for lado in ("top", "right"):
            self.ax.spines[lado].set_visible(False)
        self.ax.spines["left"].set_color("#CBD5E1"); self.ax.spines["bottom"].set_color("#CBD5E1")
        self.ax.tick_params(colors="#475569", labelsize=9)
        self.ax.grid(axis="y", color="#E2E8F0", linewidth=0.8); self.ax.set_axisbelow(True)


def tabela(df, casas=0):
    t = QTableWidget(len(df), len(df.columns))
    t.setHorizontalHeaderLabels([str(c) for c in df.columns])
    t.setVerticalHeaderLabels([str(i) for i in df.index])
    for i, linha in enumerate(df.itertuples(index=False)):
        for j, v in enumerate(linha):
            if isinstance(v, (int, float, np.floating)) and not pd.isna(v):
                txt = f"{v:,.{casas}f}".replace(",", "X").replace(".", ",").replace("X", ".")
            else:
                txt = "" if pd.isna(v) else str(v)
            it = QTableWidgetItem(txt)
            it.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter if isinstance(v, (int, float, np.floating)) else Qt.AlignLeft | Qt.AlignVCenter)
            t.setItem(i, j, it)
    t.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
    t.setEditTriggers(QTableWidget.NoEditTriggers); t.setAlternatingRowColors(True)
    return t


class Janela(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle(f"BESS GT-06 · Bateria em empresa A4 com energia solar  (v{VERSAO})")
        self.resize(1280, 800)
        self.caso, self.pr_base = carregar_caso(), premissas()
        self.sem = simular(self.caso, None, 0, 0)
        self.custo_sem = custo_anual(self.caso, self.sem)
        self.f_sem = fatura_mensal(self.caso, self.sem); self.f_sem.index = MESES
        self.q_mem, self.com, self.thread = {}, None, None
        if TABELAS_Q.exists():
            with np.load(TABELAS_Q) as z:
                self.q_mem = {int(k): z[k] for k in z.files}
        self.w_dqn = dqn.carregar_pesos() if dqn.ARQUIVO.exists() else None

        centro = QWidget(objectName="centro"); self.setCentralWidget(centro)
        raiz = QHBoxLayout(centro); raiz.setContentsMargins(0, 0, 0, 0); raiz.setSpacing(0)
        raiz.addWidget(self._lateral())
        direita = QVBoxLayout(); direita.setContentsMargins(20, 18, 20, 18); direita.setSpacing(14)
        raiz.addLayout(direita, 1)

        cab = QLabel("Uma bateria se paga nesta empresa? De que tamanho, e operada como?")
        cab.setStyleSheet("font-size: 15pt; font-weight: 700;")
        sub = QLabel("Empresa do Grupo A4, Tarifa Verde, Neoenergia PE (REH 3.583/2026), usina solar de 300 kWp em Recife. "
                     "Valores com impostos; ponta das 17:30 às 20:29 em dias úteis.")
        sub.setStyleSheet("color: #64748B;"); sub.setWordWrap(True)
        direita.addWidget(cab); direita.addWidget(sub)

        cards = QGridLayout(); cards.setSpacing(12)
        self.c_eco, self.c_inv = Cartao("Economia no 1º ano"), Cartao("Investimento")
        self.c_vpl, self.c_pay = Cartao("VPL"), Cartao("Payback simples")
        for k, c in enumerate((self.c_eco, self.c_inv, self.c_vpl, self.c_pay)):
            cards.addWidget(c, 0, k)
        direita.addLayout(cards)

        self.abas = QTabWidget(); direita.addWidget(self.abas, 1)
        self._aba_fatura(); self._aba_dia(); self._aba_tamanhos(); self._aba_casos(); self._aba_sobre()
        self.calcular()

    # ---------- barra lateral ----------
    def _lateral(self):
        f = QFrame(objectName="lateral"); f.setFixedWidth(300)
        lay = QVBoxLayout(f); lay.setContentsMargins(22, 22, 22, 18); lay.setSpacing(6)
        icone = recurso("icone_512.png") or recurso("bess_gt06.ico")
        topo = QHBoxLayout()
        if icone:
            img = QLabel(); img.setPixmap(QIcon(str(icone)).pixmap(52, 52)); topo.addWidget(img)
        tt = QVBoxLayout(); tt.addWidget(QLabel("BESS GT-06", objectName="titulo"))
        tt.addWidget(QLabel("IA 2026.2 · POLI/UPE", objectName="sub")); topo.addLayout(tt); topo.addStretch()
        lay.addLayout(topo)

        lay.addWidget(QLabel("CAPACIDADE DA BATERIA", objectName="secao"))
        self.l_cap = QLabel("50 kWh", objectName="valor"); lay.addWidget(self.l_cap)
        self.slider = QSlider(Qt.Horizontal); self.slider.setRange(1, 16); self.slider.setValue(2)
        self.slider.valueChanged.connect(self._mudou_tamanho); lay.addWidget(self.slider)
        self.l_pot = QLabel(); lay.addWidget(self.l_pot)

        lay.addWidget(QLabel("ESTRATÉGIA DE OPERAÇÃO", objectName="secao"))
        self.r_e1 = QRadioButton("Regra simples (E1)\ncarrega com sol, descarrega na ponta")
        self.r_e2 = QRadioButton("Q-learning (E2)\naprende sozinho a operar a bateria")
        self.r_e4 = QRadioButton("DQN (E4)\nrede neural já treinada")
        self.r_e4.setVisible(dqn.ARQUIVO.exists())
        self.r_e1.setChecked(True); grupo = QButtonGroup(self)
        for r in (self.r_e1, self.r_e2, self.r_e4):
            grupo.addButton(r); lay.addWidget(r)

        lay.addWidget(QLabel("PREMISSAS (EDITÁVEIS)", objectName="secao"))
        g = QGridLayout(); g.setVerticalSpacing(6)
        self.s_tma = self._spin(g, 0, "TMA (% ao ano)", self.pr_base["tma"] * 100, 0, 40, 0.5)
        self.s_reaj = self._spin(g, 1, "Reajuste (% ao ano)", self.pr_base["reajuste"] * 100, -5, 20, 0.5)
        self.s_bat = self._spin(g, 2, "Bateria (R$/kWh)", self.pr_base["bateria_rs_kwh"], 100, 5000, 50)
        lay.addLayout(g)
        rest = QPushButton("Restaurar premissas do estudo", objectName="link"); rest.clicked.connect(self._restaurar)
        lay.addWidget(rest)

        lay.addStretch()
        self.l_status = QLabel(""); self.l_status.setWordWrap(True); lay.addWidget(self.l_status)
        self.barra = QProgressBar(); self.barra.setRange(0, 0); self.barra.setTextVisible(False); self.barra.hide()
        lay.addWidget(self.barra)
        self.b_calc = QPushButton("Calcular", objectName="calcular"); self.b_calc.clicked.connect(self.calcular)
        lay.addWidget(self.b_calc)
        gh = QPushButton("Código no GitHub", objectName="link")
        gh.clicked.connect(lambda: QDesktopServices.openUrl(QUrl(GITHUB))); lay.addWidget(gh)
        at = QPushButton("Procurar atualização", objectName="link")
        at.setToolTip("Consulta a última versão no GitHub (só aqui o programa usa a internet)")
        at.clicked.connect(self._atualizar); lay.addWidget(at)
        self._mudou_tamanho()
        return f

    def _spin(self, g, linha, rotulo, valor, mn, mx, passo):
        g.addWidget(QLabel(rotulo), linha, 0)
        s = QDoubleSpinBox(); s.setRange(mn, mx); s.setSingleStep(passo); s.setDecimals(2 if passo < 1 else 0)   # 2 casas: o reajuste do estudo é 4,92%
        s.setValue(valor); s.setFixedWidth(96); g.addWidget(s, linha, 1)
        return s

    def _restaurar(self):
        self.s_tma.setValue(self.pr_base["tma"] * 100); self.s_reaj.setValue(self.pr_base["reajuste"] * 100)
        self.s_bat.setValue(self.pr_base["bateria_rs_kwh"]); self.calcular()

    def _mudou_tamanho(self):
        e = self.e_nom
        self.l_cap.setText(f"{e} kWh"); self.l_pot.setText(f"Potência: {e / 3:.1f} kW (energia ÷ 3 h de ponta)".replace(".", ","))

    @property
    def e_nom(self):
        return self.slider.value() * 25

    # ---------- abas ----------
    def _aba_fatura(self):
        w = QWidget(); lay = QVBoxLayout(w)
        self.g_fat = Grafico(); lay.addWidget(self.g_fat, 3)
        sel = QHBoxLayout(); sel.addWidget(QLabel("Tabela:"))
        self.cb_fat = QComboBox(); self.cb_fat.addItems(["Com bateria", "Sem bateria"])
        self.cb_fat.currentIndexChanged.connect(self._tabela_fatura); sel.addWidget(self.cb_fat); sel.addStretch()
        lay.addLayout(sel)
        self.box_fat = QVBoxLayout(); lay.addLayout(self.box_fat, 2)
        self.abas.addTab(w, "Fatura mensal")

    def _aba_dia(self):
        w = QWidget(); lay = QVBoxLayout(w)
        sel = QHBoxLayout(); sel.addWidget(QLabel("Dia útil do meio do mês:"))
        self.cb_mes = QComboBox(); self.cb_mes.addItems(MESES); self.cb_mes.currentIndexChanged.connect(self._grafico_dia)
        sel.addWidget(self.cb_mes); sel.addStretch(); lay.addLayout(sel)
        self.g_dia = Grafico(); lay.addWidget(self.g_dia, 1)
        nota = QLabel("Faixa amarela: ponta (17:30 às 20:29). A bateria enche com a sobra do sol e esvazia na ponta.")
        nota.setStyleSheet("color: #64748B;"); lay.addWidget(nota)
        self.abas.addTab(w, "Dia típico")

    def _aba_tamanhos(self):
        w = QWidget(); lay = QVBoxLayout(w)
        if RESULTADOS.exists():
            df = pd.read_csv(RESULTADOS)
            g = Grafico(); lay.addWidget(g, 2); g.limpar()
            for est, cor, dx in (("E1 regra simples", CINZA, -6), ("E2 Q-learning", VERDE, 6)):
                d = df[df.estrategia == est]
                g.ax.bar(np.arange(len(d)) * 30 + dx, d.vpl_rs / 1000, width=11, color=cor, label=est)
            g.ax.set_xticks(np.arange(len(d)) * 30, [f"{int(e)} kWh" for e in d.energia_kwh])
            g.ax.axhline(0, color="#475569", linewidth=0.8); g.ax.set_ylabel("VPL (mil R$)")
            g.ax.legend(frameon=False, fontsize=9); g.fig.tight_layout()
            cols = {"estrategia": "Estratégia", "energia_kwh": "kWh", "potencia_kw": "kW", "economia_ano1_rs": "Economia (R$/ano)",
                    "investimento_rs": "Investimento (R$)", "vpl_rs": "VPL (R$)", "tir_pct": "TIR (%)",
                    "payback_anos": "Payback (anos)", "payback_desc_anos": "Payback desc. (anos)"}
            t = df[list(cols)].rename(columns=cols); t.index = range(1, len(t) + 1)
            for c in ("TIR (%)", "Payback (anos)", "Payback desc. (anos)"):
                t[c] = t[c].map(lambda v: "—" if pd.isna(v) else f"{v:.1f}".replace(".", ","))
            lay.addWidget(tabela(t, 0), 2)
            n = QLabel("Resultado do estudo (premissas do artigo). Com a regra simples, o VPL da tela é igual ao desta tabela.")
        else:
            n = QLabel("Tabela do estudo não encontrada (docs/resultados/resultados.csv).")
        n.setStyleSheet("color: #64748B;"); lay.addWidget(n)
        self.abas.addTab(w, "Todos os tamanhos")

    def _aba_casos(self):
        if not (CASOS / "mapa_viabilidade.csv").exists():
            return
        self.mapa, self.varr = pd.read_csv(CASOS / "mapa_viabilidade.csv"), pd.read_csv(CASOS / "varredura.csv")
        w = QWidget(); lay = QVBoxLayout(w); sel = QHBoxLayout()
        self.cb_casos = []
        for rotulo, opcoes in (("Tarifa:", TARIFAS), ("Perfil de carga:", PERFIS), ("Operação:", OPERACOES)):
            cb = QComboBox(); cb.addItems(list(opcoes)); cb.currentIndexChanged.connect(self._mostrar_caso)
            sel.addWidget(QLabel(rotulo)); sel.addWidget(cb); self.cb_casos.append(cb)
        sel.addStretch(); lay.addLayout(sel)
        self.l_caso = QLabel(); self.l_caso.setWordWrap(True); lay.addWidget(self.l_caso)
        self.g_caso = Grafico(); lay.addWidget(self.g_caso, 1)
        n = QLabel("Melhor VPL entre os tamanhos, em mil R$. Número positivo: a bateria se paga; negativo (em vermelho): não. Resultado já calculado, com as premissas "
                   "do estudo (não muda com a barra lateral). Curvas de carga sintéticas; na B3 Branca, carga e solar em 1/6.")
        n.setWordWrap(True); n.setStyleSheet("color: #64748B;"); lay.addWidget(n)
        self.abas.addTab(w, "Vários casos"); self._mostrar_caso()

    def _mostrar_caso(self):
        mod, perfil, est = (d[cb.currentText()] for d, cb in zip((TARIFAS, PERFIS, OPERACOES), self.cb_casos))
        def filtrar(df):
            return df[(df.modalidade == mod) & (df.perfil == perfil) & (df.estrategia == est)]
        z = filtrar(self.mapa).pivot(index="fator_tarifa", columns="fator_bateria", values="vpl_rs") / 1000
        m = filtrar(self.varr).sort_values("vpl_rs").iloc[-1]
        self.l_caso.setText(f"Melhor tamanho: <b>{m.energia_kwh:g} kWh / {m.potencia_kw:.1f} kW</b> · VPL de <b>".replace(".", ",") + reais(m.vpl_rs)
                            + f"</b> · TIR de {m.tir_pct:.1f}% · cada kWh descarregado custa R$ {m.lcos_rs_kwh:.2f} (LCOS)".replace(".", ","))
        g = self.g_caso; g.limpar(); g.ax.grid(False)
        lim = max(np.abs(z.values).max(), 0.1)
        g.ax.imshow(z.values, cmap="RdYlGn", vmin=-lim, vmax=lim, aspect="auto", origin="lower")
        for (i, j), v in np.ndenumerate(z.values):
            g.ax.text(j, i, f"{v:.1f}".replace(".", ",") if lim < 100 else f"{v:.0f}", ha="center", va="center", fontsize=8,
                      color="white" if abs(v) > 0.75 * lim else "#B91C1C" if v < 0 else TEXTO)
        g.ax.set_xticks(range(z.shape[1]), [f"{b - 1:+.0%}" if b != 1 else "atual" for b in z.columns])
        g.ax.set_yticks(range(z.shape[0]), [f"{t - 1:+.0%}" if t != 1 else "atual" for t in z.index])
        g.ax.set_xlabel("Preço da bateria"); g.ax.set_ylabel("Nível da tarifa")
        g.fig.tight_layout(); g.draw()

    def _aba_sobre(self):
        w = QWidget(); lay = QVBoxLayout(w); lay.setContentsMargins(24, 20, 24, 20)
        t = QLabel(
            "<h3>Sobre o estudo</h3>"
            "<p>Simulação hora a hora de um ano (8.760 h) de uma empresa do Grupo A4, Tarifa Verde, com 300 kWp de geração solar "
            "e uma bateria de lítio-ferro-fosfato (eficiência de 94%, estado de carga entre 10% e 100%).</p>"
            "<p><b>E1, regra simples:</b> a sobra solar carrega a bateria e ela descarrega na ponta.<br>"
            "<b>E2, Q-learning tabular:</b> o agente aprende, em 600 anos simulados, quando manter, carregar pela rede ou descarregar; "
            "a recompensa é a economia da hora (inclusive a demanda evitada) menos o desgaste da bateria.<br>"
            "<b>E4, DQN:</b> uma rede neural no lugar da tabela, já treinada, que serve para qualquer tamanho de bateria.<br>"
            "<b>E3, teto ótimo:</b> o máximo possível, conhecendo o ano inteiro de antemão. Serve de régua e aparece em Vários casos.</p>"
            "<p><b>Economia:</b> investimento, O&amp;M de 2,5% ao ano, 10 anos, degradação de 2% ao ano, reajuste da tarifa e TMA editáveis na lateral.</p>"
            "<p><b>Limitação principal:</b> a curva de carga é sintética (pico de 146 kW), por falta de medição real.</p>"
            "<h3>Grupo GT-06-IA</h3><p>Tarcízio Henrique de Lima Castro, Julya Roberta Oliveira de Melo, "
            "Victor de Araújo Vieira e Vinícius Tenório Ferro Maciel.<br>Inteligência Artificial 2026.2 · Prof. Eduardo Sodré · POLI/UPE</p>"
            f"<p>Código: <a href='{GITHUB}'>{GITHUB}</a></p>"
            "<p style='color:#64748B'>Tudo roda neste computador, sem navegador nem servidor. A internet só é usada no botão Procurar atualização.</p>")
        t.setWordWrap(True); t.setOpenExternalLinks(True); t.setAlignment(Qt.AlignTop)
        lay.addWidget(t)
        self.abas.addTab(w, "Sobre")

    # ---------- cálculo ----------
    def calcular(self):
        e = self.e_nom
        if self.r_e1.isChecked():
            self._mostrar(regra_simples(self.caso)); return
        if self.r_e4.isChecked():
            self._mostrar(dqn.politica(self.caso, self.w_dqn, e)); return
        q = self.q_mem.get(e)
        if q is None and (CACHE / f"q_{e}kwh.npy").exists():
            q = self.q_mem[e] = np.load(CACHE / f"q_{e}kwh.npy")
        if q is not None:
            self._mostrar(ql.politica(self.caso, q)); return
        self.b_calc.setEnabled(False); self.barra.show()
        self.l_status.setText(f"Treinando o Q-learning para {e} kWh (1 a 2 min). Fica guardado para as próximas vezes.")
        self.thread, self.worker = QThread(), Treino(self.caso, e)
        self.worker.moveToThread(self.thread)
        self.thread.started.connect(self.worker.rodar)
        self.worker.pronto.connect(lambda q, e=e: self._treinou(e, q))
        self.worker.pronto.connect(self.thread.quit)
        self.thread.start()

    def _treinou(self, e, q):
        self.q_mem[e] = q
        self.b_calc.setEnabled(True); self.barra.hide(); self.l_status.setText("")
        if self.e_nom == e and self.r_e2.isChecked():
            self._mostrar(ql.politica(self.caso, q))

    def _premissas(self):
        pr = dict(self.pr_base)
        pr["tma"], pr["reajuste"] = self.s_tma.value() / 100, self.s_reaj.value() / 100
        pr["bateria_rs_kwh"] = self.s_bat.value()
        return pr

    def _atualizar(self):
        """Consulta a última Release no GitHub e, se for mais nova, oferece baixar o instalador."""
        QApplication.setOverrideCursor(Qt.CursorShape.WaitCursor)
        try:
            req = urllib.request.Request(API_RELEASE, headers={"User-Agent": "BESS-GT06", "Accept": "application/vnd.github+json"})
            with urllib.request.urlopen(req, timeout=10) as r:
                rel = json.load(r)
        except Exception as erro:  # sem internet, GitHub fora do ar, limite da API
            QApplication.restoreOverrideCursor()
            QMessageBox.warning(self, "Atualização", f"Não foi possível consultar o GitHub agora.\n\n{erro}")
            return
        QApplication.restoreOverrideCursor()
        nova = versao(rel.get("name")) or versao(rel.get("tag_name"))
        if nova is None or nova <= versao(VERSAO):
            QMessageBox.information(self, "Atualização", f"Você já tem a versão mais recente ({VERSAO}).")
            return
        exe = next((a["browser_download_url"] for a in rel.get("assets", []) if a["name"].endswith(".exe")), rel.get("html_url"))
        if QMessageBox.question(self, "Atualização", f"Há uma versão nova: {nova[0]}.{nova[1]} (você tem a {VERSAO}).\n\n"
                                "Baixar o instalador agora? Feche o programa e execute o arquivo baixado: ele atualiza no mesmo lugar."
                                ) == QMessageBox.StandardButton.Yes:
            QDesktopServices.openUrl(QUrl(exe))

    def _mostrar(self, politica):
        e = self.e_nom
        self.com = simular(self.caso, politica, e, e / 3)
        eco = self.custo_sem - custo_anual(self.caso, self.com)
        pr = self._premissas(); a = avaliar(eco, e, e / 3, pr)
        nome = "Q-learning" if self.r_e2.isChecked() else "DQN" if self.r_e4.isChecked() else "regra simples"
        self.c_eco.mostrar(reais(eco), f"{eco / self.custo_sem:.1%} da conta de {reais(self.custo_sem)}".replace(".", ",", 1))
        self.c_inv.mostrar(reais(a["capex_rs"]), f"O&M de {reais(a['om_rs_ano'])} por ano")
        tir = "TIR negativa" if a["tir"] is None or a["tir"] < 0 else f"TIR de {a['tir']:.1%}"
        self.c_vpl.mostrar(reais(a["vpl_rs"]), f"{tir} · TMA de {pr['tma']:.1%} · {pr['anos']} anos".replace(".", ","),
                           VERDE if a["vpl_rs"] >= 0 else "#DC2626")
        pb, pbd = a["payback_anos"], a["payback_desc_anos"]
        self.c_pay.mostrar("não se paga" if pb is None else f"{pb:.1f} anos".replace(".", ","),
                           ("descontado: não se paga" if pbd is None else f"descontado: {pbd:.1f} anos".replace(".", ","))
                           + f" · {e} kWh · {nome}")
        self.f_com = fatura_mensal(self.caso, self.com); self.f_com.index = MESES
        self._grafico_fatura(); self._tabela_fatura(); self._grafico_dia()

    def _grafico_fatura(self):
        g = self.g_fat; g.limpar(); x = np.arange(12)
        g.ax.bar(x - 0.2, self.f_sem.total_rs / 1000, 0.4, color="#CBD5E1", label="Sem bateria")
        g.ax.bar(x + 0.2, self.f_com.total_rs / 1000, 0.4, color=VERDE, label="Com bateria")
        g.ax.set_xticks(x, MESES); g.ax.set_ylabel("mil R$ por mês"); g.ax.legend(frameon=False, fontsize=9, ncol=2)
        g.fig.tight_layout(); g.draw()

    def _tabela_fatura(self):
        if self.com is None:
            return
        f = (self.f_com if self.cb_fat.currentIndex() == 0 else self.f_sem).copy()
        f.columns = ["Ponta (R$)", "Fora da ponta (R$)", "Crédito (R$)", "Demanda (kW)", "Demanda (R$)", "Total (R$)"]
        f.loc["Ano"] = f.sum(); f.loc["Ano", "Demanda (kW)"] = np.nan    # somar kW de meses diferentes não faz sentido
        while self.box_fat.count():
            self.box_fat.takeAt(0).widget().deleteLater()
        self.box_fat.addWidget(tabela(f, 0))

    def _grafico_dia(self):
        if self.com is None:
            return
        mes = self.cb_mes.currentIndex() + 1
        dias = [h for h in range(0, len(self.caso["mes"]), 24) if self.caso["mes"][h] == mes and self.caso["util"][h]]
        h0 = dias[len(dias) // 2]
        g = self.g_dia; g.limpar(); horas = np.arange(24)
        g.ax.axvspan(17.5, 20.5, color=SOL, alpha=0.18, lw=0)
        g.ax.fill_between(horas, self.com.soc.to_numpy()[h0:h0 + 24] * 100, color=VERDE2, alpha=0.25, step="mid")
        g.ax.step(horas, self.com.soc.to_numpy()[h0:h0 + 24] * 100, where="mid", color=VERDE, lw=2)
        g.ax.set_ylim(0, 105); g.ax.set_xlim(-0.5, 23.5); g.ax.set_xticks(range(0, 24, 2))
        g.ax.set_xlabel("Hora do dia"); g.ax.set_ylabel("Estado de carga (%)")
        g.fig.tight_layout(); g.draw()


def main():
    app = QApplication(sys.argv)
    app.setApplicationName("BESS GT-06"); app.setStyle("Fusion")   # mesmo visual no tema claro e no escuro do Windows
    app.styleHints().setColorScheme(Qt.ColorScheme.Light)
    app.setStyleSheet(ESTILO); app.setFont(QFont("Segoe UI", 10))
    ico = recurso("bess_gt06.ico")
    if ico:
        app.setWindowIcon(QIcon(str(ico)))
    try:
        j = Janela()
    except FileNotFoundError as erro:
        QMessageBox.critical(None, "BESS GT-06", f"Dados do estudo não encontrados:\n{erro}\n\nNo projeto, rode antes: python -m src.dados e python -m src.base")
        return 1
    j.show()
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
