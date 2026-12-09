"""Gera o relatório PBIR (ArrecadacaoFederal.Report) e o arquivo .pbip."""
import json, os, shutil, sys, hashlib
sys.path.insert(0, os.path.dirname(__file__))
from layout import *

NOME = "ArrecadacaoFederal"
OUT = "out/pbip"
REP = f"{OUT}/{NOME}.Report"
DEF = f"{REP}/definition"
HTML_GUID = "htmlContent443BE3AD55E043BF878BED274D3A6855"
SCH = "https://developer.microsoft.com/json-schemas/fabric/item/report/definition"
VC = f"{SCH}/visualContainer/2.4.0/schema.json"

def lit(v): return {"expr": {"Literal": {"Value": v}}}
def s(t): return lit("'" + t.replace("'", "''") + "'")
def b(v): return lit("true" if v else "false")
def d(v): return lit(f"{v}D")
def cor(h): return {"solid": {"color": s(h)}}
def nid(*p): return hashlib.md5("/".join(p).encode()).hexdigest()[:20]

def col(tab, c): return {"Column": {"Expression": {"SourceRef": {"Entity": tab}}, "Property": c}}
def med(c): return {"Measure": {"Expression": {"SourceRef": {"Entity": "_Medidas"}}, "Property": c}}
def proj(campo, nome_exib=None):
    tab = campo["Column" if "Column" in campo else "Measure"]["Expression"]["SourceRef"]["Entity"]
    prop = campo["Column" if "Column" in campo else "Measure"]["Property"]
    p = {"field": campo, "queryRef": f"{tab}.{prop}", "nativeQueryRef": prop}
    if nome_exib: p["displayName"] = nome_exib
    return p
def qref(campo):
    k = "Column" if "Column" in campo else "Measure"
    return f"{campo[k]['Expression']['SourceRef']['Entity']}.{campo[k]['Property']}"

def titulo(texto, sub=None):
    o = {"title": [{"properties": {"show": b(True), "text": s(texto)}}]}
    if sub: o["subTitle"] = [{"properties": {"show": b(True), "text": s(sub)}}]
    return o
SEM_TITULO = {"title": [{"properties": {"show": b(False)}}], "background": [{"properties": {"show": b(False)}}],
              "border": [{"properties": {"show": b(False)}}], "dropShadow": [{"properties": {"show": b(False)}}],
              "visualHeader": [{"properties": {"show": b(False)}}]}

class Pagina:
    def __init__(self, pid, nome):
        self.pid, self.nome, self.visuais, self.z = pid, nome, [], 1000
    def add(self, nome, x, y, w, h, visual, alt=None):
        vid = nid(self.pid, nome)
        if alt:
            visual.setdefault("visualContainerObjects", {}).setdefault("general", [{"properties": {"altText": s(alt)}}])
        self.visuais.append({"$schema": VC, "name": vid,
                             "position": {"x": x, "y": y, "z": self.z, "height": h, "width": w, "tabOrder": self.z},
                             "visual": visual})
        self.z += 1000

def cartao(pid, i):
    x, y, w, h = CARTOES[pid][i]
    return x + INSET, y + INSET, w - 2 * INSET, h - 2 * INSET

def html(medida):
    return {"visualType": HTML_GUID,
            "query": {"queryState": {"content": {"projections": [proj(med(medida))]}}},
            "objects": {"contentFormatting": [{"properties": {"showRawHtml": b(False), "hyperlinks": b(False), "userSelect": b(False),
                                                              "noDataMessage": s(" ")}}]},
            "visualContainerObjects": SEM_TITULO, "drillFilterOtherVisuals": True}

def ordenar(campo, desc=True):
    return {"sort": [{"field": campo, "direction": "Descending" if desc else "Ascending"}], "isDefaultSort": True}

def grafico(tipo, papeis, tit, sub=None, objetos=None, sort=None):
    v = {"visualType": tipo, "query": {"queryState": {r: {"projections": [proj(*c) if isinstance(c, tuple) else proj(c) for c in cs]}
                                                      for r, cs in papeis.items()}},
         "objects": objetos or {}, "visualContainerObjects": titulo(tit, sub), "drillFilterOtherVisuals": True}
    if sort: v["query"]["sortDefinition"] = sort
    return v

def serie_cor(campo, h):
    return {"properties": {"fill": cor(h)}, "selector": {"metadata": qref(campo)}}

def rotulos(show=True, extra=None):
    p = {"show": b(show)}; p.update(extra or {})
    return [{"properties": p}]

# ---------------------------------------------------------------- elementos comuns
SLICERS_DEF = [("Ano", col("dCalendario", "Ano"), "Ano"), ("Região", col("dUF", "Regiao"), "Regiao"), ("Grupo de tributo", col("dTributo", "Grupo"), "Grupo")]

def comuns(p, com_filtros=True, subtitulo=None):
    for i, (pid, menu, *_r) in enumerate(PAGINAS):
        y = MENU_Y0 + i * MENU_STEP
        p.add(f"nav_{pid}", 12, y, MENU_W - 24, MENU_H, {
            "visualType": "actionButton",
            "objects": {"icon": [{"properties": {"show": b(False)}}], "outline": [{"properties": {"show": b(False)}}],
                        "fill": [{"properties": {"show": b(False)}}], "text": [{"properties": {"show": b(False)}}]},
            "visualContainerObjects": {**SEM_TITULO, "visualLink": [{"properties": {
                "show": b(True), "type": s("PageNavigation"), "navigationSection": s(pid)}}]},
            "drillFilterOtherVisuals": True}, alt=f"Ir para a página {menu}")
    if com_filtros:
        for (x, y, w, h), (rot, campo, grupo) in zip(SLICERS, SLICERS_DEF):
            p.add(f"filtro_{grupo}", x, y, w, h, {
                "visualType": "slicer",
                "query": {"queryState": {"Values": {"projections": [proj(campo, rot)]}}},
                "objects": {"data": [{"properties": {"mode": s("Dropdown")}}],
                            "selection": [{"properties": {"strictSingleSelect": b(False), "selectAllCheckboxEnabled": b(True)}}],
                            "header": [{"properties": {"show": b(True), "text": s(rot)}}]},
                "visualContainerObjects": {"title": [{"properties": {"show": b(False)}}]},
                "syncGroup": {"groupName": f"Sync{grupo}", "fieldChanges": True, "filterChanges": True},
                "drillFilterOtherVisuals": True}, alt=f"Filtro de {rot}")
    if subtitulo:
        p.add("subtitulo", X0, Y_HEADER_SUB, 896, 34, html(subtitulo))

# ---------------------------------------------------------------- páginas
ANO, MES_ABREV, DATA = col("dCalendario", "Ano"), col("dCalendario", "MesAbrev"), col("dCalendario", "Data")
GRUPO, BASE, TRIB = col("dTributo", "Grupo"), col("dTributo", "BaseIncidencia"), col("dTributo", "Tributo")
SIGLA, UFN, REGIAO = col("dUF", "SiglaUF"), col("dUF", "UF"), col("dUF", "Regiao")
KPI = (X0, Y_KPI, X1 - X0, H_KPI)

def pg_visao():
    p = Pagina("pgVisaoGeral", "Visão geral"); comuns(p, subtitulo="HTML Subtítulo Ano Ref")
    p.add("kpis", *KPI, html("HTML KPIs Visão Geral"))
    a, v = med("Arrecadação (R$ bi)"), med("Variação % vs Ano Anterior")
    p.add("anual", *cartao(p.pid, 0), grafico("lineClusteredColumnComboChart", {"Category": [ANO], "Y": [a], "Y2": [v]},
        "Arrecadação por ano (R$ bi) e variação sobre o ano anterior",
        "2013: salto pela volta da receita previdenciária ao arquivo · ano incompleto compara os mesmos meses",
        {"dataPoint": [serie_cor(a, CORES["azul"]), serie_cor(v, CORES["dourado"])],
         "lineStyles": [{"properties": {"strokeWidth": lit("3L"), "showMarker": b(True)}}],
         "legend": [{"properties": {"show": b(True), "position": s("Top")}}],
         "categoryAxis": [{"properties": {"concatenateLabels": b(False)}}]},
        ordenar(ANO, False)))
    p.add("bases", *cartao(p.pid, 1), grafico("donutChart", {"Category": [BASE], "Y": [med("Arrecadação Ano Ref (R$ bi)")]},
        "Composição por base de incidência", "Ano de referência · R$ bi",
        {"legend": [{"properties": {"show": b(True), "position": s("Right")}}],
         "labels": rotulos(True, {"labelStyle": s("Percent of total")})}, ordenar(med("Arrecadação Ano Ref (R$ bi)"))))
    p.add("grupos", *cartao(p.pid, 2), grafico("clusteredBarChart", {"Category": [GRUPO], "Y": [med("Arrecadação Ano Ref (R$ bi)")]},
        "Grupos de tributos (R$ bi)", "Ano de referência",
        {"labels": rotulos(), "dataPoint": [serie_cor(med("Arrecadação Ano Ref (R$ bi)"), CORES["azul"])]},
        ordenar(med("Arrecadação Ano Ref (R$ bi)"))))
    t10 = med("Arrecadação Ano Ref Top 10 UF (R$ bi)")
    p.add("ufs", *cartao(p.pid, 3), grafico("clusteredBarChart", {"Category": [SIGLA], "Y": [t10]},
        "10 maiores UFs (R$ bi)", "Ano de referência",
        {"labels": rotulos(), "dataPoint": [serie_cor(t10, CORES["teal"])]}, ordenar(t10)))
    p.add("leitura", *cartao(p.pid, 4), html("HTML Leitura Automática"))
    return p

def pg_tributos():
    p = Pagina("pgTributos", "Tributos"); comuns(p, subtitulo="HTML Subtítulo Ano Ref")
    p.add("kpis", *KPI, html("HTML KPIs Tributos"))
    vals = [(med("Arrecadação Ano Ref (R$ bi)"), "R$ bi"), (med("Arrecadação Ano Anterior Ref (R$ bi)"), "Ano anterior (R$ bi)"),
            (med("Variação % Ano Ref"), "Variação"), (med("% Participação Tributo Ano Ref"), "% do total")]
    p.add("matriz", *cartao(p.pid, 0), grafico("pivotTable", {"Rows": [BASE, GRUPO, TRIB], "Values": vals},
        "Tributos por base de incidência", "Ano de referência x mesmos meses do ano anterior · use + para abrir grupos e tributos",
        {"rowHeaders": [{"properties": {"wordWrap": b(False)}}], "columnHeaders": [{"properties": {"wordWrap": b(True)}}],
         "values": [{"properties": {"fontColor": cor(CORES["texto"])}, "selector": {"metadata": qref(med("Variação % Ano Ref"))}}]},
        ordenar(med("Arrecadação Ano Ref (R$ bi)"))))
    a = med("Arrecadação (R$ bi)")
    p.add("composicao", *cartao(p.pid, 1), grafico("hundredPercentStackedColumnChart", {"Category": [ANO], "Series": [BASE], "Y": [a]},
        "Composição por base ao longo do tempo (%)", "Até 2012 a folha de pagamento aparece menor porque falta a receita previdenciária na fonte",
        {"legend": [{"properties": {"show": b(True), "position": s("Top")}}]}, ordenar(ANO, False)))
    v = med("Variação % Ano Ref (grupos >= 1%)")
    p.add("variacao", *cartao(p.pid, 2), grafico("clusteredBarChart", {"Category": [GRUPO], "Y": [v]},
        "Variação por grupo de tributos", "Ano de referência x mesmos meses do ano anterior · grupos com 1% ou mais do total",
        {"labels": rotulos(),
         "dataPoint": [{"properties": {"fill": {"solid": {"color": {"expr": med("Cor Variação")}}}},
                        "selector": {"data": [{"dataViewWildcard": {"matchingOption": 1}}]}}]},
        ordenar(v)))
    return p

def pg_estados():
    p = Pagina("pgEstados", "Estados"); comuns(p, subtitulo="HTML Subtítulo Ano Ref")
    p.add("kpis", *KPI, html("HTML KPIs Estados"))
    p.add("mapa", *cartao(p.pid, 0), html("HTML Mapa UF"))
    a = med("Arrecadação Ano Ref (R$ bi)")
    p.add("regioes", *cartao(p.pid, 1), grafico("clusteredColumnChart", {"Category": [REGIAO], "Y": [a]},
        "Arrecadação por região (R$ bi)", "Ano de referência",
        {"labels": rotulos(), "dataPoint": [serie_cor(a, CORES["azul"])]}, ordenar(a)))
    vals = [(a, "R$ bi"), (med("Variação % Ano Ref"), "Variação"), (med("% Participação UF Ano Ref"), "% do Brasil"), (med("Ranking UF Ano Ref"), "Posição")]
    p.add("matriz", *cartao(p.pid, 2), grafico("pivotTable", {"Rows": [REGIAO, UFN], "Values": vals},
        "Regiões e UFs", "Ano de referência · use + para abrir as UFs", None, ordenar(a)))
    return p

def pg_serie():
    p = Pagina("pgSerie", "Série histórica"); comuns(p, subtitulo="HTML Subtítulo Série")
    p.add("kpis", *KPI, html("HTML KPIs Série"))
    fx, a, mm = med("Faixa Lacuna (R$ bi)"), med("Arrecadação (R$ bi)"), med("Média Móvel 12M (R$ bi)")
    p.add("mensal", *cartao(p.pid, 0), grafico("lineClusteredColumnComboChart",
        {"Category": [(DATA, "Mês")], "Y": [(fx, "Lacuna da fonte")], "Y2": [(a, "Arrecadação mensal"), (mm, "Média móvel 12 meses")]},
        "Arrecadação mensal (R$ bi) e média móvel de 12 meses",
        "Faixa cinza: meses sem receita previdenciária no arquivo da Receita",
        {"dataPoint": [serie_cor(fx, CORES["lacuna"]), serie_cor(a, "#8DB3DB"), serie_cor(mm, CORES["marinho"])],
         "lineStyles": [{"properties": {"strokeWidth": lit("2L"), "showMarker": b(False)}},
                        {"properties": {"strokeWidth": lit("3L")}, "selector": {"metadata": qref(mm)}}],
         "categoryAxis": [{"properties": {"axisType": s("Continuous")}}],
         "legend": [{"properties": {"show": b(True), "position": s("Top")}}],
         "valueAxis": [{"properties": {"secShow": b(False), "alignZeros": b(True)}}]},
        ordenar(DATA, False)))
    p.add("calor", *cartao(p.pid, 1), html("HTML Mapa de Calor"))
    idx = med("Índice Sazonal Médio")
    p.add("sazonal", *cartao(p.pid, 2), grafico("clusteredColumnChart", {"Category": [(MES_ABREV, "Mês")], "Y": [(idx, "Índice médio")]},
        "Sazonalidade: índice médio por mês", "1,00 = mês médio do ano · anos completos do filtro",
        {"labels": rotulos(True, {"labelDisplayUnits": d(1), "labelPrecision": lit("2L")}),
         "dataPoint": [serie_cor(idx, CORES["dourado"])]}, ordenar(MES_ABREV, False)))
    return p

def pg_sobre():
    p = Pagina("pgSobre", "Sobre os dados"); comuns(p, com_filtros=False)
    p.add("texto", *cartao(p.pid, 0), html("HTML Sobre os Dados"))
    cols = [(col("_ControleCarga", c), n) for c, n in [("DataHoraCarga", "Carga"), ("UltimoMesKey", "Último mês"), ("LinhasFato", "Linhas"),
            ("ValoresNovos", "Novos"), ("ValoresRevisados", "Revisados"), ("ValoresRemovidos", "Removidos"), ("Alertas", "Alertas")]]
    p.add("cargas", *cartao(p.pid, 1), grafico("tableEx", {"Values": cols}, "Histórico de cargas do pipeline",
        "Uma linha por execução de main.py que gravou a silver", None, ordenar(col("_ControleCarga", "DataHoraCarga"))))
    p.add("qualidade", *cartao(p.pid, 2), html("HTML Qualidade"))
    return p

# ---------------------------------------------------------------- gravação
def w(caminho, obj):
    os.makedirs(os.path.dirname(caminho), exist_ok=True)
    with open(caminho, "w", encoding="utf-8", newline="\n") as f:
        json.dump(obj, f, ensure_ascii=False, indent=2)

def main():
    if os.path.exists(REP): shutil.rmtree(REP)
    paginas = [pg_visao(), pg_tributos(), pg_estados(), pg_serie(), pg_sobre()]
    fundos = {p.pid: f"Fundo_{p.pid[2:]}.png" for p in paginas}
    for p in paginas:
        w(f"{DEF}/pages/{p.pid}/page.json", {
            "$schema": f"{SCH}/page/2.0.0/schema.json", "name": p.pid, "displayName": p.nome, "displayOption": "FitToPage",
            "height": H, "width": W,
            "objects": {"background": [{"properties": {
                            "image": {"image": {"name": s(fundos[p.pid]),
                                                "url": {"expr": {"ResourcePackageItem": {"PackageName": "RegisteredResources", "PackageType": 1, "ItemName": fundos[p.pid]}}},
                                                "scaling": s("Fit")}},
                            "transparency": d(0)}}],
                        "outspace": [{"properties": {"color": cor(CORES["fundo"])}}]}})
        for v in p.visuais:
            w(f"{DEF}/pages/{p.pid}/visuals/{v['name']}/visual.json", v)
    w(f"{DEF}/pages/pages.json", {"$schema": f"{SCH}/pagesMetadata/1.0.0/schema.json",
                                  "pageOrder": [p.pid for p in paginas], "activePageName": paginas[0].pid})
    w(f"{DEF}/version.json", {"$schema": f"{SCH}/versionMetadata/1.0.0/schema.json", "version": "2.0.0"})
    itens = [{"name": "Tema_Arrecadacao.json", "path": "Tema_Arrecadacao.json", "type": "CustomTheme"}] + \
            [{"name": f, "path": f, "type": "Image"} for f in fundos.values()]
    w(f"{DEF}/report.json", {
        "$schema": f"{SCH}/report/3.0.0/schema.json",
        "themeCollection": {
            "baseTheme": {"name": "CY24SU10", "reportVersionAtImport": {"visual": "1.8.80", "report": "2.0.80", "page": "1.3.80"}, "type": "SharedResources"},
            "customTheme": {"name": "Tema_Arrecadacao.json", "reportVersionAtImport": {"visual": "1.8.80", "report": "2.0.80", "page": "1.3.80"}, "type": "RegisteredResources"}},
        "objects": {"section": [{"properties": {"verticalAlignment": s("Top")}}]},
        "publicCustomVisuals": [HTML_GUID],
        "resourcePackages": [
            {"name": "SharedResources", "type": "SharedResources", "items": [{"name": "CY24SU10", "path": "BaseThemes/CY24SU10.json", "type": "BaseTheme"}]},
            {"name": "RegisteredResources", "type": "RegisteredResources", "items": itens}],
        "settings": {"useStylableVisualContainerHeader": True, "exportDataMode": "AllowSummarized",
                     "defaultDrillFilterOtherVisuals": True, "allowChangeFilterTypes": True, "useEnhancedTooltips": True}})
    reg = f"{REP}/StaticResources/RegisteredResources"; os.makedirs(reg, exist_ok=True)
    for f in ["Tema_Arrecadacao.json", *fundos.values()]: shutil.copy(f"out/assets/{f}", f"{reg}/{f}")
    base = f"{REP}/StaticResources/SharedResources/BaseThemes"; os.makedirs(base, exist_ok=True)
    shutil.copy("out/assets/CY24SU10.json", f"{base}/CY24SU10.json")
    w(f"{REP}/definition.pbir", {"$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definitionProperties/2.0.0/schema.json",
                                "version": "4.0", "datasetReference": {"byPath": {"path": f"../{NOME}.SemanticModel"}}})
    w(f"{OUT}/{NOME}.pbip", {"$schema": "https://developer.microsoft.com/json-schemas/fabric/pbip/pbipProperties/1.0.0/schema.json",
                             "version": "1.0", "artifacts": [{"report": {"path": f"{NOME}.Report"}}], "settings": {"enableAutoRecovery": True}})
    print("páginas:", len(paginas), "| visuais:", sum(len(p.visuais) for p in paginas))

if __name__ == "__main__":
    main()
