# Validação automática da base

Gerado por `python -m src.base`: **15 de 15 verificações passaram**.

| # | Verificação | Resultado | Detalhe |
|---|---|---|---|
| R1 | Toda linha com valor tem fonte e data de acesso | passou | 67 linhas com valor |
| R2 | Ao menos 90% das linhas com valor têm link | passou | 99% com link |
| T1 | Tarifa de ponta maior que a de fora ponta | passou | 1565.76 contra 378.86 R$/MWh |
| T2 | Tarifa A4 Verde na ponta = 1.565,76 R$/MWh (REH 3.583/2026) | passou |  |
| T3 | Tarifa A4 Verde fora ponta = 378,86 R$/MWh (REH 3.583/2026) | passou |  |
| T4 | Valor do crédito na ponta = tarifa cheia menos a cobrança do SCEE | passou |  |
| T5 | Alíquotas entre 0 e 40% | passou |  |
| C1 | Custos: mínimo ≤ valor ≤ máximo em todas as linhas | passou | 10 linhas; fora da faixa: nenhuma |
| B-bateria_base | bateria_base: DoD + SOC mínimo = 100% e eficiência entre 50 e 100% | passou | DoD 90.0%, SOC mín. 10.0%, eficiência 94.0% |
| B-bateria_otimista | bateria_otimista: DoD + SOC mínimo = 100% e eficiência entre 50 e 100% | passou | DoD 90.0%, SOC mín. 10.0%, eficiência 95.0% |
| B3 | Bateria-base com 3.600 ciclos a 90% de DoD (datasheet) | passou |  |
| M1 | TMA acima da Selic | passou | TMA 16.0% contra Selic 13.75% |
| M2 | Horizonte de análise entre 5 e 25 anos | passou |  |
| M3 | Reajuste tarifário entre −5% e 15% ao ano | passou |  |
| S1 | Série horária de 8.760 pontos sem ausentes | passou | 8760 linhas |
