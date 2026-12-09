"""Gera os planos de fundo (PNG 1920x1080) e o tema JSON do relatório."""
import json, os, sys
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(__file__))
from layout import *

OUT = "out/assets"; os.makedirs(OUT, exist_ok=True)
FONTE = "/usr/share/fonts/truetype/google-fonts/ofl/opensans/OpenSans[wdth,wght].ttf"

def fonte(tam, peso=400):
    nome = {400: "Regular", 600: "SemiBold", 700: "Bold"}.get(peso, "Regular")
    return ImageFont.truetype(f"/usr/share/fonts/opentype/inter/Inter-{nome}.otf", tam)

def hexrgb(h): h = h.lstrip("#"); return tuple(int(h[i:i+2], 16) for i in (0, 2, 4))

def icone(d, nome, x, y, cor, s=26):
    w = 3
    if nome == "grade":
        for i in (0, 1):
            for j in (0, 1):
                d.rounded_rectangle([x + i*14, y + j*14, x + i*14 + 11, y + j*14 + 11], 2, outline=cor, width=w)
    elif nome == "barras":
        for i, hh in enumerate((10, 18, 26)):
            d.rectangle([x + i*9, y + s - hh, x + i*9 + 6, y + s], fill=cor)
    elif nome == "mapa":
        d.ellipse([x + 4, y, x + 22, y + 18], outline=cor, width=w)
        d.ellipse([x + 10, y + 6, x + 16, y + 12], fill=cor)
        d.polygon([(x + 6, y + 14), (x + 20, y + 14), (x + 13, y + 27)], fill=cor)
    elif nome == "linha":
        d.line([(x, y + 22), (x + 8, y + 12), (x + 15, y + 17), (x + 26, y + 3)], fill=cor, width=w, joint="curve")
        d.line([(x, y + 26), (x + 26, y + 26)], fill=cor, width=2)
    elif nome == "info":
        d.ellipse([x, y, x + s, y + s], outline=cor, width=w)
        d.rectangle([x + 12, y + 11, x + 14, y + 20], fill=cor); d.ellipse([x + 11, y + 5, x + 15, y + 9], fill=cor)

def fundo(pid):
    img = Image.new("RGB", (W, H), hexrgb(CORES["fundo"])); d = ImageDraw.Draw(img)
    branco, marinho = (255, 255, 255), hexrgb(CORES["marinho"])
    # menu lateral
    d.rectangle([0, 0, MENU_W, H], fill=marinho)
    d.rectangle([24, 30, 30, 92], fill=hexrgb(CORES["dourado"]))
    d.text((42, 26), "Arrecadação", font=fonte(24, 700), fill=branco)
    d.text((42, 62), "Federal por UF", font=fonte(16, 400), fill=(190, 205, 222))
    for i, (p, menu, *_ , ic) in enumerate(PAGINAS):
        y = MENU_Y0 + i * MENU_STEP
        ativo = p == pid
        if ativo:
            d.rounded_rectangle([12, y, MENU_W - 12, y + MENU_H], 10, fill=branco)
        cor = marinho if ativo else (214, 224, 236)
        icone(d, ic, 30, y + 13, cor)
        d.text((74, y + 15), menu, font=fonte(16, 600 if ativo else 400), fill=cor)
    d.text((24, H - 66), "Fonte: Receita Federal", font=fonte(13, 600), fill=(190, 205, 222))
    d.text((24, H - 44), "Valores nominais em R$", font=fonte(13), fill=(150, 168, 190))
    # cabeçalho
    pg = next(x for x in PAGINAS if x[0] == pid)
    d.text((X0, 18), pg[2], font=fonte(30, 700), fill=marinho)
    if pg[3]:
        d.text((X0, Y_HEADER_SUB + 4), pg[3], font=fonte(16), fill=hexrgb(CORES["texto2"]))
    # cartões
    for (x, y, w, h) in CARTOES[pid]:
        d.rounded_rectangle([x + 2, y + 3, x + w + 2, y + h + 3], 12, fill=(226, 231, 238))
        d.rounded_rectangle([x, y, x + w, y + h], 12, fill=branco)
    nome = f"Fundo_{pid[2:]}.png"; img.save(f"{OUT}/{nome}", optimize=True); return nome

TEMA = {
    "name": "Tema_Arrecadacao",
    "dataColors": PALETA,
    "foreground": CORES["texto"], "foregroundNeutralSecondary": CORES["texto2"], "background": "#FFFFFF",
    "tableAccent": CORES["azul"], "good": CORES["positivo"], "bad": CORES["negativo"], "neutral": CORES["texto2"],
    "maximum": CORES["marinho"], "center": "#8DB3DB", "minimum": "#F2F6FA",
    "textClasses": {
        "callout": {"fontSize": 28, "fontFace": "Segoe UI Semibold", "color": CORES["marinho"]},
        "title": {"fontSize": 13, "fontFace": "Segoe UI Semibold", "color": CORES["marinho"]},
        "header": {"fontSize": 12, "fontFace": "Segoe UI Semibold", "color": CORES["marinho"]},
        "label": {"fontSize": 11, "fontFace": "Segoe UI", "color": CORES["texto"]},
    },
    "visualStyles": {
        "*": {"*": {
            "background": [{"show": False}], "border": [{"show": False}], "dropShadow": [{"show": False}],
            "title": [{"show": True, "fontSize": 15, "fontFamily": "Segoe UI Semibold", "fontColor": {"solid": {"color": CORES["marinho"]}}}],
            "subTitle": [{"fontSize": 11, "fontFamily": "Segoe UI", "fontColor": {"solid": {"color": CORES["texto2"]}}}],
            "padding": [{"top": 6, "bottom": 6, "left": 10, "right": 10}],
            "valueAxis": [{"gridlineColor": {"solid": {"color": "#E9EDF2"}}, "fontSize": 11, "labelColor": {"solid": {"color": CORES["texto2"]}}}],
            "categoryAxis": [{"fontSize": 11, "labelColor": {"solid": {"color": CORES["texto2"]}}}],
            "legend": [{"fontSize": 11, "labelColor": {"solid": {"color": CORES["texto2"]}}}],
            "labels": [{"fontSize": 11, "color": {"solid": {"color": CORES["texto"]}}}],
        }},
        "page": {"*": {"outspace": [{"color": {"solid": {"color": CORES["fundo"]}}}], "background": [{"transparency": 0}]}},
        "slicer": {"*": {
            "data": [{"mode": "Dropdown"}],
            "header": [{"show": True, "fontColor": {"solid": {"color": CORES["texto2"]}}, "textSize": 10, "fontFamily": "Segoe UI Semibold"}],
            "items": [{"textSize": 12, "fontColor": {"solid": {"color": CORES["texto"]}}, "background": {"solid": {"color": "#FFFFFF"}}}],
            "background": [{"show": True, "color": {"solid": {"color": "#FFFFFF"}}, "transparency": 0}],
            "border": [{"show": True, "color": {"solid": {"color": CORES["borda"]}}, "radius": 8}],
        }},
        "pivotTable": {"*": {
            "columnHeaders": [{"fontColor": {"solid": {"color": "#FFFFFF"}}, "backColor": {"solid": {"color": CORES["marinho"]}}, "fontSize": 11, "fontFamily": "Segoe UI Semibold"}],
            "rowHeaders": [{"fontSize": 11, "fontColor": {"solid": {"color": CORES["texto"]}}}],
            "values": [{"fontSize": 11, "fontColorPrimary": {"solid": {"color": CORES["texto"]}}, "backColorSecondary": {"solid": {"color": "#F6F8FB"}}}],
            "grid": [{"gridHorizontal": True, "gridHorizontalColor": {"solid": {"color": "#E9EDF2"}}, "rowPadding": 5}],
            "subTotals": [{"fontColor": {"solid": {"color": CORES["marinho"]}}}],
            "total": [{"fontColor": {"solid": {"color": CORES["marinho"]}}, "backColor": {"solid": {"color": "#E8EEF6"}}}],
        }},
        "tableEx": {"*": {
            "columnHeaders": [{"fontColor": {"solid": {"color": "#FFFFFF"}}, "backColor": {"solid": {"color": CORES["marinho"]}}, "fontSize": 11, "fontFamily": "Segoe UI Semibold"}],
            "values": [{"fontSize": 11, "backColorSecondary": {"solid": {"color": "#F6F8FB"}}}],
        }},
        "actionButton": {"*": {"fill": [{"show": False}], "outline": [{"show": False}], "icon": [{"show": False}], "text": [{"show": False}]}},
    },
}

if __name__ == "__main__":
    nomes = [fundo(p[0]) for p in PAGINAS]
    json.dump(TEMA, open(f"{OUT}/Tema_Arrecadacao.json", "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    base = {"name": "CY24SU10", "dataColors": PALETA, "background": "#FFFFFF", "foreground": CORES["texto"], "tableAccent": CORES["azul"]}
    json.dump(base, open(f"{OUT}/CY24SU10.json", "w", encoding="utf-8"), indent=2)
    print(nomes)
