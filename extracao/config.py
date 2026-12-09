"""
config.py - Configurações do pipeline de Arrecadação Federal por UF.

Tudo o que pode mudar (caminhos, URL e as regras descobertas na exploração) fica aqui.
Os outros módulos só IMPORTAM estes valores: nenhum deles tem número ou texto "mágico".
"""
import os
from pathlib import Path

# ============================================================== 1. CAMINHOS
# Raiz: variável de ambiente ARRECADACAO_RAIZ (se existir) ou a pasta-mãe de extracao/
RAIZ = Path(os.environ.get("ARRECADACAO_RAIZ", Path(__file__).resolve().parent.parent))
PASTA_BRONZE = RAIZ / "dados" / "bronze"
PASTA_SILVER = RAIZ / "dados" / "silver"
PASTA_LOGS = RAIZ / "logs"

# ============================================================== 2. FONTE
URL_ARRECADACAO_UF = "https://www.gov.br/receitafederal/dados/arrecadacao-estado.csv"
ENCODING = "cp1252"     # Aula 2: o UTF-8 falha no byte 5 (o "ê" de "Mês")
SEPARADOR = ";"
UNIDADE = "R$"          # dicionário de dados: valores em reais, não em milhares
PREFIXO_BRONZE = "arrecadacao_uf"                 # arrecadacao_uf_AAAAMMDD_HHMMSS.csv
CABECALHO_ESPERADO = "Ano;Mês;UF;".encode(ENCODING)  # bytes com que o CSV verdadeiro começa
TAMANHO_MINIMO_BYTES = 1_000_000                  # o arquivo atual tem ~2,3 MB; menos de 1 MB = suspeito

# ============================================================== 3. HTTP
TIMEOUT = (10, 120)                          # (conectar, ler), em segundos
TENTATIVAS = 5
BACKOFF = 1.5                                # esperas de 0, 3, 6, 12 e 24 s entre tentativas
STATUS_PARA_REPETIR = (429, 500, 502, 503, 504)
USER_AGENT = "ArrecadacaoFederal-Estudos/1.0 (projeto pessoal de BI)"

# ============================================================== 4. LAYOUT DO CSV
COLUNAS_CHAVE = ("Ano", "Mês", "UF")
MESES = {
    "Janeiro": 1, "Fevereiro": 2, "Março": 3, "Abril": 4, "Maio": 5, "Junho": 6,
    "Julho": 7, "Agosto": 8, "Setembro": 9, "Outubro": 10, "Novembro": 11, "Dezembro": 12,
}

# ============================================================== 5. REGRAS DE CONVERSÃO
# Aula 2, blocos 7 a 11: em 2001 e 2002 a vírgula é separador de MILHAR
# e o último grupo perdeu os zeros finais (154,75 -> 154.750).
# Atenção: agora o Ano é NÚMERO (no explorar.py era texto, "2001").
ANOS_VIRGULA_MILHAR = frozenset({2001, 2002})

# ============================================================== 6. UNIDADES DA FEDERAÇÃO
# sigla: (código IBGE, nome, região)  -> o código IBGE ajuda o mapa do Power BI
UFS = {
    "RO": (11, "Rondônia", "Norte"),          "AC": (12, "Acre", "Norte"),
    "AM": (13, "Amazonas", "Norte"),          "RR": (14, "Roraima", "Norte"),
    "PA": (15, "Pará", "Norte"),              "AP": (16, "Amapá", "Norte"),
    "TO": (17, "Tocantins", "Norte"),         "MA": (21, "Maranhão", "Nordeste"),
    "PI": (22, "Piauí", "Nordeste"),          "CE": (23, "Ceará", "Nordeste"),
    "RN": (24, "Rio Grande do Norte", "Nordeste"), "PB": (25, "Paraíba", "Nordeste"),
    "PE": (26, "Pernambuco", "Nordeste"),     "AL": (27, "Alagoas", "Nordeste"),
    "SE": (28, "Sergipe", "Nordeste"),        "BA": (29, "Bahia", "Nordeste"),
    "MG": (31, "Minas Gerais", "Sudeste"),    "ES": (32, "Espírito Santo", "Sudeste"),
    "RJ": (33, "Rio de Janeiro", "Sudeste"),  "SP": (35, "São Paulo", "Sudeste"),
    "PR": (41, "Paraná", "Sul"),              "SC": (42, "Santa Catarina", "Sul"),
    "RS": (43, "Rio Grande do Sul", "Sul"),   "MS": (50, "Mato Grosso do Sul", "Centro-Oeste"),
    "MT": (51, "Mato Grosso", "Centro-Oeste"), "GO": (52, "Goiás", "Centro-Oeste"),
    "DF": (53, "Distrito Federal", "Centro-Oeste"),
}

# ============================================================== 7. TRIBUTOS
# (coluna no CSV, código, nome de exibição, grupo, base de incidência, administrada pela RFB)
# GRUPO une colunas que se sucedem no tempo (Aula 2, bloco 4): COFINS -> COFINS FINANCEIRAS/DEMAIS em 2004.
TRIBUTOS = [
    ("IMPOSTO SOBRE IMPORTAÇÃO", 1, "Imposto de Importação", "Imposto de Importação", "Comércio Exterior", True),
    ("IMPOSTO SOBRE EXPORTAÇÃO", 2, "Imposto de Exportação", "Imposto de Exportação", "Comércio Exterior", True),
    ("IPI - FUMO", 3, "IPI - Fumo", "IPI", "Produção e Consumo", True),
    ("IPI - BEBIDAS", 4, "IPI - Bebidas", "IPI", "Produção e Consumo", True),
    ("IPI - AUTOMÓVEIS", 5, "IPI - Automóveis", "IPI", "Produção e Consumo", True),
    ("IPI - VINCULADO À IMPORTACAO", 6, "IPI - Vinculado à Importação", "IPI", "Produção e Consumo", True),
    ("IPI - OUTROS", 7, "IPI - Outros", "IPI", "Produção e Consumo", True),
    ("IRPF", 8, "IRPF", "IRPF", "Renda e Lucro", True),
    ("IRPJ - ENTIDADES FINANCEIRAS", 9, "IRPJ - Entidades Financeiras", "IRPJ", "Renda e Lucro", True),
    ("IRPJ - DEMAIS EMPRESAS", 10, "IRPJ - Demais Empresas", "IRPJ", "Renda e Lucro", True),
    ("IRRF - RENDIMENTOS DO TRABALHO", 11, "IRRF - Rendimentos do Trabalho", "IRRF", "Renda e Lucro", True),
    ("IRRF - RENDIMENTOS DO CAPITAL", 12, "IRRF - Rendimentos do Capital", "IRRF", "Renda e Lucro", True),
    ("IRRF - REMESSAS P/ EXTERIOR", 13, "IRRF - Remessas ao Exterior", "IRRF", "Renda e Lucro", True),
    ("IRRF - OUTROS RENDIMENTOS", 14, "IRRF - Outros Rendimentos", "IRRF", "Renda e Lucro", True),
    ("IMPOSTO S/ OPERAÇÕES FINANCEIRAS", 15, "IOF", "IOF", "Operações Financeiras", True),
    ("IMPOSTO TERRITORIAL RURAL", 16, "ITR", "ITR", "Patrimônio", True),
    ("IMPOSTO PROVIS.S/ MOVIMENT. FINANC. - IPMF", 17, "IPMF", "CPMF/IPMF", "Operações Financeiras", True),
    ("CPMF", 18, "CPMF", "CPMF/IPMF", "Operações Financeiras", True),
    ("COFINS", 19, "Cofins", "Cofins", "Produção e Consumo", True),
    ("COFINS - FINANCEIRAS", 20, "Cofins - Financeiras", "Cofins", "Produção e Consumo", True),
    ("COFINS - DEMAIS", 21, "Cofins - Demais", "Cofins", "Produção e Consumo", True),
    ("CONTRIBUIÇÃO PARA O PIS/PASEP", 22, "PIS/Pasep", "PIS/Pasep", "Produção e Consumo", True),
    ("CONTRIBUIÇÃO PARA O PIS/PASEP - FINANCEIRAS", 23, "PIS/Pasep - Financeiras", "PIS/Pasep", "Produção e Consumo", True),
    ("CONTRIBUIÇÃO PARA O PIS/PASEP - DEMAIS", 24, "PIS/Pasep - Demais", "PIS/Pasep", "Produção e Consumo", True),
    ("CSLL", 25, "CSLL", "CSLL", "Renda e Lucro", True),
    ("CSLL - FINANCEIRAS", 26, "CSLL - Financeiras", "CSLL", "Renda e Lucro", True),
    ("CSLL - DEMAIS", 27, "CSLL - Demais", "CSLL", "Renda e Lucro", True),
    ("CIDE-COMBUSTÍVEIS (parc. não dedutível)", 28, "CIDE-Combustíveis (parc. não dedutível)", "CIDE-Combustíveis", "Produção e Consumo", True),
    ("CIDE-COMBUSTÍVEIS", 29, "CIDE-Combustíveis", "CIDE-Combustíveis", "Produção e Consumo", True),
    ("CONTRIBUIÇÃO PLANO SEG. SOC. SERVIDORES", 30, "Contrib. Seguridade do Servidor", "Previdência do Servidor", "Folha de Pagamento", True),
    ("CPSSS - Contrib. p/ o Plano de Segurid. Social Serv. Público", 31, "CPSSS", "Previdência do Servidor", "Folha de Pagamento", True),
    ("CONTRIBUICÕES PARA FUNDAF", 32, "Fundaf", "Fundaf", "Outras Receitas", True),
    ("REFIS", 33, "Refis", "Parcelamentos Especiais", "Outras Receitas", True),
    ("PAES", 34, "Paes", "Parcelamentos Especiais", "Outras Receitas", True),
    ("RETENÇÃO NA FONTE - LEI 10.833, Art. 30", 35, "Retenção na Fonte (Lei 10.833)", "Retenção Lei 10.833", "Outras Receitas", True),
    ("PAGAMENTO UNIFICADO", 36, "Pagamento Unificado", "Pagamento Unificado", "Outras Receitas", True),
    ("OUTRAS RECEITAS ADMINISTRADAS", 37, "Outras Receitas Administradas", "Outras Receitas Administradas", "Outras Receitas", True),
    ("DEMAIS RECEITAS", 38, "Demais Receitas", "Demais Receitas", "Outras Receitas", True),
    ("RECEITA PREVIDENCIÁRIA", 39, "Receita Previdenciária", "Receita Previdenciária", "Folha de Pagamento", True),
    ("RECEITA PREVIDENCIÁRIA - PRÓPRIA", 40, "Receita Previdenciária - Própria", "Receita Previdenciária", "Folha de Pagamento", True),
    ("RECEITA PREVIDENCIÁRIA - DEMAIS", 41, "Receita Previdenciária - Demais", "Receita Previdenciária", "Folha de Pagamento", True),
    ("ADMINISTRADAS POR OUTROS ÓRGÃOS", 42, "Administradas por Outros Órgãos", "Administradas por Outros Órgãos", "Outros Órgãos", False),
]

# ============================================================== 8. LACUNAS CONHECIDAS DA FONTE
# Não são erro nosso: viram aviso no BI (Aula 2, bloco 6)
LACUNAS_CONHECIDAS = [
    {"grupo": "Receita Previdenciária", "inicio": "2000-01", "fim": "2005-07",
     "motivo": "O arquivo da Receita não traz receita previdenciária neste período."},
    {"grupo": "Receita Previdenciária", "inicio": "2005-11", "fim": "2012-12",
     "motivo": "Lacuna no arquivo da Receita (em 2012 a previdência arrecadou cerca de R$ 310 bi)."},
]

# ============================================================== 8b. ANOMALIAS CONHECIDAS DA FONTE
# Diferente de lacuna: o dado EXISTE, mas está distorcido. Não corrigimos: registramos e avisamos no BI.
ANOMALIAS_CONHECIDAS = [
    {"codigo": "DF_2025", "inicio": "2025-02", "fim": "2026-01", "afeta": "Distribuição por UF",
     "motivo": "Recolhimentos de grandes contribuintes (previdência, IRRF, Cofins, IRPJ, CSLL, PIS) atribuídos ao DF "
               "em vez da UF de origem. O total do Brasil não muda; participações e rankings de UF ficam distorcidos."},
    {"codigo": "DEZ_2025", "inicio": "2025-12", "fim": "2025-12", "afeta": "Total do mês",
     "motivo": "Dezembro de 2025 tem cerca de R$ 31 bi a menos que o total oficial (R$ 261,7 bi x R$ 292,7 bi): "
               "falta a maior parte da receita previdenciária sobre o 13º salário."},
]
LIMITE_PARTICIPACAO_DF = 0.15   # o DF costuma ter ~7%; acima de 15% no período, a anomalia continua no arquivo

# ============================================================== 8c. AJUSTES DE RECONCILIAÇÃO (opção B, Aula 10)
# Quando o total de um mês no arquivo por UF não bate com o oficial, a diferença entra numa linha
# à parte ("Não distribuído por UF"), sem alterar o valor de nenhuma UF.
UF_AJUSTE = {"codigo": 99, "sigla": "ND", "nome": "Não distribuído por UF", "regiao": "Não distribuído"}
TRIBUTO_AJUSTE = {"codigo": 99, "nome": "Ajuste de reconciliação", "grupo": "Ajuste de reconciliação",
                  "base": "Ajuste de reconciliação"}
AJUSTES_RECONCILIACAO = [
    {"mes": "2025-12", "total_oficial": 292_724_000_000, "anomalia": "DEZ_2025",
     "fonte": "Receita Federal, resultado da arrecadação de dez/2025, divulgado em 22/01/2026"},
]
TOLERANCIA_AJUSTE = 0.005   # se o arquivo ficar a menos de 0,5% do oficial, o ajuste não é mais necessário

# ============================================================== 9. VALIDAÇÃO
# Totais anuais divulgados pela Receita (R$ bilhões, preços correntes).
# 2024: anúncio de 28/01/2025 | 2025: anúncio de 22/01/2026
TOTAIS_OFICIAIS_BI = {2024: 2652.0, 2025: 2887.0}
TOLERANCIA_TOTAL_OFICIAL = 0.02   # 2%: 2025 diverge cerca de 1,1% (ponto de atenção, Aula 5)
LIMITE_NEGATIVO_RELEVANTE = 100_000_000   # R$ 100 mi: abaixo disso é ruído contábil

# ============================================================== AUTOTESTE
# Só roda quando você executa "python config.py"; NÃO roda quando outro script faz "import config"
if __name__ == "__main__":
    from collections import Counter

    print("Raiz do projeto:", RAIZ)
    for pasta in (PASTA_BRONZE, PASTA_SILVER, PASTA_LOGS):
        print(f"  {pasta.relative_to(RAIZ)}: {'ok' if pasta.exists() else 'NÃO EXISTE'}")

    colunas = [t[0] for t in TRIBUTOS]
    codigos = [t[1] for t in TRIBUTOS]
    assert len(set(colunas)) == len(colunas), "Há coluna repetida em TRIBUTOS!"
    assert len(set(codigos)) == len(codigos), "Há código repetido em TRIBUTOS!"
    print(f"\nUFs: {len(UFS)} | meses: {len(MESES)} | tributos: {len(TRIBUTOS)}")
    print("Tributos por base:", dict(Counter(t[4] for t in TRIBUTOS)))
    print("Grupos distintos:", len({t[3] for t in TRIBUTOS}))

    # Confere o mapa contra o cabeçalho REAL do CSV baixado na Aula 2
    arquivo = PASTA_BRONZE / "arrecadacao_estado_exploracao.csv"
    if arquivo.exists():
        with open(arquivo, encoding=ENCODING) as f:
            cabecalho = f.readline().rstrip("\n").split(SEPARADOR)
        no_csv = set(cabecalho) - set(COLUNAS_CHAVE)
        print("\nNo CSV, mas fora do config:", (no_csv - set(colunas)) or "nenhuma ✓")
        print("No config, mas fora do CSV:", (set(colunas) - no_csv) or "nenhuma ✓")