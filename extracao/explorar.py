"""Exploração do CSV de arrecadação por estado (Aula 2). Não faz parte do pipeline."""
from pathlib import Path

import numpy as np
import pandas as pd
from clientes_api import ultimo_arquivo_bronze
from transformacoes import transformar

# Monta o caminho a partir da pasta do próprio script (funciona de qualquer lugar)
RAIZ = Path(__file__).resolve().parent.parent
ARQUIVO = RAIZ / "dados" / "bronze" / "arrecadacao_estado_exploracao.csv"

pd.set_option("display.width", 200)
pd.set_option("display.max_rows", 100)

# ---------------------------------------------------------------- 1) Codificação
print("=" * 70, "\n1) CODIFICAÇÃO")
bruto = ARQUIVO.read_bytes()
print("Começa com BOM UTF-8?", bruto[:3] == b"\xef\xbb\xbf")
try:
    bruto.decode("utf-8")
    ENCODING = "utf-8-sig"          # -sig remove o BOM, se existir
    print("Decodificou como UTF-8 sem erro -> usar 'utf-8-sig'")
except UnicodeDecodeError as erro:
    ENCODING = "cp1252"
    print(f"NÃO é UTF-8 ({erro.reason} na posição {erro.start}) -> usar 'cp1252'")

# ---------------------------------------------------------------- 2) Leitura e formato
print("=" * 70, "\n2) LEITURA")
df = pd.read_csv(ARQUIVO, sep=";", encoding=ENCODING)
print("Linhas x colunas:", df.shape)
print("\nTipos das colunas (quantas de cada):")
print(df.dtypes.value_counts())
print("\nColunas de chave:", list(df.columns[:3]))

# ---------------------------------------------------------------- 3) Chaves
print("=" * 70, "\n3) CHAVES")
print("UFs distintas:", df["UF"].nunique(), sorted(df["UF"].unique()))
print("Meses distintos:", list(df["Mês"].unique()))
print("Linhas por ano (esperado 324):")
print(df.groupby("Ano").size().to_string())
ultimo_ano = df["Ano"].max()
print("Meses do último ano:", list(df.loc[df["Ano"] == ultimo_ano, "Mês"].unique()))
duplicadas = df.duplicated(subset=["Ano", "Mês", "UF"]).sum()
print("Linhas duplicadas em (Ano, Mês, UF):", duplicadas)

# ---------------------------------------------------------------- 4) Vida de cada coluna
print("=" * 70, "\n4) PERÍODO EM QUE CADA TRIBUTO TEM DADOS")
tributos = df.columns[3:]
vida = pd.DataFrame(
    {
        "primeiro_ano": [df.loc[df[c].notna(), "Ano"].min() for c in tributos],
        "ultimo_ano": [df.loc[df[c].notna(), "Ano"].max() for c in tributos],
        "linhas_preenchidas": [df[c].notna().sum() for c in tributos],
    },
    index=tributos,
)
print(vida.to_string())

# ---------------------------------------------------------------- 5) Valores que não são números
print("=" * 70, "\n5) VALORES QUE IMPEDEM A CONVERSÃO PARA NÚMERO")
for c in tributos:
    convertido = pd.to_numeric(df[c], errors="coerce")   # o que não converte vira NaN
    problema = df[c].notna() & convertido.isna()          # tinha valor, mas não converteu
    if problema.any():
        exemplos = list(df.loc[problema, c].unique()[:4])
        primeira = df.loc[problema, ["Ano", "Mês"]].iloc[0].tolist()
        print(f"{c[:40]:40} | {problema.sum():5} valores | 1º em {primeira} | ex.: {exemplos}")

# ---------------------------------------------------------------- 6) Receita previdenciária mês a mês
print("=" * 70, "\n6) RECEITA PREVIDENCIÁRIA: UFs COM DADOS EM CADA MÊS")
prev = ["RECEITA PREVIDENCIÁRIA", "RECEITA PREVIDENCIÁRIA - PRÓPRIA", "RECEITA PREVIDENCIÁRIA - DEMAIS"]
contagem = df.groupby(["Ano", "Mês"], sort=False)[prev].count()   # count() ignora vazios
contagem.columns = ["TOTAL", "PRÓPRIA", "DEMAIS"]
contagem = contagem.query("Ano >= 2005 and Ano <= 2018")
print(contagem[contagem.sum(axis=1) > 0].to_string())

ambos = df[prev[0]].notna() & (df[prev[1]].notna() | df[prev[2]].notna())
print("\nLinhas com TOTAL e DETALHE preenchidos ao mesmo tempo:", ambos.sum())

# ---------------------------------------------------------------- 7) Formato dos números por ano
print("=" * 70, "\n7) FORMATO DOS NÚMEROS POR ANO")
# Relê TUDO como texto: na investigação, não deixamos o pandas "ajudar" convertendo nada
df_txt = pd.read_csv(ARQUIVO, sep=";", encoding=ENCODING, dtype=str)

# De largo para longo: uma linha por (Ano, Mês, UF, Tributo) - o "Desfazer dinamização" do Power Query
longo = df_txt.melt(id_vars=["Ano", "Mês", "UF"], var_name="Tributo", value_name="Valor")
longo = longo.dropna(subset=["Valor"])
v = longo["Valor"].str.strip()

def casa(padrao):
    return v.str.fullmatch(padrao)

inteiro = casa(r"-?\d+")
milhar_virg = casa(r"-?\d{1,3}(?:,\d{3})+")      # 1,234 / 12,345,678
decimal_virg = casa(r"-?\d+,\d{1,4}")           # 1234,5 / 1234,56 / 1,234
milhar_pto = casa(r"-?\d{1,3}(?:\.\d{3})+")     # 1.234 / 12.345.678
decimal_pto = casa(r"-?\d+\.\d{1,4}")           # 1234.5 / 1.234

longo["Formato"] = np.select(
    [inteiro, milhar_virg & decimal_virg, milhar_virg, decimal_virg,
     milhar_pto & decimal_pto, milhar_pto, decimal_pto],
    ["inteiro", "AMBÍGUO x,xxx", "milhar vírgula", "decimal vírgula",
     "AMBÍGUO x.xxx", "milhar ponto", "decimal ponto"],
    default="OUTRO",
)

print(pd.crosstab(longo["Ano"], longo["Formato"]).to_string())
outros = longo.loc[longo["Formato"] == "OUTRO", "Valor"].unique()[:10]
print("\nExemplos de OUTRO:", list(outros))

# ---------------------------------------------------------------- 8) Zoom nas exceções
print("=" * 70, "\n8) ZOOM NAS EXCEÇÕES")

# 8a) 2001 e 2002: o formato muda por mês?
for ano in ["2001", "2002"]:
    sub = longo[longo["Ano"] == ano]
    print(f"\n--- {ano}: Mês x Formato")
    tabela = pd.crosstab(sub["Mês"], sub["Formato"]).reindex(sub["Mês"].unique())
    print(tabela.to_string())
    print(f"\n--- {ano}: exemplos de 'decimal vírgula'")
    print(sub.loc[sub["Formato"] == "decimal vírgula", ["Mês", "UF", "Tributo", "Valor"]].head(8).to_string())

# 8b) 2023 e 2024: os valores com ponto e os 'OUTRO'
print("\n--- Valores com ponto e formato desconhecido")
excecoes = longo[longo["Formato"].isin(["milhar ponto", "AMBÍGUO x.xxx", "OUTRO"])]
print(excecoes.groupby(["Ano", "Mês", "Tributo", "Formato"]).size().to_string())
print("\nAmostra:")
print(excecoes[["Ano", "Mês", "UF", "Tributo", "Valor"]].head(15).to_string())

# ---------------------------------------------------------------- 9) Testando as hipóteses
print("=" * 70, "\n9) TESTANDO AS HIPÓTESES")

# 9a) Os decimais de 2001-2002: quantas casas e qual o maior valor?
d0102 = longo[longo["Ano"].isin(["2001", "2002"]) & (longo["Formato"] == "decimal vírgula")]
partes = d0102["Valor"].str.split(",")
print("Casas decimais (quantos valores com cada):")
print(partes.str[1].str.len().value_counts().to_string())
print("Maior parte inteira entre os decimais:", partes.str[0].astype(int).max())

# 9b) Teste de continuidade: converte 2001-2002 pela hipótese e compara com 2000/2003
sub = longo[longo["Ano"].isin(["2001", "2002"])].copy()
eh_milhar = sub["Formato"].isin(["milhar vírgula", "AMBÍGUO x,xxx"])
sub["Num"] = pd.to_numeric(
    np.where(eh_milhar,
             sub["Valor"].str.replace(",", "", regex=False),     # milhar: tira a vírgula
             sub["Valor"].str.replace(",", ".", regex=False))    # decimal: vírgula vira ponto
)

ref = longo[longo["Ano"].isin(["2000", "2003"])].copy()
ref["Num"] = pd.to_numeric(ref["Valor"])
media_ref = ref.groupby(["UF", "Tributo"])["Num"].mean().rename("MediaRef")

sub = sub.join(media_ref, on=["UF", "Tributo"])
sub = sub[sub["MediaRef"] > 0]
sub["Razao"] = sub["Num"] / sub["MediaRef"]

for formato in ["AMBÍGUO x,xxx", "milhar vírgula", "decimal vírgula", "inteiro"]:
    r = sub.loc[sub["Formato"] == formato, "Razao"]
    print(f"\n--- Razão valor / média 2000-2003 | {formato} ({len(r)} valores)")
    print(r.describe(percentiles=[0.05, 0.5, 0.95]).round(3).to_string())

print("\nOs 10 'decimal vírgula' com MENOR razão:")
cols = ["Ano", "Mês", "UF", "Tributo", "Valor", "MediaRef", "Razao"]
print(sub[sub["Formato"] == "decimal vírgula"].nsmallest(10, "Razao")[cols].round(4).to_string())

# 9c) Os 2 valores 'OUTRO' de 2024
print("\n--- Valores 'OUTRO':")
print(longo.loc[longo["Formato"] == "OUTRO", ["Ano", "Mês", "UF", "Tributo", "Valor"]].to_string())

# 9d) Os 3 ambíguos com ponto de jun/2023, ao lado de maio e julho
print("\n--- Ambíguos de jun/2023 e os mesmos UF/Tributo em mai e jul/2023:")
amb23 = longo[longo["Formato"] == "AMBÍGUO x.xxx"][["UF", "Tributo"]]
viz = longo[(longo["Ano"] == "2023") & longo["Mês"].isin(["Maio", "Junho", "Julho"])]
print(viz.merge(amb23, on=["UF", "Tributo"])[["UF", "Tributo", "Mês", "Valor"]].to_string())

# ---------------------------------------------------------------- 10) Protótipo da conversão
print("=" * 70, "\n10) PROTÓTIPO DA CONVERSÃO")

ANOS_VIRGULA_MILHAR = {"2001", "2002"}


def converter_valores(valor: pd.Series, ano: pd.Series) -> pd.Series:
    """Converte os textos do CSV da Receita em número, aplicando as regras R1 a R5."""
    v = valor.str.strip()
    tem_ponto = v.str.contains(".", regex=False)
    tem_virgula = v.str.contains(",", regex=False)
    periodo_milhar = ano.isin(ANOS_VIRGULA_MILHAR)

    r1 = tem_ponto & tem_virgula                      # 226.708.856,85
    r2 = tem_ponto & ~tem_virgula                     # 12.560.088
    r3 = tem_virgula & ~tem_ponto & periodo_milhar    # 154,75 (2001-2002)
    r4 = tem_virgula & ~tem_ponto & ~periodo_milhar   # 51856,78

    texto = v.copy()
    texto.loc[r1] = v[r1].str.replace(".", "", regex=False).str.replace(",", ".", regex=False)
    texto.loc[r2] = v[r2].str.replace(".", "", regex=False)
    texto.loc[r3] = (
        v[r3]
        .str.replace(r",(\d{1,2})$", lambda m: "," + m.group(1).ljust(3, "0"), regex=True)
        .str.replace(",", "", regex=False)
    )
    texto.loc[r4] = v[r4].str.replace(",", ".", regex=False)
    return pd.to_numeric(texto, errors="raise")       # se algo não converter, PARA tudo


longo["Num"] = converter_valores(longo["Valor"], longo["Ano"])

# Teste de continuidade de novo, agora com a regra final
teste = longo[longo["Ano"].isin(["2001", "2002"])].join(media_ref, on=["UF", "Tributo"])
teste = teste[teste["MediaRef"] > 0].copy()
teste["Razao"] = teste["Num"] / teste["MediaRef"]
print("Razão valor / média 2000-2003, por formato ORIGINAL:")
print(teste.groupby("Formato")["Razao"].describe(percentiles=[0.05, 0.5, 0.95]).round(3).to_string())

# Caça aos inteiros suspeitos (o caso raro do '975.000' que virou '975')
suspeitos = teste[(teste["Formato"] == "inteiro") & (teste["Num"] > 0) & (teste["Razao"] < 0.01)]
print(f"\nInteiros não-zero com razão < 0,01 em 2001-2002: {len(suspeitos)}")
print(suspeitos[["Ano", "Mês", "UF", "Tributo", "Valor", "MediaRef", "Razao"]].head(10).round(4).to_string())

# A prova final: total anual (R$ bilhões)
print("\nTotal arrecadado por ano (R$ bilhões, todas as colunas):")
print((longo.groupby("Ano")["Num"].sum() / 1e9).round(1).to_string())

# ---------------------------------------------------------------- 11) Controle dos inteiros suspeitos
print("=" * 70, "\n11) VALORES MINÚSCULOS: ANOS SUSPEITOS x ANOS LIMPOS")


def taxa_minusculos(dados: pd.DataFrame) -> str:
    d = dados.join(media_ref, on=["UF", "Tributo"])
    d = d[d["MediaRef"] > 0]
    minusculos = (d["Num"] > 0) & (d["Num"] / d["MediaRef"] < 0.01)
    return f"{minusculos.sum()} de {len(d)} valores ({minusculos.mean():.2%})"


print("2000 + 2003 (limpos):  ", taxa_minusculos(longo[longo["Ano"].isin(["2000", "2003"])]))
print("2001 + 2002 (suspeitos):", taxa_minusculos(longo[longo["Ano"].isin(["2001", "2002"])]))

# ---------------------------------------------------------------- 12) Valores negativos (alerta da Aula 6)
print("=" * 70, "\n12) VALORES NEGATIVOS")
tab = transformar(ultimo_arquivo_bronze().read_bytes())
neg = tab["fArrecadacao"].merge(tab["dTributo"][["CodigoTributo", "Grupo"]], on="CodigoTributo")
neg = neg[neg["Valor"] < 0].assign(Ano=lambda d: d["DataKey"] // 10000)


def resumo(grupo_por: str) -> pd.DataFrame:
    return (neg.groupby(grupo_por)["Valor"]
               .agg(qtd="count", soma_mi=lambda s: s.sum() / 1e6)
               .round(1))


print("Por grupo de tributo:")
print(resumo("Grupo").sort_values("soma_mi").to_string())
print("\nPor ano:")
print(resumo("Ano").to_string())
print("\nOs 5 mais negativos:")
print(neg.nsmallest(5, "Valor")[["DataKey", "CodigoUF", "Grupo", "Valor"]].to_string())

# ---------------------------------------------------------------- 13) Contrapartida do ajuste de dez/2013
print("=" * 70, "\n13) O AJUSTE DE DEZ/2013 NO DF: RECLASSIFICAÇÃO?")
f = tab["fArrecadacao"].merge(tab["dTributo"][["CodigoTributo", "Grupo"]], on="CodigoTributo")

df_outras = f[(f["CodigoUF"] == 53) & (f["Grupo"] == "Outras Receitas Administradas")
              & f["DataKey"].between(20130801, 20140301)]
print("DF - Outras Receitas, mês a mês (R$ bi):")
print(df_outras.groupby("DataKey")["Valor"].sum().div(1e9).round(2).to_string())

meses = [20121101, 20121201, 20131101, 20131201, 20141101, 20141201]
print("\nBrasil - total de nov e dez, três anos (R$ bi):")
print(f[f["DataKey"].isin(meses)].groupby("DataKey")["Valor"].sum().div(1e9).round(1).to_string())