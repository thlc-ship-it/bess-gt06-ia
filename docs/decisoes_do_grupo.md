# Decisões do grupo

Dúvidas e decisões são tratadas no **grupo do WhatsApp**, sem reuniões. Quem propõe escreve a proposta no grupo;
**sem objeção em 12 horas, está aprovada**. O Tarcízio registra o resultado aqui.

Os valores marcados como *provisório* valem a partir de quinta 01/10, 12h, se ninguém se opuser antes.

| # | Decisão | Valor | Situação | Quem decidiu / quando |
|---|---|---|---|---|
| 1 | Distribuidora e cidade | Neoenergia Pernambuco, Recife-PE | provisório | |
| 2 | Curva de carga: real ou sintética | Sintética por enquanto; real se obtida | decidir até sex 02/10, 18h | |
| 3 | Potência FV | 300 kWp | provisório | |
| 4 | Grupo tarifário e modalidade | A4 Verde, mercado cativo | decidido | plano |
| 5 | Horário de ponta oficial (Grupo A) | 17:30 às 20:29 em dias úteis. No modelo horário: 50% da hora 17, horas 18 e 19, 50% da hora 20 | **corrigido em 05/10**: REH 3.451/2025 (art. 14) e CUSD de um A4, conferido pelo Victor. O 18:00–20:59 que eu havia confirmado era da Tarifa Branca (Grupo B) | Victor |
| 6 | Horizonte de análise | **10 anos**, como no `macro.xlsx` do Vinícius. A vida útil da bateria (15 anos, Julya) fica como sensibilidade: com 10 anos o valor residual da bateria não é contado | **aprovado em 05/10** (parte do Vinícius) | Tarcízio |
| 7 | Cenários alternativos | Tarifa Branca (Grupo B) e ACL com PLD | decidido | plano |
| 13 | Repositório no GitHub | Fica como entrega da **2ª Avaliação** (Victor), não da 1ª | decidido | Tarcízio, 13/10 |
| 14 | Escopo enxuto (após a 1ª Avaliação) | Um único caso (empresa A4 Verde, 300 kWp, Recife); regra simples (E1) x Q-learning tabular (E2); 5 tamanhos de bateria; VPL e payback. Fora: mercado livre/PLD, Tarifa Branca, MILP, interface | proposto em 26/11, **confirmar no grupo** | Tarcízio, 26/11 |

## Propostas aguardando o grupo (valem se não houver objeção em 12 h após postadas)

| # | Proposta | Motivo | Situação |
|---|---|---|---|
| 8 | Caso-base **com impostos** (ICMS + PIS/COFINS), consumidor comercial sem créditos; "sem impostos" só como sensibilidade. Dados do Victor: ICMS 20,5%, PIS 1,14% e COFINS 5,29% (média de 7 ciclos de faturamento, atualizada em 08/12), fórmula em cascata `tarifa / [(1 − PIS − COFINS) × (1 − ICMS)]`, conferida em fatura | Mede o que o consumidor realmente deixa de pagar | **decidido em 27/11 (Tarcízio): o modelo usa a tarifa com impostos** |
| 9 | **TMA acima da Selic** (13,75% ao ano em 03/10/2026), valor-base sugerido de **16%** (Selic mais cerca de 2 a 3 pontos de prêmio de risco), com sensibilidade de 12% a 20% | A TMA de 12% proposta usou uma Selic desatualizada (10,75%) | **aprovada em 05/10** (parte do Vinícius); valor já no `macro.xlsx` |
| 10 | **Inversor (PCS):** trocar o valor-base de R$ 1.300/kW (varejo residencial) por uma cotação de porte comercial ou pelo ponto médio da faixa (cerca de R$ 940/kW), declarado como estimativa | O valor atual deve estar alto para 300 kWp | **Julya atualizou o arquivo em 03/10 (R$ 940/kW, estimativa)**; vale se ninguém se opuser em 12 h |
| 11 | **Bateria-base:** ZTROON ZTS48100S (3.600 ciclos a 90% de DoD, 94%) como caso-base e Dyness DL5.0C (6.000 ciclos, 95%) como cenário otimista | A ZTROON é mais conservadora | **Julya concordou em 03/10**; vale se ninguém se opuser em 12 h |
| 12 | **O&M-base de 2,5% do capex por ano (NREL), que já inclui a reposição das baterias**; a reposição não entra de novo no modelo. Faixa de 0,95% a 2,8% como sensibilidade | Evita dupla contagem | **Proposta da Julya em 03/10**; vale se ninguém se opuser em 12 h |

Regra: se não houver curva de carga real até sexta 02/10 às 18h, o grupo adota a curva sintética e declara isso
explicitamente na apresentação e no artigo.
