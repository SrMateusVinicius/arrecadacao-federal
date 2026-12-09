"""Aula 10: o DF em 2025 e a diferença de 2025 com o total oficial."""
import pandas as pd

from clientes_api import ultimo_arquivo_bronze
from transformacoes import transformar

pd.set_option("display.width", 220)

tab = transformar(ultimo_arquivo_bronze().read_bytes())
f = (tab["fArrecadacao"]
     .merge(tab["dTributo"][["CodigoTributo", "Grupo"]], on="CodigoTributo")
     .merge(tab["dUF"][["CodigoUF", "SiglaUF"]], on="CodigoUF"))
f["Ano"] = f["DataKey"] // 10000
f["Mes"] = f["DataKey"] // 100 % 100

# 1) DF mês a mês: o excesso está em todos os meses ou em alguns?
df = f[f["SiglaUF"] == "DF"]
print("=" * 70, "\n1) DF: arrecadação mensal (R$ bi)")
mensal_df = df.pivot_table(index="Mes", columns="Ano", values="Valor", aggfunc="sum")
print(mensal_df[[2024, 2025, 2026]].div(1e9).round(1).to_string())

# 2) Quais grupos de tributos explicam o excesso do DF?
print("=" * 70, "\n2) DF: 2025 menos 2024, por grupo (R$ bi)")
g = df.pivot_table(index="Grupo", columns="Ano", values="Valor", aggfunc="sum")
print(((g[2025] - g[2024]) / 1e9).sort_values(ascending=False).head(8).round(1).to_string())

# 3) Se o DF ganhou, alguma UF perdeu? (teste de H1 x H2)
print("=" * 70, "\n3) Todas as UFs: 2025 menos 2024 (R$ bi)")
u = f.pivot_table(index="SiglaUF", columns="Ano", values="Valor", aggfunc="sum")
print(((u[2025] - u[2024]) / 1e9).sort_values().round(1).to_string())

# 4) Brasil 2025 mês a mês (para comparar com os relatórios mensais da Receita)
print("=" * 70, "\n4) Brasil 2025: total por mês (R$ bi)")
brasil = f[f["Ano"] == 2025].groupby("Mes")["Valor"].sum().div(1e9)
print(brasil.round(3).to_string())
print("Soma do ano:", round(brasil.sum(), 1))

# 5) Dezembro de 2025: quais grupos vieram menores do que o esperado?
print("=" * 70, "\n5) Dezembro: 2025 x 2024 por grupo (R$ bi)")
dez = f[f["Mes"] == 12].pivot_table(index="Grupo", columns="Ano", values="Valor", aggfunc="sum")
dez = dez[[2024, 2025]].div(1e9)
dez["Var %"] = (dez[2025] / dez[2024] - 1) * 100
print(dez.sort_values("Var %").round(1).head(10).to_string())

# 6) Dezembro de 2025 por UF: quem veio menor do que em dezembro de 2024?
print("=" * 70, "\n6) Dezembro: 2025 x 2024 por UF (R$ bi)")
dez_uf = f[f["Mes"] == 12].pivot_table(index="SiglaUF", columns="Ano", values="Valor", aggfunc="sum")[[2024, 2025]].div(1e9)
dez_uf["Diferença"] = dez_uf[2025] - dez_uf[2024]
print(dez_uf.sort_values("Diferença").round(1).head(8).to_string())