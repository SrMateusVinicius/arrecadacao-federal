# Arrecadação Federal por UF

[![Atualizar dados da arrecadação](https://github.com/SrMateusVinicius/arrecadacao-federal/actions/workflows/atualizar-dados.yml/badge.svg)](https://github.com/SrMateusVinicius/arrecadacao-federal/actions/workflows/atualizar-dados.yml)

Painel de Power BI com a **arrecadação dos tributos federais por estado e por tributo**, de janeiro de 2000 até o último mês publicado pela Receita Federal. Um pipeline em Python baixa os dados abertos da Receita, corrige os problemas do arquivo, valida contra os totais oficiais e grava tabelas prontas para o BI. O pipeline roda sozinho, toda semana, no GitHub Actions.

![Visão geral do painel](docs/img/visao-geral.png)

## Arquitetura

```
Receita Federal (CSV público)
        │  toda segunda, 08:00 (Brasília) — GitHub Actions
        ▼
extracao/main.py ── baixa ──► bronze (cópia original, só no runner / máquina local)
        │
        ├─ trata: 5 formatos de número, formato largo → longo, grupos de tributos
        ├─ valida: chave única, 27 UFs por mês, meses contínuos, totais oficiais
        ▼
dados/silver/*.parquet  ──► commit do github-actions[bot] neste repositório
        │
        ▼
Power BI (lê os Parquet pela URL raw do GitHub, credencial Anônimo)
```

## Estrutura

```
.github/workflows/atualizar-dados.yml   automação semanal
extracao/                               pipeline Python
  config.py          fonte, tributos, UFs, lacunas, anomalias e limites de validação
  clientes_api.py    download com novas tentativas, validação do conteúdo, bronze com hash
  transformacoes.py  conversão dos números, formato longo, dimensões, ajuste de reconciliação
  validacoes.py      10 regras (ERRO reprova a carga, ALERTA só avisa)
  armazenamento.py   gravação da silver em duas fases e histórico de cargas
  main.py            orquestração, log e códigos de saída
dados/silver/                           tabelas tratadas (Parquet), consumidas pelo Power BI
powerbi/                                relatório em PBIP (TMDL + PBIR), ver powerbi/README.md
docs/                                   catálogo de medidas DAX e imagens do README
```

## O que o tratamento resolve

- **Cinco formatos de número no mesmo arquivo.** Em 2001 e 2002 a vírgula é separador de milhar e os zeros finais foram cortados na origem (`154,75` = R$ 154.750).
- **Tributos que mudam de nome ou se dividem** (ex.: COFINS em Financeiras + Demais) ficam no mesmo grupo, para a série não quebrar.
- **Lacunas da previdência** (até jul/2005 e de nov/2005 a dez/2012): registradas em `dLacuna` e marcadas no painel.
- **Anomalias de 2025**, documentadas em `dAnomalia`:
  - de fev/2025 a jan/2026, cerca de R$ 385 bi de outras UFs aparecem no DF (o total do Brasil não muda; o painel mostra o dado publicado e avisa);
  - em dez/2025 falta a previdência do 13º salário (R$ 31,1 bi). A diferença para o total oficial entra numa linha **"Não distribuído por UF"**, sem alterar nenhum estado.
- **Validação contra os totais oficiais**: 2024 e 2025 precisam ficar a menos de 2% dos números divulgados pela Receita (hoje: −0,03% e 0,00%).

## Automação (GitHub Actions)

O workflow [`atualizar-dados.yml`](.github/workflows/atualizar-dados.yml) roda **toda segunda-feira às 08:00 (Brasília)** e também pelo botão *Run workflow*.

1. Uma máquina Linux nova instala Python 3.13 e as versões exatas de `extracao/requirements-lock.txt`.
2. `python extracao/main.py` baixa o CSV e compara o hash com a última carga registrada em `_controle_carga.parquet`. Se a Receita não publicou nada novo, a silver fica como está e **nenhum commit é criado**.
3. Se há dados novos e todas as validações passam, o `github-actions[bot]` faz commit **só de `dados/silver/`**.
4. Se algo falha (fonte fora do ar, dado reprovado), **nada é gravado**, o workflow fica vermelho e o GitHub avisa por e-mail. Os logs de cada execução ficam 30 dias na aba Actions.

**Segurança:** não há token, senha ou segredo no repositório. O workflow usa o token temporário que o GitHub cria a cada execução, com permissão de escrita apenas neste repositório. Os commits usam e-mail noreply. A bronze, os logs, o ambiente virtual e os arquivos locais do Power BI ficam fora do Git pelo `.gitignore`.

> O GitHub desativa agendamentos de repositórios públicos depois de 60 dias sem atividade. Se isso acontecer, basta reativar o workflow na aba Actions.

## Power BI

5 páginas (Visão geral, Tributos, Estados, Série histórica, Sobre os dados), 87 medidas DAX e um visual HTML para a leitura automática e os quadros de qualidade. Os dados vêm de `https://raw.githubusercontent.com/SrMateusVinicius/arrecadacao-federal/main/dados/silver/`, então o arquivo abre e atualiza em qualquer máquina, sem caminho local. Detalhes em [`powerbi/README.md`](powerbi/README.md).

## Rodar localmente

```bash
python -m venv extracao/.venv
source extracao/.venv/Scripts/activate      # Windows (Git Bash)
pip install -r extracao/requirements-lock.txt
python extracao/main.py                     # --forcar reprocessa, --offline usa a última bronze
```

Códigos de saída: `0` ok · `1` erro inesperado · `2` dados reprovados · `3` falha na fonte.

## Fonte

Receita Federal do Brasil, dados abertos: [Arrecadação por Estado](https://www.gov.br/receitafederal/dados/arrecadacao-estado.csv). Valores nominais em reais, como publicados. O dicionário de dados (metadados do arquivo) está na mesma página de dados abertos da Receita.
