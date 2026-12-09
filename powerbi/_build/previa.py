"""Prévias: fundo real + posição real de cada visual; HTMLs renderizados por réplica Python da mesma lógica DAX, com os dados reais."""
import json, glob, os, re, sys, base64
import pandas as pd
sys.path.insert(0, ".")
from layout import *
import medidas, medidas_html
from dax_util import CSS_KPI
CSS = {k: v for k, v in vars(medidas_html).items() if k.startswith(("CSS_", "LEG", "SOBRE"))}

f = pd.read_parquet("../silver/fArrecadacao.parquet"); t = pd.read_parquet("../silver/dTributo.parquet"); u = pd.read_parquet("../silver/dUF.parquet")
POS = {"RR": (2, 0), "AP": (4, 0), "AM": (1, 1), "PA": (3, 1), "MA": (4, 1), "CE": (5, 1), "RN": (6, 1), "AC": (0, 2), "RO": (1, 2), "MT": (2, 2), "TO": (3, 2), "PI": (4, 2), "PE": (5, 2), "PB": (6, 2), "MS": (2, 3), "GO": (3, 3), "DF": (4, 3), "BA": (5, 3), "AL": (6, 3), "SP": (3, 4), "MG": (4, 4), "ES": (5, 4), "SE": (6, 4), "PR": (2, 5), "RJ": (4, 5), "SC": (2, 6), "RS": (2, 7)}
F = f.merge(t, on="CodigoTributo").merge(u, on="CodigoUF"); F["Ano"] = F.DataKey // 10000; F["Mes"] = F.DataKey // 100 % 100
ANO = int(F.Ano.max()); MESES = sorted(F[F.Ano == ANO].Mes.unique())
cur = F[F.Ano == ANO]; prev = F[(F.Ano == ANO - 1) & F.Mes.isin(MESES)]
ABR = "jan fev mar abr mai jun jul ago set out nov dez".split()
def br(v, casas=1): return f"{v:,.{casas}f}".replace(",", "X").replace(".", ",").replace("X", ".")
def brl(v): return f"R$ {br(v/1e12, 2)} tri" if abs(v) >= 1e12 else f"R$ {br(v/1e9)} bi"
def pc(v, s=False): return (("+" if v >= 0 else "") if s else "") + br(v * 100) + "%"
def chip(v): return f"<span class='{'up' if v >= 0 else 'dn'}'>{'▲' if v >= 0 else '▼'} {pc(v, True)}</span>"
def card(ti, va, su, cl="", m=False): return f"<div class='k {cl}'><div class='kt'>{ti}</div><div class='kv{' m' if m else ''}'>{va}</div><div class='ks'>{su}</div></div>"
comp = f"{ABR[MESES[0]-1]}–{ABR[MESES[-1]-1]}/{ANO-1}"
A, B = cur.Valor.sum(), prev.Valor.sum()
s_uf = cur.groupby("UF").Valor.sum().sort_values(ascending=False); s_g = cur.groupby("Grupo").Valor.sum().sort_values(ascending=False)
F["MS"] = F.Ano * 12 + F.Mes; L = F.MS.max(); r12 = F[F.MS > L - 12].Valor.sum(); r12p = F[(F.MS <= L - 12) & (F.MS > L - 24)].Valor.sum()
rfb = cur[cur.AdministradaRFB].Valor.sum() / A
kpi_vg = CSS_KPI + "<div class='kb'>" + card("Arrecadação no ano", brl(A), chip(A/B-1) + " vs " + comp) + card("Média mensal", brl(A/len(MESES)), "no ano de referência", "t") \
    + card("Acumulado 12 meses", brl(r12), chip(r12/r12p-1) + " vs 12 meses anteriores") + card("Administrada pela RFB", pc(rfb), "outros órgãos: " + pc(1-rfb), "t") \
    + card("UF líder", s_uf.index[0], pc(s_uf.iloc[0]/A) + " do total do Brasil", "d", True) + card("Maior grupo de tributos", s_g.index[0], pc(s_g.iloc[0]/A) + " do total", "d", True) + "</div>"
# mapa
tot = cur.Valor.sum(); su = cur.groupby("SiglaUF").Valor.sum(); nomes = dict(zip(u.SiglaUF, u.UF))
def cores(p): return ("#0E2F4F" if p >= .2 else "#1F5C99" if p >= .05 else "#4F86C0" if p >= .02 else "#8DB3DB" if p >= .01 else "#C3D7EC" if p >= .005 else "#E6EEF7", "#FFFFFF" if p >= .02 else "#0E2F4F")
pecas = "".join(f"<div class='t' style='left:{24+POS[s_][0]*86}px;top:{70+POS[s_][1]*82}px;background:{cores(v/tot)[0]};color:{cores(v/tot)[1]};opacity:1' title='{nomes[s_]}'><b>{s_}</b><span>{br(v/1e9)} bi</span><i>{pc(v/tot)}</i></div>" for s_, v in su.items() if s_ in POS)
mapa = CSS["CSS_MAPA"] + f"<div class='mp'><div class='h'>Arrecadação por UF · {ANO} (jan–out)</div><div class='sh'>Valores em R$ bi e participação no total do Brasil</div>{pecas}{CSS['LEGENDA']}<div class='av' style='width:100px'>⚠ <b>Distribuição por UF distorcida neste ano.</b> A Receita atribuiu ao DF recolhimentos de outras UFs entre fev/2025 e jan/2026: o DF aparece maior e as demais UFs menores. O total do Brasil não muda.</div></div>"
# calor
g = F.groupby(["Ano", "Mes"]).Valor.sum().unstack(); comp_ = F.groupby("Ano").Mes.nunique()
def cc(i): return ("#F7F8FA", "#1B2733") if pd.isna(i) else ("#2F6DB5", "#fff") if i < .9 else ("#9EC0E3", "#1B2733") if i < .97 else ("#F2F4F7", "#1B2733") if i <= 1.03 else ("#F3CF85", "#1B2733") if i <= 1.1 else ("#D99A1E", "#fff")
cab = "<tr><th style='width:30px'></th>" + "".join(f"<th>{str(a)[2:]}</th>" for a in g.index) + "</tr>"
lin = ""
for mth in range(1, 13):
    lin += f"<tr><td class='mn'>{ABR[mth-1]}</td>"
    for a in g.index:
        i = g.loc[a, mth] / (g.loc[a].sum() / 12) if comp_[a] == 12 else float("nan")
        bg, fg = cc(i); lin += f"<td style='background:{bg};color:{fg}'>{'' if pd.isna(i) else br(i, 2)}</td>"
    lin += "</tr>"
calor = CSS["CSS_CALOR"] + "<div class='hm'><div class='h'>Sazonalidade mês a mês</div><div class='sh'>Índice = arrecadação do mês ÷ média mensal do ano (1,00 = mês médio). Colunas: anos.</div><table>" + cab + lin + "</table>" + CSS["LEG_CALOR"] + "</div>"

VISUAL_HTML = {"HTML KPIs Visão Geral": kpi_vg, "HTML Mapa UF": mapa, "HTML Mapa de Calor": calor,
               "HTML Subtítulo Ano Ref": f"<div style='font-family:Segoe UI,sans-serif;font-size:14px;color:#5B6B7D;white-space:nowrap;padding-top:4px'>Ano de referência: <b style='color:#0E2F4F'>{ANO} (jan–out)</b> x {comp} · Dados até out/2026 · carga de 08/12/2026 · <b style='color:#B9770E'>⚠ 1 aviso da fonte</b></div>"}

def pagina(pid):
    fundo = base64.b64encode(open(f"out/assets/Fundo_{pid[2:]}.png", "rb").read()).decode()
    els = []
    for vf in sorted(glob.glob(f"out/pbip/ArrecadacaoFederal.Report/definition/pages/{pid}/visuals/*/visual.json")):
        v = json.load(open(vf)); p = v["position"]; vt = v["visual"]["visualType"]
        st = f"position:absolute;left:{p['x']}px;top:{p['y']}px;width:{p['width']}px;height:{p['height']}px;overflow:hidden;box-sizing:border-box"
        if vt == "actionButton": continue
        if vt.startswith("htmlContent"):
            nome = v["visual"]["query"]["queryState"]["content"]["projections"][0]["field"]["Measure"]["Property"]
            corpo = VISUAL_HTML.get(nome, f"<div style='font:13px Segoe UI;color:#8A97A6;padding:12px;border:1px dashed #C9D3DE;height:100%;box-sizing:border-box'>{nome}<br>(HTML calculado no Power BI)</div>")
            els.append(f"<div style='{st}'>{corpo}</div>")
        else:
            tt = v["visual"].get("visualContainerObjects", {}).get("title", [{}])[0].get("properties", {}).get("text", {}).get("expr", {}).get("Literal", {}).get("Value", "''")[1:-1]
            if vt == "slicer":
                rot = v["visual"]["objects"]["header"][0]["properties"]["text"]["expr"]["Literal"]["Value"][1:-1]
                els.append(f"<div style='{st};background:#fff;border:1px solid #E3E8EF;border-radius:8px;font:11px Segoe UI;color:#5B6B7D;padding:8px 12px'>{rot}<div style='font-size:13px;color:#1B2733;margin-top:6px'>Todos ▾</div></div>")
            else:
                els.append(f"<div style='{st};font:600 15px Segoe UI;color:#0E2F4F;padding:10px 14px'>{tt}<div style='margin-top:12px;height:calc(100% - 48px);border:1px dashed #D5DEE8;border-radius:8px;display:flex;align-items:center;justify-content:center;font:400 12px Segoe UI;color:#9AA7B5'>{vt} (gráfico nativo)</div></div>")
    return f"<html><body style='margin:0'><div style='position:relative;width:1920px;height:1080px;background:url(data:image/png;base64,{fundo})'>{''.join(els)}</div></body></html>"

if __name__ == "__main__":
    from playwright.sync_api import sync_playwright
    os.makedirs("out/previas", exist_ok=True)
    with sync_playwright() as pw:
        br_ = pw.chromium.launch(executable_path="/usr/bin/google-chrome"); pg = br_.new_page(viewport={"width": 1920, "height": 1080})
        for pid in [p[0] for p in PAGINAS]:
            open(f"out/previas/{pid}.html", "w").write(pagina(pid)); pg.goto("file://" + os.path.abspath(f"out/previas/{pid}.html"))
            pg.screenshot(path=f"out/previas/{pid}.png"); print(pid)
        br_.close()
