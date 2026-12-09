# Arrecadação Federal por UF — Catálogo de Medidas DAX

87 medidas na tabela `_Medidas`, organizadas em pastas. Todas usam VAR/RETURN quando há mais de um passo, `DIVIDE` em divisões e textos formatados em pt-BR.

**Conceito central — ano de referência:** os KPIs, rankings, mapa e matrizes mostram o *último ano com dados no filtro de Ano* comparado aos **mesmos meses** do ano anterior (2026 jan–out x 2025 jan–out). Os gráficos de série mostram todo o período filtrado.

| Pasta | Medidas |
|---|---|
| 01 Base | 7 |
| 02 Período | 11 |
| 03 Comparativos | 8 |
| 04 Ano de Referência | 11 |
| 05 Participação e Destaques | 19 |
| 06 Série e Sazonalidade | 10 |
| 07 Qualidade | 5 |
| 08 Cores | 1 |
| 08 HTML | 11 |
| 09 Anomalias e Ajustes | 4 |

## 01 Base

### Arrecadação  ·  formato `#,0`
Soma dos valores arrecadados (R$, nominal) no contexto do filtro.

```dax
Arrecadação =
SUM ( fArrecadacao[Valor] )
```

### Arrecadação (R$ bi)  ·  formato `#,0.0`
Arrecadação em bilhões de reais, para eixos e rótulos.

```dax
Arrecadação (R$ bi) =
DIVIDE ( [Arrecadação], 1E9 )
```

### Arrecadação Administrada RFB  ·  formato `#,0`
Arrecadação dos tributos administrados pela Receita Federal (dTributo[AdministradaRFB] = verdadeiro).

```dax
Arrecadação Administrada RFB =
CALCULATE ( [Arrecadação], dTributo[AdministradaRFB] = TRUE () )
```

### Arrecadação Outros Órgãos  ·  formato `#,0`
Receitas recolhidas por DARF/GPS mas administradas por outros órgãos.

```dax
Arrecadação Outros Órgãos =
CALCULATE ( [Arrecadação], dTributo[AdministradaRFB] = FALSE () )
```

### % Administrada RFB  ·  formato `0.0%`
Participação das receitas administradas pela RFB no total.

```dax
% Administrada RFB =
DIVIDE ( [Arrecadação Administrada RFB], [Arrecadação] )
```

### Meses com Dados  ·  formato `0`
Quantidade de meses com algum valor no contexto.

```dax
Meses com Dados =
DISTINCTCOUNT ( fArrecadacao[DataKey] )
```

### Média Mensal  ·  formato `#,0`
Arrecadação média por mês com dados.

```dax
Média Mensal =
DIVIDE ( [Arrecadação], [Meses com Dados] )
```

## 02 Período

### Último Mês Disponível (Key)  ·  formato `0`
Último mês publicado pela Receita (ignora todos os filtros).

```dax
Último Mês Disponível (Key) =
CALCULATE ( MAX ( fArrecadacao[DataKey] ), REMOVEFILTERS () )
```

### Primeiro Mês no Contexto (Key)  ·  formato `0`
Primeiro mês com dados no filtro de período (ignora UF e tributo).

```dax
Primeiro Mês no Contexto (Key) =
CALCULATE ( MIN ( fArrecadacao[DataKey] ), REMOVEFILTERS ( dUF ), REMOVEFILTERS ( dTributo ) )
```

### Último Mês no Contexto (Key)  ·  formato `0`
Último mês com dados no filtro de período (ignora UF e tributo).

```dax
Último Mês no Contexto (Key) =
CALCULATE ( MAX ( fArrecadacao[DataKey] ), REMOVEFILTERS ( dUF ), REMOVEFILTERS ( dTributo ) )
```

### Ano de Referência  ·  formato `0`
Ano do último mês com dados no filtro de período. Os KPIs, rankings e matrizes mostram esse ano comparado ao mesmo período do ano anterior.

```dax
Ano de Referência =
VAR _k = [Último Mês no Contexto (Key)]
RETURN
    IF ( NOT ISBLANK ( _k ), INT ( _k / 10000 ) )
```

### Texto Ano de Referência
Ex.: 2026 (jan–out). Mostra os meses quando o ano está incompleto.

```dax
Texto Ano de Referência =
VAR _ano = [Ano de Referência]
VAR _k1 = CALCULATE ( MIN ( fArrecadacao[DataKey] ), REMOVEFILTERS ( dCalendario ), dCalendario[Ano] = _ano, REMOVEFILTERS ( dUF ), REMOVEFILTERS ( dTributo ) )
VAR _k2 = CALCULATE ( MAX ( fArrecadacao[DataKey] ), REMOVEFILTERS ( dCalendario ), dCalendario[Ano] = _ano, REMOVEFILTERS ( dUF ), REMOVEFILTERS ( dTributo ) )
VAR _n = MOD ( INT ( _k2 / 100 ), 100 ) - MOD ( INT ( _k1 / 100 ), 100 ) + 1
RETURN
    IF (
        ISBLANK ( _ano ), BLANK (),
        IF ( _n = 12, FORMAT ( _ano, "0" ), FORMAT ( _ano, "0" ) & " (" & FORMAT ( DATE ( INT ( _k1 / 10000 ), MOD ( INT ( _k1 / 100 ), 100 ), 1 ), "mmm", "pt-BR" ) & "–" & FORMAT ( DATE ( INT ( _k2 / 10000 ), MOD ( INT ( _k2 / 100 ), 100 ), 1 ), "mmm", "pt-BR" ) & ")" )
    )
```

### Texto Período Comparado
Período do ano anterior usado na comparação. Ex.: jan–out/2025.

```dax
Texto Período Comparado =
VAR _ano = [Ano de Referência]
VAR _k1 = CALCULATE ( MIN ( fArrecadacao[DataKey] ), REMOVEFILTERS ( dCalendario ), dCalendario[Ano] = _ano, REMOVEFILTERS ( dUF ), REMOVEFILTERS ( dTributo ) )
VAR _k2 = CALCULATE ( MAX ( fArrecadacao[DataKey] ), REMOVEFILTERS ( dCalendario ), dCalendario[Ano] = _ano, REMOVEFILTERS ( dUF ), REMOVEFILTERS ( dTributo ) )
VAR _n = MOD ( INT ( _k2 / 100 ), 100 ) - MOD ( INT ( _k1 / 100 ), 100 ) + 1
RETURN
    IF (
        ISBLANK ( _ano ), BLANK (),
        IF ( _n = 12, FORMAT ( _ano - 1, "0" ), FORMAT ( DATE ( INT ( _k1 / 10000 ), MOD ( INT ( _k1 / 100 ), 100 ), 1 ), "mmm", "pt-BR" ) & "–" & FORMAT ( DATE ( INT ( _k2 / 10000 ), MOD ( INT ( _k2 / 100 ), 100 ), 1 ), "mmm", "pt-BR" ) & "/" & FORMAT ( _ano - 1, "0" ) )
    )
```

### Texto Período no Contexto
Ex.: jan/2000 a out/2026.

```dax
Texto Período no Contexto =
VAR _k1 = [Primeiro Mês no Contexto (Key)]
VAR _k2 = [Último Mês no Contexto (Key)]
RETURN
    IF ( ISBLANK ( _k1 ), "sem dados", FORMAT ( DATE ( INT ( _k1 / 10000 ), MOD ( INT ( _k1 / 100 ), 100 ), 1 ), "mmm/yyyy", "pt-BR" ) & " a " & FORMAT ( DATE ( INT ( _k2 / 10000 ), MOD ( INT ( _k2 / 100 ), 100 ), 1 ), "mmm/yyyy", "pt-BR" ) )
```

### Texto Dados Até
Último mês publicado. Ex.: Dados até out/2026.

```dax
Texto Dados Até =
VAR _k = [Último Mês Disponível (Key)]
RETURN
    "Dados até " & FORMAT ( DATE ( INT ( _k / 10000 ), MOD ( INT ( _k / 100 ), 100 ), 1 ), "mmm/yyyy", "pt-BR" )
```

### Texto Última Carga
Data e hora da última execução do pipeline (tabela _ControleCarga).

```dax
Texto Última Carga =
VAR _d = CALCULATE ( MAX ( _ControleCarga[DataHoraCarga] ), REMOVEFILTERS () )
RETURN
    IF ( ISBLANK ( _d ), "carga não registrada", "Atualizado em " & FORMAT ( _d, "dd/mm/yyyy hh:nn", "pt-BR" ) )
```

### Ano Ref Primeiro Mês (Key)  ·  formato `0`
Primeiro mês com dados do ano de referência (AAAAMMDD).

```dax
Ano Ref Primeiro Mês (Key) =
VAR _ano = [Ano de Referência]
VAR _k1 = CALCULATE ( MIN ( fArrecadacao[DataKey] ), REMOVEFILTERS ( dCalendario ), dCalendario[Ano] = _ano, REMOVEFILTERS ( dUF ), REMOVEFILTERS ( dTributo ) )
VAR _k2 = CALCULATE ( MAX ( fArrecadacao[DataKey] ), REMOVEFILTERS ( dCalendario ), dCalendario[Ano] = _ano, REMOVEFILTERS ( dUF ), REMOVEFILTERS ( dTributo ) )
VAR _n = MOD ( INT ( _k2 / 100 ), 100 ) - MOD ( INT ( _k1 / 100 ), 100 ) + 1
RETURN
    _k1
```

### Ano Ref Último Mês (Key)  ·  formato `0`
Último mês com dados do ano de referência (AAAAMMDD).

```dax
Ano Ref Último Mês (Key) =
VAR _ano = [Ano de Referência]
VAR _k1 = CALCULATE ( MIN ( fArrecadacao[DataKey] ), REMOVEFILTERS ( dCalendario ), dCalendario[Ano] = _ano, REMOVEFILTERS ( dUF ), REMOVEFILTERS ( dTributo ) )
VAR _k2 = CALCULATE ( MAX ( fArrecadacao[DataKey] ), REMOVEFILTERS ( dCalendario ), dCalendario[Ano] = _ano, REMOVEFILTERS ( dUF ), REMOVEFILTERS ( dTributo ) )
VAR _n = MOD ( INT ( _k2 / 100 ), 100 ) - MOD ( INT ( _k1 / 100 ), 100 ) + 1
RETURN
    _k2
```

## 03 Comparativos

### Arrecadação Ano Anterior  ·  formato `#,0`
Arrecadação nos MESMOS meses do ano anterior. Meses ainda não publicados não entram na comparação (ex.: 2026 jan–out x 2025 jan–out).

```dax
Arrecadação Ano Anterior =
VAR _Ult = [Último Mês Disponível (Key)]
VAR _UltSeq = INT ( _Ult / 10000 ) * 12 + MOD ( INT ( _Ult / 100 ), 100 )
VAR _MesesAtuais =
    FILTER ( VALUES ( dCalendario[MesSequencial] ), dCalendario[MesSequencial] <= _UltSeq )
VAR _MesesAnteriores =
    SELECTCOLUMNS ( _MesesAtuais, "MesSequencial", dCalendario[MesSequencial] - 12 )
RETURN
    IF (
        COUNTROWS ( _MesesAtuais ) > 0,
        CALCULATE ( [Arrecadação], REMOVEFILTERS ( dCalendario ), TREATAS ( _MesesAnteriores, dCalendario[MesSequencial] ) )
    )
```

### Arrecadação Ano Anterior (R$ bi)  ·  formato `#,0.0`
Arrecadação do ano anterior em R$ bi.

```dax
Arrecadação Ano Anterior (R$ bi) =
DIVIDE ( [Arrecadação Ano Anterior], 1E9 )
```

### Variação vs Ano Anterior  ·  formato `#,0`
Diferença em R$ contra os mesmos meses do ano anterior.

```dax
Variação vs Ano Anterior =
VAR _b = [Arrecadação Ano Anterior]
RETURN
    IF ( NOT ISBLANK ( _b ), [Arrecadação] - _b )
```

### Variação % vs Ano Anterior  ·  formato `+0.0%;-0.0%;0.0%`
Variação percentual nominal contra os mesmos meses do ano anterior.

```dax
Variação % vs Ano Anterior =
VAR _a = [Arrecadação]
VAR _b = [Arrecadação Ano Anterior]
RETURN
    IF ( NOT ISBLANK ( _b ) && _b <> 0, DIVIDE ( _a - _b, ABS ( _b ) ) )
```

### Arrecadação 12 Meses  ·  formato `#,0`
Soma móvel dos 12 meses encerrados no último mês do contexto.

```dax
Arrecadação 12 Meses =
VAR _k = [Último Mês no Contexto (Key)]
VAR _fim = INT ( _k / 10000 ) * 12 + MOD ( INT ( _k / 100 ), 100 )
RETURN
    IF (
        NOT ISBLANK ( _k ),
        CALCULATE ( [Arrecadação], REMOVEFILTERS ( dCalendario ), dCalendario[MesSequencial] > _fim - 12, dCalendario[MesSequencial] <= _fim )
    )
```

### Arrecadação 12 Meses Anteriores  ·  formato `#,0`
Os 12 meses imediatamente anteriores à janela de [Arrecadação 12 Meses].

```dax
Arrecadação 12 Meses Anteriores =
VAR _k = [Último Mês no Contexto (Key)]
VAR _fim = INT ( _k / 10000 ) * 12 + MOD ( INT ( _k / 100 ), 100 )
RETURN
    IF (
        NOT ISBLANK ( _k ),
        CALCULATE ( [Arrecadação], REMOVEFILTERS ( dCalendario ), dCalendario[MesSequencial] > _fim - 24, dCalendario[MesSequencial] <= _fim - 12 )
    )
```

### Variação % 12 Meses  ·  formato `+0.0%;-0.0%;0.0%`
Últimos 12 meses contra os 12 anteriores.

```dax
Variação % 12 Meses =
VAR _a = [Arrecadação 12 Meses]
VAR _b = [Arrecadação 12 Meses Anteriores]
RETURN
    IF ( NOT ISBLANK ( _b ) && _b <> 0, DIVIDE ( _a - _b, ABS ( _b ) ) )
```

### Média Móvel 12M (R$ bi)  ·  formato `#,0.0`
Média mensal dos 12 meses encerrados no mês do eixo. Fica em branco enquanto a janela não tem 12 meses com dados.

```dax
Média Móvel 12M (R$ bi) =
VAR _k = MAX ( dCalendario[DataKey] )
VAR _fim = INT ( _k / 10000 ) * 12 + MOD ( INT ( _k / 100 ), 100 )
VAR _n =
    CALCULATE ( DISTINCTCOUNT ( fArrecadacao[DataKey] ), REMOVEFILTERS ( dCalendario ),
        dCalendario[MesSequencial] > _fim - 12, dCalendario[MesSequencial] <= _fim )
VAR _soma =
    CALCULATE ( [Arrecadação], REMOVEFILTERS ( dCalendario ),
        dCalendario[MesSequencial] > _fim - 12, dCalendario[MesSequencial] <= _fim )
RETURN
    IF ( _k <= [Último Mês Disponível (Key)] && _n = 12, DIVIDE ( _soma, 12 * 1E9 ) )
```

## 04 Ano de Referência

### Arrecadação Ano Ref  ·  formato `#,0`
Arrecadação no ano de referência.

```dax
Arrecadação Ano Ref =
VAR _ano = [Ano de Referência]
RETURN
    CALCULATE ( [Arrecadação], dCalendario[Ano] = _ano )
```

### Arrecadação Ano Ref (R$ bi)  ·  formato `#,0.0`
Arrecadação no ano de referência, em R$ bi.

```dax
Arrecadação Ano Ref (R$ bi) =
VAR _ano = [Ano de Referência]
RETURN
    CALCULATE ( [Arrecadação (R$ bi)], dCalendario[Ano] = _ano )
```

### Arrecadação Ano Anterior Ref (R$ bi)  ·  formato `#,0.0`
Mesmos meses do ano anterior ao de referência, em R$ bi.

```dax
Arrecadação Ano Anterior Ref (R$ bi) =
VAR _ano = [Ano de Referência]
RETURN
    CALCULATE ( [Arrecadação Ano Anterior (R$ bi)], dCalendario[Ano] = _ano )
```

### Variação % Ano Ref  ·  formato `+0.0%;-0.0%;0.0%`
Variação do ano de referência contra os mesmos meses do ano anterior.

```dax
Variação % Ano Ref =
VAR _ano = [Ano de Referência]
RETURN
    CALCULATE ( [Variação % vs Ano Anterior], dCalendario[Ano] = _ano )
```

### Média Mensal Ano Ref  ·  formato `#,0`
Média mensal no ano de referência.

```dax
Média Mensal Ano Ref =
VAR _ano = [Ano de Referência]
RETURN
    CALCULATE ( [Média Mensal], dCalendario[Ano] = _ano )
```

### % Administrada RFB Ano Ref  ·  formato `0.0%`
Participação da RFB no ano de referência.

```dax
% Administrada RFB Ano Ref =
VAR _ano = [Ano de Referência]
RETURN
    CALCULATE ( [% Administrada RFB], dCalendario[Ano] = _ano )
```

### % Participação UF Ano Ref  ·  formato `0.0%`
Participação da UF/Região no Brasil, no ano de referência.

```dax
% Participação UF Ano Ref =
VAR _ano = [Ano de Referência]
RETURN
    CALCULATE ( [% Participação UF], dCalendario[Ano] = _ano )
```

### % Participação Tributo Ano Ref  ·  formato `0.0%`
Participação do tributo/grupo/base no total, no ano de referência.

```dax
% Participação Tributo Ano Ref =
VAR _ano = [Ano de Referência]
RETURN
    CALCULATE ( [% Participação Tributo], dCalendario[Ano] = _ano )
```

### Ranking UF Ano Ref  ·  formato `0`
Posição da UF no Brasil pela arrecadação do ano de referência (1 = maior). A linha de ajuste 'Não distribuído' não entra no ranking.

```dax
Ranking UF Ano Ref =
IF (
    ( ISINSCOPE ( dUF[SiglaUF] ) || ISINSCOPE ( dUF[UF] ) ) && SELECTEDVALUE ( dUF[EhUF] ) = TRUE (),
    RANKX ( FILTER ( ALL ( dUF ), dUF[EhUF] = TRUE () ), [Arrecadação Ano Ref], , DESC, DENSE )
)
```

### Arrecadação Ano Ref Top 10 UF (R$ bi)  ·  formato `#,0.0`
Arrecadação do ano de referência só para as 10 maiores UFs (as demais ficam em branco e saem do gráfico).

```dax
Arrecadação Ano Ref Top 10 UF (R$ bi) =
VAR _r = [Ranking UF Ano Ref]
RETURN
    IF ( NOT ISBLANK ( _r ) && _r <= 10, [Arrecadação Ano Ref (R$ bi)] )
```

### Variação % Ano Ref (grupos >= 1%)  ·  formato `+0.0%;-0.0%;0.0%`
Variação do ano de referência só para grupos com pelo menos 1% do total (evita percentuais enormes de grupos residuais).

```dax
Variação % Ano Ref (grupos >= 1%) =
IF ( [% Participação Tributo Ano Ref] >= 0.01, [Variação % Ano Ref] )
```

## 05 Participação e Destaques

### % Participação UF  ·  formato `0.0%`
Participação no total do Brasil (remove filtros de UF/Região).

```dax
% Participação UF =
DIVIDE ( [Arrecadação], CALCULATE ( [Arrecadação], REMOVEFILTERS ( dUF ) ) )
```

### % Participação Tributo  ·  formato `0.0%`
Participação no total de todos os tributos (remove filtros de tributo).

```dax
% Participação Tributo =
DIVIDE ( [Arrecadação], CALCULATE ( [Arrecadação], REMOVEFILTERS ( dTributo ) ) )
```

### UF Líder
Item de dUF[UF] com a maior arrecadação no ano de referência (entre os itens do filtro).

```dax
UF Líder =
VAR _ano = [Ano de Referência]
VAR _t =
    TOPN ( 1, ADDCOLUMNS ( CALCULATETABLE ( VALUES ( dUF[UF] ), dUF[EhUF] = TRUE () ), "@v", CALCULATE ( [Arrecadação], dCalendario[Ano] = _ano ) ), [@v], DESC )
RETURN
    MAXX ( _t, dUF[UF] )
```

### Região Líder
Item de dUF[Regiao] com a maior arrecadação no ano de referência (entre os itens do filtro).

```dax
Região Líder =
VAR _ano = [Ano de Referência]
VAR _t =
    TOPN ( 1, ADDCOLUMNS ( CALCULATETABLE ( VALUES ( dUF[Regiao] ), dUF[EhUF] = TRUE () ), "@v", CALCULATE ( [Arrecadação], dCalendario[Ano] = _ano ) ), [@v], DESC )
RETURN
    MAXX ( _t, dUF[Regiao] )
```

### Grupo Líder
Item de dTributo[Grupo] com a maior arrecadação no ano de referência (entre os itens do filtro).

```dax
Grupo Líder =
VAR _ano = [Ano de Referência]
VAR _t =
    TOPN ( 1, ADDCOLUMNS ( VALUES ( dTributo[Grupo] ), "@v", CALCULATE ( [Arrecadação], dCalendario[Ano] = _ano ) ), [@v], DESC )
RETURN
    MAXX ( _t, dTributo[Grupo] )
```

### Base Líder
Item de dTributo[BaseIncidencia] com a maior arrecadação no ano de referência (entre os itens do filtro).

```dax
Base Líder =
VAR _ano = [Ano de Referência]
VAR _t =
    TOPN ( 1, ADDCOLUMNS ( VALUES ( dTributo[BaseIncidencia] ), "@v", CALCULATE ( [Arrecadação], dCalendario[Ano] = _ano ) ), [@v], DESC )
RETURN
    MAXX ( _t, dTributo[BaseIncidencia] )
```

### UF Líder %  ·  formato `0.0%`
Participação da UF líder no Brasil, no ano de referência.

```dax
UF Líder % =
VAR _uf = [UF Líder]
RETURN
    CALCULATE ( [% Participação UF Ano Ref], dUF[UF] = _uf )
```

### Região Líder %  ·  formato `0.0%`
Participação da região líder no Brasil, no ano de referência.

```dax
Região Líder % =
VAR _r = [Região Líder]
RETURN
    CALCULATE ( [% Participação UF Ano Ref], dUF[Regiao] = _r )
```

### Grupo Líder %  ·  formato `0.0%`
Participação do maior grupo de tributos no ano de referência.

```dax
Grupo Líder % =
VAR _g = [Grupo Líder]
RETURN
    CALCULATE ( [% Participação Tributo Ano Ref], dTributo[Grupo] = _g )
```

### Base Líder %  ·  formato `0.0%`
Participação da maior base de incidência no ano de referência.

```dax
Base Líder % =
VAR _b = [Base Líder]
RETURN
    CALCULATE ( [% Participação Tributo Ano Ref], dTributo[BaseIncidencia] = _b )
```

### Concentração 3 Maiores UFs  ·  formato `0.0%`
Quanto as 3 maiores UFs somam do total do Brasil no ano de referência.

```dax
Concentração 3 Maiores UFs =
VAR _ano = [Ano de Referência]
VAR _tab =
    ADDCOLUMNS (
        CALCULATETABLE ( VALUES ( dUF[SiglaUF] ), REMOVEFILTERS ( dUF ), dUF[EhUF] = TRUE () ),
        "@v",
            VAR _s = dUF[SiglaUF]
            RETURN
                CALCULATE ( [Arrecadação], REMOVEFILTERS ( dUF ), dUF[SiglaUF] = _s, dCalendario[Ano] = _ano )
    )
VAR _total = CALCULATE ( [Arrecadação], REMOVEFILTERS ( dUF ), dCalendario[Ano] = _ano )
RETURN
    DIVIDE ( SUMX ( TOPN ( 3, _tab, [@v], DESC ), [@v] ), _total )
```

### Grupo Maior Alta
Nome do item de dTributo[Grupo] com maior variação no ano de referência, entre itens com pelo menos 1.0% do total.

```dax
Grupo Maior Alta =
VAR _ano = [Ano de Referência]
VAR _t =
    FILTER (
        ADDCOLUMNS (
            VALUES ( dTributo[Grupo] ),
            "@v", CALCULATE ( [Variação % vs Ano Anterior], dCalendario[Ano] = _ano ),
            "@p", CALCULATE ( [% Participação Tributo], dCalendario[Ano] = _ano )
        ),
        NOT ISBLANK ( [@v] ) && [@p] >= 0.01
    )
RETURN
    MAXX ( TOPN ( 1, _t, [@v], DESC ), dTributo[Grupo] )
```

### Grupo Maior Alta %  ·  formato `+0.0%;-0.0%;0.0%`
Variação do item de dTributo[Grupo] com maior variação no ano de referência, entre itens com pelo menos 1.0% do total.

```dax
Grupo Maior Alta % =
VAR _ano = [Ano de Referência]
VAR _t =
    FILTER (
        ADDCOLUMNS (
            VALUES ( dTributo[Grupo] ),
            "@v", CALCULATE ( [Variação % vs Ano Anterior], dCalendario[Ano] = _ano ),
            "@p", CALCULATE ( [% Participação Tributo], dCalendario[Ano] = _ano )
        ),
        NOT ISBLANK ( [@v] ) && [@p] >= 0.01
    )
RETURN
    MAXX ( TOPN ( 1, _t, [@v], DESC ), [@v] )
```

### Grupo Menor Variação
Nome do item de dTributo[Grupo] com menor variação no ano de referência, entre itens com pelo menos 1.0% do total.

```dax
Grupo Menor Variação =
VAR _ano = [Ano de Referência]
VAR _t =
    FILTER (
        ADDCOLUMNS (
            VALUES ( dTributo[Grupo] ),
            "@v", CALCULATE ( [Variação % vs Ano Anterior], dCalendario[Ano] = _ano ),
            "@p", CALCULATE ( [% Participação Tributo], dCalendario[Ano] = _ano )
        ),
        NOT ISBLANK ( [@v] ) && [@p] >= 0.01
    )
RETURN
    MAXX ( TOPN ( 1, _t, [@v], ASC ), dTributo[Grupo] )
```

### Grupo Menor Variação %  ·  formato `+0.0%;-0.0%;0.0%`
Variação do item de dTributo[Grupo] com menor variação no ano de referência, entre itens com pelo menos 1.0% do total.

```dax
Grupo Menor Variação % =
VAR _ano = [Ano de Referência]
VAR _t =
    FILTER (
        ADDCOLUMNS (
            VALUES ( dTributo[Grupo] ),
            "@v", CALCULATE ( [Variação % vs Ano Anterior], dCalendario[Ano] = _ano ),
            "@p", CALCULATE ( [% Participação Tributo], dCalendario[Ano] = _ano )
        ),
        NOT ISBLANK ( [@v] ) && [@p] >= 0.01
    )
RETURN
    MAXX ( TOPN ( 1, _t, [@v], ASC ), [@v] )
```

### UF Maior Alta
Nome do item de dUF[UF] com maior variação no ano de referência, entre itens com pelo menos 0.5% do total.

```dax
UF Maior Alta =
VAR _ano = [Ano de Referência]
VAR _t =
    FILTER (
        ADDCOLUMNS (
            CALCULATETABLE ( VALUES ( dUF[UF] ), dUF[EhUF] = TRUE () ),
            "@v", CALCULATE ( [Variação % vs Ano Anterior], dCalendario[Ano] = _ano ),
            "@p", CALCULATE ( [% Participação UF], dCalendario[Ano] = _ano )
        ),
        NOT ISBLANK ( [@v] ) && [@p] >= 0.005
    )
RETURN
    MAXX ( TOPN ( 1, _t, [@v], DESC ), dUF[UF] )
```

### UF Maior Alta %  ·  formato `+0.0%;-0.0%;0.0%`
Variação do item de dUF[UF] com maior variação no ano de referência, entre itens com pelo menos 0.5% do total.

```dax
UF Maior Alta % =
VAR _ano = [Ano de Referência]
VAR _t =
    FILTER (
        ADDCOLUMNS (
            CALCULATETABLE ( VALUES ( dUF[UF] ), dUF[EhUF] = TRUE () ),
            "@v", CALCULATE ( [Variação % vs Ano Anterior], dCalendario[Ano] = _ano ),
            "@p", CALCULATE ( [% Participação UF], dCalendario[Ano] = _ano )
        ),
        NOT ISBLANK ( [@v] ) && [@p] >= 0.005
    )
RETURN
    MAXX ( TOPN ( 1, _t, [@v], DESC ), [@v] )
```

### UF Menor Variação
Nome do item de dUF[UF] com menor variação no ano de referência, entre itens com pelo menos 0.5% do total.

```dax
UF Menor Variação =
VAR _ano = [Ano de Referência]
VAR _t =
    FILTER (
        ADDCOLUMNS (
            CALCULATETABLE ( VALUES ( dUF[UF] ), dUF[EhUF] = TRUE () ),
            "@v", CALCULATE ( [Variação % vs Ano Anterior], dCalendario[Ano] = _ano ),
            "@p", CALCULATE ( [% Participação UF], dCalendario[Ano] = _ano )
        ),
        NOT ISBLANK ( [@v] ) && [@p] >= 0.005
    )
RETURN
    MAXX ( TOPN ( 1, _t, [@v], ASC ), dUF[UF] )
```

### UF Menor Variação %  ·  formato `+0.0%;-0.0%;0.0%`
Variação do item de dUF[UF] com menor variação no ano de referência, entre itens com pelo menos 0.5% do total.

```dax
UF Menor Variação % =
VAR _ano = [Ano de Referência]
VAR _t =
    FILTER (
        ADDCOLUMNS (
            CALCULATETABLE ( VALUES ( dUF[UF] ), dUF[EhUF] = TRUE () ),
            "@v", CALCULATE ( [Variação % vs Ano Anterior], dCalendario[Ano] = _ano ),
            "@p", CALCULATE ( [% Participação UF], dCalendario[Ano] = _ano )
        ),
        NOT ISBLANK ( [@v] ) && [@p] >= 0.005
    )
RETURN
    MAXX ( TOPN ( 1, _t, [@v], ASC ), [@v] )
```

## 06 Série e Sazonalidade

### Lacuna no Mês  ·  formato `0`
1 quando o mês do eixo está numa lacuna conhecida da fonte (dLacuna) e o grupo afetado está no filtro; 0 caso contrário.

```dax
Lacuna no Mês =
VAR _k = MAX ( dCalendario[DataKey] )
VAR _grupos = VALUES ( dTributo[Grupo] )
RETURN
    IF (
        HASONEVALUE ( dCalendario[DataKey] ),
        IF ( COUNTROWS ( FILTER ( dLacuna, dLacuna[InicioKey] <= _k && dLacuna[FimKey] >= _k && dLacuna[Grupo] IN _grupos ) ) > 0, 1, 0 )
    )
```

### Faixa Lacuna (R$ bi)  ·  formato `#,0.0`
Altura da faixa cinza que marca as lacunas no gráfico mensal (= maior valor mensal da seleção).

```dax
Faixa Lacuna (R$ bi) =
IF (
    [Lacuna no Mês] = 1,
    CALCULATE ( MAXX ( VALUES ( dCalendario[DataKey] ), [Arrecadação (R$ bi)] ), ALLSELECTED ( dCalendario ) )
)
```

### Índice Sazonal  ·  formato `0.00`
Arrecadação do mês dividida pela média mensal do mesmo ano (1,00 = mês médio). Só para anos com 12 meses.

```dax
Índice Sazonal =
VAR _ano = MAX ( dCalendario[Ano] )
VAR _mesesAno =
    CALCULATE ( DISTINCTCOUNT ( fArrecadacao[DataKey] ), REMOVEFILTERS ( dCalendario ), dCalendario[Ano] = _ano )
VAR _media =
    DIVIDE ( CALCULATE ( [Arrecadação], REMOVEFILTERS ( dCalendario ), dCalendario[Ano] = _ano ), 12 )
RETURN
    IF ( HASONEVALUE ( dCalendario[MesNum] ) && HASONEVALUE ( dCalendario[Ano] ) && _mesesAno = 12, DIVIDE ( [Arrecadação], _media ) )
```

### Índice Sazonal Médio  ·  formato `0.00`
Média do índice sazonal do mês entre os anos completos do filtro.

```dax
Índice Sazonal Médio =
AVERAGEX ( VALUES ( dCalendario[Ano] ), [Índice Sazonal] )
```

### Mês Mais Forte
Mês do ano com o maior índice sazonal médio.

```dax
Mês Mais Forte =
VAR _t =
    TOPN ( 1, ADDCOLUMNS ( ALL ( dCalendario[MesNum], dCalendario[MesNome] ), "@i", [Índice Sazonal Médio] ), [@i], DESC )
RETURN
    MAXX ( _t, dCalendario[MesNome] )
```

### Mês Mais Forte Índice  ·  formato `0.00`
Índice sazonal médio do mês mais forte.

```dax
Mês Mais Forte Índice =
VAR _t =
    TOPN ( 1, ADDCOLUMNS ( ALL ( dCalendario[MesNum], dCalendario[MesNome] ), "@i", [Índice Sazonal Médio] ), [@i], DESC )
RETURN
    MAXX ( _t, [@i] )
```

### Recorde Mensal  ·  formato `#,0`
Maior arrecadação mensal no contexto.

```dax
Recorde Mensal =
VAR _t =
    TOPN ( 1, ADDCOLUMNS ( VALUES ( dCalendario[DataKey] ), "@v", [Arrecadação] ), [@v], DESC )
RETURN
    MAXX ( _t, [@v] )
```

### Recorde Mensal (Key)  ·  formato `0`
Mês do recorde (AAAAMMDD).

```dax
Recorde Mensal (Key) =
VAR _t =
    TOPN ( 1, ADDCOLUMNS ( VALUES ( dCalendario[DataKey] ), "@v", [Arrecadação] ), [@v], DESC )
RETURN
    MAXX ( _t, dCalendario[DataKey] )
```

### Crescimento Médio Anual  ·  formato `0.0%`
Taxa composta de crescimento nominal entre o primeiro e o último ano completo sem lacuna (a partir do ano seguinte à última lacuna).

```dax
Crescimento Médio Anual =
VAR _inicio = INT ( MAXX ( ALL ( dLacuna ), dLacuna[FimKey] ) / 10000 ) + 1
VAR _anos =
    FILTER (
        ADDCOLUMNS ( VALUES ( dCalendario[Ano] ), "@m", CALCULATE ( DISTINCTCOUNT ( fArrecadacao[DataKey] ) ), "@v", [Arrecadação] ),
        [@m] = 12 && dCalendario[Ano] >= _inicio
    )
VAR _a0 = MINX ( _anos, dCalendario[Ano] )
VAR _a1 = MAXX ( _anos, dCalendario[Ano] )
VAR _v0 = MAXX ( FILTER ( _anos, dCalendario[Ano] = _a0 ), [@v] )
VAR _v1 = MAXX ( FILTER ( _anos, dCalendario[Ano] = _a1 ), [@v] )
RETURN
    IF ( _a1 > _a0 && _v0 > 0, POWER ( DIVIDE ( _v1, _v0 ), 1 / ( _a1 - _a0 ) ) - 1 )
```

### Texto Crescimento Médio Período
Anos usados no crescimento médio. Ex.: 2013–2025.

```dax
Texto Crescimento Médio Período =
VAR _inicio = INT ( MAXX ( ALL ( dLacuna ), dLacuna[FimKey] ) / 10000 ) + 1
VAR _anos =
    FILTER (
        ADDCOLUMNS ( VALUES ( dCalendario[Ano] ), "@m", CALCULATE ( DISTINCTCOUNT ( fArrecadacao[DataKey] ) ), "@v", [Arrecadação] ),
        [@m] = 12 && dCalendario[Ano] >= _inicio
    )
VAR _a0 = MINX ( _anos, dCalendario[Ano] )
VAR _a1 = MAXX ( _anos, dCalendario[Ano] )
RETURN
    IF ( _a1 > _a0, FORMAT ( _a0, "0" ) & "–" & FORMAT ( _a1, "0" ) )
```

## 07 Qualidade

### Valores Negativos  ·  formato `#,0`
Quantidade de valores negativos (ajustes e reclassificações da fonte).

```dax
Valores Negativos =
CALCULATE ( COUNTROWS ( fArrecadacao ), fArrecadacao[Valor] < 0 ) + 0
```

### Soma dos Negativos  ·  formato `#,0`
Soma dos valores negativos.

```dax
Soma dos Negativos =
CALCULATE ( [Arrecadação], fArrecadacao[Valor] < 0 )
```

### Ajustes Negativos Relevantes  ·  formato `#,0`
Valores negativos de R$ 100 mi ou mais (mesmo limite do pipeline).

```dax
Ajustes Negativos Relevantes =
CALCULATE ( COUNTROWS ( fArrecadacao ), fArrecadacao[Valor] <= -1E8 ) + 0
```

### Linhas no Fato  ·  formato `#,0`
Linhas da fArrecadacao no contexto.

```dax
Linhas no Fato =
COUNTROWS ( fArrecadacao ) + 0
```

### Revisões na Última Carga  ·  formato `#,0`
Valores revisados pela Receita detectados na última carga do pipeline.

```dax
Revisões na Última Carga =
VAR _d = CALCULATE ( MAX ( _ControleCarga[DataHoraCarga] ), REMOVEFILTERS () )
RETURN
    CALCULATE ( MAX ( _ControleCarga[ValoresRevisados] ), REMOVEFILTERS (), _ControleCarga[DataHoraCarga] = _d )
```

## 08 Cores

### Cor Variação
Verde para alta, vermelho para queda, cinza sem comparação.

```dax
Cor Variação =
VAR _v = [Variação % Ano Ref]
RETURN
    IF ( ISBLANK ( _v ), "#9FB4C7", IF ( _v >= 0, "#2E8B57", "#C0392B" ) )
```

## 08 HTML

### HTML Subtítulo Ano Ref
Linha sob o título das páginas analíticas: ano de referência, período comparado, dados até e última carga.

```dax
HTML Subtítulo Ano Ref =
VAR _ref = [Texto Ano de Referência]
VAR _n = [Anomalias no Ano Ref]
RETURN
    "<div style='font-family:Segoe UI,sans-serif;font-size:14px;color:#5B6B7D;white-space:nowrap;padding-top:4px'>"
        & IF (
            ISBLANK ( _ref ),
            "Sem dados no filtro selecionado",
            "Ano de referência: <b style='color:#0E2F4F'>" & _ref & "</b> x " & [Texto Período Comparado]
        )
        & " · " & [Texto Dados Até] & " · carga de " & FORMAT ( CALCULATE ( MAX ( _ControleCarga[DataHoraCarga] ), REMOVEFILTERS () ), "dd/mm/yyyy", "pt-BR" )
        & IF ( _n > 0, " · <b style='color:#B9770E'>⚠ " & _n & IF ( _n = 1, " aviso", " avisos" ) & " da fonte</b>", "" ) & "</div>"
```

### HTML Subtítulo Série
Linha sob o título da página Série histórica.

```dax
HTML Subtítulo Série =
"<div style='font-family:Segoe UI,sans-serif;font-size:14px;color:#5B6B7D;white-space:nowrap;padding-top:4px'>Período: <b style='color:#0E2F4F'>"
    & [Texto Período no Contexto] & "</b> · valores nominais · " & [Texto Dados Até] & " · " & [Texto Última Carga] & "</div>"
```

### HTML KPIs Visão Geral
Faixa de 6 KPIs da Visão geral (ano de referência).

```dax
HTML KPIs Visão Geral =
VAR _ano = [Ano de Referência]
VAR _a = [Arrecadação Ano Ref]
VAR _var = [Variação % Ano Ref]
VAR _comp = [Texto Período Comparado]
VAR _media = [Média Mensal Ano Ref]
VAR _r12 = [Arrecadação 12 Meses]
VAR _r12v = [Variação % 12 Meses]
VAR _rfb = [% Administrada RFB Ano Ref]
VAR _uf = [UF Líder]
VAR _ufp = [UF Líder %]
VAR _g = [Grupo Líder]
VAR _gp = [Grupo Líder %]
RETURN
    IF (
        ISBLANK ( _ano ),
        "<div style='font-family:Segoe UI;color:#5B6B7D;padding:20px'>Sem dados no filtro selecionado.</div>",
        "<style>.kb{display:flex;gap:16px;height:100%;font-family:Segoe UI,sans-serif;box-sizing:border-box}.k{flex:1;min-width:0;background:#fff;border-radius:12px;padding:14px 18px;box-sizing:border-box;border-top:4px solid #1F5C99;box-shadow:0 2px 0 #E2E7EE}.k.d{border-top-color:#D99A1E}.k.t{border-top-color:#2A9D8F}.kt{font-size:12px;color:#5B6B7D;text-transform:uppercase;letter-spacing:.5px;font-weight:600;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}.kv{font-size:30px;font-weight:700;color:#0E2F4F;margin-top:8px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}.kv.m{font-size:19px;line-height:22px;margin-top:8px;white-space:normal;max-height:44px;overflow:hidden}.ks{font-size:13px;color:#5B6B7D;margin-top:8px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}.up{color:#2E8B57;font-weight:700}.dn{color:#C0392B;font-weight:700}.nt{color:#8A97A6}</style>" & "<div class='kb'>" & "<div class='k '><div class='kt'>Arrecadação no ano</div><div class='kv'>" & SWITCH ( TRUE (), ISBLANK ( _a ), "–", ABS ( _a ) >= 1E12, "R$ " & FORMAT ( _a / 1E12, "#,0.00", "pt-BR" ) & " tri", ABS ( _a ) >= 1E9, "R$ " & FORMAT ( _a / 1E9, "#,0.0", "pt-BR" ) & " bi", "R$ " & FORMAT ( _a / 1E6, "#,0.0", "pt-BR" ) & " mi" ) & "</div><div class='ks'>" & IF ( ISBLANK ( _var ), "<span class='nt'>sem base de comparação</span>", IF ( _var >= 0, "<span class='up'>▲ ", "<span class='dn'>▼ " ) & FORMAT ( _var, "+0.0%;-0.0%;0.0%", "pt-BR" ) & "</span>" ) & " vs " & _comp & "</div></div>" & "<div class='k t'><div class='kt'>Média mensal</div><div class='kv'>" & SWITCH ( TRUE (), ISBLANK ( _media ), "–", ABS ( _media ) >= 1E12, "R$ " & FORMAT ( _media / 1E12, "#,0.00", "pt-BR" ) & " tri", ABS ( _media ) >= 1E9, "R$ " & FORMAT ( _media / 1E9, "#,0.0", "pt-BR" ) & " bi", "R$ " & FORMAT ( _media / 1E6, "#,0.0", "pt-BR" ) & " mi" ) & "</div><div class='ks'>" & "no ano de referência" & "</div></div>" & "<div class='k '><div class='kt'>Acumulado 12 meses</
-- ... (trecho longo de HTML/CSS omitido; código completo em _Medidas.tmdl)
```

### HTML KPIs Tributos
Faixa de 6 KPIs da página Tributos (ano de referência).

```dax
HTML KPIs Tributos =
VAR _ano = [Ano de Referência]
VAR _a = [Arrecadação Ano Ref]
VAR _var = [Variação % Ano Ref]
VAR _comp = [Texto Período Comparado]
VAR _g = [Grupo Líder]
VAR _gp = [Grupo Líder %]
VAR _b = [Base Líder]
VAR _bp = [Base Líder %]
VAR _alta = [Grupo Maior Alta]
VAR _altav = [Grupo Maior Alta %]
VAR _baixa = [Grupo Menor Variação]
VAR _baixav = [Grupo Menor Variação %]
VAR _rfb = [% Administrada RFB Ano Ref]
RETURN
    IF (
        ISBLANK ( _ano ),
        "<div style='font-family:Segoe UI;color:#5B6B7D;padding:20px'>Sem dados no filtro selecionado.</div>",
        "<style>.kb{display:flex;gap:16px;height:100%;font-family:Segoe UI,sans-serif;box-sizing:border-box}.k{flex:1;min-width:0;background:#fff;border-radius:12px;padding:14px 18px;box-sizing:border-box;border-top:4px solid #1F5C99;box-shadow:0 2px 0 #E2E7EE}.k.d{border-top-color:#D99A1E}.k.t{border-top-color:#2A9D8F}.kt{font-size:12px;color:#5B6B7D;text-transform:uppercase;letter-spacing:.5px;font-weight:600;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}.kv{font-size:30px;font-weight:700;color:#0E2F4F;margin-top:8px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}.kv.m{font-size:19px;line-height:22px;margin-top:8px;white-space:normal;max-height:44px;overflow:hidden}.ks{font-size:13px;color:#5B6B7D;margin-top:8px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}.up{color:#2E8B57;font-weight:700}.dn{color:#C0392B;font-weight:700}.nt{color:#8A97A6}</style>" & "<div class='kb'>" & "<div class='k '><div class='kt'>Arrecadação no ano</div><div class='kv'>" & SWITCH ( TRUE (), ISBLANK ( _a ), "–", ABS ( _a ) >= 1E12, "R$ " & FORMAT ( _a / 1E12, "#,0.00", "pt-BR" ) & " tri", ABS ( _a ) >= 1E9, "R$ " & FORMAT ( _a / 1E9, "#,0.0", "pt-BR" ) & " bi", "R$ " & FORMAT ( _a / 1E6, "#,0.0", "pt-BR" ) & " mi" ) & "</div><div class='ks'>" & IF ( ISBLANK ( _var ), "<span class='nt'>sem base de comparação</span>", IF ( _var >= 0, "<span class='up'>▲ ", "<span class='dn'>▼ " ) & FORMAT ( _var, "+0.0%;-0.0%;0.0%", "pt-BR" ) & "</span>" ) & " vs " & _comp & "</div></div>" & "<div class='k d'><div class='kt'>Maior grupo</div><div class='kv m'>" & SUBSTITUTE ( SUBSTITUTE ( SUBSTITUTE ( _g, "&", "&amp;" ), "<", "&lt;" ), ">", "&gt;" ) & "</div><div class='ks'>" & IF ( ISBLANK ( _gp ), "–", FORMAT ( _gp, "0.0%", "pt-BR" ) ) & " do total" & "</div></div>" & "<div class='k t'><div class='kt'>Maior base de incidência</div><div class='kv m'>" & SUBSTITUTE ( SUBSTITUTE ( SUBSTITUTE ( _b, "&", "&amp;" ), 
-- ... (trecho longo de HTML/CSS omitido; código completo em _Medidas.tmdl)
```

### HTML KPIs Estados
Faixa de 6 KPIs da página Estados (ano de referência).

```dax
HTML KPIs Estados =
VAR _ano = [Ano de Referência]
VAR _a = [Arrecadação Ano Ref]
VAR _var = [Variação % Ano Ref]
VAR _comp = [Texto Período Comparado]
VAR _uf = [UF Líder]
VAR _ufp = [UF Líder %]
VAR _c3 = [Concentração 3 Maiores UFs]
VAR _r = [Região Líder]
VAR _rp = [Região Líder %]
VAR _alta = [UF Maior Alta]
VAR _altav = [UF Maior Alta %]
VAR _baixa = [UF Menor Variação]
VAR _baixav = [UF Menor Variação %]
RETURN
    IF (
        ISBLANK ( _ano ),
        "<div style='font-family:Segoe UI;color:#5B6B7D;padding:20px'>Sem dados no filtro selecionado.</div>",
        "<style>.kb{display:flex;gap:16px;height:100%;font-family:Segoe UI,sans-serif;box-sizing:border-box}.k{flex:1;min-width:0;background:#fff;border-radius:12px;padding:14px 18px;box-sizing:border-box;border-top:4px solid #1F5C99;box-shadow:0 2px 0 #E2E7EE}.k.d{border-top-color:#D99A1E}.k.t{border-top-color:#2A9D8F}.kt{font-size:12px;color:#5B6B7D;text-transform:uppercase;letter-spacing:.5px;font-weight:600;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}.kv{font-size:30px;font-weight:700;color:#0E2F4F;margin-top:8px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}.kv.m{font-size:19px;line-height:22px;margin-top:8px;white-space:normal;max-height:44px;overflow:hidden}.ks{font-size:13px;color:#5B6B7D;margin-top:8px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}.up{color:#2E8B57;font-weight:700}.dn{color:#C0392B;font-weight:700}.nt{color:#8A97A6}</style>" & "<div class='kb'>" & "<div class='k '><div class='kt'>Arrecadação no ano</div><div class='kv'>" & SWITCH ( TRUE (), ISBLANK ( _a ), "–", ABS ( _a ) >= 1E12, "R$ " & FORMAT ( _a / 1E12, "#,0.00", "pt-BR" ) & " tri", ABS ( _a ) >= 1E9, "R$ " & FORMAT ( _a / 1E9, "#,0.0", "pt-BR" ) & " bi", "R$ " & FORMAT ( _a / 1E6, "#,0.0", "pt-BR" ) & " mi" ) & "</div><div class='ks'>" & IF ( ISBLANK ( _var ), "<span class='nt'>sem base de comparação</span>", IF ( _var >= 0, "<span class='up'>▲ ", "<span class='dn'>▼ " ) & FORMAT ( _var, "+0.0%;-0.0%;0.0%", "pt-BR" ) & "</span>" ) & " vs " & _comp & "</div></div>" & "<div class='k d'><div class='kt'>UF líder</div><div class='kv m'>" & SUBSTITUTE ( SUBSTITUTE ( SUBSTITUTE ( _uf, "&", "&amp;" ), "<", "&lt;" ), ">", "&gt;" ) & "</div><div class='ks'>" & IF ( ISBLANK ( _ufp ), "–", FORMAT ( _ufp, "0.0%", "pt-BR" ) ) & " do total do Brasil" & "</div></div>" & "<div class='k t'><div class='kt'>3 maiores UFs</div><div class='kv'>" & IF ( ISBLANK ( _c3 ), "–", FORMAT ( _c3, "0.0%", "pt-BR" ) ) & "</div><div 
-- ... (trecho longo de HTML/CSS omitido; código completo em _Medidas.tmdl)
```

### HTML KPIs Série
Faixa de KPIs da Série histórica (todo o período filtrado).

```dax
HTML KPIs Série =
VAR _rec = [Recorde Mensal]
VAR _reck = [Recorde Mensal (Key)]
VAR _r12 = [Arrecadação 12 Meses]
VAR _r12v = [Variação % 12 Meses]
VAR _cagr = [Crescimento Médio Anual]
VAR _cagrp = [Texto Crescimento Médio Período]
VAR _mes = [Mês Mais Forte]
VAR _mesi = [Mês Mais Forte Índice]
VAR _media = [Média Mensal]
VAR _n = [Meses com Dados]
RETURN
    IF (
        ISBLANK ( _rec ),
        "<div style='font-family:Segoe UI;color:#5B6B7D;padding:20px'>Sem dados no filtro selecionado.</div>",
        "<style>.kb{display:flex;gap:16px;height:100%;font-family:Segoe UI,sans-serif;box-sizing:border-box}.k{flex:1;min-width:0;background:#fff;border-radius:12px;padding:14px 18px;box-sizing:border-box;border-top:4px solid #1F5C99;box-shadow:0 2px 0 #E2E7EE}.k.d{border-top-color:#D99A1E}.k.t{border-top-color:#2A9D8F}.kt{font-size:12px;color:#5B6B7D;text-transform:uppercase;letter-spacing:.5px;font-weight:600;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}.kv{font-size:30px;font-weight:700;color:#0E2F4F;margin-top:8px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}.kv.m{font-size:19px;line-height:22px;margin-top:8px;white-space:normal;max-height:44px;overflow:hidden}.ks{font-size:13px;color:#5B6B7D;margin-top:8px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}.up{color:#2E8B57;font-weight:700}.dn{color:#C0392B;font-weight:700}.nt{color:#8A97A6}</style>" & "<div class='kb'>"
            & "<div class='k '><div class='kt'>Recorde mensal</div><div class='kv'>" & SWITCH ( TRUE (), ISBLANK ( _rec ), "–", ABS ( _rec ) >= 1E12, "R$ " & FORMAT ( _rec / 1E12, "#,0.00", "pt-BR" ) & " tri", ABS ( _rec ) >= 1E9, "R$ " & FORMAT ( _rec / 1E9, "#,0.0", "pt-BR" ) & " bi", "R$ " & FORMAT ( _rec / 1E6, "#,0.0", "pt-BR" ) & " mi" ) & "</div><div class='ks'>" & FORMAT ( DATE ( INT ( _reck / 10000 ), MOD ( INT ( _reck / 100 ), 100 ), 1 ), "mmm/yyyy", "pt-BR" ) & "</div></div>"
            & "<div class='k '><div class='kt'>Últimos 12 meses</div><div class='kv'>" & SWITCH ( TRUE (), ISBLANK ( _r12 ), "–", ABS ( _r12 ) >= 1E12, "R$ " & FORMAT ( _r12 / 1E12, "#,0.00", "pt-BR" ) & " tri", ABS ( _r12 ) >= 1E9, "R$ " & FORMAT ( _r12 / 1E9, "#,0.0", "pt-BR" ) & " bi", "R$ " & FORMAT ( _r12 / 1E6, "#,0.0", "pt-BR" ) & " mi" ) & "</div><div class='ks'>" & IF ( ISBLANK ( _r12v ), "<span class='nt'>sem base de comparação</span>", IF ( _r12v >= 0, "<span class='up'>▲ ", "<span class='dn'>▼ " ) & FORMAT ( _r12v, "+0.0%;-0.0%;0.0%", "pt-BR" ) & "</span>" ) & " vs 12 meses anter
-- ... (trecho longo de HTML/CSS omitido; código completo em _Medidas.tmdl)
```

### HTML Mapa UF
Mapa do Brasil em mosaico (uma peça por UF), colorido pela participação no total do ano de referência.

```dax
HTML Mapa UF =
VAR _ano = [Ano de Referência]
VAR _total = CALCULATE ( [Arrecadação], REMOVEFILTERS ( dUF ), dCalendario[Ano] = _ano )
VAR _sel = VALUES ( dUF[SiglaUF] )
VAR _avisoUF = [Anomalia de UF no Ano Ref]
VAR _nd = [Arrecadação Não Distribuída Ano Ref]
VAR _pecas =
    CONCATENATEX (
        FILTER ( ALL ( dUF ), dUF[EhUF] = TRUE () ),
        VAR _s = dUF[SiglaUF]
        VAR _v = CALCULATE ( [Arrecadação], REMOVEFILTERS ( dUF ), dUF[SiglaUF] = _s, dCalendario[Ano] = _ano )
        VAR _p = DIVIDE ( _v, _total )
        VAR _bg = SWITCH ( TRUE (), _p >= 0.2, "#0E2F4F", _p >= 0.05, "#1F5C99", _p >= 0.02, "#4F86C0", _p >= 0.01, "#8DB3DB", _p >= 0.005, "#C3D7EC", "#E6EEF7" )
        VAR _fg = IF ( _p >= 0.02, "#FFFFFF", "#0E2F4F" )
        VAR _op = IF ( _s IN _sel, "1", "0.28" )
        RETURN
            "<div class='t' style='left:" & FORMAT ( 24 + dUF[MapaColuna] * 86, "0" ) & "px;top:" & FORMAT ( 70 + dUF[MapaLinha] * 82, "0" )
                & "px;background:" & _bg & ";color:" & _fg & ";opacity:" & _op & "' title='" & dUF[UF] & "'><b>" & _s & "</b><span>"
                & FORMAT ( _v / 1E9, "#,0.0", "pt-BR" ) & " bi</span><i>" & FORMAT ( _p, "0.0%", "pt-BR" ) & "</i></div>",
        ""
    )
RETURN
    IF (
        ISBLANK ( _ano ),
        "<div style='font-family:Segoe UI;color:#5B6B7D;padding:20px'>Sem dados no filtro selecionado.</div>",
        "<style>.mp{position:relative;width:100%;height:100%;font-family:Segoe UI,sans-serif;color:#1B2733}.mp .h{position:absolute;left:24px;top:10px;font-size:17px;font-weight:600;color:#0E2F4F}.mp .sh{position:absolute;left:24px;top:36px;font-size:12px;color:#5B6B7D}.t{position:absolute;width:80px;height:76px;border-radius:9px;display:flex;flex-direction:column;align-items:center;justify-content:center;box-sizing:border-box}.t b{font-size:19px;line-height:20px}.t span{font-size:11px;margin-top:3px}.t i{font-style:normal;font-size:11px;opacity:.85}.lg{position:absolute;left:648px;top:84px;font-size:12px;color:#5B6B7D}.lg div{display:flex;align-items:center;margin-bottom:8px}.lg s{display:inline-block;width:16px;height:16px;border-radius:4px;margin-right:8px}.nt2{position:absolute;left:648px;top:360px;width:120px;font-size:11px;color:#8A97A6}.mp .av{position:absolute;left:648px;top:420px;width:100px;background:#FFF6E3;border-left:4px solid #D99A1E;border-radius:6px;padding:8px;font-size:11px;line-height:1.35;color:#1B2733}.ndv{position:absolute;left:24px;bottom:14px;font-size:12px;color:#5B6B7D}.ndv b{color:#0E2F4F}</
-- ... (trecho longo de HTML/CSS omitido; código completo em _Medidas.tmdl)
```

### HTML Mapa de Calor
Mapa de calor mês x ano do índice sazonal (arrecadação do mês / média mensal do ano).

```dax
HTML Mapa de Calor =
VAR _anos = CALCULATETABLE ( VALUES ( dCalendario[Ano] ), fArrecadacao )
VAR _cab =
    "<tr><th style='width:30px'></th>"
        & CONCATENATEX ( _anos, "<th>" & RIGHT ( FORMAT ( dCalendario[Ano], "0" ), 2 ) & "</th>", "", dCalendario[Ano], ASC )
        & "</tr>"
VAR _linhas =
    CONCATENATEX (
        GENERATESERIES ( 1, 12, 1 ),
        VAR _m = [Value]
        RETURN
            "<tr><td class='mn'>" & FORMAT ( DATE ( 2000, _m, 1 ), "mmm", "pt-BR" ) & "</td>"
                & CONCATENATEX (
                    _anos,
                    VAR _a = dCalendario[Ano]
                    VAR _i = CALCULATE ( [Índice Sazonal], REMOVEFILTERS ( dCalendario ), dCalendario[Ano] = _a, dCalendario[MesNum] = _m )
                    VAR _bg = SWITCH ( TRUE (), ISBLANK ( _i ), "#F7F8FA", _i < 0.9, "#2F6DB5", _i < 0.97, "#9EC0E3", _i <= 1.03, "#F2F4F7", _i <= 1.1, "#F3CF85", "#D99A1E" )
                    VAR _fg = IF ( NOT ISBLANK ( _i ) && ( _i < 0.9 || _i > 1.1 ), "#FFFFFF", "#1B2733" )
                    RETURN
                        "<td style='background:" & _bg & ";color:" & _fg & "' title='" & FORMAT ( DATE ( _a, _m, 1 ), "mmm/yyyy", "pt-BR" ) & "'>"
                            & IF ( ISBLANK ( _i ), "", FORMAT ( _i, "0.00", "pt-BR" ) ) & "</td>",
                    "",
                    dCalendario[Ano], ASC
                )
                & "</tr>",
        "",
        [Value], ASC
    )
RETURN
    IF (
        COUNTROWS ( _anos ) = 0,
        "<div style='font-family:Segoe UI;color:#5B6B7D;padding:20px'>Sem dados no filtro selecionado.</div>",
        "<style>.hm{font-family:Segoe UI,sans-serif;color:#1B2733;padding:6px 14px}.hm .h{font-size:16px;font-weight:600;color:#0E2F4F}.hm .sh{font-size:12px;color:#5B6B7D;margin:2px 0 8px}.hm table{border-collapse:separate;border-spacing:2px;width:100%;table-layout:fixed}.hm th{font-size:10px;color:#5B6B7D;font-weight:600}.hm td{font-size:10px;text-align:center;height:19px;border-radius:3px}.hm td.mn{text-align:left;color:#5B6B7D;font-weight:600;width:30px}.hm .lg{font-size:11px;color:#5B6B7D;margin-top:8px}.hm .lg s{display:inline-block;width:12px;height:12px;border-radius:3px;margin:0 4px -2px 10px}</style>" & "<div class='hm'><div class='h'>Sazonalidade mês a mês</div>"
            & "<div class='sh'>Índice = arrecadação do mês ÷ média mensal do ano (1,00 = mês médio). Colunas: anos.</div><table>"
            & _cab & _linhas & "</table>" & "<div class='lg'>Índice:<s style='background:#2F6DB5'></s>abai
-- ... (trecho longo de HTML/CSS omitido; código completo em _Medidas.tmdl)
```

### HTML Leitura Automática
Resumo em texto do ano de referência, com aviso quando o período toca uma lacuna da fonte.

```dax
HTML Leitura Automática =
VAR _ref = [Texto Ano de Referência]
VAR _comp = [Texto Período Comparado]
VAR _a = [Arrecadação Ano Ref]
VAR _var = [Variação % Ano Ref]
VAR _uf = [UF Líder]
VAR _ufp = [UF Líder %]
VAR _c3 = [Concentração 3 Maiores UFs]
VAR _g = [Grupo Líder]
VAR _gp = [Grupo Líder %]
VAR _alta = [Grupo Maior Alta]
VAR _altav = [Grupo Maior Alta %]
VAR _b = [Base Líder]
VAR _bp = [Base Líder %]
VAR _k1 = [Primeiro Mês no Contexto (Key)]
VAR _k2 = [Último Mês no Contexto (Key)]
VAR _r1 = [Ano Ref Primeiro Mês (Key)]
VAR _r2 = [Ano Ref Último Mês (Key)]
VAR _grupos = VALUES ( dTributo[Grupo] )
VAR _lac = COUNTROWS ( FILTER ( dLacuna, dLacuna[InicioKey] <= _k2 && dLacuna[FimKey] >= _k1 && dLacuna[Grupo] IN _grupos ) )
RETURN
    IF (
        ISBLANK ( _ref ),
        "<div style='font-family:Segoe UI;color:#5B6B7D;padding:20px'>Sem dados no filtro selecionado.</div>",
        "<style>.lt{font-family:Segoe UI,sans-serif;color:#1B2733;padding:8px 16px;font-size:14px;line-height:1.5}.lt .h{font-size:16px;font-weight:600;color:#0E2F4F;margin-bottom:8px}.lt ul{margin:0;padding-left:18px}.lt li{margin-bottom:8px}.lt b{color:#0E2F4F}.up{color:#2E8B57;font-weight:700}.dn{color:#C0392B;font-weight:700}.nt{color:#8A97A6}.lt .av{background:#FFF6E3;border-left:4px solid #D99A1E;padding:8px 10px;border-radius:6px;font-size:13px;margin-top:6px}</style>" & "<div class='lt'><div class='h'>Leitura do ano de referência</div><ul>"
            & "<li>Em <b>" & _ref & "</b>, a arrecadação federal somou <b>" & SWITCH ( TRUE (), ISBLANK ( _a ), "–", ABS ( _a ) >= 1E12, "R$ " & FORMAT ( _a / 1E12, "#,0.00", "pt-BR" ) & " tri", ABS ( _a ) >= 1E9, "R$ " & FORMAT ( _a / 1E9, "#,0.0", "pt-BR" ) & " bi", "R$ " & FORMAT ( _a / 1E6, "#,0.0", "pt-BR" ) & " mi" ) & "</b>, " & IF ( ISBLANK ( _var ), "<span class='nt'>sem base de comparação</span>", IF ( _var >= 0, "<span class='up'>▲ ", "<span class='dn'>▼ " ) & FORMAT ( _var, "+0.0%;-0.0%;0.0%", "pt-BR" ) & "</span>" ) & " em relação a " & _comp & ".</li>"
            & "<li><b>" & SUBSTITUTE ( SUBSTITUTE ( SUBSTITUTE ( _uf, "&", "&amp;" ), "<", "&lt;" ), ">", "&gt;" ) & "</b> respondeu por <b>" & IF ( ISBLANK ( _ufp ), "–", FORMAT ( _ufp, "0.0%", "pt-BR" ) ) & "</b> do total; as 3 maiores UFs concentram <b>" & IF ( ISBLANK ( _c3 ), "–", FORMAT ( _c3, "0.0%", "pt-BR" ) ) & "</b>.</li>"
            & "<li><b>" & SUBSTITUTE ( SUBSTITUTE ( SUBSTITUTE ( _g, "&", "&amp;" ), "<", "&lt;" ), ">", "&gt;" ) & "</b> foi o maior grupo (" & IF ( ISBLANK ( _gp ), "–", F
-- ... (trecho longo de HTML/CSS omitido; código completo em _Medidas.tmdl)
```

### HTML Sobre os Dados
Texto da página Sobre os dados, com os números da carga atual.

```dax
HTML Sobre os Dados =
VAR _linhas = CALCULATE ( [Linhas no Fato], REMOVEFILTERS () )
VAR _k1 = CALCULATE ( MIN ( fArrecadacao[DataKey] ), REMOVEFILTERS () )
VAR _k2 = [Último Mês Disponível (Key)]
VAR _neg = CALCULATE ( [Valores Negativos], REMOVEFILTERS () )
VAR _rel = CALCULATE ( [Ajustes Negativos Relevantes], REMOVEFILTERS () )
VAR _rev = [Revisões na Última Carga]
RETURN
    "<style>.sb{font-family:Segoe UI,sans-serif;color:#1B2733;padding:14px 26px;font-size:14px;line-height:1.55}.sb h2{font-size:17px;color:#0E2F4F;margin:16px 0 6px;font-weight:600}.sb h2:first-child{margin-top:4px}.sb ul{margin:0;padding-left:20px}.sb li{margin-bottom:5px}.sb code{background:#EEF1F5;border-radius:4px;padding:1px 5px;font-size:13px}.sb .nm{display:flex;gap:12px;margin-top:6px}.sb .nm div{flex:1;background:#F4F7FB;border-radius:10px;padding:10px 14px}.sb .nm b{display:block;font-size:22px;color:#0E2F4F}.sb .nm span{font-size:12px;color:#5B6B7D}</style><div class='sb'><h2>De onde vêm os dados</h2><ul><li>Arquivo público <b>Arrecadação por Estado</b> da Receita Federal (dados abertos), com valores mensais por UF desde janeiro de 2000.</li><li>Valores <b>nominais em reais</b> (sem correção pela inflação), como publicados pela Receita.</li><li>O pipeline Python baixa o CSV, guarda a cópia original (bronze) e grava as tabelas tratadas em Parquet (silver), que este relatório lê.</li></ul><h2>O que o tratamento corrige</h2><ul><li><b>Cinco formatos de número</b> no mesmo arquivo. Em 2001 e 2002 a vírgula é separador de milhar e os zeros finais foram cortados na origem (154,75 = R$ 154.750).</li><li><b>Colunas que se sucedem no tempo</b> (ex.: COFINS vira COFINS Financeiras + Demais em 2004) são unidas no mesmo <b>grupo</b>, para as séries não quebrarem.</li><li>Receitas <b>administradas por outros órgãos</b> ficam separadas das administradas pela RFB.</li><li>Cada carga é validada: chave única, 27 UFs em todos os meses, nenhum mês faltando e totais de 2024 e 2025 dentro de 2% dos números oficiais.</li></ul><h2>Limites conhecidos</h2><ul><li><b>Receita previdenciária</b> não aparece no arquivo antes de ago/2005 nem de nov/2005 a dez/2012. Por isso a série dá um salto em 2013; o gráfico mensal marca esses meses em cinza.</li><li><b>Valores negativos</b> são ajustes e reclassificações da própria Receita (concentrados em Outras Receitas Administradas, no DF). Foram mantidos para não distorcer os totais.</li><li><b>Fev/2025 a jan/2026:</b> recolhimentos de grandes contribuintes (previdência, IRRF, Cof
-- ... (trecho longo de HTML/CSS omitido; código completo em _Medidas.tmdl)
```

### HTML Qualidade
Quadro de qualidade da carga: lacunas, negativos e revisões.

```dax
HTML Qualidade =
VAR _lac =
    CONCATENATEX (
        dLacuna,
        "<b>" & dLacuna[Grupo] & "</b>: " & FORMAT ( DATE ( INT ( dLacuna[InicioKey] / 10000 ), MOD ( INT ( dLacuna[InicioKey] / 100 ), 100 ), 1 ), "mmm/yyyy", "pt-BR" ) & " a " & FORMAT ( DATE ( INT ( dLacuna[FimKey] / 10000 ), MOD ( INT ( dLacuna[FimKey] / 100 ), 100 ), 1 ), "mmm/yyyy", "pt-BR" ),
        "<br>",
        dLacuna[InicioKey], ASC
    )
VAR _anom =
    CONCATENATEX (
        dAnomalia,
        "<b>" & dAnomalia[Afeta] & "</b>: " & FORMAT ( DATE ( INT ( dAnomalia[InicioKey] / 10000 ), MOD ( INT ( dAnomalia[InicioKey] / 100 ), 100 ), 1 ), "mmm/yyyy", "pt-BR" ) & IF ( dAnomalia[FimKey] <> dAnomalia[InicioKey], " a " & FORMAT ( DATE ( INT ( dAnomalia[FimKey] / 10000 ), MOD ( INT ( dAnomalia[FimKey] / 100 ), 100 ), 1 ), "mmm/yyyy", "pt-BR" ), "" ),
        "<br>",
        dAnomalia[InicioKey], ASC
    )
VAR _aj = [Ajuste de Reconciliação Total]
VAR _neg = CALCULATE ( [Valores Negativos], REMOVEFILTERS () )
VAR _negv = CALCULATE ( [Soma dos Negativos], REMOVEFILTERS () )
VAR _rel = CALCULATE ( [Ajustes Negativos Relevantes], REMOVEFILTERS () )
VAR _rev = [Revisões na Última Carga]
VAR _meses = CALCULATE ( [Meses com Dados], REMOVEFILTERS () )
RETURN
    "<style>.ql{font-family:Segoe UI,sans-serif;color:#1B2733;padding:10px 18px;font-size:13px}.ql .h{font-size:16px;font-weight:600;color:#0E2F4F;margin-bottom:8px}.ql table{width:100%;border-collapse:collapse}.ql td{padding:7px 4px;border-bottom:1px solid #E9EDF2;vertical-align:top}.ql td:first-child{color:#5B6B7D;width:46%}.ql b{color:#0E2F4F}.ql .ok{color:#2E8B57;font-weight:700}.ql .at{color:#B9770E;font-weight:700}</style>" & "<div class='ql'><div class='h'>Qualidade da carga</div><table>"
        & "<tr><td>Meses publicados</td><td><b>" & FORMAT ( _meses, "#,0", "pt-BR" ) & "</b> <span class='ok'>✔ sem meses faltando</span></td></tr>"
        & "<tr><td>Lacunas conhecidas da fonte</td><td>" & _lac & "</td></tr>"
        & "<tr><td>Anomalias conhecidas da fonte</td><td>" & _anom & "</td></tr>"
        & "<tr><td>Ajuste de reconciliação (Não distribuído por UF)</td><td><b>" & SWITCH ( TRUE (), ISBLANK ( _aj ), "–", ABS ( _aj ) >= 1E12, "R$ " & FORMAT ( _aj / 1E12, "#,0.00", "pt-BR" ) & " tri", ABS ( _aj ) >= 1E9, "R$ " & FORMAT ( _aj / 1E9, "#,0.0", "pt-BR" ) & " bi", "R$ " & FORMAT ( _aj / 1E6, "#,0.0", "pt-BR" ) & " mi" ) & "</b> para os totais mensais baterem com os oficiais</td></tr>"
        & "<tr><td>Valores negativos (ajustes)</td><td><b>" & 
-- ... (trecho longo de HTML/CSS omitido; código completo em _Medidas.tmdl)
```

## 09 Anomalias e Ajustes

### Anomalias no Ano Ref  ·  formato `0`
Quantas anomalias conhecidas da fonte (dAnomalia) tocam o ano de referência.

```dax
Anomalias no Ano Ref =
VAR _k1 = [Ano Ref Primeiro Mês (Key)]
VAR _k2 = [Ano Ref Último Mês (Key)]
VAR _t = FILTER ( dAnomalia, dAnomalia[InicioKey] <= _k2 && dAnomalia[FimKey] >= _k1 )
RETURN
    COUNTROWS ( _t ) + 0
```

### Anomalia de UF no Ano Ref  ·  formato `0`
1 quando uma anomalia que distorce a distribuição por UF toca o ano de referência.

```dax
Anomalia de UF no Ano Ref =
VAR _k1 = [Ano Ref Primeiro Mês (Key)]
VAR _k2 = [Ano Ref Último Mês (Key)]
VAR _t = FILTER ( dAnomalia, dAnomalia[InicioKey] <= _k2 && dAnomalia[FimKey] >= _k1 )
RETURN
    IF ( COUNTROWS ( FILTER ( _t, dAnomalia[Afeta] = "Distribuição por UF" ) ) > 0, 1, 0 )
```

### Arrecadação Não Distribuída Ano Ref  ·  formato `#,0`
Ajuste de reconciliação (linha 'Não distribuído por UF') no ano de referência.

```dax
Arrecadação Não Distribuída Ano Ref =
VAR _ano = [Ano de Referência]
RETURN
    CALCULATE ( [Arrecadação], REMOVEFILTERS ( dUF ), dUF[EhUF] = FALSE (), dCalendario[Ano] = _ano )
```

### Ajuste de Reconciliação Total  ·  formato `#,0`
Soma de todos os ajustes de reconciliação da silver (diferença entre os totais oficiais e o arquivo por UF).

```dax
Ajuste de Reconciliação Total =
CALCULATE ( [Arrecadação], REMOVEFILTERS (), dUF[EhUF] = FALSE () )
```
