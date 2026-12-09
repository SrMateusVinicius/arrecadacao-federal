"""
armazenamento.py - Grava a camada silver (Parquet) e o histórico de cargas.

Estratégia: SUBSTITUIÇÃO COMPLETA. O CSV da Receita sempre traz a série inteira
(2000 até o último mês), então cada carga reescreve a silver do zero.
Antes de gravar, compara com a carga anterior para registrar o que mudou.
"""
import logging
from datetime import datetime
from pathlib import Path

import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq

import config

log = logging.getLogger(__name__)

CHAVE_FATO = ["DataKey", "CodigoUF", "CodigoTributo"]

# Esquema explícito: tipo errado ou coluna fora de ordem -> falha AQUI, não no Power BI
ESQUEMAS = {
    "fArrecadacao": pa.schema([
        ("DataKey", pa.int32()), ("CodigoUF", pa.int32()),
        ("CodigoTributo", pa.int32()), ("Valor", pa.float64()),
    ]),
    "dTributo": pa.schema([
        ("CodigoTributo", pa.int32()), ("Tributo", pa.string()), ("Grupo", pa.string()),
        ("BaseIncidencia", pa.string()), ("AdministradaRFB", pa.bool_()),
        ("PrimeiroMesKey", pa.int32()), ("UltimoMesKey", pa.int32()), ("ColunaOrigem", pa.string()),
    ]),
    "dUF": pa.schema([
        ("CodigoUF", pa.int32()), ("SiglaUF", pa.string()), ("UF", pa.string()), ("Regiao", pa.string()),
    ]),
    "dLacuna": pa.schema([
        ("Grupo", pa.string()), ("InicioKey", pa.int32()), ("FimKey", pa.int32()), ("Motivo", pa.string()),
    ]),
    "dAnomalia": pa.schema([
        ("Codigo", pa.string()), ("InicioKey", pa.int32()), ("FimKey", pa.int32()),
        ("Afeta", pa.string()), ("Motivo", pa.string()),
    ]),
    "_controle_carga": pa.schema([
        ("DataHoraCarga", pa.timestamp("ms")), ("ArquivoBronze", pa.string()), ("Sha256", pa.string()),
        ("PrimeiroMesKey", pa.int32()), ("UltimoMesKey", pa.int32()), ("LinhasFato", pa.int32()),
        ("TotalGeralBi", pa.float64()), ("ValoresNovos", pa.int32()), ("ValoresRemovidos", pa.int32()),
        ("ValoresRevisados", pa.int32()), ("Alertas", pa.int32()),
    ]),
}


def caminho(nome: str) -> Path:
    return config.PASTA_SILVER / f"{nome}.parquet"

def ultimo_sha_carregado() -> str | None:
    """Hash do CSV usado na última carga gravada (None se nunca houve carga)."""
    arquivo = caminho("_controle_carga")
    if not arquivo.exists():
        return None
    historico = pd.read_parquet(arquivo, columns=["DataHoraCarga", "Sha256"])
    return historico.sort_values("DataHoraCarga")["Sha256"].iloc[-1]

def para_arrow(nome: str, df: pd.DataFrame) -> pa.Table:
    """Converte para Arrow conferindo colunas (nome e ordem) e tipos contra o esquema."""
    esperadas = ESQUEMAS[nome].names
    if list(df.columns) != esperadas:
        raise ValueError(f"{nome}: colunas {list(df.columns)} diferentes do esquema {esperadas}")
    return pa.Table.from_pandas(df, schema=ESQUEMAS[nome], preserve_index=False)


def comparar_com_anterior(fato_novo: pd.DataFrame) -> dict[str, int]:
    """Compara o fato novo com o que está gravado: o que entrou, saiu ou mudou."""
    arquivo = caminho("fArrecadacao")
    if not arquivo.exists():
        log.info("Primeira carga: não há silver anterior para comparar.")
        return {"ValoresNovos": len(fato_novo), "ValoresRemovidos": 0, "ValoresRevisados": 0}

    antigo = pd.read_parquet(arquivo)
    junto = antigo.merge(fato_novo, on=CHAVE_FATO, how="outer",
                         suffixes=("Antigo", "Novo"), indicator=True)
    novos = int((junto["_merge"] == "right_only").sum())
    removidos = int((junto["_merge"] == "left_only").sum())
    ambos = junto[junto["_merge"] == "both"].copy()
    ambos["Diferenca"] = ambos["ValorNovo"] - ambos["ValorAntigo"]
    revisados = ambos[ambos["Diferenca"].abs() > 0.005]          # mais de meio centavo

    log.info("Comparação com a carga anterior: %s novos, %s removidos, %s revisados",
             novos, removidos, len(revisados))
    if len(revisados):
        maiores = revisados.loc[revisados["Diferenca"].abs().sort_values(ascending=False).index].head(5)
        log.info("Maiores revisões:\n%s",
                 maiores[CHAVE_FATO + ["ValorAntigo", "ValorNovo", "Diferenca"]].to_string(index=False))
    if removidos:
        log.warning("ALERTA: %s valores da carga anterior sumiram da fonte.", removidos)
    return {"ValoresNovos": novos, "ValoresRemovidos": removidos, "ValoresRevisados": len(revisados)}


def gravar_silver(tabelas: dict[str, pd.DataFrame]) -> None:
    """Fase 1: grava todos como .tmp. Fase 2: só se TODOS deram certo, troca todos."""
    config.PASTA_SILVER.mkdir(parents=True, exist_ok=True)
    pendentes: list[tuple[Path, Path]] = []
    try:
        for nome, df in tabelas.items():
            final = caminho(nome)
            tmp = final.with_suffix(".parquet.tmp")
            pendentes.append((tmp, final))
            pq.write_table(para_arrow(nome, df), tmp, compression="snappy")
    except Exception:
        for tmp, _ in pendentes:
            tmp.unlink(missing_ok=True)                       # limpa os .tmp e repassa o erro
        raise
    for tmp, final in pendentes:
        tmp.replace(final)
        log.info("Silver gravada: %s (%s linhas)", final.name, f"{pq.read_metadata(final).num_rows:,}")


def montar_registro(arquivo_bronze: Path, sha: str, tabelas: dict[str, pd.DataFrame],
                    alertas: list[str], diferencas: dict[str, int]) -> dict:
    fato = tabelas["fArrecadacao"]
    return {
        "DataHoraCarga": datetime.now().replace(microsecond=0),
        "ArquivoBronze": arquivo_bronze.name,
        "Sha256": sha,
        "PrimeiroMesKey": int(fato["DataKey"].min()),
        "UltimoMesKey": int(fato["DataKey"].max()),
        "LinhasFato": len(fato),
        "TotalGeralBi": round(fato["Valor"].sum() / 1e9, 3),
        **diferencas,
        "Alertas": len(alertas),
    }


def registrar_controle(registro: dict) -> None:
    """Acrescenta uma linha ao histórico de cargas (_controle_carga.parquet)."""
    arquivo = caminho("_controle_carga")
    nova = pd.DataFrame([registro])
    historico = pd.concat([pd.read_parquet(arquivo), nova], ignore_index=True) if arquivo.exists() else nova
    tmp = arquivo.with_suffix(".parquet.tmp")
    pq.write_table(para_arrow("_controle_carga", historico), tmp, compression="snappy")
    tmp.replace(arquivo)
    log.info("Controle de carga: %s execuções registradas", len(historico))


if __name__ == "__main__":
    from clientes_api import sha256, ultimo_arquivo_bronze
    from transformacoes import transformar
    from validacoes import validar

    logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)s | %(message)s")
    pd.set_option("display.width", 220)

    arquivo = ultimo_arquivo_bronze()
    conteudo = arquivo.read_bytes()
    tabelas = transformar(conteudo)
    alertas = validar(tabelas)
    diferencas = comparar_com_anterior(tabelas["fArrecadacao"])     # ANTES de gravar!
    gravar_silver(tabelas)
    registrar_controle(montar_registro(arquivo, sha256(conteudo), tabelas, alertas, diferencas))

    print("\n=== Conferência: relendo o que foi gravado")
    for nome in [*tabelas, "_controle_carga"]:
        arq = caminho(nome)
        print(f"{arq.name:26} {arq.stat().st_size / 1024:8.1f} KB | {pq.read_metadata(arq).num_rows:>8,} linhas")
    print("\nHistórico de cargas:")
    print(pd.read_parquet(caminho("_controle_carga")).drop(columns="Sha256").to_string())