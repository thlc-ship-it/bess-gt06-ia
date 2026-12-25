# PLD horário do Nordeste (CCEE)

Fonte: [CCEE, Dados Abertos, PLD_HORARIO](https://dadosabertos.ccee.org.br/dataset/pld_horario), licença CC-BY 4.0. Gerado por `python -m src.pld`.

- Período: 01/01/2023 00:00 a 05/10/2026 23:00; 32976 horas.

- Horas esperadas no intervalo: 32976; faltando: 0.

Ponta: 17:30 a 20:30 em dias úteis (com fração nas horas parciais). Valores em R$/MWh.

| Período | Horas | Média | Mínimo | Máximo | Média na ponta | Média fora da ponta | Diferença |
|---|---|---|---|---|---|---|---|
| 2023 | 8760 | 72.16 | 69.04 | 620.95 | 81.08 | 71.28 | 9.79 |
| 2024 | 8784 | 118.66 | 61.07 | 1,470.57 | 159.86 | 114.61 | 45.25 |
| 2025 | 8760 | 177.16 | 58.60 | 1,421.86 | 231.84 | 171.79 | 60.05 |
| 2026 | 6672 | 190.55 | 57.31 | 1,611.04 | 335.68 | 176.37 | 159.31 |
| Últimos 12 meses | 8760 | 206.28 | 57.31 | 1,611.04 | 337.61 | 193.38 | 144.23 |

- A diferença entre a ponta e o resto do dia cresceu muito: em 2023 e 2024 o preço era baixo e quase plano; em 2025 e 2026 aparece um pico no fim da tarde.
- Os horários dos arquivos da CCEE são de Brasília (UTC-3), o mesmo fuso de Recife.
