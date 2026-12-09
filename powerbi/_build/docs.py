import sys, os, csv, shutil, glob
sys.path.insert(0, ".")
import medidas, medidas_html
from medidas import M
os.makedirs("out/docs", exist_ok=True); os.makedirs("out/pbip/tests/previas", exist_ok=True); os.makedirs("out/pbip/_build", exist_ok=True)

# ---------- catálogo
L = ["# Arrecadação Federal por UF — Catálogo de Medidas DAX", "",
     f"{len(M)} medidas na tabela `_Medidas`, organizadas em pastas. Todas usam VAR/RETURN quando há mais de um passo, `DIVIDE` em divisões e textos formatados em pt-BR.", "",
     "**Conceito central — ano de referência:** os KPIs, rankings, mapa e matrizes mostram o *último ano com dados no filtro de Ano* "
     "comparado aos **mesmos meses** do ano anterior (2026 jan–out x 2025 jan–out). Os gráficos de série mostram todo o período filtrado.", ""]
pastas = {}
for x in M: pastas.setdefault(x["pasta"], []).append(x)
L.append("| Pasta | Medidas |"); L.append("|---|---|")
for p, xs in sorted(pastas.items()): L.append(f"| {p} | {len(xs)} |")
L.append("")
for p, xs in sorted(pastas.items()):
    L.append(f"## {p}"); L.append("")
    for x in xs:
        L.append(f"### {x['nome']}" + (f"  ·  formato `{x['fmt']}`" if x['fmt'] else ""))
        L.append(x["desc"]); L.append(""); L.append("```dax"); L.append(f"{x['nome']} =")
        expr = x["expr"]
        if p == "08 HTML" and len(expr) > 2500:
            expr = expr[:2500] + "\n-- ... (trecho longo de HTML/CSS omitido; código completo em _Medidas.tmdl)"
        L.append(expr); L.append("```"); L.append("")
open("out/docs/medidas_dax.md", "w", encoding="utf-8").write("\n".join(L))

# ---------- reconciliação (valores esperados sem filtros, calculados em Python direto da silver)
rec = [
 ("Ano de Referência", "2026", "Visão geral · subtítulo"), ("Texto Ano de Referência", "2026 (jan–out)", "subtítulo"),
 ("Arrecadação Ano Ref", "R$ 2,61 tri (2.614,2 bi)", "KPI Arrecadação no ano"),
 ("Arrecadação Ano Anterior Ref (R$ bi)", "2.367,4", "matriz Tributos (total)"),
 ("Variação % Ano Ref", "+10,4%", "KPI Arrecadação no ano"), ("Média Mensal Ano Ref", "R$ 261,4 bi", "KPI Média mensal"),
 ("Arrecadação 12 Meses", "R$ 3,13 tri (3.133,7 bi, inclui o ajuste de dez/2025)", "KPI Acumulado 12 meses"), ("Variação % 12 Meses", "+10,4%", "KPI Acumulado 12 meses"),
 ("% Administrada RFB Ano Ref", "95,7%", "KPI Administrada pela RFB"),
 ("UF Líder / %", "São Paulo / 39,8%", "KPI UF líder"), ("Concentração 3 Maiores UFs", "64,5%", "KPI Estados"),
 ("Região Líder / %", "Sudeste / 65,3%", "KPI Estados"), ("Grupo Líder / %", "Receita Previdenciária / 23,3%", "KPI Maior grupo"),
 ("Base Líder / %", "Renda e Lucro / 38,9%", "KPI Tributos"),
 ("Grupo Maior Alta / %", "Outras Receitas Administradas / +47,3%", "KPI Tributos"),
 ("Grupo Menor Variação / %", "Receita Previdenciária / +5,8%", "KPI Tributos (rótulo 'Menor alta')"),
 ("UF Maior Alta / %", "Espírito Santo / +35,3%", "KPI Estados"), ("UF Menor Variação / %", "Distrito Federal / -59,3%", "KPI Estados (rótulo 'Maior queda')"),
 ("Recorde Mensal", "R$ 325,8 bi em jan/2026", "KPI Série (bate com o número oficial de jan/2026)"),
 ("Crescimento Médio Anual", "8,1% (2013–2025)", "KPI Série"), ("Mês Mais Forte", "Janeiro (índice 1,18)", "KPI Série"),
 ("Valores Negativos", "2.663", "Sobre os dados"), ("Ajustes Negativos Relevantes", "28", "Sobre os dados"),
 ("Arrecadação por ano 2024 / 2025 (R$ bi)", "2.651,3 / 2.886,9", "gráfico anual (tooltip)"),
 ("Filtro Ano = 2025: Arrecadação no ano / variação", "R$ 2,89 tri / +8,9% vs 2024", "KPI (bate com o oficial de R$ 2,887 tri)"),
 ("Ajuste de Reconciliação Total", "R$ 31,1 bi (dez/2025)", "Sobre os dados › Qualidade"),
 ("Anomalias no Ano Ref (sem filtro / 2025)", "1 aviso (DF, jan/2026) / 2 avisos", "subtítulo das páginas"),
]
with open("out/pbip/tests/reconciliacao.csv", "w", newline="", encoding="utf-8-sig") as fh:
    w = csv.writer(fh, delimiter=";"); w.writerow(["Medida", "Esperado (sem filtros)", "Onde conferir"]); w.writerows(rec)
for p in glob.glob("out/previas/pg*.png"): shutil.copy(p, "out/pbip/tests/previas/")
for p in ["layout.py", "make_assets.py", "dax_util.py", "medidas.py", "medidas_html.py", "build_model.py", "build_report.py", "validar.py", "previa.py", "docs.py"]:
    shutil.copy(p, "out/pbip/_build/")
print("ok", len(rec))
