"""Catálogo de medidas: (nome, pasta, formato, descrição, expressão DAX)."""
from dax_util import brl, pct, mes_ano, mes, esc, chip, CSS_KPI, card

M = []
def m(nome, pasta, fmt, desc, expr):
    M.append(dict(nome=nome, pasta=pasta, fmt=fmt, desc=desc, expr=expr.strip("\n")))

RS_BI, PCT, SPCT, INT = "#,0.0", "0.0%", "+0.0%;-0.0%;0.0%", "#,0"
REF = "dCalendario[Ano] = _ano"
SEM_LINHAS = "REMOVEFILTERS ( dUF ), REMOVEFILTERS ( dTributo )"

# ============================================================ 01 Base
m("Arrecadação", "01 Base", INT, "Soma dos valores arrecadados (R$, nominal) no contexto do filtro.",
  "SUM ( fArrecadacao[Valor] )")
m("Arrecadação (R$ bi)", "01 Base", RS_BI, "Arrecadação em bilhões de reais, para eixos e rótulos.",
  "DIVIDE ( [Arrecadação], 1E9 )")
m("Arrecadação Administrada RFB", "01 Base", INT, "Arrecadação dos tributos administrados pela Receita Federal (dTributo[AdministradaRFB] = verdadeiro).",
  "CALCULATE ( [Arrecadação], dTributo[AdministradaRFB] = TRUE () )")
m("Arrecadação Outros Órgãos", "01 Base", INT, "Receitas recolhidas por DARF/GPS mas administradas por outros órgãos.",
  "CALCULATE ( [Arrecadação], dTributo[AdministradaRFB] = FALSE () )")
m("% Administrada RFB", "01 Base", PCT, "Participação das receitas administradas pela RFB no total.",
  "DIVIDE ( [Arrecadação Administrada RFB], [Arrecadação] )")
m("Meses com Dados", "01 Base", "0", "Quantidade de meses com algum valor no contexto.",
  "DISTINCTCOUNT ( fArrecadacao[DataKey] )")
m("Média Mensal", "01 Base", INT, "Arrecadação média por mês com dados.",
  "DIVIDE ( [Arrecadação], [Meses com Dados] )")

# ============================================================ 02 Período
m("Último Mês Disponível (Key)", "02 Período", "0", "Último mês publicado pela Receita (ignora todos os filtros).",
  "CALCULATE ( MAX ( fArrecadacao[DataKey] ), REMOVEFILTERS () )")
m("Primeiro Mês no Contexto (Key)", "02 Período", "0", "Primeiro mês com dados no filtro de período (ignora UF e tributo).",
  f"CALCULATE ( MIN ( fArrecadacao[DataKey] ), {SEM_LINHAS} )")
m("Último Mês no Contexto (Key)", "02 Período", "0", "Último mês com dados no filtro de período (ignora UF e tributo).",
  f"CALCULATE ( MAX ( fArrecadacao[DataKey] ), {SEM_LINHAS} )")
m("Ano de Referência", "02 Período", "0",
  "Ano do último mês com dados no filtro de período. Os KPIs, rankings e matrizes mostram esse ano comparado ao mesmo período do ano anterior.",
  """VAR _k = [Último Mês no Contexto (Key)]
RETURN
    IF ( NOT ISBLANK ( _k ), INT ( _k / 10000 ) )""")
_k12 = f"""VAR _ano = [Ano de Referência]
VAR _k1 = CALCULATE ( MIN ( fArrecadacao[DataKey] ), REMOVEFILTERS ( dCalendario ), {REF}, {SEM_LINHAS} )
VAR _k2 = CALCULATE ( MAX ( fArrecadacao[DataKey] ), REMOVEFILTERS ( dCalendario ), {REF}, {SEM_LINHAS} )
VAR _n = MOD ( INT ( _k2 / 100 ), 100 ) - MOD ( INT ( _k1 / 100 ), 100 ) + 1"""
m("Texto Ano de Referência", "02 Período", "", "Ex.: 2026 (jan–out). Mostra os meses quando o ano está incompleto.",
  f"""{_k12}
RETURN
    IF (
        ISBLANK ( _ano ), BLANK (),
        IF ( _n = 12, FORMAT ( _ano, "0" ), FORMAT ( _ano, "0" ) & " (" & {mes('_k1')} & "–" & {mes('_k2')} & ")" )
    )""")
m("Texto Período Comparado", "02 Período", "", "Período do ano anterior usado na comparação. Ex.: jan–out/2025.",
  f"""{_k12}
RETURN
    IF (
        ISBLANK ( _ano ), BLANK (),
        IF ( _n = 12, FORMAT ( _ano - 1, "0" ), {mes('_k1')} & "–" & {mes('_k2')} & "/" & FORMAT ( _ano - 1, "0" ) )
    )""")
m("Texto Período no Contexto", "02 Período", "", "Ex.: jan/2000 a out/2026.",
  f"""VAR _k1 = [Primeiro Mês no Contexto (Key)]
VAR _k2 = [Último Mês no Contexto (Key)]
RETURN
    IF ( ISBLANK ( _k1 ), "sem dados", {mes_ano('_k1')} & " a " & {mes_ano('_k2')} )""")
m("Texto Dados Até", "02 Período", "", "Último mês publicado. Ex.: Dados até out/2026.",
  f"""VAR _k = [Último Mês Disponível (Key)]
RETURN
    "Dados até " & {mes_ano('_k')}""")
m("Texto Última Carga", "02 Período", "", "Data e hora da última execução do pipeline (tabela _ControleCarga).",
  """VAR _d = CALCULATE ( MAX ( _ControleCarga[DataHoraCarga] ), REMOVEFILTERS () )
RETURN
    IF ( ISBLANK ( _d ), "carga não registrada", "Atualizado em " & FORMAT ( _d, "dd/mm/yyyy hh:nn", "pt-BR" ) )""")

# ============================================================ 03 Comparativos
m("Arrecadação Ano Anterior", "03 Comparativos", INT,
  "Arrecadação nos MESMOS meses do ano anterior. Meses ainda não publicados não entram na comparação (ex.: 2026 jan–out x 2025 jan–out).",
  """VAR _Ult = [Último Mês Disponível (Key)]
VAR _UltSeq = INT ( _Ult / 10000 ) * 12 + MOD ( INT ( _Ult / 100 ), 100 )
VAR _MesesAtuais =
    FILTER ( VALUES ( dCalendario[MesSequencial] ), dCalendario[MesSequencial] <= _UltSeq )
VAR _MesesAnteriores =
    SELECTCOLUMNS ( _MesesAtuais, "MesSequencial", dCalendario[MesSequencial] - 12 )
RETURN
    IF (
        COUNTROWS ( _MesesAtuais ) > 0,
        CALCULATE ( [Arrecadação], REMOVEFILTERS ( dCalendario ), TREATAS ( _MesesAnteriores, dCalendario[MesSequencial] ) )
    )""")
m("Arrecadação Ano Anterior (R$ bi)", "03 Comparativos", RS_BI, "Arrecadação do ano anterior em R$ bi.",
  "DIVIDE ( [Arrecadação Ano Anterior], 1E9 )")
m("Variação vs Ano Anterior", "03 Comparativos", INT, "Diferença em R$ contra os mesmos meses do ano anterior.",
  """VAR _b = [Arrecadação Ano Anterior]
RETURN
    IF ( NOT ISBLANK ( _b ), [Arrecadação] - _b )""")
m("Variação % vs Ano Anterior", "03 Comparativos", SPCT, "Variação percentual nominal contra os mesmos meses do ano anterior.",
  """VAR _a = [Arrecadação]
VAR _b = [Arrecadação Ano Anterior]
RETURN
    IF ( NOT ISBLANK ( _b ) && _b <> 0, DIVIDE ( _a - _b, ABS ( _b ) ) )""")
_jan12 = """VAR _k = [Último Mês no Contexto (Key)]
VAR _fim = INT ( _k / 10000 ) * 12 + MOD ( INT ( _k / 100 ), 100 )"""
m("Arrecadação 12 Meses", "03 Comparativos", INT, "Soma móvel dos 12 meses encerrados no último mês do contexto.",
  f"""{_jan12}
RETURN
    IF (
        NOT ISBLANK ( _k ),
        CALCULATE ( [Arrecadação], REMOVEFILTERS ( dCalendario ), dCalendario[MesSequencial] > _fim - 12, dCalendario[MesSequencial] <= _fim )
    )""")
m("Arrecadação 12 Meses Anteriores", "03 Comparativos", INT, "Os 12 meses imediatamente anteriores à janela de [Arrecadação 12 Meses].",
  f"""{_jan12}
RETURN
    IF (
        NOT ISBLANK ( _k ),
        CALCULATE ( [Arrecadação], REMOVEFILTERS ( dCalendario ), dCalendario[MesSequencial] > _fim - 24, dCalendario[MesSequencial] <= _fim - 12 )
    )""")
m("Variação % 12 Meses", "03 Comparativos", SPCT, "Últimos 12 meses contra os 12 anteriores.",
  """VAR _a = [Arrecadação 12 Meses]
VAR _b = [Arrecadação 12 Meses Anteriores]
RETURN
    IF ( NOT ISBLANK ( _b ) && _b <> 0, DIVIDE ( _a - _b, ABS ( _b ) ) )""")
m("Média Móvel 12M (R$ bi)", "03 Comparativos", RS_BI,
  "Média mensal dos 12 meses encerrados no mês do eixo. Fica em branco enquanto a janela não tem 12 meses com dados.",
  """VAR _k = MAX ( dCalendario[DataKey] )
VAR _fim = INT ( _k / 10000 ) * 12 + MOD ( INT ( _k / 100 ), 100 )
VAR _n =
    CALCULATE ( DISTINCTCOUNT ( fArrecadacao[DataKey] ), REMOVEFILTERS ( dCalendario ),
        dCalendario[MesSequencial] > _fim - 12, dCalendario[MesSequencial] <= _fim )
VAR _soma =
    CALCULATE ( [Arrecadação], REMOVEFILTERS ( dCalendario ),
        dCalendario[MesSequencial] > _fim - 12, dCalendario[MesSequencial] <= _fim )
RETURN
    IF ( _k <= [Último Mês Disponível (Key)] && _n = 12, DIVIDE ( _soma, 12 * 1E9 ) )""")

# ============================================================ 04 Ano de referência
def ref(nome, base, fmt, desc):
    m(nome, "04 Ano de Referência", fmt, desc, f"""VAR _ano = [Ano de Referência]
RETURN
    CALCULATE ( {base}, {REF} )""")
ref("Arrecadação Ano Ref", "[Arrecadação]", INT, "Arrecadação no ano de referência.")
ref("Arrecadação Ano Ref (R$ bi)", "[Arrecadação (R$ bi)]", RS_BI, "Arrecadação no ano de referência, em R$ bi.")
ref("Arrecadação Ano Anterior Ref (R$ bi)", "[Arrecadação Ano Anterior (R$ bi)]", RS_BI, "Mesmos meses do ano anterior ao de referência, em R$ bi.")
ref("Variação % Ano Ref", "[Variação % vs Ano Anterior]", SPCT, "Variação do ano de referência contra os mesmos meses do ano anterior.")
ref("Média Mensal Ano Ref", "[Média Mensal]", INT, "Média mensal no ano de referência.")
ref("% Administrada RFB Ano Ref", "[% Administrada RFB]", PCT, "Participação da RFB no ano de referência.")
m("% Participação UF", "05 Participação e Destaques", PCT, "Participação no total do Brasil (remove filtros de UF/Região).",
  "DIVIDE ( [Arrecadação], CALCULATE ( [Arrecadação], REMOVEFILTERS ( dUF ) ) )")
m("% Participação Tributo", "05 Participação e Destaques", PCT, "Participação no total de todos os tributos (remove filtros de tributo).",
  "DIVIDE ( [Arrecadação], CALCULATE ( [Arrecadação], REMOVEFILTERS ( dTributo ) ) )")
ref("% Participação UF Ano Ref", "[% Participação UF]", PCT, "Participação da UF/Região no Brasil, no ano de referência.")
ref("% Participação Tributo Ano Ref", "[% Participação Tributo]", PCT, "Participação do tributo/grupo/base no total, no ano de referência.")
m("Ranking UF Ano Ref", "04 Ano de Referência", "0", "Posição da UF no Brasil pela arrecadação do ano de referência (1 = maior). A linha de ajuste 'Não distribuído' não entra no ranking.",
  """IF (
    ( ISINSCOPE ( dUF[SiglaUF] ) || ISINSCOPE ( dUF[UF] ) ) && SELECTEDVALUE ( dUF[EhUF] ) = TRUE (),
    RANKX ( FILTER ( ALL ( dUF ), dUF[EhUF] = TRUE () ), [Arrecadação Ano Ref], , DESC, DENSE )
)""")
m("Arrecadação Ano Ref Top 10 UF (R$ bi)", "04 Ano de Referência", RS_BI, "Arrecadação do ano de referência só para as 10 maiores UFs (as demais ficam em branco e saem do gráfico).",
  """VAR _r = [Ranking UF Ano Ref]
RETURN
    IF ( NOT ISBLANK ( _r ) && _r <= 10, [Arrecadação Ano Ref (R$ bi)] )""")
m("Variação % Ano Ref (grupos >= 1%)", "04 Ano de Referência", SPCT, "Variação do ano de referência só para grupos com pelo menos 1% do total (evita percentuais enormes de grupos residuais).",
  """IF ( [% Participação Tributo Ano Ref] >= 0.01, [Variação % Ano Ref] )""")

# ============================================================ 05 Destaques
def lider(nome_base, coluna, so_uf=False):
    tabela = f"CALCULATETABLE ( VALUES ( {coluna} ), dUF[EhUF] = TRUE () )" if so_uf else f"VALUES ( {coluna} )"
    m(f"{nome_base} Líder", "05 Participação e Destaques", "", f"Item de {coluna} com a maior arrecadação no ano de referência (entre os itens do filtro).",
      f"""VAR _ano = [Ano de Referência]
VAR _t =
    TOPN ( 1, ADDCOLUMNS ( {tabela}, "@v", CALCULATE ( [Arrecadação], {REF} ) ), [@v], DESC )
RETURN
    MAXX ( _t, {coluna} )""")
lider("UF", "dUF[UF]", True); lider("Região", "dUF[Regiao]", True); lider("Grupo", "dTributo[Grupo]"); lider("Base", "dTributo[BaseIncidencia]")
m("UF Líder %", "05 Participação e Destaques", PCT, "Participação da UF líder no Brasil, no ano de referência.",
  """VAR _uf = [UF Líder]
RETURN
    CALCULATE ( [% Participação UF Ano Ref], dUF[UF] = _uf )""")
m("Região Líder %", "05 Participação e Destaques", PCT, "Participação da região líder no Brasil, no ano de referência.",
  """VAR _r = [Região Líder]
RETURN
    CALCULATE ( [% Participação UF Ano Ref], dUF[Regiao] = _r )""")
m("Grupo Líder %", "05 Participação e Destaques", PCT, "Participação do maior grupo de tributos no ano de referência.",
  """VAR _g = [Grupo Líder]
RETURN
    CALCULATE ( [% Participação Tributo Ano Ref], dTributo[Grupo] = _g )""")
m("Base Líder %", "05 Participação e Destaques", PCT, "Participação da maior base de incidência no ano de referência.",
  """VAR _b = [Base Líder]
RETURN
    CALCULATE ( [% Participação Tributo Ano Ref], dTributo[BaseIncidencia] = _b )""")
m("Concentração 3 Maiores UFs", "05 Participação e Destaques", PCT, "Quanto as 3 maiores UFs somam do total do Brasil no ano de referência.",
  f"""VAR _ano = [Ano de Referência]
VAR _tab =
    ADDCOLUMNS (
        CALCULATETABLE ( VALUES ( dUF[SiglaUF] ), REMOVEFILTERS ( dUF ), dUF[EhUF] = TRUE () ),
        "@v",
            VAR _s = dUF[SiglaUF]
            RETURN
                CALCULATE ( [Arrecadação], REMOVEFILTERS ( dUF ), dUF[SiglaUF] = _s, {REF} )
    )
VAR _total = CALCULATE ( [Arrecadação], REMOVEFILTERS ( dUF ), {REF} )
RETURN
    DIVIDE ( SUMX ( TOPN ( 3, _tab, [@v], DESC ), [@v] ), _total )""")

def extremo(nome, coluna, part, minimo, ordem, campo, so_uf=False):
    tabela = f"CALCULATETABLE ( VALUES ( {coluna} ), dUF[EhUF] = TRUE () )" if so_uf else f"VALUES ( {coluna} )"
    m(nome, "05 Participação e Destaques", "" if campo == "nome" else SPCT,
      f"{'Nome' if campo == 'nome' else 'Variação'} do item de {coluna} com {'maior' if ordem == 'DESC' else 'menor'} variação no ano de referência, entre itens com pelo menos {minimo:.1%} do total.",
      f"""VAR _ano = [Ano de Referência]
VAR _t =
    FILTER (
        ADDCOLUMNS (
            {tabela},
            "@v", CALCULATE ( [Variação % vs Ano Anterior], {REF} ),
            "@p", CALCULATE ( {part}, {REF} )
        ),
        NOT ISBLANK ( [@v] ) && [@p] >= {minimo}
    )
RETURN
    MAXX ( TOPN ( 1, _t, [@v], {ordem} ), {"[@v]" if campo == "valor" else coluna} )""")
extremo("Grupo Maior Alta", "dTributo[Grupo]", "[% Participação Tributo]", 0.01, "DESC", "nome")
extremo("Grupo Maior Alta %", "dTributo[Grupo]", "[% Participação Tributo]", 0.01, "DESC", "valor")
extremo("Grupo Menor Variação", "dTributo[Grupo]", "[% Participação Tributo]", 0.01, "ASC", "nome")
extremo("Grupo Menor Variação %", "dTributo[Grupo]", "[% Participação Tributo]", 0.01, "ASC", "valor")
extremo("UF Maior Alta", "dUF[UF]", "[% Participação UF]", 0.005, "DESC", "nome", True)
extremo("UF Maior Alta %", "dUF[UF]", "[% Participação UF]", 0.005, "DESC", "valor", True)
extremo("UF Menor Variação", "dUF[UF]", "[% Participação UF]", 0.005, "ASC", "nome", True)
extremo("UF Menor Variação %", "dUF[UF]", "[% Participação UF]", 0.005, "ASC", "valor", True)

# ============================================================ 06 Série e sazonalidade
m("Lacuna no Mês", "06 Série e Sazonalidade", "0",
  "1 quando o mês do eixo está numa lacuna conhecida da fonte (dLacuna) e o grupo afetado está no filtro; 0 caso contrário.",
  """VAR _k = MAX ( dCalendario[DataKey] )
VAR _grupos = VALUES ( dTributo[Grupo] )
RETURN
    IF (
        HASONEVALUE ( dCalendario[DataKey] ),
        IF ( COUNTROWS ( FILTER ( dLacuna, dLacuna[InicioKey] <= _k && dLacuna[FimKey] >= _k && dLacuna[Grupo] IN _grupos ) ) > 0, 1, 0 )
    )""")
m("Faixa Lacuna (R$ bi)", "06 Série e Sazonalidade", RS_BI,
  "Altura da faixa cinza que marca as lacunas no gráfico mensal (= maior valor mensal da seleção).",
  """IF (
    [Lacuna no Mês] = 1,
    CALCULATE ( MAXX ( VALUES ( dCalendario[DataKey] ), [Arrecadação (R$ bi)] ), ALLSELECTED ( dCalendario ) )
)""")
m("Índice Sazonal", "06 Série e Sazonalidade", "0.00",
  "Arrecadação do mês dividida pela média mensal do mesmo ano (1,00 = mês médio). Só para anos com 12 meses.",
  """VAR _ano = MAX ( dCalendario[Ano] )
VAR _mesesAno =
    CALCULATE ( DISTINCTCOUNT ( fArrecadacao[DataKey] ), REMOVEFILTERS ( dCalendario ), dCalendario[Ano] = _ano )
VAR _media =
    DIVIDE ( CALCULATE ( [Arrecadação], REMOVEFILTERS ( dCalendario ), dCalendario[Ano] = _ano ), 12 )
RETURN
    IF ( HASONEVALUE ( dCalendario[MesNum] ) && HASONEVALUE ( dCalendario[Ano] ) && _mesesAno = 12, DIVIDE ( [Arrecadação], _media ) )""")
m("Índice Sazonal Médio", "06 Série e Sazonalidade", "0.00", "Média do índice sazonal do mês entre os anos completos do filtro.",
  """AVERAGEX ( VALUES ( dCalendario[Ano] ), [Índice Sazonal] )""")
m("Mês Mais Forte", "06 Série e Sazonalidade", "", "Mês do ano com o maior índice sazonal médio.",
  """VAR _t =
    TOPN ( 1, ADDCOLUMNS ( ALL ( dCalendario[MesNum], dCalendario[MesNome] ), "@i", [Índice Sazonal Médio] ), [@i], DESC )
RETURN
    MAXX ( _t, dCalendario[MesNome] )""")
m("Mês Mais Forte Índice", "06 Série e Sazonalidade", "0.00", "Índice sazonal médio do mês mais forte.",
  """VAR _t =
    TOPN ( 1, ADDCOLUMNS ( ALL ( dCalendario[MesNum], dCalendario[MesNome] ), "@i", [Índice Sazonal Médio] ), [@i], DESC )
RETURN
    MAXX ( _t, [@i] )""")
_rec = """VAR _t =
    TOPN ( 1, ADDCOLUMNS ( VALUES ( dCalendario[DataKey] ), "@v", [Arrecadação] ), [@v], DESC )"""
m("Recorde Mensal", "06 Série e Sazonalidade", INT, "Maior arrecadação mensal no contexto.", f"{_rec}\nRETURN\n    MAXX ( _t, [@v] )")
m("Recorde Mensal (Key)", "06 Série e Sazonalidade", "0", "Mês do recorde (AAAAMMDD).", f"{_rec}\nRETURN\n    MAXX ( _t, dCalendario[DataKey] )")
_cagr = """VAR _inicio = INT ( MAXX ( ALL ( dLacuna ), dLacuna[FimKey] ) / 10000 ) + 1
VAR _anos =
    FILTER (
        ADDCOLUMNS ( VALUES ( dCalendario[Ano] ), "@m", CALCULATE ( DISTINCTCOUNT ( fArrecadacao[DataKey] ) ), "@v", [Arrecadação] ),
        [@m] = 12 && dCalendario[Ano] >= _inicio
    )
VAR _a0 = MINX ( _anos, dCalendario[Ano] )
VAR _a1 = MAXX ( _anos, dCalendario[Ano] )"""
m("Crescimento Médio Anual", "06 Série e Sazonalidade", PCT,
  "Taxa composta de crescimento nominal entre o primeiro e o último ano completo sem lacuna (a partir do ano seguinte à última lacuna).",
  f"""{_cagr}
VAR _v0 = MAXX ( FILTER ( _anos, dCalendario[Ano] = _a0 ), [@v] )
VAR _v1 = MAXX ( FILTER ( _anos, dCalendario[Ano] = _a1 ), [@v] )
RETURN
    IF ( _a1 > _a0 && _v0 > 0, POWER ( DIVIDE ( _v1, _v0 ), 1 / ( _a1 - _a0 ) ) - 1 )""")
m("Texto Crescimento Médio Período", "06 Série e Sazonalidade", "", "Anos usados no crescimento médio. Ex.: 2013–2025.",
  f"""{_cagr}
RETURN
    IF ( _a1 > _a0, FORMAT ( _a0, "0" ) & "–" & FORMAT ( _a1, "0" ) )""")

# ============================================================ 07 Qualidade
m("Valores Negativos", "07 Qualidade", "#,0", "Quantidade de valores negativos (ajustes e reclassificações da fonte).",
  "CALCULATE ( COUNTROWS ( fArrecadacao ), fArrecadacao[Valor] < 0 ) + 0")
m("Soma dos Negativos", "07 Qualidade", INT, "Soma dos valores negativos.", "CALCULATE ( [Arrecadação], fArrecadacao[Valor] < 0 )")
m("Ajustes Negativos Relevantes", "07 Qualidade", "#,0", "Valores negativos de R$ 100 mi ou mais (mesmo limite do pipeline).",
  "CALCULATE ( COUNTROWS ( fArrecadacao ), fArrecadacao[Valor] <= -1E8 ) + 0")
m("Linhas no Fato", "07 Qualidade", "#,0", "Linhas da fArrecadacao no contexto.", "COUNTROWS ( fArrecadacao ) + 0")
m("Revisões na Última Carga", "07 Qualidade", "#,0", "Valores revisados pela Receita detectados na última carga do pipeline.",
  """VAR _d = CALCULATE ( MAX ( _ControleCarga[DataHoraCarga] ), REMOVEFILTERS () )
RETURN
    CALCULATE ( MAX ( _ControleCarga[ValoresRevisados] ), REMOVEFILTERS (), _ControleCarga[DataHoraCarga] = _d )""")

# ============================================================ 08 Cores
m("Cor Variação", "08 Cores", "", "Verde para alta, vermelho para queda, cinza sem comparação.",
  """VAR _v = [Variação % Ano Ref]
RETURN
    IF ( ISBLANK ( _v ), "#9FB4C7", IF ( _v >= 0, "#2E8B57", "#C0392B" ) )""")

# ============================================================ 09 Anomalias e ajustes (Aula 10)
m("Ano Ref Primeiro Mês (Key)", "02 Período", "0", "Primeiro mês com dados do ano de referência (AAAAMMDD).",
  f"""{_k12}
RETURN
    _k1""")
m("Ano Ref Último Mês (Key)", "02 Período", "0", "Último mês com dados do ano de referência (AAAAMMDD).",
  f"""{_k12}
RETURN
    _k2""")
_anom = """VAR _k1 = [Ano Ref Primeiro Mês (Key)]
VAR _k2 = [Ano Ref Último Mês (Key)]
VAR _t = FILTER ( dAnomalia, dAnomalia[InicioKey] <= _k2 && dAnomalia[FimKey] >= _k1 )"""
m("Anomalias no Ano Ref", "09 Anomalias e Ajustes", "0",
  "Quantas anomalias conhecidas da fonte (dAnomalia) tocam o ano de referência.",
  f"""{_anom}
RETURN
    COUNTROWS ( _t ) + 0""")
m("Anomalia de UF no Ano Ref", "09 Anomalias e Ajustes", "0",
  "1 quando uma anomalia que distorce a distribuição por UF toca o ano de referência.",
  f"""{_anom}
RETURN
    IF ( COUNTROWS ( FILTER ( _t, dAnomalia[Afeta] = "Distribuição por UF" ) ) > 0, 1, 0 )""")
m("Arrecadação Não Distribuída Ano Ref", "09 Anomalias e Ajustes", INT,
  "Ajuste de reconciliação (linha 'Não distribuído por UF') no ano de referência.",
  f"""VAR _ano = [Ano de Referência]
RETURN
    CALCULATE ( [Arrecadação], REMOVEFILTERS ( dUF ), dUF[EhUF] = FALSE (), {REF} )""")
m("Ajuste de Reconciliação Total", "09 Anomalias e Ajustes", INT,
  "Soma de todos os ajustes de reconciliação da silver (diferença entre os totais oficiais e o arquivo por UF).",
  "CALCULATE ( [Arrecadação], REMOVEFILTERS (), dUF[EhUF] = FALSE () )")
