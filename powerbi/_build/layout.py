"""Grade única do relatório (px, página 1920x1080)."""
W, H = 1920, 1080
MENU_W = 264
X0, X1 = 288, 1896          # área útil (largura 1608)
GAP = 24
Y_HEADER_SUB = 66           # subtítulo dinâmico
Y_KPI, H_KPI = 112, 148
Y_R1, H_R1 = 284, 372
Y_R2, H_R2 = 680, 376       # termina em 1056
INSET = 8                   # recuo do visual dentro do cartão

CORES = {
    "marinho": "#0E2F4F", "azul": "#1F5C99", "dourado": "#D99A1E", "teal": "#2A9D8F",
    "fundo": "#EEF1F5", "cartao": "#FFFFFF", "texto": "#1B2733", "texto2": "#5B6B7D",
    "positivo": "#2E8B57", "negativo": "#C0392B", "lacuna": "#DDE3EA", "borda": "#E3E8EF",
}
PALETA = ["#1F5C99", "#D99A1E", "#2A9D8F", "#7A4EAB", "#E26D5A", "#5B8DB8", "#9FB4C7", "#B5874B", "#4C6A8A", "#C9A227"]

PAGINAS = [  # (id, nome no menu, título, subtítulo estático, ícone)
    ("pgVisaoGeral", "Visão geral", "Visão geral", "", "grade"),
    ("pgTributos", "Tributos", "Tributos", "", "barras"),
    ("pgEstados", "Estados", "Estados", "", "mapa"),
    ("pgSerie", "Série histórica", "Série histórica", "", "linha"),
    ("pgSobre", "Sobre os dados", "Sobre os dados", "Fonte, regras de tratamento, lacunas e histórico de cargas do pipeline", "info"),
]
MENU_Y0, MENU_STEP, MENU_H = 168, 72, 52

def colunas(*larguras_rel):
    """Divide a área útil em colunas proporcionais. Retorna lista de (x, largura)."""
    total = X1 - X0 - GAP * (len(larguras_rel) - 1)
    soma = sum(larguras_rel); xs = []; x = X0
    for i, r in enumerate(larguras_rel):
        w = round(total * r / soma) if i < len(larguras_rel) - 1 else X1 - x
        xs.append((x, w)); x += w + GAP
    return xs

# Cartões de conteúdo por página: (x, y, w, h)
c2 = colunas(1, 1); c3 = colunas(1, 1, 1); c60 = colunas(960, 624); c63 = colunas(1008, 576)
CARTOES = {
    "pgVisaoGeral": [(c60[0][0], Y_R1, c60[0][1], H_R1), (c60[1][0], Y_R1, c60[1][1], H_R1),
                     (c3[0][0], Y_R2, c3[0][1], H_R2), (c3[1][0], Y_R2, c3[1][1], H_R2), (c3[2][0], Y_R2, c3[2][1], H_R2)],
    "pgTributos": [(c2[0][0], Y_R1, c2[0][1], Y_R2 + H_R2 - Y_R1), (c2[1][0], Y_R1, c2[1][1], H_R1), (c2[1][0], Y_R2, c2[1][1], H_R2)],
    "pgEstados": [(c2[0][0], Y_R1, c2[0][1], Y_R2 + H_R2 - Y_R1), (c2[1][0], Y_R1, c2[1][1], H_R1), (c2[1][0], Y_R2, c2[1][1], H_R2)],
    "pgSerie": [(X0, Y_R1, X1 - X0, H_R1), (c63[0][0], Y_R2, c63[0][1], H_R2), (c63[1][0], Y_R2, c63[1][1], H_R2)],
    "pgSobre": [(c60[0][0], Y_KPI, c60[0][1], Y_R2 + H_R2 - Y_KPI), (c60[1][0], Y_KPI, c60[1][1], 452), (c60[1][0], Y_KPI + 452 + GAP, c60[1][1], Y_R2 + H_R2 - (Y_KPI + 452 + GAP))],
}
SLICERS = [(1896 - 3 * 228 - 2 * 12 + i * 240, 26, 228, 64) for i in range(3)]
