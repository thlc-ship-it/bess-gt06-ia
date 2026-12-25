# Limitações e premissas (escopo enxuto, 26/11/2026)

Para declarar no artigo e na apresentação. Cada item é uma pergunta que o professor pode fazer.

## O caso
- Um único consumidor: empresa do Grupo A4, Tarifa Verde, Neoenergia PE, Recife, usina FV de 300 kWp, regime GD II da Lei 14.300.
- A **curva de carga é sintética** (perfil comercial calibrado, demanda máxima de 146 kW), por falta de medição real. Os resultados valem para esse perfil. Na v3, com o formato do dia medido em 10 consumidores-tipo A4 de Pernambuco (ANEEL), o VPL positivo de 25 kWh com a regra simples não se repete em nenhum (`docs/resultados/v3/curvas_medidas.md`).
- A geração FV é o ano típico do PVGIS (média de 2015 a 2020), que suaviza dias extremos.

## Modelo da bateria
- Bateria de lítio-ferro-fosfato com os parâmetros da ZTROON ZTS48100S: eficiência de ida e volta de 94%, estado de carga entre 10% e 100%. A potência é a energia dividida por 3 h (a ponta dura 3 h).
- A sobra solar sempre carrega a bateria primeiro. A bateria só descarrega para atender a carga; não injeta energia na rede.
- O desgaste entra só na recompensa do Q-learning: R$ 0,39 por kWh descarregado (preço da bateria dividido por 3.600 ciclos a 90%). Na conta econômica, ele está no O&M de 2,5% ao ano, que já inclui a reposição.
- Degradação de capacidade de 2% ao ano (estimativa para LFP a 25 °C; não está no datasheet). Simplificação: a economia cai na mesma proporção que a capacidade; como o O&M de 2,5% já inclui reposição, isso é conservador.
- A eficiência de 94% é a da bateria; as perdas do inversor não foram modeladas. Com eficiência do sistema de 90%, o VPL de 50 kWh (E1) cairia de −R$ 0,8 mil para −R$ 4,4 mil.
- O estudo principal treina e avalia o Q-learning no mesmo ano típico. O teste em 2015 a 2020 (`docs/resultados/fora_da_amostra.md`) usa 1 semente e a mesma carga, e o ano típico é a média desses anos (não é totalmente independente). O ano típico superestima a economia da bateria de 50 kWh nesses anos. O resultado varia com a semente: em 400 kWh as 5 sementes ganham da regra simples, mas o ganho vai de 11,6% a 12,9%, e em 100 kWh o Q-learning fica ligeiramente abaixo da regra (`docs/resultados/sensibilidade.md`).

## Tarifa e conta de energia
- Tarifa A4 Verde da REH 3.583/2026, **com impostos**: ICMS 20,5%, PIS 1,14% e COFINS 5,29% em cascata (fator 1,344; PIS/COFINS: média de 7 ciclos de faturamento, dez/2025 a set/2026), aplicados à energia comprada e ao crédito da energia injetada. Ponta das 17:30 às 20:29 em dias úteis; as horas 17 e 20 contam pela metade.
- A energia injetada vale o crédito fora da ponta da Tabela 4 da REH (R$ 0,379/kWh sem impostos, R$ 0,509/kWh com impostos), um valor fixo. Simplificação: os impostos incidem igual sobre a energia compensada; a isenção de ICMS sobre parte dela em PE não foi modelada.
- **Demanda:** cobrada pelo maior pico horário de compra de cada mês (R$ 26,23/kW com impostos). Simplificação: a demanda contratada é igual à medida (sem ultrapassagem nem sobra contratada). A carga pela rede não passa do pico do mês já registrado.

## Economia
- Preços: bateria R$ 1.250/kWh, instalação R$ 261/kWh, inversor R$ 940/kW (estimativa), O&M de 2,5% do investimento ao ano.
- TMA de 16% ao ano, horizonte de 10 anos, reajuste da tarifa de 4,92% ao ano. O valor residual da bateria no fim dos 10 anos não é contado.
