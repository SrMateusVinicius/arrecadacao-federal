# Arrecadação Federal por UF — Power BI

Painel executivo da arrecadação federal por estado e por tributo, de jan/2000 até o último mês publicado pela Receita Federal.
Ele lê a **silver** gerada pelo pipeline Python (`extracao/main.py`) e é entregue em **PBIP**: modelo semântico em TMDL e relatório em PBIR.

- Tela 1920 × 1080 (Ajustar à página), menu lateral, cartões e tema próprio (`Tema_Arrecadacao.json`)
- 5 páginas · 62 visuais · 8 tabelas · 3 relacionamentos · 87 medidas em 9 pastas
- Valores **nominais** em R$ (como a Receita publica)

## Como abrir

1. Nada a instalar: o relatório lê os Parquet direto do GitHub (`dados/silver/` do repositório público), sem caminho da sua máquina.
2. Abra `powerbi\ArrecadacaoFederal.pbip` no Power BI Desktop (versão com PBIP/PBIR/TMDL, padrão em 2026).
3. Na primeira atualização, se o Desktop pedir credencial para `raw.githubusercontent.com`, escolha **Anônimo**. A base do `Web.Contents` é só o domínio `https://raw.githubusercontent.com/` (o teste de conexão do Service passa, como no Monitor de Inflação); o caminho `usuário/repositório/branch/dados/silver/` fica no parâmetro **`pCaminhoSilver`**, terminando com `/`.
4. **Página Inicial › Atualizar.** O PBIP guarda a definição, não os dados.
5. O visual **HTML Content** (AppSource, GUID `htmlContent443BE3AD55E043BF878BED274D3A6855`) está declarado no relatório e é baixado na primeira abertura. Se pedir, aceite habilitar visuais personalizados.
6. Confira os números da seção **Validação** abaixo.
7. Opcional: **Arquivo › Salvar como › .pbix**.

**Atualização automática:** toda segunda-feira às 08:00 (Brasília) um workflow do GitHub Actions roda `extracao/main.py` e, se a Receita publicou dados novos, grava a silver no repositório. No Desktop basta **Atualizar**; no Power BI Service, a atualização agendada busca a versão nova.

## Páginas

| Página | O que mostra |
|---|---|
| Visão geral | 6 KPIs do ano de referência, arrecadação por ano com variação %, composição por base de incidência, grupos de tributos, 10 maiores UFs e leitura automática em texto |
| Tributos | 6 KPIs (maior grupo, maior base, maior alta e maior queda), matriz Base › Grupo › Tributo, composição por base ao longo do tempo e variação por grupo |
| Estados | 6 KPIs (UF e região líderes, concentração das 3 maiores, maior alta e maior queda), **mapa do Brasil em mosaico**, arrecadação por região e matriz Região › UF |
| Série histórica | Recorde mensal, 12 meses, crescimento médio anual, mês mais forte; série mensal com média móvel e **faixa cinza nas lacunas**; mapa de calor mês × ano e índice sazonal médio |
| Sobre os dados | Fonte, tratamento, limites conhecidos, histórico de cargas do pipeline e quadro de qualidade |

Filtros no cabeçalho (sincronizados entre as páginas): **Ano**, **Região** e **Grupo de tributo**.

### Ano de referência
Os KPIs, rankings, mapa e matrizes mostram o **último ano com dados no filtro de Ano**, comparado aos **mesmos meses** do ano anterior.
Sem filtro: **2026 (jan–out) x jan–out/2025**. Escolhendo 2024 no filtro: 2024 x 2023. O subtítulo de cada página diz qual período está sendo usado.
Os gráficos de série (anual, mensal, composição ao longo do tempo, mapa de calor) mostram todo o período filtrado.

## Estrutura

```
powerbi/
├── ArrecadacaoFederal.pbip                  ← abrir no Power BI Desktop
├── ArrecadacaoFederal.SemanticModel/        modelo TMDL (tabelas, Power Query, medidas, relacionamentos)
├── ArrecadacaoFederal.Report/               páginas e visuais (PBIR), tema e fundos
├── tests/reconciliacao.csv                  valores esperados (calculados em Python direto da silver)
├── tests/previas/                           prévias das páginas
└── _build/                                  scripts Python que geram todo o projeto
docs/medidas_dax.md                          catálogo completo das 87 medidas
```

## Modelo

| Tabela | Tipo | Conteúdo |
|---|---|---|
| `fArrecadacao` | Fato | mês × UF × tributo (234 mil linhas) |
| `dCalendario` | Dimensão (Power Query) | 1 linha por mês, de jan/2000 ao último mês; nomes de mês fixos em português |
| `dTributo` | Dimensão | 42 tributos, 22 grupos, 8 bases de incidência, indicador RFB, mais o tributo 99 **Ajuste de reconciliação** |
| `dUF` | Dimensão | 27 UFs, região, código IBGE e posição no mapa em mosaico, mais a linha **ND – Não distribuído por UF** (ajuste de reconciliação, `EhUF` = falso) |
| `dLacuna` | Desconectada | lacunas conhecidas da fonte: o dado não existe (usada pelas medidas) |
| `dAnomalia` | Desconectada | anomalias conhecidas da fonte: o dado existe, mas está distorcido (avisos automáticos) |
| `_ControleCarga` | Desconectada | histórico de cargas do pipeline |
| `_Medidas` | Medidas | 87 medidas em 9 pastas (ver `docs/medidas_dax.md`) |

Estrela com 3 relacionamentos 1:* unidirecionais por chaves inteiras; Data/Hora automática desligada; medidas implícitas desencorajadas;
nenhuma coluna calculada; descrição em todas as tabelas, colunas e medidas; caminho da silver no GitHub no parâmetro `pCaminhoSilver` (acesso anônimo).

## Decisões técnicas

| Decisão | Por quê |
|---|---|
| **Ano de referência** em vez de "período selecionado" | Sem filtro, um painel executivo precisa mostrar o ano corrente, e não 27 anos somados. Comparar os mesmos meses evita o erro clássico de comparar um ano incompleto com um ano cheio. |
| **Comparação por `MesSequencial`** (ano × 12 + mês) com `TREATAS` | Funciona em qualquer granularidade (ano, mês, cartão) sem depender de funções de inteligência de tempo nem de marcar tabela de datas. |
| **Mapa em mosaico (HTML)** em vez de mapa do Bing | Não depende de serviço externo nem de configuração do administrador, e o SP não "engole" o mapa: cada UF tem o mesmo tamanho. |
| **Lacunas numa tabela (`dLacuna`)** | O aviso de lacuna vem dos dados do pipeline, não de datas fixas no DAX. Se a Receita preencher a lacuna e o `config.py` mudar, o painel acompanha. |
| **Negativos mantidos** | São ajustes da própria Receita; apagá-los alteraria os totais. O quadro de qualidade mostra quantos são. |
| **Variação só para grupos ≥ 1% e UFs ≥ 0,5%** | Grupos residuais (Refis, Paes) têm variações de milhares por cento que dominariam o gráfico sem dizer nada. |

## Validação

### Feita aqui (estática)
| Verificação | Resultado |
|---|---|
| Arquivos PBIR/PBIP contra os esquemas JSON oficiais da Microsoft | 73 arquivos, 0 erros |
| Campos e medidas usados nos visuais existem no modelo; destinos de navegação e imagens existem | 80 referências, 0 problemas |
| DAX: parênteses, aspas, medidas, colunas e variáveis referenciadas | 87 medidas, 0 problemas |
| Valores esperados recalculados em Python direto da silver | `tests/reconciliacao.csv` (27 casos) |

### A fazer no Power BI Desktop
Sem filtros, confira:

| Onde | Esperado |
|---|---|
| Subtítulo | Ano de referência: 2026 (jan–out) x jan–out/2025 · … · ⚠ 1 aviso da fonte |
| KPI Arrecadação no ano | R$ 2,61 tri · ▲ +10,4% |
| KPI Acumulado 12 meses | R$ 3,13 tri · ▲ +10,4% (inclui o ajuste de dez/2025) |
| KPI Administrada pela RFB | 95,7% |
| KPI UF líder | São Paulo · 39,8% |
| Estados › 3 maiores UFs | 64,5% |
| Série › Recorde mensal | R$ 325,8 bi em jan/2026 (é o número oficial divulgado pela Receita para jan/2026) |
| Série › Crescimento médio anual | 8,1% (2013–2025) |
| Ano = 2025 › Arrecadação no ano | R$ 2,89 tri · ▲ +8,9% (bate com o oficial) · ⚠ 2 avisos da fonte |

Depois: troque o Ano para 2024 (os KPIs devem passar a 2024 x 2023), navegue pelo menu e confirme que os filtros acompanham entre páginas.

## Limitações e pontos de atenção

- **Gerado fora do Desktop.** Os arquivos passam nos esquemas oficiais, mas propriedades de formatação de visuais não são cobertas pelos esquemas: se alguma formatação não aparecer, ajuste no painel Formatar (não quebra o visual). O DAX foi verificado estaticamente, não executado: um erro de sintaxe aparece ao abrir, com a medida indicada.
- **Anomalia DF (fev/2025 a jan/2026)** — investigada na Aula 10. A Receita atribuiu ao DF recolhimentos de grandes contribuintes de outras UFs (~R$ 385 bi em 2025): o DF passa de ~7% para ~21% do total e as demais UFs encolhem. O total do Brasil não muda. Não dá para "devolver" os valores sem inventar a UF de origem, então o painel **mostra o dado publicado e avisa**: subtítulo "⚠ aviso da fonte", quadro no mapa e na leitura automática. Por isso, em 2026, o KPI "Maior queda" de Estados mostra o DF (jan/2026 ainda está na janela).
- **Dezembro de 2025 (ajuste de reconciliação)** — o arquivo por UF traz R$ 261,7 bi e o oficial é R$ 292,7 bi; falta a previdência sobre o 13º salário. O pipeline grava a diferença (R$ 31,1 bi) na linha **ND – Não distribuído por UF**, tributo **Ajuste de reconciliação**: o total de 2025 bate com o oficial e nenhuma UF é alterada. O ND aparece na matriz Região › UF e no gráfico de regiões ("Não distribuído"), fica fora do mapa e dos rankings de UF. Se a Receita corrigir o arquivo, o pipeline deixa de criar o ajuste e avisa.
- **Lacuna da previdência** (até 2012): marcada em cinza no gráfico mensal e avisada na leitura automática.
- **Valores nominais.** Para crescimento real, o próximo passo é trazer o IPCA para o pipeline.
- **Arquivos locais do Desktop.** Ao abrir o PBIP, o Desktop cria `.pbi/localSettings.json` e `.pbi/cache.abf` (cópia dos dados). Eles ficam fora do Git pelo `.gitignore`.
- **Fonte no GitHub.** O relatório depende do repositório público estar no ar. Uma carga feita só na sua máquina aparece no painel depois do push.
