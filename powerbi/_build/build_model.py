"""Gera o modelo semântico em TMDL (ArrecadacaoFederal.SemanticModel)."""
import json, os, sys, uuid
sys.path.insert(0, os.path.dirname(__file__))
import medidas, medidas_html  # noqa: F401  (medidas_html registra as medidas HTML em medidas.M)
from medidas import M

NOME = "ArrecadacaoFederal"
RAIZ = f"out/pbip/{NOME}.SemanticModel"
DEF = f"{RAIZ}/definition"
CAMINHO_PADRAO = "SrMateusVinicius/arrecadacao-federal/main/dados/silver/"

def tag(*partes):
    return str(uuid.uuid5(uuid.NAMESPACE_URL, "arrecadacao/" + "/".join(partes)))

def q(nome):
    """Nome TMDL: aspas simples se tiver caractere especial."""
    import re
    return nome if re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", nome) else "'" + nome.replace("'", "''") + "'"

def indent(texto, n):
    return "\n".join(("\t" * n + l) if l.strip() else "" for l in texto.splitlines())

# ---------------------------------------------------------------- Tabelas
# coluna: (nome, tipo TMDL, formato, oculta, sortBy, descrição, summarizeBy)
TABELAS = {
    "fArrecadacao": dict(
        desc="Fato: arrecadação mensal por UF e tributo (R$ nominais). Origem: dados/silver/fArrecadacao.parquet.",
        cols=[("DataKey", "int64", "0", True, None, "Primeiro dia do mês, AAAAMMDD. Liga com dCalendario.", "none"),
              ("CodigoUF", "int64", "0", True, None, "Código IBGE da UF. Liga com dUF.", "none"),
              ("CodigoTributo", "int64", "0", True, None, "Código do tributo. Liga com dTributo.", "none"),
              ("Valor", "double", "#,0.00", True, None, "Valor arrecadado em R$ (pode ser negativo em ajustes da fonte). Use a medida [Arrecadação].", "sum")],
        m=r'''let
    Fonte = Parquet.Document(Binary.Buffer(Web.Contents("https://raw.githubusercontent.com/", [RelativePath = pCaminhoSilver & "fArrecadacao.parquet"]))),
    Tipos = Table.TransformColumnTypes(Fonte, {{"DataKey", Int64.Type}, {"CodigoUF", Int64.Type}, {"CodigoTributo", Int64.Type}, {"Valor", type number}})
in
    Tipos'''),
    "dTributo": dict(
        desc="Dimensão: os 42 tributos do arquivo da Receita, agrupados em grupos (séries contínuas) e bases de incidência, mais o tributo 99 'Ajuste de reconciliação'.",
        cols=[("CodigoTributo", "int64", "0", True, None, "Chave do tributo.", "none"),
              ("Tributo", "string", None, False, None, "Nome de exibição do tributo (coluna original do CSV).", "none"),
              ("Grupo", "string", None, False, None, "Grupo que une colunas sucessivas no tempo (ex.: COFINS + COFINS Demais/Financeiras).", "none"),
              ("BaseIncidencia", "string", None, False, None, "Base de incidência: Renda e Lucro, Produção e Consumo, Folha de Pagamento etc.", "none"),
              ("AdministradaRFB", "boolean", None, False, None, "Verdadeiro para receitas administradas pela Receita Federal.", "none"),
              ("PrimeiroMesKey", "int64", "0", True, None, "Primeiro mês com valor (AAAAMMDD).", "none"),
              ("UltimoMesKey", "int64", "0", True, None, "Último mês com valor (AAAAMMDD).", "none"),
              ("ColunaOrigem", "string", None, False, None, "Nome exato da coluna no CSV da Receita.", "none")],
        m=r'''let
    Fonte = Parquet.Document(Binary.Buffer(Web.Contents("https://raw.githubusercontent.com/", [RelativePath = pCaminhoSilver & "dTributo.parquet"]))),
    Tipos = Table.TransformColumnTypes(Fonte, {{"CodigoTributo", Int64.Type}, {"Tributo", type text}, {"Grupo", type text}, {"BaseIncidencia", type text}, {"AdministradaRFB", type logical}, {"PrimeiroMesKey", Int64.Type}, {"UltimoMesKey", Int64.Type}, {"ColunaOrigem", type text}})
in
    Tipos'''),
    "dUF": dict(
        desc="Dimensão: 27 UFs com região, código IBGE e posição no mapa em mosaico, mais a linha de ajuste ND (Não distribuído por UF).",
        cols=[("CodigoUF", "int64", "0", True, None, "Código IBGE da UF.", "none"),
              ("SiglaUF", "string", None, False, None, "Sigla da UF.", "none"),
              ("UF", "string", None, False, None, "Nome da UF.", "none"),
              ("Regiao", "string", None, False, None, "Região geográfica.", "none"),
              ("MapaColuna", "int64", "0", True, None, "Coluna da peça no mapa em mosaico (HTML).", "none"),
              ("MapaLinha", "int64", "0", True, None, "Linha da peça no mapa em mosaico (HTML).", "none"),
              ("EhUF", "boolean", None, True, None, "Verdadeiro para as 27 UFs; falso para a linha de ajuste 'Não distribuído por UF' (ND).", "none")],
        m=r'''let
    Fonte = Parquet.Document(Binary.Buffer(Web.Contents("https://raw.githubusercontent.com/", [RelativePath = pCaminhoSilver & "dUF.parquet"]))),
    Posicoes = #table(
        type table [SiglaUF = text, MapaColuna = Int64.Type, MapaLinha = Int64.Type],
        {{"RR", 2, 0}, {"AP", 4, 0}, {"AM", 1, 1}, {"PA", 3, 1}, {"MA", 4, 1}, {"CE", 5, 1}, {"RN", 6, 1},
         {"AC", 0, 2}, {"RO", 1, 2}, {"MT", 2, 2}, {"TO", 3, 2}, {"PI", 4, 2}, {"PE", 5, 2}, {"PB", 6, 2},
         {"MS", 2, 3}, {"GO", 3, 3}, {"DF", 4, 3}, {"BA", 5, 3}, {"AL", 6, 3},
         {"SP", 3, 4}, {"MG", 4, 4}, {"ES", 5, 4}, {"SE", 6, 4}, {"PR", 2, 5}, {"RJ", 4, 5}, {"SC", 2, 6}, {"RS", 2, 7}}),
    Juntar = Table.NestedJoin(Fonte, {"SiglaUF"}, Posicoes, {"SiglaUF"}, "Pos", JoinKind.LeftOuter),
    Expandir = Table.ExpandTableColumn(Juntar, "Pos", {"MapaColuna", "MapaLinha"}),
    // UF real = tem posição no mapa; a linha de ajuste ND (Aula 10) não tem
    ComFlag = Table.AddColumn(Expandir, "EhUF", each [MapaColuna] <> null, type logical),
    Tipos = Table.TransformColumnTypes(ComFlag, {{"CodigoUF", Int64.Type}, {"SiglaUF", type text}, {"UF", type text}, {"Regiao", type text}, {"MapaColuna", Int64.Type}, {"MapaLinha", Int64.Type}})
in
    Tipos'''),
    "dCalendario": dict(
        desc="Calendário mensal contínuo, do primeiro ao último mês da fArrecadacao (gerado no Power Query, nomes de mês fixos em português).",
        cols=[("Data", "dateTime", "mmm/yyyy", False, None, "Primeiro dia do mês.", "none"),
              ("DataKey", "int64", "0", True, None, "AAAAMMDD do primeiro dia do mês.", "none"),
              ("Ano", "int64", "0", False, None, "Ano.", "none"),
              ("MesNum", "int64", "0", True, None, "Número do mês (1-12).", "none"),
              ("MesNome", "string", None, False, "MesNum", "Nome do mês.", "none"),
              ("MesAbrev", "string", None, False, "MesNum", "Mês abreviado (jan, fev...).", "none"),
              ("AnoMes", "string", None, False, "MesSequencial", "Rótulo mês/ano (jan/26).", "none"),
              ("Trimestre", "string", None, False, None, "Trimestre (T1-T4).", "none"),
              ("MesSequencial", "int64", "0", True, None, "Ano x 12 + mês: facilita janelas móveis e comparações.", "none"),
              ("EhUltimoMes", "boolean", None, True, None, "Verdadeiro no último mês com dados.", "none")],
        m=r'''let
    Fato = Parquet.Document(Binary.Buffer(Web.Contents("https://raw.githubusercontent.com/", [RelativePath = pCaminhoSilver & "fArrecadacao.parquet"]))),
    ChaveMin = List.Min(Fato[DataKey]),
    ChaveMax = List.Max(Fato[DataKey]),
    Inicio = #date(Number.IntegerDivide(ChaveMin, 10000), Number.Mod(Number.IntegerDivide(ChaveMin, 100), 100), 1),
    Fim = #date(Number.IntegerDivide(ChaveMax, 10000), Number.Mod(Number.IntegerDivide(ChaveMax, 100), 100), 1),
    Meses = List.Generate(() => Inicio, each _ <= Fim, each Date.AddMonths(_, 1)),
    Base = Table.FromList(Meses, Splitter.SplitByNothing(), {"Data"}),
    NomesMes = {"Janeiro", "Fevereiro", "Março", "Abril", "Maio", "Junho", "Julho", "Agosto", "Setembro", "Outubro", "Novembro", "Dezembro"},
    AbrevMes = {"jan", "fev", "mar", "abr", "mai", "jun", "jul", "ago", "set", "out", "nov", "dez"},
    C1 = Table.AddColumn(Base, "DataKey", each Date.Year([Data]) * 10000 + Date.Month([Data]) * 100 + 1, Int64.Type),
    C2 = Table.AddColumn(C1, "Ano", each Date.Year([Data]), Int64.Type),
    C3 = Table.AddColumn(C2, "MesNum", each Date.Month([Data]), Int64.Type),
    C4 = Table.AddColumn(C3, "MesNome", each NomesMes{[MesNum] - 1}, type text),
    C5 = Table.AddColumn(C4, "MesAbrev", each AbrevMes{[MesNum] - 1}, type text),
    C6 = Table.AddColumn(C5, "AnoMes", each AbrevMes{[MesNum] - 1} & "/" & Text.End(Text.From([Ano]), 2), type text),
    C7 = Table.AddColumn(C6, "Trimestre", each "T" & Text.From(Date.QuarterOfYear([Data])), type text),
    C8 = Table.AddColumn(C7, "MesSequencial", each [Ano] * 12 + [MesNum], Int64.Type),
    C9 = Table.AddColumn(C8, "EhUltimoMes", each [Data] = Fim, type logical),
    Tipos = Table.TransformColumnTypes(C9, {{"Data", type date}})
in
    Tipos'''),
    "dLacuna": dict(
        desc="Lacunas conhecidas da fonte (períodos em que um grupo de tributos não aparece no arquivo da Receita). Desconectada: usada pelas medidas.",
        cols=[("Grupo", "string", None, False, None, "Grupo de tributos afetado.", "none"),
              ("InicioKey", "int64", "0", False, None, "Primeiro mês da lacuna (AAAAMMDD).", "none"),
              ("FimKey", "int64", "0", False, None, "Último mês da lacuna (AAAAMMDD).", "none"),
              ("Motivo", "string", None, False, None, "Explicação da lacuna.", "none")],
        m=r'''let
    Fonte = Parquet.Document(Binary.Buffer(Web.Contents("https://raw.githubusercontent.com/", [RelativePath = pCaminhoSilver & "dLacuna.parquet"]))),
    Tipos = Table.TransformColumnTypes(Fonte, {{"Grupo", type text}, {"InicioKey", Int64.Type}, {"FimKey", Int64.Type}, {"Motivo", type text}})
in
    Tipos'''),
    "dAnomalia": dict(
        desc="Anomalias conhecidas da fonte (o dado existe, mas está distorcido). Desconectada: usada pelas medidas de aviso.",
        cols=[("Codigo", "string", None, False, None, "Código da anomalia (config.py).", "none"),
              ("InicioKey", "int64", "0", False, None, "Primeiro mês afetado (AAAAMMDD).", "none"),
              ("FimKey", "int64", "0", False, None, "Último mês afetado (AAAAMMDD).", "none"),
              ("Afeta", "string", None, False, None, "O que a anomalia distorce (ex.: Distribuição por UF).", "none"),
              ("Motivo", "string", None, False, None, "Explicação da anomalia.", "none")],
        m=r'''let
    Fonte = Parquet.Document(Binary.Buffer(Web.Contents("https://raw.githubusercontent.com/", [RelativePath = pCaminhoSilver & "dAnomalia.parquet"]))),
    Tipos = Table.TransformColumnTypes(Fonte, {{"Codigo", type text}, {"InicioKey", Int64.Type}, {"FimKey", Int64.Type}, {"Afeta", type text}, {"Motivo", type text}})
in
    Tipos'''),
    "_ControleCarga": dict(
        desc="Histórico de execuções do pipeline Python (uma linha por carga). Desconectada.",
        cols=[("DataHoraCarga", "dateTime", "dd/mm/yyyy hh:nn", False, None, "Data e hora da carga.", "none"),
              ("ArquivoBronze", "string", None, False, None, "Arquivo bruto (bronze) usado na carga.", "none"),
              ("Sha256", "string", None, True, None, "Impressão digital do arquivo bruto.", "none"),
              ("PrimeiroMesKey", "int64", "0", False, None, "Primeiro mês da carga.", "none"),
              ("UltimoMesKey", "int64", "0", False, None, "Último mês da carga.", "none"),
              ("LinhasFato", "int64", "#,0", False, None, "Linhas gravadas na fArrecadacao.", "none"),
              ("TotalGeralBi", "double", "#,0.0", False, None, "Soma de todos os valores, em R$ bi.", "none"),
              ("ValoresNovos", "int64", "#,0", False, None, "Valores que não existiam na carga anterior.", "none"),
              ("ValoresRemovidos", "int64", "#,0", False, None, "Valores que sumiram da fonte.", "none"),
              ("ValoresRevisados", "int64", "#,0", False, None, "Valores que mudaram desde a carga anterior.", "none"),
              ("Alertas", "int64", "0", False, None, "Alertas da validação.", "none")],
        m=r'''let
    Fonte = Parquet.Document(Binary.Buffer(Web.Contents("https://raw.githubusercontent.com/", [RelativePath = pCaminhoSilver & "_controle_carga.parquet"]))),
    Tipos = Table.TransformColumnTypes(Fonte, {{"DataHoraCarga", type datetime}, {"ArquivoBronze", type text}, {"Sha256", type text}, {"PrimeiroMesKey", Int64.Type}, {"UltimoMesKey", Int64.Type}, {"LinhasFato", Int64.Type}, {"TotalGeralBi", type number}, {"ValoresNovos", Int64.Type}, {"ValoresRemovidos", Int64.Type}, {"ValoresRevisados", Int64.Type}, {"Alertas", Int64.Type}})
in
    Tipos'''),
}

def tabela_tmdl(nome, t):
    L = [f"/// {t['desc']}", f"table {q(nome)}", f"\tlineageTag: {tag('t', nome)}", ""]
    for (c, tipo, fmt, oculta, sort, desc, summ) in t["cols"]:
        L.append(f"\t/// {desc}")
        L.append(f"\tcolumn {q(c)}")
        L.append(f"\t\tdataType: {tipo}")
        if fmt: L.append(f"\t\tformatString: {fmt}")
        if oculta: L.append("\t\tisHidden")
        L.append(f"\t\tlineageTag: {tag('c', nome, c)}")
        L.append(f"\t\tsummarizeBy: {summ}")
        L.append(f"\t\tsourceColumn: {c}")
        if sort: L.append(f"\t\tsortByColumn: {sort}")
        L += ["", "\t\tannotation SummarizationSetBy = Automatic", ""]
    L += [f"\tpartition {q(nome)} = m", "\t\tmode: import", "\t\tsource =", indent(t["m"], 4), "",
          "\tannotation PBI_ResultType = Table", ""]
    return "\n".join(L)

def medidas_tmdl():
    L = ["/// Tabela de medidas (todas as medidas do relatório, organizadas em pastas).", "table _Medidas",
         f"\tlineageTag: {tag('t', '_Medidas')}", ""]
    for x in M:
        L.append(f"\t/// {x['desc']}")
        expr = x["expr"]
        if "\n" in expr:
            L.append(f"\tmeasure {q(x['nome'])} =")
            L.append(indent(expr, 3))
        else:
            L.append(f"\tmeasure {q(x['nome'])} = {expr}")
        if x["fmt"]: L.append(f"\t\tformatString: {x['fmt']}")
        L.append(f"\t\tdisplayFolder: {x['pasta']}")
        L.append(f"\t\tlineageTag: {tag('m', x['nome'])}")
        L.append("")
    L += ["\tcolumn Coluna", "\t\tdataType: string", "\t\tisHidden", f"\t\tlineageTag: {tag('c', '_Medidas', 'Coluna')}",
          "\t\tsummarizeBy: none", "\t\tsourceColumn: Coluna", "", "\t\tannotation SummarizationSetBy = Automatic", "",
          "\tpartition _Medidas = m", "\t\tmode: import", "\t\tsource =", "\t\t\t\t#table(type table [Coluna = text], {})", "",
          "\tannotation PBI_ResultType = Table", ""]
    return "\n".join(L)

RELS = [("fArrecadacao", "DataKey", "dCalendario", "DataKey"),
        ("fArrecadacao", "CodigoUF", "dUF", "CodigoUF"),
        ("fArrecadacao", "CodigoTributo", "dTributo", "CodigoTributo")]

def escrever(caminho, texto):
    os.makedirs(os.path.dirname(caminho), exist_ok=True)
    with open(caminho, "w", encoding="utf-8", newline="\n") as f: f.write(texto)

def main():
    escrever(f"{RAIZ}/definition.pbism", json.dumps({
        "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/semanticModel/definitionProperties/1.0.0/schema.json",
        "version": "4.2", "settings": {}}, indent=2))
    escrever(f"{DEF}/database.tmdl", "database\n\tcompatibilityLevel: 1600\n")
    ordem = ["pCaminhoSilver"] + list(TABELAS) + ["_Medidas"]
    escrever(f"{DEF}/model.tmdl", "\n".join([
        "model Model", "\tculture: pt-BR", "\tdefaultPowerBIDataSourceVersion: powerBI_V3", "\tdiscourageImplicitMeasures",
        "\tsourceQueryCulture: pt-BR", "\tdataAccessOptions", "\t\tlegacyRedirects", "\t\treturnErrorValuesAsNull", "",
        "annotation __PBI_TimeIntelligenceEnabled = 0", "",
        f"annotation PBI_QueryOrder = {json.dumps(ordem, ensure_ascii=False)}", "",
        'annotation PBI_ProTooling = ["DevMode"]', ""] +
        [f"ref table {q(t)}" for t in list(TABELAS) + ["_Medidas"]] + [""]))
    escrever(f"{DEF}/expressions.tmdl", "\n".join([
        "/// Caminho da pasta silver dentro de raw.githubusercontent.com (usuário/repositório/branch/pasta/, termine com /).",
        f'expression pCaminhoSilver = "{CAMINHO_PADRAO}" meta [IsParameterQuery=true, Type="Text", IsParameterQueryRequired=true]',
        f"\tlineageTag: {tag('e', 'pCaminhoSilver')}", "", "\tannotation PBI_ResultType = Text", ""]))
    escrever(f"{DEF}/relationships.tmdl", "\n".join(
        sum([[f"relationship {tag('r', a, b, c, d)}", f"\tfromColumn: {q(a)}.{q(b)}", f"\ttoColumn: {q(c)}.{q(d)}", ""]
             for a, b, c, d in RELS], [])))
    for nome, t in TABELAS.items():
        escrever(f"{DEF}/tables/{nome}.tmdl", tabela_tmdl(nome, t))
    escrever(f"{DEF}/tables/_Medidas.tmdl", medidas_tmdl())
    print("medidas:", len(M), "| tabelas:", len(TABELAS) + 1)

if __name__ == "__main__":
    main()
