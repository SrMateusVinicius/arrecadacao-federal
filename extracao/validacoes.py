"""
validacoes.py - Confere as tabelas da silver ANTES de gravar.

ERRO   -> o pipeline para e nada é gravado (dado errado no BI é pior que dado atrasado).
ALERTA -> grava, mas registra no log para alguém olhar.
"""
import logging

import pandas as pd

import config

log = logging.getLogger(__name__)


class ErroValidacao(Exception):
    """Uma ou mais regras de qualidade falharam."""


def validar(tabelas: dict[str, pd.DataFrame]) -> list[str]:
    """Roda todas as regras. Levanta ErroValidacao se houver ERRO; devolve a lista de ALERTAS."""
    fato, dim_tributo, dim_uf = tabelas["fArrecadacao"], tabelas["dTributo"], tabelas["dUF"]
    erros: list[str] = []
    alertas: list[str] = []

    # 1. Chave única
    duplicadas = fato.duplicated(["DataKey", "CodigoUF", "CodigoTributo"]).sum()
    if duplicadas:
        erros.append(f"{duplicadas} linhas duplicadas em (DataKey, CodigoUF, CodigoTributo)")

    # 2. Valores nulos
    nulos = fato["Valor"].isna().sum()
    if nulos:
        erros.append(f"{nulos} valores nulos na fArrecadacao")

    # 3. Integridade referencial: toda chave do fato existe na dimensão
    ufs_orfas = set(fato["CodigoUF"]) - set(dim_uf["CodigoUF"])
    tributos_orfaos = set(fato["CodigoTributo"]) - set(dim_tributo["CodigoTributo"])
    if ufs_orfas:
        erros.append(f"CodigoUF sem correspondente na dUF: {sorted(ufs_orfas)}")
    if tributos_orfaos:
        erros.append(f"CodigoTributo sem correspondente na dTributo: {sorted(tributos_orfaos)}")

    # 4. Grade completa: todo mês tem as 27 UFs, e não há mês faltando na sequência
    reais = fato[fato["CodigoUF"] != config.UF_AJUSTE["codigo"]]       # a linha de ajuste não é UF
    ufs_por_mes = reais.groupby("DataKey")["CodigoUF"].nunique()
    incompletos = ufs_por_mes[ufs_por_mes != len(config.UFS)]
    if len(incompletos):
        erros.append(f"{len(incompletos)} meses sem as 27 UFs, ex.: {list(incompletos.index[:5])}")
    meses = pd.to_datetime(ufs_por_mes.index.astype(str), format="%Y%m%d")
    esperados = pd.date_range(meses.min(), meses.max(), freq="MS")      # MS = início de cada mês
    ausentes = esperados.difference(meses)
    if len(ausentes):
        erros.append(f"Meses ausentes na sequência: {[m.strftime('%Y-%m') for m in ausentes[:5]]}")

    # 5. Negativos: ajustes/reclassificações da fonte -> alerta, separando ruído de ajuste relevante
    negativos = fato[fato["Valor"] < 0]
    relevantes = negativos[negativos["Valor"] <= -config.LIMITE_NEGATIVO_RELEVANTE]
    if len(negativos):
        alertas.append(
            f"{len(negativos)} valores negativos (soma R$ {negativos['Valor'].sum() / 1e9:,.1f} bi), "
            f"dos quais {len(relevantes)} abaixo de -R$ {config.LIMITE_NEGATIVO_RELEVANTE / 1e6:,.0f} mi"
        )

    # 6. Totais anuais x números oficiais
    anual = fato.groupby(fato["DataKey"] // 10000)["Valor"].sum() / 1e9
    for ano, oficial in config.TOTAIS_OFICIAIS_BI.items():
        if ano not in anual.index:
            continue
        diferenca = anual[ano] / oficial - 1
        texto = f"Total {ano}: R$ {anual[ano]:,.1f} bi x oficial R$ {oficial:,.1f} bi ({diferenca:+.2%})"
        if abs(diferenca) > config.TOLERANCIA_TOTAL_OFICIAL:
            erros.append(texto)
        else:
            log.info("OK: %s", texto)

    # 7. As lacunas conhecidas continuam vazias?
    grupo_do_codigo = dim_tributo.set_index("CodigoTributo")["Grupo"]
    grupo_no_fato = fato["CodigoTributo"].map(grupo_do_codigo)
    for lacuna in config.LACUNAS_CONHECIDAS:
        inicio = int(lacuna["inicio"].replace("-", "")) * 100 + 1      # "2005-11" -> 20051101
        fim = int(lacuna["fim"].replace("-", "")) * 100 + 1
        dentro = fato["DataKey"].between(inicio, fim) & (grupo_no_fato == lacuna["grupo"])
        if dentro.any():
            alertas.append(f"A lacuna de {lacuna['grupo']} ({lacuna['inicio']} a {lacuna['fim']}) "
                           f"agora tem {dentro.sum()} linhas. Revise LACUNAS_CONHECIDAS no config.")

    # 9. A anomalia do DF continua no arquivo? Se a Receita corrigir, o config precisa ser revisto
    df_anom = next((a for a in config.ANOMALIAS_CONHECIDAS if a["codigo"] == "DF_2025"), None)
    if df_anom:
        inicio = int(df_anom["inicio"].replace("-", "")) * 100 + 1
        fim = int(df_anom["fim"].replace("-", "")) * 100 + 1
        janela = fato[fato["DataKey"].between(inicio, fim)]
        part_df = janela.loc[janela["CodigoUF"] == config.UFS["DF"][0], "Valor"].sum() / janela["Valor"].sum()
        if part_df < config.LIMITE_PARTICIPACAO_DF:
            alertas.append(f"O DF tem {part_df:.1%} do total entre {df_anom['inicio']} e {df_anom['fim']}: "
                           "a anomalia DF_2025 parece corrigida pela Receita. Revise ANOMALIAS_CONHECIDAS.")
        else:
            log.info("Anomalia DF_2025 ainda presente (DF com %.1f%% do total na janela)", part_df * 100)

    # 10. Ajustes de reconciliação: o tamanho é plausível? (um ajuste enorme indica total oficial digitado errado)
    ajustes = fato[fato["CodigoUF"] == config.UF_AJUSTE["codigo"]]
    for _, linha in ajustes.iterrows():
        total_mes = fato.loc[fato["DataKey"] == linha["DataKey"], "Valor"].sum()
        peso = linha["Valor"] / total_mes
        texto = f"Ajuste de reconciliação em {int(linha['DataKey'])}: R$ {linha['Valor'] / 1e9:,.1f} bi ({peso:.1%} do mês)"
        if abs(peso) > 0.2:
            erros.append(texto + ". Grande demais: confira o total oficial no config.")
        else:
            alertas.append(texto)

    # Resultado: mostra TUDO antes de decidir
    for alerta in alertas:
        log.warning("ALERTA: %s", alerta)
    if erros:
        for erro in erros:
            log.error("ERRO: %s", erro)
        raise ErroValidacao(f"{len(erros)} regra(s) falharam: " + " | ".join(erros))
    log.info("Validação concluída: 0 erros, %s alerta(s)", len(alertas))
    return alertas


if __name__ == "__main__":
    from clientes_api import ultimo_arquivo_bronze
    from transformacoes import transformar

    logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)s | %(message)s")
    tabelas = transformar(ultimo_arquivo_bronze().read_bytes())

    print("\n======== 1) DADOS REAIS")
    validar(tabelas)

    print("\n======== 2) SABOTAGEM: as regras pegam o que deveriam pegar?")
    fato = tabelas["fArrecadacao"]
    sabotado = pd.concat([fato, fato.head(1)], ignore_index=True)       # duplica uma linha
    sabotado.loc[5, "Valor"] = float("nan")                             # apaga um valor
    sabotado = sabotado[sabotado["DataKey"] != 20150301]                # some com mar/2015
    try:
        validar({**tabelas, "fArrecadacao": sabotado})
    except ErroValidacao as erro:
        print(f"\n>>> Pegou! {erro}")