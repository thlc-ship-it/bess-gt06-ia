# Resultados do caso único

Custo anual de energia sem bateria: R$ 276.253 (com impostos).

| estrategia | energia_kwh | potencia_kw | economia_ano1_rs | da_demanda_rs | ciclos_ano | investimento_rs | vpl_rs | tir_pct | payback_anos | payback_desc_anos | preco_bateria_vpl_zero_rs_kwh |
|---|---|---|---|---|---|---|---|---|---|---|---|
| E1 regra simples | 25 | 8.3 | 9711 | 2573 | 252 | 45608 | 507 | 16.3 | 5.0 | 9.8 | 1268 |
| E2 Q-learning | 25 | 8.3 | 9979 | 2573 | 266 | 45608 | 1933 | 17.1 | 4.9 | 9.3 | 1319 |
| E1 regra simples | 50 | 16.7 | 19077 | 4813 | 252 | 91217 | -818 | 15.8 | 5.1 | nan | 1235 |
| E2 Q-learning | 50 | 16.7 | 19129 | 4770 | 272 | 91217 | -547 | 15.8 | 5.1 | nan | 1240 |
| E1 regra simples | 100 | 33.3 | 34311 | 5907 | 251 | 182433 | -22072 | 12.8 | 5.7 | nan | 1053 |
| E2 Q-learning | 100 | 33.3 | 34144 | 5653 | 267 | 182433 | -22962 | 12.7 | 5.7 | nan | 1045 |
| E1 regra simples | 200 | 66.7 | 60955 | 5291 | 247 | 364867 | -84902 | 9.7 | 6.4 | nan | 871 |
| E2 Q-learning | 200 | 66.7 | 63593 | 6289 | 292 | 364867 | -70879 | 10.8 | 6.2 | nan | 934 |
| E1 regra simples | 300 | 100.0 | 84934 | 5078 | 238 | 547300 | -161905 | 7.9 | 7.0 | nan | 768 |
| E2 Q-learning | 300 | 100.0 | 92812 | 6289 | 264 | 547300 | -120023 | 10.1 | 6.3 | nan | 893 |
| E1 regra simples | 400 | 133.3 | 104928 | 4993 | 224 | 729733 | -260087 | 6.1 | 7.5 | nan | 670 |
| E2 Q-learning | 400 | 133.3 | 118356 | 7168 | 263 | 729733 | -188704 | 9.0 | 6.6 | nan | 829 |
