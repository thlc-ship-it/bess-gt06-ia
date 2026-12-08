# Conferências feitas em 03/10/2026

Conferência de pontos das entregas do Victor e do Vinícius contra fontes públicas, feita pelo Claude. As fontes marcadas como
*secundária* (notícias, blogs) ajudam a confirmar, mas o grupo deve citar a fonte oficial na apresentação.

## Confirmado

| Ponto | Resultado | Fonte | Tipo |
|---|---|---|---|
| ~~Horário de ponta da Neoenergia PE: 18:00 às 20:59~~ **CORRIGIDO em 05/10** | O 18:00–20:59:59 da página de composição tarifária vale para a **Tarifa Branca (Grupo B)**. Para o Grupo A a ponta é **17:30 às 20:29**, em dias úteis, conforme o Victor (REH 3.451/2025, art. 14, e o CUSD de uma unidade A4) e portais da Neoenergia. Eu havia dado o horário como confirmado por ler essa página; foi erro meu | [Composição tarifária](https://www.neoenergia.com/web/pernambuco/sua-casa/composicao-tarifaria) (era só Branca) | corrigido |
| Tarifas A4 Horo Sazonal Verde (REH 3.583/2026, vigência 29/04/2026 a 28/04/2027) | Ponta: TUSD 1,12806 + TE 0,43770 = 1,56576 R$/kWh. Fora ponta: TUSD 0,12359 + TE 0,25527 = 0,37886 R$/kWh. Demanda: 19,51 R$/kW. Ultrapassagem: 39,02 R$/kW. Todos batem com o `tarifas.xlsx` do Victor | [Tabela Grupo A – Neoenergia PE](https://www.neoenergia.com/documents/d/pernambuco/02-neoenergia-pernambuco_tarifas-de-energia-eletrica_abr2026_reh_n-3-583_grupo-a?download=true) | oficial |
| Linhas "A4 – SCEE" (Verde) | Ponta: TUSD 1,12806 + TE 0,00189 = 1,12995. Fora ponta: 0,12359 + 0,00189 = 0,12548 R$/kWh. Batem com a observação do Victor | mesma tabela | oficial |
| Bandeiras tarifárias | Amarela 0,01885, vermelha 1 0,04463, vermelha 2 0,07877 R$/kWh (página atualizada em 08/01/2026). A página não diz qual bandeira está ativa | [ANEEL – Bandeiras tarifárias](https://www.gov.br/aneel/pt-br/assuntos/tarifas/bandeiras-tarifarias) | oficial |
| Fio B, art. 27 | 15% (2023), 30% (2024), 45% (2025), 60% (2026), 75% (2027), 90% (2028); de 2029 em diante, regra definida pela ANEEL; corte em 07/01/2023 | [Canal Solar](https://canalsolar.com.br/tarifacao-fio-b-lei-14-300/); [Helexia](https://www.helexia.com.br/fio-b-em-60-em-2026-o-que-muda-na-geracao-distribuida-de-energia-solar/) | secundária (várias concordam) |
| Limites de potência, art. 1º | Micro até 75 kW; mini até 5 MW (despacháveis) e até 3 MW (não despacháveis) | [Lei 14.300 – texto reproduzido](https://modeloinicial.com.br/lei/L-14300-2022/lei-14300) | secundária |
| IPCA 12 meses (ago/2026) | 4,22%; IBGE divulgou em 11/09 (variação do mês: −0,32%) | [QuintoAndar – IPCA](https://www.quintoandar.com.br/guias/dados-indices/ipca-acumulado-reajuste-de-aluguel-2026/) | secundária |

## Validação do macro.xlsx do Vinícius (05/10, fontes oficiais)

| Parâmetro | Resultado |
|---|---|
| IPCA em 12 meses (4,22%) | **Confirmado** na [API do IBGE (SIDRA)](https://apisidra.ibge.gov.br/values/t/1737/n1/all/v/2265/p/last%203?formato=json): junho 4,64%, julho 4,44%, agosto 4,22% |
| Selic | **13,75%** confirmada na [API do Banco Central (SGS 432)](https://api.bcb.gov.br/dados/serie/bcdata.sgs.432/dados/ultimos/1?formato=json). O 10,75% do Vinícius estava errado |
| Reajuste tarifário | O 9,4% não se sustenta. **Para alta tensão** (a classe do A4), o efeito médio da Neoenergia PE foi 2022 +19,01%; 2023 +10,41%; 2024 −2,85%; 2025 −7,10%; 2026 +7,19%. Taxa composta: **4,92% ao ano**. Corrijo a minha 1ª correção (6,03%), que usava todas as classes. 2024 ([Folha PE](https://www.folhape.com.br/noticia/amp/331287/aneel-aprova-reajuste-tarifario-anual-2024-da-neoenergia-pernambuco/)) e 2025 ([Neoenergia](https://www.neoenergia.com/web/pernambuco/w/aneel-define-novas-tarifas-energia-pernambucanos)) foram abertos; 2022, 2023 e 2026 vêm de buscas e da planilha do Victor |
| TMA | 16% é proposta. Em termos reais, a Selic é cerca de 9,1% e a TMA de 16% cerca de 11,3% |
| ACL | Valor segue como estimativa. **Os números de PLD da Abraceel não batem com a CCEE**: R$ 129 em jan/2024 e R$ 236 em mar/2026, contra R$ 61,14 (todos os submercados) e R$ 301,85 no Sudeste e R$ 250,39 no Nordeste. Não consegui reconciliar |
| Texto do PDF sobre RL | Tecnicamente correto: DQN com replay buffer e rede-alvo, estado, ação e recompensa bem definidos. Só as "três estratégias" (arbitragem, demanda e ancilares) não são as do projeto, e há restos `[cite: 5, 6]` |

## PLD horário do Nordeste (baixado em 05/10)

| Ponto | Resultado |
|---|---|
| Arquivos | `pld_horario_2023.csv` a `pld_horario_2026.csv`, baixados do [portal da CCEE](https://dadosabertos.ccee.org.br/dataset/pld_horario) (licença CC-BY 4.0) pelo navegador; a CCEE bloqueia download automático |
| Formato | `MES_REFERENCIA; SUBMERCADO; PERIODO_COMERCIALIZACAO; DIA; HORA; PLD_HORA`; 4 submercados; contagens batem (35.040 linhas em 2023 e 2025, 35.136 em 2024 bissexto, 26.688 em 2026 até 05/10) |
| Resultado | 32.976 horas do Nordeste de 01/01/2023 a 05/10/2026, **sem lacunas, duplicados ou valores nulos** |
| Conferência independente | A média de 2025 do arquivo gerado (R$ 177,16/MWh) é igual à calculada direto no CSV bruto. O Nordeste difere de Sudeste, Sul e Norte em mais da metade das horas, então o filtro por submercado importa |
| Médias | 2023: R$ 72,16; 2024: R$ 118,66; 2025: R$ 177,16; 2026 até 05/10: R$ 190,55 por MWh |
| Ponta x fora da ponta | **Correção minha:** eu havia dito que a diferença era de só R$ 62,83/MWh, mas era uma média de 2023 a 2026 que misturava anos de preço baixo e plano. Por ano (ponta menos o resto do dia): 2023 R$ 9,79; 2024 R$ 45,25; 2025 R$ 60,05; **2026 R$ 159,31; últimos 12 meses R$ 144,23/MWh**. No cativo A4 Verde a diferença é de cerca de R$ 1.187/MWh (sem impostos), então a tarifa ainda vale muito mais, mas o PLD recente não é fraco |

## Atualização do Victor (tarifas1.xlsx, regulacao1.md e fala victor.md, de 05/10)

| Ponto | Resultado |
|---|---|
| Horário de ponta | Corrigido para 17:30 às 20:29 (ver acima). O modelo horário usa fração: 50% da hora 17, horas 18 e 19 e 50% da hora 20 |
| Tarifa de geração A4 (TUSDg) de R$ 8,51/kW | **Confere** na tabela oficial da REH 3.583/2026 (seção Geração, A4 – Demanda) |
| Limite de 3 MW para FV com baterias (art. 1º, IX) | **Confere**: o inciso diz que FV com baterias que modulem ao menos 20% conta como despachável, limitada a 3 MW. Limites de micro (75 kW) e mini (5 MW despachável, 3 MW não despachável) também conferem, em [reprodução do texto da lei](https://modeloinicial.com.br/lei/L-14300-2022/lei-14300) |
| Bandeiras | Os valores conferem com a [página oficial da ANEEL](https://www.gov.br/aneel/pt-br/assuntos/tarifas/bandeiras-tarifarias) (atualizada em 08/01/2026), que o Victor não havia aberto |
| ICMS de 20,5% | Resolvido pelo Victor: conferido em fatura da Neoenergia PE (03/2026) e na Resolução de Consulta 27/2024 da SEFAZ-PE; os 27% eram a alíquota antiga. Não abri esses documentos |
| PIS 1,04% e COFINS 4,81% | Médias de **3 meses** (jan–mar/2026) de faturas públicas, e não de 12. As contas conferem (1,14, 1,11 e 0,87; 5,23, 5,16 e 4,03). Fórmula em cascata conferida: 0,48778 ÷ [(1 − 0,049) × (1 − 0,205)] = 0,64517 R$/kWh |
| Fio B da Tarifa Verde (704,19 R$/MWh na ponta, zero fora da ponta, 11,60 R$/kW na demanda) | Vem dos dados abertos da ANEEL; **não verifiquei contra o conjunto de dados**. É coerente com a soma da TUSD de ponta (1.128,06) |
| Valor do crédito compensado | As contas conferem: 0,60 × 704,19 + 1,89 = 424,40; 1.565,76 − 424,40 = 1.141,36; fora da ponta 378,86 − 1,89 = 376,97 (99,5%); fator 439,66 ÷ 255,61 = 1,72 e 1 ÷ 1,72 ≈ 0,58; comparação R$ 0,66 contra R$ 1,41 por kWh |
| **Premissa a conferir (Tabela 4 da REH)** | **Apoiada em princípio, ainda não lida na fonte.** Segundo a descrição da regra do GD II ([ANEEL, perguntas frequentes](https://www.gov.br/aneel/pt-br/acesso-a-informacao/perguntas-frequentes/micro-e-minigeracao-distribuida)), os percentuais (15, 30, 45 e 60%) incidem sobre toda a energia compensada, nas componentes de remuneração dos ativos, reintegração e O&M (o Fio B), e a REH da distribuidora traz os descontos tarifários. Isso é o que o cálculo do Victor faz. A Tabela 4 e o texto da REN 1.000 não foram abertos: o site da ANEEL bloqueou o acesso. Apresentar o valor do crédito como cálculo do grupo |
| Horários da Tarifa Branca (Victor deixou como divergentes) | **Resolvido**: ponta 17:30–20:29; intermediário 16:30–17:29 e 20:30–21:29 (1 h antes e 1 h depois da ponta); fora de ponta 21:30–16:29; fins de semana e feriados só fora de ponta ([portal da Neoenergia PE](https://www.neoenergia.com/web/pernambuco/w/saiba-mais-sobre-a-tarifa-branca-que-entra-em-vigor-em-1-de-janeiro)). Os horários da página de composição tarifária estão inconsistentes com isso |
| Bandeiras: página oficial da ANEEL | Já conferida no item de 03/10; anotado na cópia do `tarifas.xlsx` do repositório |

## Entrega da Julya (custos_bess.xlsx e parametros_bateria.xlsx)

| Ponto | Resultado |
|---|---|
| Completude | Todas as linhas dos dois modelos preenchidas, com valor, faixa mín./máx., fonte, link e data; duas baterias (ZTROON ZTS48100S e Dyness DL5.0C) |
| Contas mostradas | Conferem: 125 × 5,2238 ≈ 654 R$/kWh; 199 × 5,2238 ≈ 1.040; 97,5 × 5,2238 ≈ 509; 50 × 5,2238 ≈ 261; 70 ÷ 7.350 = 0,95%; 140 ÷ 5.000 = 2,8%; 20.489 ÷ 15 ≈ 1.366 R$/kW |
| Câmbio (PTAX de venda, 02/10/2026) | **Confirmado na API oficial do Banco Central**: compra R$ 5,2232 e venda R$ 5,2238, cotação das 13:03 ([API PTAX do BCB](https://olinda.bcb.gov.br/olinda/servico/PTAX/versao/v1/odata/CotacaoDolarDia(dataCotacao=@dataCotacao)?@dataCotacao='10-02-2026'&$format=json)) |
| Faixa de câmbio de 12 meses (4,90 a 5,57) | **Confirmada** na mesma API, com a PTAX diária de 02/10/2025 a 02/10/2026 (252 dias): menor venda R$ 4,8973 (11/05/2026) e maior R$ 5,5739 (29/12/2025) |
| Dyness DL5.0C: DoD 90%, ≥6.000 ciclos, descarga máxima 1C, temperaturas | **Confirmados** no [datasheet V1.0-20230704](https://assets-global.website-files.com/6459f6ee0c7f63a3b1a74a51/64e45a305f40f6196cd39d70_Dyness%20DL5.0C%20datasheet-EN.pdf): DoD 90%; ≥6.000 ciclos a 0,2C, 25 °C e 80% de DoD; descarga máxima 1C (contínua 100 A); carga de 0 a 55 °C e descarga de −20 a 55 °C. Também traz 5,12 kWh, 51,2 V, carga recomendada de 0,5C e carga contínua máxima de 75 A (0,75C) |
| Dyness DL5.0C: eficiência de ida e volta (95%) | **Não consta no datasheet.** O valor vem de uma revenda que cita o fabricante. Manter como valor do cenário otimista, declarado como fonte secundária |
| Dyness DL5.0C: porte do produto | O próprio datasheet descreve o módulo como feito para uso residencial e comercial pequeno, o que confirma que serve de referência da tecnologia, não do sistema de 300 kWp |
| ZTROON ZTS48100S (bateria-base) | **Confirmados** no [datasheet V1.0, fev/2024](https://www.neosolar.com.br/amfile/file/download/file/257/product/33877/): eficiência de carga e descarga >94%; 4.000 ciclos a 0,5C, 25 °C e 80% de DoD; SOH de 70% ao fim da vida; corrente máxima de 100 A (1C); carga de −5 a 45 °C e descarga de −20 a 50 °C; 4,8 kWh a 48 V |
| ZTROON: DoD 90% x ciclos de vida | ~~Inconsistência~~ **Corrigida em 05/10** na cópia do repositório: 3.600 ciclos a 90% de DoD (do datasheet), mantendo o DoD de 90%; o ano mínimo de reposição passou de 11 para 10 |
| ZTROON: o que o datasheet não traz | SOC máximo, degradação por calendário e autodescarga. Já estão marcados como estimativa pela Julya |
| Alerta de dupla contagem | Correto: o O&M de 2,5% do NREL já inclui reposição, então não contar a reposição de novo |
| Para decisão do grupo | Valor-base do inversor (R$ 1.300/kW parece alto) e bateria-base: ver propostas 10 e 11 em `decisoes_do_grupo.md` |

## Entrega do Vinícius (PDF de relatório; sem PLD e sem macro.xlsx)

| Ponto | Resultado |
|---|---|
| IPCA 12 meses (4,22%) | Confere (secundária) |
| Selic (10,75%) | **Errada**: 13,75% ao ano. A TMA de 12% fica abaixo da Selic |
| Reajuste tarifário médio (9,4% ao ano) | **Não confere** com o que achei do efeito médio da Neoenergia PE: 2022 +18,98%, 2023 +9,02%, 2024 −2,69%, 2025 +0,61%, 2026 +4,25% (alta tensão em 2026: +7,19%). Média simples de 2022 a 2026: cerca de 6,0%; de 2024 a 2026: cerca de 0,7%. Fontes: [Mercado&Consumo](https://mercadoeconsumo.com.br/29/04/2025/economia/aneel-aprova-aumento-tarifario-medio-de-061-para-consumidores-da-neoenergia-pernambuco/), [Folha PE](https://www.folhape.com.br/noticia/amp/331287/aneel-aprova-reajuste-tarifario-anual-2024-da-neoenergia-pernambuco/), [Neoenergia](https://www.neoenergia.com/web/pernambuco/w/aneel-define-novas-tarifas-energia-pernambucanos) (secundárias; conferir nas resoluções da ANEEL). São efeitos médios de todas as classes; o de alta tensão varia |
| Preço ACL (R$ 185/MWh) | **Baixo**, e minha primeira correção também estava errada. As referências que conferi em 05/10: [Abraceel](https://abraceel.com.br/destaques/2026/04/preco-da-energia-no-mercado-livre-dispara-em-dois-anos/) (estudo de 01/04/2026): contrato convencional de longo prazo (4 anos) R$ 233/MWh em março/2026 (R$ 147 em janeiro/2024), trimestral R$ 317, PLD de R$ 236; [COC Energia](https://cocenergia.substack.com/p/mercado-livre-de-energia-em-2026) (boletim): R$ 262,79 (1º trimestre/2026, observado em dezembro/2025) e R$ 291,77 de incentivada 50% (BBCE); [O Setor Elétrico](https://www.osetoreletrico.com.br/energia-no-mercado-livre-sera-mais-cara-em-2026/): cerca de R$ 355/MWh no Sudeste/Centro-Oeste (curva forward da BBCE). O `macro.xlsx` usa R$ 233/MWh com faixa de R$ 230 a 355. Nenhuma fonte informa o submercado |
| Horizonte de 10 anos | Difere da vida útil de 15 anos da Julya. Alinhar ou justificar |
| Links | Eram páginas iniciais. O PLD horário tem página própria: [dadosabertos.ccee.org.br/dataset/pld_horario](https://dadosabertos.ccee.org.br/dataset/pld_horario) (CSV por ano, de 2021 a 2026, por submercado, atualizado todo mês, licença CC BY 4.0) |

## Divergências

| Ponto | Entregue | Encontrado | Consequência |
|---|---|---|---|
| **Selic atual** | 10,75% (Vinícius) | **13,75% ao ano**, após o Copom de 16/09/2026 (corte de 0,25 ponto sobre 14,0%). Boletim Focus de 14/09: 13,75% no fim de 2026, 12% em 2027, 10,5% em 2028 e 10% em 2029 | A TMA de 12% fica abaixo da Selic e a justificativa não se sustenta. Refazer a TMA. Fontes: [DGABC](https://www.dgabc.com.br/Noticia/4347352/copom-reduz-taxa-selic-em-0-25-ponto-porcentual-para-13-75-ao-ano), [Melhor Investimento](https://melhorinvestimento.net/noticias/copom-decisao-selic-setembro-2026) (secundárias; citar o Banco Central) |

## Não confirmado (situação de 03/10; ver a atualização do Victor, de 05/10, acima)

| Ponto | Situação |
|---|---|
| Texto oficial da Lei 14.300 (planalto.gov.br) | O site não respondeu em duas tentativas. Victor deve conferir os arts. 1º, 26 e 27 no texto oficial |
| ICMS de Pernambuco sobre energia (20,5%) | Fontes divergem. Uma diz que 20,5% é a regra geral e a energia não aparece na tabela específica ([Tax Group](https://www.taxgroup.com.br/intelligence/icms-pe-tabela-atualizada/)); outra cita 27% para energia. Conferir em fatura de Grupo A ou na SEFAZ-PE |
| ICMS sobre a demanda | Decisão do TJPE indica que o ICMS não incide sobre demanda contratada e não utilizada ([TJPE](https://portal.tjpe.jus.br/comunicacao/-/asset_publisher/ubhL04hQXv5n/content/icms-incide-somente-na-energia-consumida-pelo-cliente-e-nao-pode-ser-cobrado-pela-demanda-contratada-e-nao-utilizada)). Tratamento da demanda no modelo a definir |
| PIS e COFINS da Neoenergia PE | Não encontrados; variam todo mês. Usar uma fatura recente ou a página da Neoenergia |
| Valor do componente TUSD Fio B (R$/MWh) | Não aparece na tabela de tarifas. Procurar na nota técnica da REH 3.583/2026 |
| Reajustes dos últimos 3 a 5 anos (Vinícius: 9,4%) | Só confirmei o de 2026: +4,25% médio e +7,19% em alta tensão. A série não foi verificada |
| ACL de R$ 185/MWh (Vinícius) | Sem documento que sustente o valor |
