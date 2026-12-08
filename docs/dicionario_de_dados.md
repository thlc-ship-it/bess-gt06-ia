# Dicionário de dados

## `data/processed/serie_horaria.csv` (ano típico, 8760 linhas, horário local UTC-3)

| Coluna | Unidade | Descrição | Origem |
|---|---|---|---|
| `datetime_local` | — | Início da hora, fuso America/Recife | calendário de 2025 sem 29/02 |
| `carga_kw` | kW | Potência média demandada na hora | **SINTÉTICA** (`src/carga_sintetica.py`) |
| `fv_kw` | kW | Potência CA média da usina FV na hora | PVGIS via pvlib, média 2015–2020 |
| `hora` | 0–23 | Hora do dia | derivada |
| `mes` | 1–12 | Mês | derivada |
| `dia_semana` | 0–6 | 0 = segunda | derivada |
| `fim_de_semana` | bool | Sábado ou domingo | derivada |
| `ponta_frac` | 0 a 1 | Fração da hora dentro da ponta (17:30 às 20:29 em dias úteis): 0,5 na hora 17, 1 nas horas 18 e 19 e 0,5 na hora 20 | derivada; REH 3.451/2025, art. 14 |
| `ponta` | bool | `ponta_frac > 0` | derivada |
| `excedente_kw` | kW | `max(fv − carga, 0)` sem bateria | derivada |
| `deficit_kw` | kW | `max(carga − fv, 0)` sem bateria | derivada |

Como o passo é de 1 h, kW médio numérico equivale a kWh na hora.

## `data/processed/fv_multiano.csv`
Série FV horária de todos os anos baixados (sem 29/02), útil para separar treino e teste do agente de RL sem usar a média.

## `data/raw/pvgis_horario.csv`
Resposta do PVGIS convertida para horário local, em cache. Apagar o arquivo força novo download.

## `data/raw/tarifas_template.csv`
Modelo a preencher com os valores da resolução homologatória da distribuidora. **Não contém valores ainda.**

## Limitações conhecidas
1. A curva de carga é sintética; qualquer VPL calculado com ela é ilustrativo.
2. O ano típico é uma média multianual e suaviza dias extremos; para o RL usar `fv_multiano.csv`.
3. Localização, distribuidora, potência FV e horário de ponta são provisórios (ver `config.yaml`).

## `data/processed/pld_horario_NE.csv` (PLD horário do Nordeste)

| Coluna | Unidade | Descrição |
|---|---|---|
| `datahora` | — | Início da hora, horário de Brasília (o mesmo de Recife) |
| `pld_rs_mwh` | R$/MWh | PLD da hora para o submercado Nordeste |
| `submercado` | — | `NE` |

Fonte: CCEE, Dados Abertos, PLD_HORARIO (CC-BY 4.0), arquivos de 2023 a 2026 em `data/raw/pld/`. Gerado por `python -m src.pld`; resumo em `docs/pld_ne.md`.
O preço do Nordeste difere dos demais submercados em mais da metade das horas (em 2025, só 40% das horas coincidem com o Sudeste).
