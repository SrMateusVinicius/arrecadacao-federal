"""Medidas HTML (visual HTML Content). Sem JavaScript, sem recursos externos."""
from medidas import m, REF
from dax_util import brl, pct, mes_ano, mes, esc, chip, CSS_KPI, card

def dstr(s):
    """Texto Python -> literal de texto DAX (aspas duplicadas)."""
    return '"' + s.replace('"', '""') + '"'

P = "08 HTML"

# ------------------------------------------------------------ Subtítulos
m("HTML Subtítulo Ano Ref", P, "", "Linha sob o título das páginas analíticas: ano de referência, período comparado, dados até e última carga.",
  """VAR _ref = [Texto Ano de Referência]
VAR _n = [Anomalias no Ano Ref]
RETURN
    "<div style='font-family:Segoe UI,sans-serif;font-size:14px;color:#5B6B7D;white-space:nowrap;padding-top:4px'>"
        & IF (
            ISBLANK ( _ref ),
            "Sem dados no filtro selecionado",
            "Ano de referência: <b style='color:#0E2F4F'>" & _ref & "</b> x " & [Texto Período Comparado]
        )
        & " · " & [Texto Dados Até] & " · carga de " & FORMAT ( CALCULATE ( MAX ( _ControleCarga[DataHoraCarga] ), REMOVEFILTERS () ), "dd/mm/yyyy", "pt-BR" )
        & IF ( _n > 0, " · <b style='color:#B9770E'>⚠ " & _n & IF ( _n = 1, " aviso", " avisos" ) & " da fonte</b>", "" ) & "</div>\"""")
m("HTML Subtítulo Série", P, "", "Linha sob o título da página Série histórica.",
  """"<div style='font-family:Segoe UI,sans-serif;font-size:14px;color:#5B6B7D;white-space:nowrap;padding-top:4px'>Período: <b style='color:#0E2F4F'>"
    & [Texto Período no Contexto] & "</b> · valores nominais · " & [Texto Dados Até] & " · " & [Texto Última Carga] & "</div>\"""")

# ------------------------------------------------------------ KPIs
VAZIO = "\"<div style='font-family:Segoe UI;color:#5B6B7D;padding:20px'>Sem dados no filtro selecionado.</div>\""

def kpis(nome, desc, vars_dax, cards):
    corpo = " & ".join(cards)
    m(nome, P, "", desc, f"""VAR _ano = [Ano de Referência]
{vars_dax}
RETURN
    IF (
        ISBLANK ( _ano ),
        {VAZIO},
        {dstr(CSS_KPI)} & "<div class='kb'>" & {corpo} & "</div>"
    )""")

kpis("HTML KPIs Visão Geral", "Faixa de 6 KPIs da Visão geral (ano de referência).",
"""VAR _a = [Arrecadação Ano Ref]
VAR _var = [Variação % Ano Ref]
VAR _comp = [Texto Período Comparado]
VAR _media = [Média Mensal Ano Ref]
VAR _r12 = [Arrecadação 12 Meses]
VAR _r12v = [Variação % 12 Meses]
VAR _rfb = [% Administrada RFB Ano Ref]
VAR _uf = [UF Líder]
VAR _ufp = [UF Líder %]
VAR _g = [Grupo Líder]
VAR _gp = [Grupo Líder %]""",
[card("Arrecadação no ano", brl("_a"), f'{chip("_var")} & " vs " & _comp'),
 card("Média mensal", brl("_media"), '"no ano de referência"', "t"),
 card("Acumulado 12 meses", brl("_r12"), f'{chip("_r12v")} & " vs 12 meses anteriores"'),
 card("Administrada pela RFB", pct("_rfb"), f'"outros órgãos: " & {pct("1 - _rfb")}', "t"),
 card("UF líder", esc("_uf"), f'{pct("_ufp")} & " do total do Brasil"', "d", True),
 card("Maior grupo de tributos", esc("_g"), f'{pct("_gp")} & " do total"', "d", True)])

kpis("HTML KPIs Tributos", "Faixa de 6 KPIs da página Tributos (ano de referência).",
"""VAR _a = [Arrecadação Ano Ref]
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
VAR _rfb = [% Administrada RFB Ano Ref]""",
[card("Arrecadação no ano", brl("_a"), f'{chip("_var")} & " vs " & _comp'),
 card("Maior grupo", esc("_g"), f'{pct("_gp")} & " do total"', "d", True),
 card("Maior base de incidência", esc("_b"), f'{pct("_bp")} & " do total"', "t", True),
 card("Maior alta (grupos ≥ 1%)", esc("_alta"), f'{chip("_altav")} & " vs " & _comp', "", True),
 "\"<div class='k d'><div class='kt'>\" & IF ( _baixav < 0, \"Maior queda (grupos ≥ 1%)\", \"Menor alta (grupos ≥ 1%)\" ) & \"</div><div class='kv m'>\" & " + esc("_baixa") + " & \"</div><div class='ks'>\" & " + chip("_baixav") + " & \" vs \" & _comp & \"</div></div>\"",
 card("Administrada pela RFB", pct("_rfb"), f'"outros órgãos: " & {pct("1 - _rfb")}', "t")])

kpis("HTML KPIs Estados", "Faixa de 6 KPIs da página Estados (ano de referência).",
"""VAR _a = [Arrecadação Ano Ref]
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
VAR _baixav = [UF Menor Variação %]""",
[card("Arrecadação no ano", brl("_a"), f'{chip("_var")} & " vs " & _comp'),
 card("UF líder", esc("_uf"), f'{pct("_ufp")} & " do total do Brasil"', "d", True),
 card("3 maiores UFs", pct("_c3"), '"do total do Brasil"', "t"),
 card("Região líder", esc("_r"), f'{pct("_rp")} & " do total"', "t", True),
 card("Maior alta (UFs ≥ 0,5%)", esc("_alta"), f'{chip("_altav")} & " vs " & _comp', "", True),
 "\"<div class='k d'><div class='kt'>\" & IF ( _baixav < 0, \"Maior queda (UFs ≥ 0,5%)\", \"Menor alta (UFs ≥ 0,5%)\" ) & \"</div><div class='kv m'>\" & " + esc("_baixa") + " & \"</div><div class='ks'>\" & " + chip("_baixav") + " & \" vs \" & _comp & \"</div></div>\""])

m("HTML KPIs Série", P, "", "Faixa de KPIs da Série histórica (todo o período filtrado).",
  f"""VAR _rec = [Recorde Mensal]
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
        {VAZIO},
        {dstr(CSS_KPI)} & "<div class='kb'>"
            & {card("Recorde mensal", brl("_rec"), mes_ano("_reck"))}
            & {card("Últimos 12 meses", brl("_r12"), chip("_r12v") + ' & " vs 12 meses anteriores"')}
            & {card("Crescimento médio anual", pct("_cagr"), 'IF ( ISBLANK ( _cagrp ), "sem anos completos suficientes", _cagrp & ", nominal" )', "t")}
            & {card("Mês mais forte", "_mes", '"índice " & FORMAT ( _mesi, "0.00", "pt-BR" ) & " (1,00 = mês médio)"', "d", True)}
            & {card("Média mensal", brl("_media"), 'FORMAT ( _n, "#,0", "pt-BR" ) & " meses com dados"', "t")}
            & "</div>"
    )""")

# ------------------------------------------------------------ Mapa em mosaico
CSS_MAPA = ("<style>.mp{position:relative;width:100%;height:100%;font-family:Segoe UI,sans-serif;color:#1B2733}"
            ".mp .h{position:absolute;left:24px;top:10px;font-size:17px;font-weight:600;color:#0E2F4F}"
            ".mp .sh{position:absolute;left:24px;top:36px;font-size:12px;color:#5B6B7D}"
            ".t{position:absolute;width:80px;height:76px;border-radius:9px;display:flex;flex-direction:column;align-items:center;justify-content:center;box-sizing:border-box}"
            ".t b{font-size:19px;line-height:20px}.t span{font-size:11px;margin-top:3px}.t i{font-style:normal;font-size:11px;opacity:.85}"
            ".lg{position:absolute;left:648px;top:84px;font-size:12px;color:#5B6B7D}.lg div{display:flex;align-items:center;margin-bottom:8px}"
            ".lg s{display:inline-block;width:16px;height:16px;border-radius:4px;margin-right:8px}"
            ".nt2{position:absolute;left:648px;top:360px;width:120px;font-size:11px;color:#8A97A6}"
            ".mp .av{position:absolute;left:648px;top:420px;width:100px;background:#FFF6E3;border-left:4px solid #D99A1E;border-radius:6px;padding:8px;font-size:11px;line-height:1.35;color:#1B2733}"
            ".ndv{position:absolute;left:24px;bottom:14px;font-size:12px;color:#5B6B7D}.ndv b{color:#0E2F4F}</style>")
LEGENDA = ("<div class='lg'><div style='font-weight:600;color:#0E2F4F'>Participação</div>"
           "<div><s style='background:#0E2F4F'></s>20% ou mais</div><div><s style='background:#1F5C99'></s>5% a 20%</div>"
           "<div><s style='background:#4F86C0'></s>2% a 5%</div><div><s style='background:#8DB3DB'></s>1% a 2%</div>"
           "<div><s style='background:#C3D7EC'></s>0,5% a 1%</div><div><s style='background:#E6EEF7;border:1px solid #D5DEE8'></s>menos de 0,5%</div></div>"
           "<div class='nt2'>UFs fora do filtro aparecem esmaecidas.</div>")
m("HTML Mapa UF", P, "", "Mapa do Brasil em mosaico (uma peça por UF), colorido pela participação no total do ano de referência.",
  f"""VAR _ano = [Ano de Referência]
VAR _total = CALCULATE ( [Arrecadação], REMOVEFILTERS ( dUF ), {REF} )
VAR _sel = VALUES ( dUF[SiglaUF] )
VAR _avisoUF = [Anomalia de UF no Ano Ref]
VAR _nd = [Arrecadação Não Distribuída Ano Ref]
VAR _pecas =
    CONCATENATEX (
        FILTER ( ALL ( dUF ), dUF[EhUF] = TRUE () ),
        VAR _s = dUF[SiglaUF]
        VAR _v = CALCULATE ( [Arrecadação], REMOVEFILTERS ( dUF ), dUF[SiglaUF] = _s, {REF} )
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
        {VAZIO},
        {dstr(CSS_MAPA)} & "<div class='mp'><div class='h'>Arrecadação por UF · " & [Texto Ano de Referência]
            & "</div><div class='sh'>Valores em R$ bi e participação no total do Brasil</div>" & _pecas & {dstr(LEGENDA)}
            & IF ( _avisoUF = 1, "<div class='av'>⚠ <b>Distribuição por UF distorcida neste ano.</b> A Receita atribuiu ao DF recolhimentos de outras UFs entre fev/2025 e jan/2026: o DF aparece maior e as demais UFs menores. O total do Brasil não muda.</div>", "" )
            & IF ( NOT ISBLANK ( _nd ), "<div class='ndv'>+ Não distribuído por UF (ajuste de reconciliação): <b>" & FORMAT ( _nd / 1E9, "#,0.0", "pt-BR" ) & " bi</b></div>", "" )
            & "</div>"
    )""")

# ------------------------------------------------------------ Mapa de calor
CSS_CALOR = ("<style>.hm{font-family:Segoe UI,sans-serif;color:#1B2733;padding:6px 14px}"
             ".hm .h{font-size:16px;font-weight:600;color:#0E2F4F}.hm .sh{font-size:12px;color:#5B6B7D;margin:2px 0 8px}"
             ".hm table{border-collapse:separate;border-spacing:2px;width:100%;table-layout:fixed}"
             ".hm th{font-size:10px;color:#5B6B7D;font-weight:600}.hm td{font-size:10px;text-align:center;height:19px;border-radius:3px}"
             ".hm td.mn{text-align:left;color:#5B6B7D;font-weight:600;width:30px}"
             ".hm .lg{font-size:11px;color:#5B6B7D;margin-top:8px}.hm .lg s{display:inline-block;width:12px;height:12px;border-radius:3px;margin:0 4px -2px 10px}</style>")
LEG_CALOR = ("<div class='lg'>Índice:<s style='background:#2F6DB5'></s>abaixo de 0,90<s style='background:#9EC0E3'></s>0,90 a 0,97"
             "<s style='background:#F2F4F7;border:1px solid #DDE3EA'></s>0,97 a 1,03<s style='background:#F3CF85'></s>1,03 a 1,10"
             "<s style='background:#D99A1E'></s>acima de 1,10 · em branco: ano incompleto</div>")
m("HTML Mapa de Calor", P, "", "Mapa de calor mês x ano do índice sazonal (arrecadação do mês / média mensal do ano).",
  f"""VAR _anos = CALCULATETABLE ( VALUES ( dCalendario[Ano] ), fArrecadacao )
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
        {VAZIO},
        {dstr(CSS_CALOR)} & "<div class='hm'><div class='h'>Sazonalidade mês a mês</div>"
            & "<div class='sh'>Índice = arrecadação do mês ÷ média mensal do ano (1,00 = mês médio). Colunas: anos.</div><table>"
            & _cab & _linhas & "</table>" & {dstr(LEG_CALOR)} & "</div>"
    )""")

# ------------------------------------------------------------ Leitura automática
CSS_TXT = ("<style>.lt{font-family:Segoe UI,sans-serif;color:#1B2733;padding:8px 16px;font-size:14px;line-height:1.5}"
           ".lt .h{font-size:16px;font-weight:600;color:#0E2F4F;margin-bottom:8px}.lt ul{margin:0;padding-left:18px}.lt li{margin-bottom:8px}"
           ".lt b{color:#0E2F4F}.up{color:#2E8B57;font-weight:700}.dn{color:#C0392B;font-weight:700}.nt{color:#8A97A6}"
           ".lt .av{background:#FFF6E3;border-left:4px solid #D99A1E;padding:8px 10px;border-radius:6px;font-size:13px;margin-top:6px}</style>")
m("HTML Leitura Automática", P, "", "Resumo em texto do ano de referência, com aviso quando o período toca uma lacuna da fonte.",
  f"""VAR _ref = [Texto Ano de Referência]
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
        {VAZIO},
        {dstr(CSS_TXT)} & "<div class='lt'><div class='h'>Leitura do ano de referência</div><ul>"
            & "<li>Em <b>" & _ref & "</b>, a arrecadação federal somou <b>" & {brl("_a")} & "</b>, " & {chip("_var")} & " em relação a " & _comp & ".</li>"
            & "<li><b>" & {esc("_uf")} & "</b> respondeu por <b>" & {pct("_ufp")} & "</b> do total; as 3 maiores UFs concentram <b>" & {pct("_c3")} & "</b>.</li>"
            & "<li><b>" & {esc("_g")} & "</b> foi o maior grupo (" & {pct("_gp")} & ")"
            & IF ( ISBLANK ( _alta ), ".", "; a maior alta entre os grupos relevantes foi de <b>" & {esc("_alta")} & "</b> (" & {chip("_altav")} & ")." ) & "</li>"
            & "<li>Por base de incidência, <b>" & {esc("_b")} & "</b> lidera, com " & {pct("_bp")} & ".</li></ul>"
            & IF ( _lac > 0, "<div class='av'>⚠ O período filtrado inclui meses sem receita previdenciária no arquivo da Receita. Comparações com anos posteriores ficam distorcidas.</div>", "" )
            & CONCATENATEX (
                FILTER ( dAnomalia, dAnomalia[InicioKey] <= _r2 && dAnomalia[FimKey] >= _r1 ),
                "<div class='av'>⚠ <b>" & dAnomalia[Afeta] & "</b>: " & {esc("dAnomalia[Motivo]")} & "</div>",
                ""
            )
            & "</div>"
    )""")

# ------------------------------------------------------------ Sobre os dados
SOBRE = (
 "<style>.sb{font-family:Segoe UI,sans-serif;color:#1B2733;padding:14px 26px;font-size:14px;line-height:1.55}"
 ".sb h2{font-size:17px;color:#0E2F4F;margin:16px 0 6px;font-weight:600}.sb h2:first-child{margin-top:4px}"
 ".sb ul{margin:0;padding-left:20px}.sb li{margin-bottom:5px}.sb code{background:#EEF1F5;border-radius:4px;padding:1px 5px;font-size:13px}"
 ".sb .nm{display:flex;gap:12px;margin-top:6px}.sb .nm div{flex:1;background:#F4F7FB;border-radius:10px;padding:10px 14px}"
 ".sb .nm b{display:block;font-size:22px;color:#0E2F4F}.sb .nm span{font-size:12px;color:#5B6B7D}</style>"
 "<div class='sb'><h2>De onde vêm os dados</h2><ul>"
 "<li>Arquivo público <b>Arrecadação por Estado</b> da Receita Federal (dados abertos), com valores mensais por UF desde janeiro de 2000.</li>"
 "<li>Valores <b>nominais em reais</b> (sem correção pela inflação), como publicados pela Receita.</li>"
 "<li>Toda segunda-feira um <b>GitHub Actions</b> roda o pipeline Python: baixa o CSV, valida e grava as tabelas tratadas em Parquet (silver) no repositório público, de onde este relatório lê.</li></ul>"
 "<h2>O que o tratamento corrige</h2><ul>"
 "<li><b>Cinco formatos de número</b> no mesmo arquivo. Em 2001 e 2002 a vírgula é separador de milhar e os zeros finais foram cortados na origem (154,75 = R$ 154.750).</li>"
 "<li><b>Colunas que se sucedem no tempo</b> (ex.: COFINS vira COFINS Financeiras + Demais em 2004) são unidas no mesmo <b>grupo</b>, para as séries não quebrarem.</li>"
 "<li>Receitas <b>administradas por outros órgãos</b> ficam separadas das administradas pela RFB.</li>"
 "<li>Cada carga é validada: chave única, 27 UFs em todos os meses, nenhum mês faltando e totais de 2024 e 2025 dentro de 2% dos números oficiais.</li></ul>"
 "<h2>Limites conhecidos</h2><ul>"
 "<li><b>Receita previdenciária</b> não aparece no arquivo antes de ago/2005 nem de nov/2005 a dez/2012. Por isso a série dá um salto em 2013; o gráfico mensal marca esses meses em cinza.</li>"
 "<li><b>Valores negativos</b> são ajustes e reclassificações da própria Receita (concentrados em Outras Receitas Administradas, no DF). Foram mantidos para não distorcer os totais.</li>"
 "<li><b>Fev/2025 a jan/2026:</b> recolhimentos de grandes contribuintes (previdência, IRRF, Cofins, IRPJ, CSLL) foram atribuídos ao DF em vez da UF de origem. O total do Brasil não muda, mas o DF aparece maior e as outras UFs menores. As páginas avisam quando o ano de referência toca esse período.</li>"
 "<li><b>Dez/2025:</b> o arquivo por UF tem R$ 31 bi a menos que o total oficial (falta a previdência sobre o 13º salário). A diferença entra como <b>ajuste de reconciliação</b>, na linha <b>Não distribuído por UF</b>, sem alterar o valor de nenhuma UF.</li></ul>"
 "<h2>Números desta carga</h2>")
m("HTML Sobre os Dados", P, "", "Texto da página Sobre os dados, com os números da carga atual.",
  f"""VAR _linhas = CALCULATE ( [Linhas no Fato], REMOVEFILTERS () )
VAR _k1 = CALCULATE ( MIN ( fArrecadacao[DataKey] ), REMOVEFILTERS () )
VAR _k2 = [Último Mês Disponível (Key)]
VAR _neg = CALCULATE ( [Valores Negativos], REMOVEFILTERS () )
VAR _rel = CALCULATE ( [Ajustes Negativos Relevantes], REMOVEFILTERS () )
VAR _rev = [Revisões na Última Carga]
RETURN
    {dstr(SOBRE)}
        & "<div class='nm'><div><b>" & FORMAT ( _linhas, "#,0", "pt-BR" ) & "</b><span>valores mês × UF × tributo</span></div>"
        & "<div><b>" & {mes_ano('_k1')} & " a " & {mes_ano('_k2')} & "</b><span>período publicado</span></div>"
        & "<div><b>" & FORMAT ( _neg, "#,0", "pt-BR" ) & "</b><span>valores negativos (" & FORMAT ( _rel, "0", "pt-BR" ) & " ≤ −R$ 100 mi)</span></div>"
        & "<div><b>" & FORMAT ( _rev, "#,0", "pt-BR" ) & "</b><span>revisões na última carga</span></div></div>"
        & "<h2>Como atualizar</h2><ul><li>No PowerShell, na pasta do projeto: <code>python extracao\\main.py</code> (só reprocessa se a Receita publicou dados novos).</li>"
        & "<li>No Power BI: <b>Página Inicial › Atualizar</b>. " & [Texto Última Carga] & ".</li></ul></div>\"""")

CSS_QL = ("<style>.ql{font-family:Segoe UI,sans-serif;color:#1B2733;padding:10px 18px;font-size:13px}"
          ".ql .h{font-size:16px;font-weight:600;color:#0E2F4F;margin-bottom:8px}.ql table{width:100%;border-collapse:collapse}"
          ".ql td{padding:7px 4px;border-bottom:1px solid #E9EDF2;vertical-align:top}.ql td:first-child{color:#5B6B7D;width:46%}"
          ".ql b{color:#0E2F4F}.ql .ok{color:#2E8B57;font-weight:700}.ql .at{color:#B9770E;font-weight:700}</style>")
m("HTML Qualidade", P, "", "Quadro de qualidade da carga: lacunas, negativos e revisões.",
  f"""VAR _lac =
    CONCATENATEX (
        dLacuna,
        "<b>" & dLacuna[Grupo] & "</b>: " & {mes_ano('dLacuna[InicioKey]')} & " a " & {mes_ano('dLacuna[FimKey]')},
        "<br>",
        dLacuna[InicioKey], ASC
    )
VAR _anom =
    CONCATENATEX (
        dAnomalia,
        "<b>" & dAnomalia[Afeta] & "</b>: " & {mes_ano('dAnomalia[InicioKey]')} & IF ( dAnomalia[FimKey] <> dAnomalia[InicioKey], " a " & {mes_ano('dAnomalia[FimKey]')}, "" ),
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
    {dstr(CSS_QL)} & "<div class='ql'><div class='h'>Qualidade da carga</div><table>"
        & "<tr><td>Meses publicados</td><td><b>" & FORMAT ( _meses, "#,0", "pt-BR" ) & "</b> <span class='ok'>✔ sem meses faltando</span></td></tr>"
        & "<tr><td>Lacunas conhecidas da fonte</td><td>" & _lac & "</td></tr>"
        & "<tr><td>Anomalias conhecidas da fonte</td><td>" & _anom & "</td></tr>"
        & "<tr><td>Ajuste de reconciliação (Não distribuído por UF)</td><td><b>" & {brl("_aj")} & "</b> para os totais mensais baterem com os oficiais</td></tr>"
        & "<tr><td>Valores negativos (ajustes)</td><td><b>" & FORMAT ( _neg, "#,0", "pt-BR" ) & "</b>, somando " & {brl("_negv")}
        & IF ( _rel > 0, "<br><span class='at'>⚠ " & FORMAT ( _rel, "0", "pt-BR" ) & " ajustes de R$ 100 mi ou mais</span>", "" ) & "</td></tr>"
        & "<tr><td>Revisões da Receita na última carga</td><td><b>" & FORMAT ( _rev, "#,0", "pt-BR" ) & "</b>"
        & IF ( _rev > 0, " <span class='at'>valores mudaram desde a carga anterior</span>", " <span class='ok'>✔</span>" ) & "</td></tr>"
        & "<tr><td>Última carga</td><td>" & [Texto Última Carga] & "</td></tr></table></div>\"""")
