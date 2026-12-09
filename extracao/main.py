"""
main.py - Executa o pipeline completo: fonte -> bronze -> silver.

Uso:
    python main.py              baixa; só reprocessa se a fonte mudou
    python main.py --forcar     reprocessa mesmo sem mudança na fonte
    python main.py --offline    não baixa: usa o último arquivo da bronze
    python main.py --verbose    log detalhado (DEBUG)

Códigos de saída: 0 ok | 1 erro inesperado | 2 dados reprovados | 3 falha na fonte/rede
"""
import argparse
import logging
import sys
import time
from contextlib import contextmanager
from datetime import datetime

import requests

import armazenamento
import clientes_api
import config
import transformacoes
import validacoes

log = logging.getLogger("pipeline")

OK, ERRO_INESPERADO, ERRO_DADOS, ERRO_FONTE = 0, 1, 2, 3


def argumentos() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Pipeline de Arrecadação Federal por UF (Receita Federal -> Parquet).")
    parser.add_argument("--offline", action="store_true", help="não baixa; usa o último arquivo da bronze")
    parser.add_argument("--forcar", action="store_true", help="reprocessa mesmo que a fonte não tenha mudado")
    parser.add_argument("--verbose", action="store_true", help="log detalhado (DEBUG)")
    return parser.parse_args()


def configurar_log(verbose: bool) -> None:
    """Uma configuração, dois destinos: a tela e o arquivo logs/extracao_AAAAMMDD.log."""
    config.PASTA_LOGS.mkdir(parents=True, exist_ok=True)
    arquivo = config.PASTA_LOGS / f"extracao_{datetime.now():%Y%m%d}.log"
    logging.basicConfig(
        level=logging.DEBUG if verbose else logging.INFO,
        format="%(asctime)s | %(levelname)-7s | %(name)-14s | %(message)s",
        handlers=[logging.FileHandler(arquivo, encoding="utf-8"), logging.StreamHandler()],
    )


@contextmanager
def etapa(nome: str):
    """Marca início e fim de cada etapa no log, com o tempo gasto."""
    log.info("-> %s", nome)
    inicio = time.perf_counter()
    yield
    log.info("ok %s (%.1f s)", nome, time.perf_counter() - inicio)


def executar(args: argparse.Namespace) -> int:
    with etapa("Obter dados da fonte"):
        if args.offline:
            arquivo = clientes_api.ultimo_arquivo_bronze()
            if arquivo is None:
                raise clientes_api.ErroFonte("Modo --offline, mas a bronze está vazia. Rode sem --offline.")
            conteudo, fonte_mudou = arquivo.read_bytes(), True
            log.info("Modo offline: usando %s", arquivo.name)
        else:
            with clientes_api.criar_sessao() as sessao:
                conteudo = clientes_api.baixar_csv(sessao)
                arquivo, _ = clientes_api.salvar_bronze(conteudo)
            fonte_mudou = clientes_api.sha256(conteudo) != armazenamento.ultimo_sha_carregado()

    if not fonte_mudou and armazenamento.caminho("fArrecadacao").exists() and not args.forcar:
        log.info("A fonte não mudou desde a última carga: silver mantida. Use --forcar para reprocessar.")
        return OK

    with etapa("Transformar"):
        tabelas = transformacoes.transformar(conteudo)
    with etapa("Validar"):
        alertas = validacoes.validar(tabelas)
    with etapa("Gravar silver"):
        diferencas = armazenamento.comparar_com_anterior(tabelas["fArrecadacao"])
        armazenamento.gravar_silver(tabelas)
        registro = armazenamento.montar_registro(
            arquivo, clientes_api.sha256(conteudo), tabelas, alertas, diferencas)
        armazenamento.registrar_controle(registro)

    ultimo = int(tabelas["fArrecadacao"]["DataKey"].max())
    log.info("Pronto: dados até %02d/%d | %s alerta(s)", ultimo // 100 % 100, ultimo // 10000, len(alertas))
    return OK


def main() -> int:
    args = argumentos()
    configurar_log(args.verbose)
    log.info("=" * 70)
    log.info("Início | modo %s%s", "offline" if args.offline else "online", " | forçado" if args.forcar else "")
    inicio = time.perf_counter()
    try:
        codigo = executar(args)
    except (validacoes.ErroValidacao, transformacoes.ErroTransformacao) as erro:
        log.error("DADOS REPROVADOS - silver não foi alterada: %s", erro)
        codigo = ERRO_DADOS
    except (clientes_api.ErroFonte, requests.RequestException) as erro:
        log.error("FALHA NA FONTE - silver não foi alterada: %s", erro)
        codigo = ERRO_FONTE
    except Exception:
        log.exception("ERRO INESPERADO - silver não foi alterada")
        codigo = ERRO_INESPERADO
    log.info("Fim | código de saída %s | %.1f s", codigo, time.perf_counter() - inicio)
    return codigo


if __name__ == "__main__":
    sys.exit(main())