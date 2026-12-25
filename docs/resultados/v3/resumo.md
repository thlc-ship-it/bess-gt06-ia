# v3: vários casos (curvas de carga sintéticas)

## Melhor tamanho por caso (varredura kWh x kW)

| modalidade | perfil | estrategia | energia_kwh | potencia_kw | vpl_rs | tir_pct | lcos_rs_kwh |
|---|---|---|---|---|---|---|---|
| acl_contrato | comercial | E1 | 100.0 | 25.0 | 11508 | 17.7 | 1.917 |
| acl_contrato | comercial | E3 | 250.0 | 83.34 | 61059 | 19.3 | 1.516 |
| acl_contrato | industrial_diurno | E1 | 31.2 | 7.81 | 3229 | 17.5 | 1.931 |
| acl_contrato | industrial_diurno | E3 | 125.0 | 41.66 | 36660 | 20.0 | 1.514 |
| acl_contrato | noturno | E1 | 18.8 | 4.69 | -4499 | 12.4 | 1.898 |
| acl_contrato | noturno | E3 | 150.0 | 60.0 | 32060 | 18.8 | 1.484 |
| acl_pld | comercial | E1 | 100.0 | 25.0 | 11371 | 17.6 | 1.917 |
| acl_pld | comercial | E3 | 200.0 | 66.67 | 53135 | 19.6 | 1.673 |
| acl_pld | industrial_diurno | E1 | 31.2 | 7.81 | 3232 | 17.5 | 1.931 |
| acl_pld | industrial_diurno | E3 | 125.0 | 41.66 | 32390 | 19.5 | 1.68 |
| acl_pld | noturno | E1 | 18.8 | 4.69 | -4556 | 12.4 | 1.898 |
| acl_pld | noturno | E3 | 62.5 | 25.0 | 23427 | 20.9 | 1.547 |
| branca | comercial | E1 | 3.8 | 0.94 | -1900 | 8.2 | 1.903 |
| branca | comercial | E3 | 3.8 | 1.25 | -1874 | 8.6 | 1.98 |
| branca | industrial_diurno | E1 | 3.8 | 0.94 | -1959 | 7.9 | 1.925 |
| branca | industrial_diurno | E3 | 3.8 | 1.25 | -1878 | 8.6 | 1.98 |
| branca | noturno | E1 | 3.8 | 0.94 | -1876 | 8.3 | 1.895 |
| branca | noturno | E3 | 3.8 | 1.25 | -1872 | 8.7 | 1.98 |
| verde | comercial | E1 | 31.2 | 10.41 | 563 | 16.3 | 1.991 |
| verde | comercial | E3 | 75.0 | 25.0 | 11185 | 18.1 | 1.983 |
| verde | industrial_diurno | E1 | 18.8 | 6.25 | -1723 | 14.7 | 1.999 |
| verde | industrial_diurno | E3 | 31.2 | 15.62 | 10220 | 20.1 | 2.15 |
| verde | noturno | E1 | 18.8 | 4.69 | -8981 | 8.6 | 1.898 |
| verde | noturno | E3 | 25.0 | 12.5 | 10462 | 21.2 | 1.712 |

## Mapa de viabilidade: maior custo de bateria (× referência) com VPL > 0, tarifa atual

| modalidade | perfil | estrategia | maior_custo_viavel |
|---|---|---|---|
| acl_contrato | comercial | E1 | 1.1 |
| acl_contrato | comercial | E3 | 1.2 |
| acl_contrato | industrial_diurno | E1 | 1.0 |
| acl_contrato | industrial_diurno | E3 | 1.2 |
| acl_contrato | noturno | E1 | 0.8 |
| acl_contrato | noturno | E3 | 1.2 |
| acl_pld | comercial | E1 | 1.1 |
| acl_pld | comercial | E3 | 1.2 |
| acl_pld | industrial_diurno | E1 | 1.0 |
| acl_pld | industrial_diurno | E3 | 1.2 |
| acl_pld | noturno | E1 | 0.8 |
| acl_pld | noturno | E3 | 1.2 |
| branca | comercial | E1 | 0.5 |
| branca | comercial | E3 | 0.6 |
| branca | industrial_diurno | E1 | 0.5 |
| branca | industrial_diurno | E3 | 0.6 |
| branca | noturno | E1 | 0.6 |
| branca | noturno | E3 | 0.6 |
| verde | comercial | E1 | 1.0 |
| verde | comercial | E3 | 1.1 |
| verde | industrial_diurno | E1 | 0.9 |
| verde | industrial_diurno | E3 | 1.1 |
| verde | noturno | E1 | 0.6 |
| verde | noturno | E3 | 1.1 |

## Sensibilidade ampla (50 kWh, A4 Verde, comercial)

| cenario | vpl_E1_rs | vpl_E3_rs |
|---|---|---|
| Base | -818 | 8173 |
| Bateria -50% | 34207 | 43199 |
| Bateria +20% | -14829 | -5837 |
| TMA 12% | 15358 | 25949 |
| TMA 20% | -13412 | -5667 |
| Reajuste 0% | -15883 | -8227 |
| Reajuste 8% | 10448 | 20439 |
| Degradação por ciclo | -8115 | 200 |
| FV -20% | -9695 | 8154 |
| FV +20% | 225 | 8176 |
| Perfil industrial diurno | -13935 | 7385 |
| Perfil noturno | -26066 | 2000 |
