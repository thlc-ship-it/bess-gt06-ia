# Relatório de qualidade dos dados

Gerado por `python -m src.dados`. Local: Recife-PE (-8.05, -34.9).

> **Atenção:** a curva de carga é **SINTÉTICA** (placeholder). Só a geração FV vem de fonte externa (PVGIS).

## Fontes e tratamento
- Geração FV: PVGIS via pvlib, base de radiação `padrão PVGIS`, anos 2015–2020, usina de 300 kWp, inclinação 10°, perdas 14%.
- Conversão de UTC para horário local (America/Recife), remoção de 29/02 e média por (mês, dia, hora) entre os anos para formar o ano típico.
- Carga: perfil comercial paramétrico (dia útil/fim de semana), sazonalidade e ruído com semente fixa. Ver `src/carga_sintetica.py`.

## Verificações
- Pontos na série: 8760 (esperado 8760).
- Valores ausentes: 0.
- FV negativa: 0 pontos.
- Anos de FV usados: 2015–2020 (o ano típico é a média entre eles, o que suaviza a variabilidade interanual).

## Indicadores do ano típico
- Consumo anual: 716.5 MWh; demanda máxima: 146 kW.
- Geração FV anual: 512.5 MWh; produtividade: 1,708 kWh/kWp.
- FV / consumo: 71.5%.
- Excedente FV (hora a hora, sem bateria): 155.0 MWh (30.2% da geração).
- Energia consumida na ponta (17:30 a 20:30, dias úteis, com fração nas horas parciais): 83.7 MWh; déficit na ponta (o que a bateria poderia atender): 83.4 MWh.
