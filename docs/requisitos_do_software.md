# Requisitos do software (escopo enxuto, 26/11/2026)

Um único caso: empresa do Grupo A4 Verde em Recife, com usina FV de 300 kWp, avaliando se uma bateria se paga.

| # | Requisito | Onde está |
|---|---|---|
| RF1 | Montar a série horária do ano típico: geração FV (PVGIS) e carga | `src/dados.py`, `src/fv.py`, `src/carga_sintetica.py` |
| RF2 | Consolidar e validar os parâmetros (tarifa, bateria, custos, economia) com fonte | `src/base.py` |
| RF3 | Simular a bateria hora a hora (estado de carga, potência, eficiência, limites) e o custo de energia e de demanda | `src/simulador.py` |
| RF4 | Operar a bateria por duas estratégias: regra simples (E1) e Q-learning tabular (E2) | `src/simulador.py`, `src/qlearning.py` |
| RF5 | Calcular investimento, O&M, VPL e payback | `src/economia.py` |
| RF6 | Comparar 6 tamanhos de bateria (25 a 400 kWh) e gerar tabela e figuras para o artigo | `src/estudo.py` |
| RF7 | Robustez do Q-learning (sementes) e sensibilidade do VPL (TMA, preço da bateria, reajuste, economia) | `src/sensibilidade.py` |
| RF8 | Testar em 2015 a 2020 a política treinada no ano típico | `src/fora_da_amostra.py` |
| RF9 | Calcular a fatura mensal com e sem bateria e mostrar os resultados numa interface (Streamlit) | `src/fatura.py`, `app.py` |

| # | Requisito não funcional |
|---|---|
| RNF1 | Reprodutível: `config.yaml`, semente fixa, `requirements.txt` |
| RNF2 | Todo dado com fonte, link e data (`docs/fontes.md`) |
| RNF3 | Testes automáticos: balanço e limites da bateria, conta do VPL, aprendizado do Q-learning (`python -m pytest -q`) |
| RNF4 | Código curto, que o responsável (Tarcízio) saiba explicar linha a linha |
