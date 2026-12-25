# Expectativas futuras

O trabalho da disciplina está concluído: a 4ª Avaliação foi entregue em 08/12/2026 e a versão 3.0 foi publicada em 25/12/2026. Os itens abaixo são continuações possíveis (artigo, TCC ou uso em um caso real). Nenhum é pendência da entrega.

| Continuação | Por que vale a pena | O que é preciso |
|---|---|---|
| Curva de carga real de uma empresa | É o que mais pode mudar o resultado: nas curvas medidas da ANEEL, a bateria de 25 kWh com a regra simples não se pagou em nenhum dos 10 tipos | Memória de massa do medidor, 12 meses em intervalos de 15 min, com autorização do titular |
| Cotação da bateria, do inversor e da instalação | O estudo usa R$ 1.824/kWh instalado, sem proposta comercial | Propostas de pelo menos três integradores |
| Preço do contrato no mercado livre | O VPL de 100 kWh com a regra simples zera perto de R$ 227/MWh, e o valor usado (R$ 233/MWh) é estimado | Proposta de comercializadora, com encargos, perdas e taxa |
| PIS/COFINS de 12 meses | Hoje é a média de 7 ciclos de faturamento | Mais 5 faturas |
| Perdas do inversor | Só a eficiência da bateria (94%) foi modelada; com 90% no sistema, o VPL de 50 kWh cai de −R$ 0,8 mil para −R$ 4,4 mil | Eficiência do sistema completo, na cotação |
| Treinar o agente com vários perfis de carga | O agente treinado em uma só curva perde desempenho em outras | Curvas da ANEEL, que já estão no projeto |
| PPO | Terceiro método de IA do plano original. Prioridade baixa: Q-learning e DQN já cobrem a comparação | Tempo de treino |

Ordem sugerida: curva real, cotação e só depois métodos novos. Os três primeiros dependem de dados de terceiros.
