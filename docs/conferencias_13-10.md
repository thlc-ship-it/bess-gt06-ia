# Conferência do Fio B e das tarifas nos dados abertos da ANEEL (13/10/2026)

**Fonte:** ANEEL, Dados Abertos, conjunto "Componentes Tarifárias", recurso `componentes-tarifarias-2026.csv` (gerado em 13/10/2026; ~300 MB, não guardado no repositório).
Link: https://dadosabertos.aneel.gov.br/dataset/componentes-tarifarias · Acesso: 13/10/2026.
Dicionário de metadados: `data/raw/aneel/dm-componentes-tarifarias.pdf`.
Recorte guardado: `data/raw/aneel/neoenergia_pe_A4_verde_reh3583_2026.csv` (Neoenergia PE, REH nº 3.583/2026, A4 Verde, base "Tarifa de Aplicação": 328 linhas).

## O que foi conferido (bate com `tarifas.xlsx`)

| Item | Dados abertos | `tarifas.xlsx` |
|---|---|---|
| Fio B, energia na ponta (R$/MWh) | 704,1933 | 704,19 |
| Fio B, energia fora da ponta (R$/MWh) | 0,0000 | 0 |
| Fio B, demanda (R$/kW) | 11,5986 | 11,60 |
| TUSD ponta / fora da ponta (R$/MWh) | 1.128,06 / 123,59 | 1.128,06 / 123,59 |
| TE ponta / fora da ponta (R$/MWh) | 437,70 / 255,27 | 437,70 / 255,27 |
| TUSD demanda (R$/kW) | 19,51 | 19,51 |
| TE SCEE (R$/MWh) | 1,89 (soma dos encargos da TE: 1,8867) | 1,89 |

Aritmética do valor do crédito em 2026 (cálculo do grupo): tarifa − (60% × Fio B + TE SCEE).
Ponta: 1.565,76 − (0,60 × 704,19 + 1,89) = 1.141,35 R$/MWh (planilha: 1.141,36). Fora da ponta: 378,86 − 1,89 = 376,97 R$/MWh (igual).

## Valor do crédito compensado: a Lei 14.300

Texto oficial lido em https://www.planalto.gov.br/ccivil_03/_ato2019-2022/2022/lei/l14300.htm (acesso em 13/10/2026), art. 27:

- O faturamento incide, sobre toda a energia compensada, em percentuais das componentes de **remuneração dos ativos, depreciação (QRR) e O&M da distribuição** (o Fio B): 60% a partir de 2026 (inciso IV), 75% a partir de 2027 (V), 90% a partir de 2028 (VI) e a regra do art. 17 a partir de 2029 (VII).
- TFSEE e P&D/EE a 100% e 40% das componentes de transmissão aparecem **só no §1º**, para minigeração acima de 500 kW em autoconsumo remoto ou geração compartilhada (GD III). Nossa usina (300 kWp, local) não está nesse caso.

Consequência: a dúvida sobre TFSEE (R$ 0,31/MWh) e P&D (R$ 5,91/MWh) na ponta **está resolvida**: não entram no crédito deste consumidor. O percentual (60% em 2026) e as componentes (Fio B) do cálculo do grupo ficam confirmados na Lei.

Fórmula do grupo, com cada parte rastreada: crédito = tarifa cheia do posto − (60% × Fio B + TE SCEE).

| Parte | Fonte | Situação |
|---|---|---|
| 60% (2026), 75% (2027), 90% (2028) | Lei 14.300, art. 27, IV a VI | conferido no texto oficial |
| Fio B: R$ 704,19/MWh na ponta e zero fora da ponta | ANEEL, Dados Abertos, REH 3.583/2026 | conferido no CSV |
| TE SCEE: R$ 1,89/MWh | Tabela de tarifas da Neoenergia PE ("A4 - SCEE", 0,00189 R$/kWh) e Dados Abertos | conferido |
| Tarifas cheias (ponta 1.565,76; fora da ponta 378,86) | REH 3.583/2026 | conferido |

## Valor do crédito compensado: Tabela 4 da REH 3.583/2026 e REN 1.000/2021

Lidos em 13/10/2026 (cópias do leis.org salvas pelo grupo; a REH está em `data/raw/aneel/REH_3583_2026_leis.org.pdf`).

**REH 3.583/2026, art. 5º §3º e Tabela 4.** A tabela dá os percentuais de **desconto** na TUSD e na TE que formam a tarifa de aplicação da energia compensada (a tarifa SCEE da Tabela 1: TUSD ponta 1.128,06 e TE 1,89 R$/MWh). Para A4 Verde:

| Posto | GD I | GD II, 2026 (29/04 a 31/12/2026) | GD II, 2027 (01/01 a 28/04/2027) | GD III |
|---|---|---|---|---|
| Ponta | 100% TUSD e TE | **62,55% TUSD**, 100% TE | 53,18% TUSD, 100% TE | 24,68% TUSD, −47,03% TE |
| Fora da ponta | 100% | 100% TUSD e TE | 100% TUSD e TE | 99,34% TUSD, −47,03% TE |

**Conferência numérica:**
- Ponta 2026: 1.128,06 × (1 − 62,55%) = 422,45 R$/MWh, contra 0,60 × 704,19 = 422,52 pela Lei (diferença de R$ 0,07).
- Ponta 2027: 1.128,06 × (1 − 53,18%) = 528,2 contra 0,75 × 704,19 = 528,1.

A Tabela 4 e a Lei dão o mesmo resultado.

**REN 1.000/2021, art. 655-G §5º.** Quando o crédito é usado em posto diferente, aplica-se a relação entre os componentes **TE Energia** dos dois postos. Pelos dados abertos: 439,66 / 255,61 = 1,72, e 1/1,72 = 0,58 kWh. O fator do grupo está certo.

**Correção encontrada.** A TE SCEE (1,89 R$/MWh) tem 100% de desconto no GD I e no GD II; só o GD III a paga (com −47,03%, 2,78). O grupo somava 1,89 à cobrança. Corrigido em `tarifas.xlsx`:

| Item (R$/MWh) | Antes | Agora | Diferença |
|---|---|---|---|
| Cobrança na ponta, GD II 2026 | 424,40 | 422,45 | −1,95 |
| Crédito na ponta | 1.141,36 | 1.143,31 | +1,95 (0,2%) |
| Crédito fora da ponta | 376,97 | 378,86 (100% da tarifa) | +1,89 (0,5%) |

Os valores por kWh dos slides (R$ 0,38 / 0,66 / 1,41) não mudam no arredondamento (0,3789; 0,6647; 1,4092).

**Limite de validade.** A Tabela 4 vale de 29/04/2026 a 28/04/2027. Para 2028 em diante (90% do Fio B) é projeção pela Lei, e de 2029 em diante vale o art. 17, sem valoração definida.

## PIS e COFINS

Faturas da Neoenergia PE (Companhia Energética de Pernambuco). As alíquotas efetivas são do distribuidor, iguais para todos os consumidores no mês.

| Mês de referência | Fonte | PIS | COFINS | ICMS |
|---|---|---|---|---|
| dez/2025 | fatura pública (Câmara, cota parlamentar) | 1,14% | 5,23% | 20,50% |
| jan/2026 | fatura pública (Câmara) | 1,11% | 5,16% | 20,50% |
| fev/2026 | fatura pública (Câmara) | 0,87% | 4,03% | 20,50% |
| jul/2026 | fatura própria, emitida em 25/07/2026 (leituras de 23/06 a 24/07) | 1,17% | 5,39% | 20,50% |
| set/2026 | fatura própria, emitida em 25/09/2026 (leituras de 24/08 a 24/09) | 1,25% | 5,80% | 20,50% |

- Média de 5 observações: **PIS 1,11% e COFINS 5,12%** (antes 1,04% e 4,81% com 3 faturas; 1,09% e 5,06% com 4). O ICMS de 20,5% aparece em todas.
- Fator de impostos (ICMS 20,5%): 1,341 com a média; 1,323 no mínimo (fev/2026) e 1,353 no máximo (set/2026). Variação de cerca de ±1,5%.
- As faturas de jul e set/2026 são de unidades residenciais (B1) e não foram copiadas para o repositório (dados pessoais): só as alíquotas foram registradas.
- Faltam abr, mai, jun e ago/2026 para fechar 12 meses. Qualquer fatura da Neoenergia PE serve.

## Preço no ACL

Preços futuros da BBCE, publicados pelo Canal Solar em 26/06/2026 (https://canalsolar.com.br/bbce-precos-futuros-energia-sequencia-de-quedas/): jul/2026 SE R$ 174,50; ago/2026 SE R$ 203,60; 3º tri/2026 R$ 205,69; 2º sem./2026 R$ 247,57; out/2026 R$ 292,17 por MWh. São contratos de curto prazo e o submercado não é informado para a maioria.

- Não achei curva do Nordeste nem preço de contrato de longo prazo mais novo que o da Abraceel (R$ 233/MWh, março/2026).
- Decisão: manter R$ 233 como base (estimativa) e registrar a faixa de sensibilidade de R$ 205 a 355/MWh. O preço de um contrato real só sai de cotação de comercializadora.

## Inversor (PCS)

Conferência no nível do sistema, com a reportagem da ESS News de 23/07/2026 (https://www.ess-news.com/2026/07/23/brazil-bess-sales-hit-504-mwh-in-q1-as-market-accelerates/): a Greener reporta capex de **R$ 1,88/Wh em 2025** para um sistema de 500 kW e 1.000 kWh (2 h) no Brasil.

| Parte do sistema de 500 kW e 1.000 kWh | R$ |
|---|---|
| Bateria: R$ 1.250/kWh × 1.000 kWh | 1.250.000 |
| Instalação: R$ 261/kWh × 1.000 kWh | 261.000 |
| PCS: R$ 940/kW × 500 kW | 470.000 |
| **Total** | **1.981.000 (R$ 1,98/Wh)** |

O total do grupo fica 5% acima do valor da Greener. Isso apoia o conjunto, mas **não** o PCS isolado: o valor de R$ 940/kW segue estimativa, e a Greener não abre o preço do PCS nessa reportagem. Preços de PCS de 50 kW encontrados na busca eram de lojas europeias e não foram usados.

## O que continua em aberto

1. Crédito compensado: **resolvido** para 2026 e início de 2027 (Tabela 4 e REN 1.000 lidas). Para 2028 em diante, acompanhar a valoração do art. 17.
2. Série de 12 meses de PIS/COFINS: faltam abr, mai, jun e ago/2026 (5 de 12 meses conferidos). **Atualizado em 08/12/2026:** 49 faturas A4 e B3 (referências 04 a 07/2026) acrescentaram dois ciclos distintos (1,34%/6,20% e 1,13%/5,24%); média de 7 ciclos: PIS 1,14% e COFINS 5,29%, fator 1,344.
3. Contrato real de ACL: cotação de comercializadora.
4. PCS de 50 a 100 kW: cotação de integrador nacional.
