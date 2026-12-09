"""
clientes_api.py - Download do CSV da Receita Federal e gravação na camada bronze.

A bronze guarda o arquivo EXATAMENTE como veio (bytes), com data e hora no nome.
Nada é convertido aqui: decodificar e limpar é trabalho do transformacoes.py.
"""
import hashlib
import logging
from datetime import datetime
from pathlib import Path

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

import config

log = logging.getLogger(__name__)


class ErroFonte(Exception):
    """A fonte respondeu, mas o conteúdo não é o CSV esperado."""


def criar_sessao() -> requests.Session:
    """Sessão HTTP com novas tentativas automáticas para erros temporários."""
    retry = Retry(
        total=config.TENTATIVAS,
        backoff_factor=config.BACKOFF,
        status_forcelist=config.STATUS_PARA_REPETIR,
        allowed_methods=frozenset({"GET"}),
        respect_retry_after_header=True,
        raise_on_status=False,
    )
    sessao = requests.Session()
    sessao.mount("https://", HTTPAdapter(max_retries=retry))
    sessao.headers["User-Agent"] = config.USER_AGENT
    return sessao


def validar_conteudo(conteudo: bytes) -> None:
    """Confere se os bytes recebidos são mesmo o CSV da Receita."""
    inicio = conteudo[:500].lower()
    if b"<html" in inicio or b"<!doctype" in inicio:
        raise ErroFonte("A URL devolveu uma página HTML, e não o CSV. O endereço pode ter mudado.")
    if not conteudo.startswith(config.CABECALHO_ESPERADO):
        raise ErroFonte(f"O arquivo não começa com {config.CABECALHO_ESPERADO!r}. Início: {conteudo[:40]!r}")
    if len(conteudo) < config.TAMANHO_MINIMO_BYTES:
        raise ErroFonte(f"Arquivo pequeno demais ({len(conteudo):,} bytes). Download incompleto?")


def baixar_csv(sessao: requests.Session) -> bytes:
    """Baixa o CSV e devolve os bytes, já validados."""
    log.info("Baixando %s", config.URL_ARRECADACAO_UF)
    inicio = datetime.now()
    resposta = sessao.get(config.URL_ARRECADACAO_UF, timeout=config.TIMEOUT)
    resposta.raise_for_status()                      # 4xx/5xx que sobraram após as tentativas -> erro
    conteudo = resposta.content                      # bytes, não texto
    segundos = (datetime.now() - inicio).total_seconds()
    log.info("Recebidos %.2f MB em %.1f s (HTTP %s)", len(conteudo) / 1e6, segundos, resposta.status_code)
    validar_conteudo(conteudo)
    return conteudo


def sha256(conteudo: bytes) -> str:
    """Impressão digital do arquivo: muda se qualquer byte mudar."""
    return hashlib.sha256(conteudo).hexdigest()


def ultimo_arquivo_bronze() -> Path | None:
    arquivos = sorted(config.PASTA_BRONZE.glob(f"{config.PREFIXO_BRONZE}_*.csv"))
    return arquivos[-1] if arquivos else None


def salvar_bronze(conteudo: bytes) -> tuple[Path, bool]:
    """Grava o CSV bruto com data e hora no nome. Devolve (caminho, é_novo).

    Se o conteúdo for idêntico ao do último download, não grava uma cópia repetida.
    """
    anterior = ultimo_arquivo_bronze()
    if anterior is not None and sha256(anterior.read_bytes()) == sha256(conteudo):
        log.info("Conteúdo idêntico ao último download (%s): nada novo na fonte.", anterior.name)
        return anterior, False

    config.PASTA_BRONZE.mkdir(parents=True, exist_ok=True)
    carimbo = datetime.now().strftime("%Y%m%d_%H%M%S")
    destino = config.PASTA_BRONZE / f"{config.PREFIXO_BRONZE}_{carimbo}.csv"
    temporario = destino.with_suffix(".tmp")
    temporario.write_bytes(conteudo)                 # 1) escreve num arquivo temporário
    temporario.replace(destino)                      # 2) renomeia de uma vez (operação atômica)
    log.info("Bronze gravada: %s (sha256 %s...)", destino.name, sha256(conteudo)[:12])
    return destino, True


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)s | %(message)s")
    with criar_sessao() as sessao:
        conteudo = baixar_csv(sessao)
    caminho, novo = salvar_bronze(conteudo)
    print(f"\nArquivo: {caminho.name}\nNovo? {novo}")