# Bateria em uma empresa com energia solar: vale a pena?

Projeto da disciplina de Inteligência Artificial (Prof. Sodré, 2026.2). Tarcízio Henrique de Lima Castro, Julya Roberta Oliveira de Melo, Victor de Araújo Vieira e Vinícius Tenório Ferro Maciel (POLI/UPE).

**Caso único:** empresa do Grupo A4, Tarifa Verde, Neoenergia Pernambuco, em Recife, com usina solar de 300 kWp.
**Pergunta:** uma bateria se paga para essa empresa? De que tamanho, e operada como?
**IA:** a bateria é operada por Q-learning tabular (aprendizado por reforço) e comparada com uma regra simples.

## Resultado principal (com impostos e demanda, TMA de 16%, 10 anos, degradação de 2% ao ano; PIS/COFINS médio de 7 ciclos de faturas)

| Bateria | Estratégia | Economia no 1º ano (da demanda) | Investimento | VPL | TIR | Payback | Payback descontado |
|---|---|---|---|---|---|---|---|
| **25 kWh / 8 kW** | Regra simples (E1) | R$ 9,7 mil (R$ 2,6 mil) | R$ 46 mil | **+R$ 0,5 mil** | 16,3% | 5,0 anos | 9,8 anos |
| **25 kWh / 8 kW** | Q-learning (E2) | R$ 10,0 mil (R$ 2,6 mil) | R$ 46 mil | **+R$ 1,9 mil** | 17,1% | 4,9 anos | 9,3 anos |
| 50 kWh / 17 kW | Regra simples (E1) | R$ 19,1 mil (R$ 4,8 mil) | R$ 91 mil | −R$ 0,8 mil | 15,8% | 5,1 anos | — |
| 50 kWh / 17 kW | Q-learning (E2) | R$ 19,1 mil (R$ 4,8 mil) | R$ 91 mil | −R$ 0,5 mil | 15,8% | 5,1 anos | — |
| 400 kWh / 133 kW | Regra simples (E1) | R$ 104,9 mil (R$ 5,0 mil) | R$ 730 mil | −R$ 260 mil | 6,1% | 7,5 anos | — |
| 400 kWh / 133 kW | Q-learning (E2) | R$ 118,4 mil (R$ 7,2 mil) | R$ 730 mil | −R$ 189 mil | 9,0% | 6,6 anos | — |

**Resposta no ano típico (ver abaixo o teste nos anos reais):** a bateria **não se paga de forma robusta**. Só a de 25 kWh tem VPL positivo, e pequeno;
a de 50 kWh fica perto de zero, e de 100 kWh para cima o VPL é negativo. A TIR só supera a TMA de 16% na de 25 kWh (16,3% e 17,1%), a única com payback descontado dentro dos 10 anos (9,8 e 9,3 anos); o payback simples fica abaixo de 10 anos em todos os tamanhos porque não desconta o dinheiro no tempo.
Na bateria pequena, o corte do pico de demanda pesa (cerca de um quarto da economia) e a regra simples já é quase ótima.
O Q-learning se destaca nas baterias grandes (+13% de economia em 400 kWh): carrega também pela rede (47 MWh/ano,
contra zero na regra), descarrega mais na ponta e corta mais o pico do mês (R$ 7,2 mil contra R$ 5,0 mil de demanda por ano).
Tabela completa (6 tamanhos, de 25 a 400 kWh) e figuras: `docs/resultados/`.

**Robustez (5 sementes):** em 50 kWh o Q-learning dá sempre cerca de R$ 19,1 mil, empatado com a regra. Em 400 kWh, as 5 sementes ganham da regra (11,6 a 12,9%); a política varia de uma semente para outra, e em 100 kWh o Q-learning fica ligeiramente abaixo da regra.
**Teste nos anos reais de sol (2015 a 2020, treino só no ano típico, semente 0):** o Q-learning ganha da regra nos 6 anos (+5,7 a 10,5% em 50 kWh; +6,7 a 10,4% em 400 kWh). **Mas a economia em 50 kWh cai** para R$ 16,1 a 17,3 mil (E1) e R$ 17,1 a 18,6 mil (E2). Se cada valor se repetisse por 10 anos (com reajuste e degradação), o VPL ficaria negativo nos 6 anos com as duas estratégias: −R$ 10 a −17 mil na regra e −R$ 3 a −11 mil no Q-learning. A maior parte da queda vem da demanda: o ano típico é uma média, e na regra o corte de demanda cai de R$ 4,8 mil para R$ 2,4 a 3,4 mil. O ano típico é a média desses mesmos 6 anos, então o teste não é totalmente independente. Detalhes: `docs/resultados/fora_da_amostra.md`.
**Sensibilidade (50 kWh):** o VPL, perto de zero no caso-base, fica positivo com bateria 30% mais barata (+R$ 20 mil), economia 20% maior (+R$ 19 mil), TMA de 12% (+R$ 15 mil) ou reajuste de 8% (+R$ 10 mil); e negativo com TMA de 20%, bateria 30% mais cara, tarifa sem reajuste ou economia 20% menor (−R$ 13 a −22 mil). Detalhes: `docs/resultados/sensibilidade.md`.

## Abrir a ferramenta em qualquer computador

A ferramenta é um **programa de janela própria, 100% local** (`app_desktop.py`, em PySide6): não usa navegador, servidor nem internet (só o botão **Procurar atualização** consulta a última versão no GitHub e, se houver uma nova, abre o download do instalador).
Escolha o tamanho da bateria, a estratégia (regra simples ou Q-learning) e, se quiser, a TMA, o reajuste e o preço da bateria; o programa
mostra economia, investimento, VPL, payback, a fatura mês a mês, o estado de carga num dia útil e a comparação de todos os tamanhos.

**Windows, sem precisar de Python:** baixe `Instalar_BESS_GT06.exe` na aba **Releases** deste repositório no GitHub e dê dois cliques.
O instalador traz o programa pronto (não precisa de internet depois do download nem de senha de administrador) e cria os atalhos
"BESS GT-06". Como o instalador não tem assinatura digital paga, o Windows pode mostrar "O Windows protegeu o computador":
clique em **Mais informações** e depois em **Executar assim mesmo**. Para remover: Iniciar > "Desinstalar BESS GT-06".

**Com Python instalado (Windows, macOS ou Linux):**

1. Tenha o Python 3.11 a 3.14 instalado (https://www.python.org/downloads/; no Windows, marque "Add python.exe to PATH").
2. **Windows:** dê dois cliques em `INSTALAR_E_ABRIR_APP.bat`. **macOS/Linux:** `bash instalar_e_abrir_app.sh`.
3. Na 1ª vez ele cria a pasta `.venv` e instala as bibliotecas (cerca de 2 minutos, precisa de internet); depois só abre.
   Depois o programa abre na própria janela.

## Como rodar

```bash
pip install -r requirements.txt
python -m src.dados        # série horária: geração FV (PVGIS) e carga -> data/processed/serie_horaria.csv
python -m src.base         # parâmetros das planilhas de entregas/ -> data/processed/parametros_consolidados.json
python -m src.estudo       # E1 e E2 para 6 tamanhos -> docs/resultados/ (cerca de 5 min)
python -m src.sensibilidade # robustez (5 sementes) e sensibilidade do VPL (cerca de 10 min)
python -m src.fora_da_amostra # Q-learning treinado no ano típico e testado em 2015-2020 (cerca de 2 min)
python -m src.fatura      # fatura mensal sem e com bateria de 50 kWh -> docs/resultados/fatura_mensal.csv
python -m pytest -q        # testes (27)
python app_desktop.py     # programa de janela (100% local): tamanho, estratégia, premissas, economia, VPL e fatura
streamlit run app.py      # a mesma tela no navegador (versão Streamlit)
# rode sempre pelo terminal, na pasta que tem src/ e tests/; o botão Run do VS Code dá "No module named 'src'"
```

## Código

O código foi desenvolvido em conjunto pelo grupo no GitHub.

| Módulo | O que faz |
|---|---|
| `src/dados.py`, `src/fv.py`, `src/carga_sintetica.py` | Série horária do ano típico (geração FV e carga) |
| `src/base.py` | Lê as planilhas da equipe (tarifa, bateria, custos, economia) e valida |
| `src/simulador.py` | Bateria hora a hora, custo de energia, regra simples (E1) |
| `src/qlearning.py` | Q-learning tabular (E2): estado, ação, recompensa, treino |
| `src/economia.py` | Investimento, O&M, VPL e payback |
| `src/estudo.py` | Roda os tamanhos e gera tabela e figuras |
| `src/sensibilidade.py` | Robustez do Q-learning e sensibilidade do VPL |
| `src/fora_da_amostra.py` | Q-learning treinado no ano típico e testado nos anos reais de sol, 2015 a 2020 (Vinícius) |
| `src/fatura.py` | Fatura mensal com e sem bateria: energia na ponta e fora, crédito, demanda (Victor) |
| `app_desktop.py` | Programa de janela (PySide6), 100% local, com os mesmos módulos do estudo; é o que o instalador leva |
| `app.py` | A mesma tela no navegador, em Streamlit (Victor) |
| `tests/` (6 arquivos) | 40 testes automáticos (27 na entrega; balanço e limites da bateria, VPL, TIR, demanda, fatura, anos reais, teto, DQN, PLD) |

Premissas e limitações: `docs/limitacoes_e_premissas.md`. Expectativas futuras: `docs/trabalhos_futuros.md`. Fontes de cada número: `docs/fontes.md`.

## v3: vários casos (ramo `v3-casos`, depois da entrega)

`python -m src.casos` (~2 min) roda o que o plano original previa e saiu do escopo enxuto. Saída em `docs/resultados/v3/`:

- **Teto ótimo (E3)**: programação linear com previsão perfeita (`src/otimizacao.py`, SciPy/HiGHS). É o máximo que qualquer controle consegue.
- **Varredura kWh × kW**: durações de 1 a 4 h, com refino em volta do melhor VPL. Calcula também LCOS e degradação por ciclo (opcional, desligada no caso entregue).
- **Perfis de carga sintéticos**: comercial, industrial diurno e noturno, todos com a mesma energia anual.
- **Curvas medidas** (`python -m src.curvas_medidas`, ~5 min): o formato do dia de consumidores-tipo A4 da Neoenergia PE, medidos na revisão tarifária de 2025 (ANEEL, dados abertos), no lugar da curva sintética. Com a regra simples, **nenhum dos 10 tipos** tem VPL positivo, nem com 25 kWh; com Q-learning treinado em cada curva, 3 de 10. A economia na ponta quase não muda; o que cai é o corte de demanda. Resultado em `docs/resultados/v3/curvas_medidas.md`.
- **Tarifa Branca B3**: valores da REH 3.583/2026, com carga e FV em 1/6. Ponta das 17:30 às 20:29 e intermediário 1 h antes e 1 h depois (REH 3.451/2025).
- **Mercado livre**: mesma TUSD e demanda do A4 Verde, com energia em contrato (R$ 233/MWh, estimativa) ou ao PLD horário do Nordeste de 2025 (CCEE). A sobra solar é liquidada ao PLD, porque no mercado livre não há crédito da GD. Sem encargos, perdas nem taxa da comercializadora. O preço do contrato pesa: com a regra simples, 100 kWh e 3 h, o VPL vai de −R$ 14,9 mil (R$ 135/MWh) a +R$ 15,0 mil (R$ 320/MWh) e zera perto de R$ 227/MWh.
- **DQN (E4)**: `python -m src.dqn`, rede neural em numpy, sem PyTorch. Uma só rede serve para 25 a 400 kWh. No ano típico captura de 80% a 94% do teto e fica igual ou acima do Q-learning (diferença de −R$ 125 a +R$ 2.051 por ano); com o sol real de 2015 a 2020 os dois empatam. PPO não foi feito.
- **App 3.0**: aba "Vários casos", DQN na barra lateral e Q-learning já treinado para os 16 tamanhos (`python -m src.pretreino`), sem a espera de 1 a 2 min.
- **Mapa de viabilidade**: custo da bateria × nível de tarifa, também no app. **Sensibilidade ampla**: bateria −50%/+20%, TMA de 12 a 20%, reajuste, FV ±20%.
- **Fio B ano a ano**: não muda o caso A4 Verde, porque o Fio B fora da ponta é zero e o crédito é usado fora da ponta.

O caso entregue (seções acima) não muda.

## Entrega (4ª Avaliação)

Sem apresentação: o trabalho vai por e-mail ao professor até 23h59 de 08/12/2026, com todos os membros em cópia. Vão o software e o código (este repositório, tag `avaliacao-4`), a documentação (`docs/`) e o artigo no template IEEE Access (`IA 2026.2/Projeto/Artigo/`, gerado pelos scripts de `Projeto/Artigo/gerador/` a partir de `docs/resultados/`).

O escopo amplo anterior (mercado livre, PLD, MILP, apresentação da 1ª Avaliação) está guardado na tag `escopo-amplo-final`.
