# Entregas até sábado 03/10, 12h

Cada pessoa coloca seus arquivos na sua pasta:

| Pasta | Pessoa | Conteúdo |
|---|---|---|
| `A_tarcizio/` | Tarcízio | curva de carga (real, se houver) e decisões |
| `B_julya/` | Julya | `custos_bess.csv`, `parametros_bateria.csv` |
| `C_vinicius/` | Vinícius | `pld_horario_NE.csv`, `macro.csv` |
| `D_victor/` | Victor | `tarifas.csv`, resumo de regulação, esqueleto dos slides |

## Regras

1. **Todo número precisa de fonte**: nome, link e data de acesso. A 1ª avaliação cobra base de dados documentada.
2. **Não deixar a IA inventar número.** Se um valor não foi achado, deixar em branco e escrever a dúvida na coluna de observação.
3. Usar os modelos em `data/raw/*_template.csv`: copiar, renomear tirando `_template` e preencher.
4. Manter as colunas e os nomes dos arquivos. É assim que o Claude vai ler tudo no domingo.
5. Se travar, avisar no grupo na sexta; não esperar o sábado.

## Como entregar

Quem ainda não tem o repositório envia o arquivo no grupo do WhatsApp, com o nome exato abaixo, e o Tarcízio guarda na
pasta da pessoa. Os modelos preenchíveis (Excel) vêm no pacote `Pedidos/` de cada um. Arquivos de tabela podem ser **CSV ou
Excel (.xlsx)**, desde que as colunas sejam as dos modelos.

## Formatos esperados

| Arquivo | Colunas / conteúdo |
|---|---|
| `A_tarcizio/carga_real.csv` | `datahora` (AAAA-MM-DD HH:MM), `kw` (potência média do intervalo). 12 meses seguidos. Informar no topo do e-mail/mensagem a origem e o passo (15 min ou 1 h). |
| `C_vinicius/pld_horario_NE.csv` | `datahora`, `pld_rs_mwh`, `submercado`. Informar o período coberto. |
| `B_julya/custos_bess.csv`, `parametros_bateria.csv` | mesmas colunas dos modelos em `data/raw/` |
| `C_vinicius/macro.csv` | mesmas colunas do modelo em `data/raw/macro_template.csv` |
| `D_victor/tarifas.csv` | mesmas colunas de `data/raw/tarifas_template.csv` |
| `D_victor/regulacao.md` | texto livre, 1 página, com fontes no final |

Use ponto como separador decimal e vírgula como separador de colunas (CSV padrão), sem células mescladas.
