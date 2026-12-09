"""
transformacoes.py - Da bronze (CSV bruto) para tabelas prontas para o Power BI.

Entrada: os bytes do CSV da Receita.
Saída: fArrecadacao (fato, formato longo), dTributo e dUF (dimensões).
Toda regra aqui foi descoberta e provada na exploração (Aula 2).
"""
import io
import logging

import pandas as pd

import config

log = logging.getLogger(__name__)


class ErroTransformacao(Exception):
    """O arquivo tem algo que as regras atuais não sabem tratar."""


# ------------------------------------------------------------------ 1. Leitura
def ler_csv(conteudo: bytes) -> pd.DataFrame:
    """Lê o CSV bruto com TUDO como texto e confere o cabeçalho contra o config."""
    largo = pd.read_csv(io.BytesIO(conteudo), sep=config.SEPARADOR,
                        encoding=config.ENCODING, dtype=str)
    esperadas = set(config.COLUNAS_CHAVE) | {t[0] for t in config.TRIBUTOS}
    novas = set(largo.columns) - esperadas
    sumidas = esperadas - set(largo.columns)
    if novas or sumidas:
        raise ErroTransformacao(
            f"O layout do CSV mudou. Colunas novas: {sorted(novas)} | sumidas: {sorted(sumidas)}. "
            "Atualize TRIBUTOS no config.py."
        )
    log.info("CSV lido: %s linhas x %s colunas", *largo.shape)
    return largo


# ------------------------------------------------------------------ 2. Chaves
def converter_chaves(largo: pd.DataFrame) -> pd.DataFrame:
    """Ano vira número, Mês por extenso vira número, UF é conferida."""
    df = largo.copy()
    df["Ano"] = pd.to_numeric(df["Ano"], errors="raise").astype("int32")

    df["MesNum"] = df["Mês"].str.strip().map(config.MESES)
    if df["MesNum"].isna().any():
        desconhecidos = sorted(df.loc[df["MesNum"].isna(), "Mês"].unique())
        raise ErroTransformacao(f"Mês com nome desconhecido: {desconhecidos}")
    df["MesNum"] = df["MesNum"].astype("int32")

    df["UF"] = df["UF"].str.strip().str.upper()
    desconhecidas = set(df["UF"]) - set(config.UFS)
    if desconhecidas:
        raise ErroTransformacao(f"UF desconhecida: {sorted(desconhecidas)}")
    return df


# ------------------------------------------------------------------ 3. Valores
def converter_valores(valor: pd.Series, ano: pd.Series) -> pd.Series:
    """Converte os textos em número aplicando as regras R1 a R5 (Aula 2, bloco 10)."""
    v = valor.str.strip()
    tem_ponto = v.str.contains(".", regex=False)
    tem_virgula = v.str.contains(",", regex=False)
    periodo_milhar = ano.isin(config.ANOS_VIRGULA_MILHAR)

    r1 = tem_ponto & tem_virgula                      # 226.708.856,85
    r2 = tem_ponto & ~tem_virgula                     # 12.560.088
    r3 = tem_virgula & ~tem_ponto & periodo_milhar    # 154,75 em 2001-2002 -> 154750
    r4 = tem_virgula & ~tem_ponto & ~periodo_milhar   # 51856,78

    # Suposição vira verificação: fora de 2001-2002, "x,xxx" é lido como decimal. Avisa se aparecer.
    ambiguos = r4 & v.str.fullmatch(r"-?\d{1,3},\d{3}")
    if ambiguos.any():
        log.warning("ALERTA: %s valores no formato x,xxx fora de 2001-2002 (lidos como decimal). Ex.: %s",
                    ambiguos.sum(), list(v[ambiguos].head(3)))

    texto = v.copy()
    texto.loc[r1] = v[r1].str.replace(".", "", regex=False).str.replace(",", ".", regex=False)
    texto.loc[r2] = v[r2].str.replace(".", "", regex=False)
    texto.loc[r3] = (
        v[r3]
        .str.replace(r",(\d{1,2})$", lambda m: "," + m.group(1).ljust(3, "0"), regex=True)
        .str.replace(",", "", regex=False)
    )
    texto.loc[r4] = v[r4].str.replace(",", ".", regex=False)

    log.info("Formatos de número: R1=%s R2=%s R3=%s R4=%s inteiros=%s",
             r1.sum(), r2.sum(), r3.sum(), r4.sum(), (~tem_ponto & ~tem_virgula).sum())
    return pd.to_numeric(texto, errors="raise")       # formato desconhecido -> PARA tudo


# ------------------------------------------------------------------ 4. Formato longo
def para_formato_longo(df: pd.DataFrame) -> pd.DataFrame:
    """42 colunas de tributo viram linhas. Vazio = o tributo não existia no período."""
    colunas_tributo = [t[0] for t in config.TRIBUTOS]
    longo = df.melt(id_vars=["Ano", "MesNum", "UF"], value_vars=colunas_tributo,
                    var_name="ColunaOrigem", value_name="ValorTexto")
    total = len(longo)
    longo = longo.dropna(subset=["ValorTexto"])
    longo = longo[longo["ValorTexto"].str.strip() != ""]
    log.info("Formato longo: %s combinações, %s com valor", f"{total:,}", f"{len(longo):,}")
    return longo


# ------------------------------------------------------------------ 5. Tabelas finais
def montar_fato(longo: pd.DataFrame) -> pd.DataFrame:
    codigo_tributo = {t[0]: t[1] for t in config.TRIBUTOS}
    codigo_uf = {sigla: dados[0] for sigla, dados in config.UFS.items()}
    fato = pd.DataFrame({
        "DataKey": (longo["Ano"] * 10000 + longo["MesNum"] * 100 + 1).astype("int32"),
        "CodigoUF": longo["UF"].map(codigo_uf).astype("int32"),
        "CodigoTributo": longo["ColunaOrigem"].map(codigo_tributo).astype("int32"),
        "Valor": converter_valores(longo["ValorTexto"], longo["Ano"]).astype("float64"),
    })
    return fato.sort_values(["DataKey", "CodigoUF", "CodigoTributo"]).reset_index(drop=True)

def aplicar_ajustes(fato: pd.DataFrame) -> pd.DataFrame:
    """Opção B (Aula 10): a diferença entre o total oficial do mês e o arquivo vira uma linha 'Não distribuído'."""
    linhas = []
    for aj in config.AJUSTES_RECONCILIACAO:
        chave = int(aj["mes"].replace("-", "")) * 100 + 1
        no_arquivo = fato.loc[fato["DataKey"] == chave, "Valor"].sum()
        if no_arquivo == 0:
            log.warning("ALERTA: ajuste de %s ignorado: o mês ainda não está no arquivo.", aj["mes"])
            continue
        diferenca = aj["total_oficial"] - no_arquivo
        if abs(diferenca) / aj["total_oficial"] < config.TOLERANCIA_AJUSTE:
            log.warning("ALERTA: %s já bate com o oficial (diferença de R$ %.1f bi). Remova o ajuste do config.",
                        aj["mes"], diferenca / 1e9)
            continue
        linhas.append({"DataKey": chave, "CodigoUF": config.UF_AJUSTE["codigo"],
                       "CodigoTributo": config.TRIBUTO_AJUSTE["codigo"], "Valor": float(diferenca)})
        log.info("Ajuste de reconciliação em %s: R$ %.1f bi (oficial R$ %.1f bi x arquivo R$ %.1f bi)",
                 aj["mes"], diferenca / 1e9, aj["total_oficial"] / 1e9, no_arquivo / 1e9)
    if not linhas:
        return fato
    ajustes = pd.DataFrame(linhas).astype(
        {"DataKey": "int32", "CodigoUF": "int32", "CodigoTributo": "int32", "Valor": "float64"})
    return (pd.concat([fato, ajustes], ignore_index=True)
              .sort_values(["DataKey", "CodigoUF", "CodigoTributo"]).reset_index(drop=True))

def montar_dim_tributo(fato: pd.DataFrame) -> pd.DataFrame:
    dim = pd.DataFrame(config.TRIBUTOS, columns=[
        "ColunaOrigem", "CodigoTributo", "Tributo", "Grupo", "BaseIncidencia", "AdministradaRFB"])
    aj = config.TRIBUTO_AJUSTE
    dim = pd.concat([dim, pd.DataFrame([{
        "ColunaOrigem": "(ajuste de reconciliação)", "CodigoTributo": aj["codigo"], "Tributo": aj["nome"],
        "Grupo": aj["grupo"], "BaseIncidencia": aj["base"], "AdministradaRFB": True}])], ignore_index=True)
    vigencia = fato.groupby("CodigoTributo")["DataKey"].agg(PrimeiroMesKey="min", UltimoMesKey="max")
    dim = dim.join(vigencia, on="CodigoTributo").fillna({"PrimeiroMesKey": 0, "UltimoMesKey": 0})
    dim = dim.astype({"CodigoTributo": "int32", "AdministradaRFB": "bool",
                      "PrimeiroMesKey": "int32", "UltimoMesKey": "int32"})
    return dim[["CodigoTributo", "Tributo", "Grupo", "BaseIncidencia", "AdministradaRFB",
                "PrimeiroMesKey", "UltimoMesKey", "ColunaOrigem"]]


def montar_dim_uf() -> pd.DataFrame:
    linhas = [(cod, sigla, nome, regiao) for sigla, (cod, nome, regiao) in config.UFS.items()]
    u = config.UF_AJUSTE
    linhas.append((u["codigo"], u["sigla"], u["nome"], u["regiao"]))
    dim = pd.DataFrame(linhas, columns=["CodigoUF", "SiglaUF", "UF", "Regiao"])
    dim["CodigoUF"] = dim["CodigoUF"].astype("int32")
    return dim.sort_values("CodigoUF").reset_index(drop=True)

def montar_dim_lacuna() -> pd.DataFrame:
    """Lacunas conhecidas da fonte, para o BI exibir avisos nos gráficos."""
    linhas = [
        (lac["grupo"], int(lac["inicio"].replace("-", "")) * 100 + 1,
         int(lac["fim"].replace("-", "")) * 100 + 1, lac["motivo"])
        for lac in config.LACUNAS_CONHECIDAS
    ]
    dim = pd.DataFrame(linhas, columns=["Grupo", "InicioKey", "FimKey", "Motivo"])
    return dim.astype({"InicioKey": "int32", "FimKey": "int32"})

def montar_dim_anomalia() -> pd.DataFrame:
    """Anomalias conhecidas da fonte (dado existe, mas distorcido), para o BI exibir avisos."""
    linhas = [
        (a["codigo"], int(a["inicio"].replace("-", "")) * 100 + 1,
         int(a["fim"].replace("-", "")) * 100 + 1, a["afeta"], a["motivo"])
        for a in config.ANOMALIAS_CONHECIDAS
    ]
    dim = pd.DataFrame(linhas, columns=["Codigo", "InicioKey", "FimKey", "Afeta", "Motivo"])
    return dim.astype({"InicioKey": "int32", "FimKey": "int32"})


# ------------------------------------------------------------------ 6. Orquestração
def transformar(conteudo: bytes) -> dict[str, pd.DataFrame]:
    """Executa todas as etapas e devolve as tabelas da silver."""
    largo = ler_csv(conteudo)
    com_chaves = converter_chaves(largo)
    longo = para_formato_longo(com_chaves)
    fato = aplicar_ajustes(montar_fato(longo))
    return {
        "fArrecadacao": fato,
        "dTributo": montar_dim_tributo(fato),
        "dUF": montar_dim_uf(),
        "dLacuna": montar_dim_lacuna(),
        "dAnomalia": montar_dim_anomalia(),
    }


if __name__ == "__main__":
    from clientes_api import ultimo_arquivo_bronze

    logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)s | %(message)s")
    pd.set_option("display.width", 200)

    arquivo = ultimo_arquivo_bronze()
    print("Transformando:", arquivo.name)
    tabelas = transformar(arquivo.read_bytes())

    for nome, tabela in tabelas.items():
        print(f"\n=== {nome}: {len(tabela):,} linhas")
        print(tabela.dtypes.to_string())
        print(tabela.head(3).to_string())

    # Prova: a divisão RFB x outros órgãos bate com os números oficiais?
    fato = tabelas["fArrecadacao"].merge(
        tabelas["dTributo"][["CodigoTributo", "AdministradaRFB"]], on="CodigoTributo")
    fato["Ano"] = fato["DataKey"] // 10000
    resumo = fato.pivot_table(index="Ano", columns="AdministradaRFB", values="Valor", aggfunc="sum") / 1e9
    resumo.columns = ["Outros órgãos", "Administrada RFB"]       # False vem antes de True
    resumo["Total"] = resumo.sum(axis=1)
    print("\nR$ bilhões por ano (últimos 6):")
    print(resumo.round(1).tail(6).to_string())