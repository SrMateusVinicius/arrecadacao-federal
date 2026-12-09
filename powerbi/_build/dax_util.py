"""Trechos DAX reutilizados (o gerador repete o padrão, já que DAX não tem funções de usuário estáveis)."""
CULT = '"pt-BR"'

def brl(v):
    """Texto em R$ com escala automática (tri / bi / mi). v = nome de VAR."""
    return (f'SWITCH ( TRUE (), ISBLANK ( {v} ), "–", '
            f'ABS ( {v} ) >= 1E12, "R$ " & FORMAT ( {v} / 1E12, "#,0.00", {CULT} ) & " tri", '
            f'ABS ( {v} ) >= 1E9, "R$ " & FORMAT ( {v} / 1E9, "#,0.0", {CULT} ) & " bi", '
            f'"R$ " & FORMAT ( {v} / 1E6, "#,0.0", {CULT} ) & " mi" )')

def pct(v, sinal=False):
    f = '"+0.0%;-0.0%;0.0%"' if sinal else '"0.0%"'
    return f'IF ( ISBLANK ( {v} ), "–", FORMAT ( {v}, {f}, {CULT} ) )'

def mes_ano(k):
    """DataKey AAAAMMDD -> 'out/2026'."""
    return f'FORMAT ( DATE ( INT ( {k} / 10000 ), MOD ( INT ( {k} / 100 ), 100 ), 1 ), "mmm/yyyy", {CULT} )'

def mes(k):
    return f'FORMAT ( DATE ( INT ( {k} / 10000 ), MOD ( INT ( {k} / 100 ), 100 ), 1 ), "mmm", {CULT} )'

def esc(texto_dax):
    """Neutraliza caracteres de HTML em textos vindos dos dados."""
    return f'SUBSTITUTE ( SUBSTITUTE ( SUBSTITUTE ( {texto_dax}, "&", "&amp;" ), "<", "&lt;" ), ">", "&gt;" )'

def chip(v):
    """Selo de variação colorido: ▲ verde / ▼ vermelho."""
    return (f'IF ( ISBLANK ( {v} ), "<span class=\'nt\'>sem base de comparação</span>", '
            f'IF ( {v} >= 0, "<span class=\'up\'>▲ ", "<span class=\'dn\'>▼ " ) & FORMAT ( {v}, "+0.0%;-0.0%;0.0%", {CULT} ) & "</span>" )')

CSS_KPI = ("<style>"
           ".kb{display:flex;gap:16px;height:100%;font-family:Segoe UI,sans-serif;box-sizing:border-box}"
           ".k{flex:1;min-width:0;background:#fff;border-radius:12px;padding:14px 18px;box-sizing:border-box;"
           "border-top:4px solid #1F5C99;box-shadow:0 2px 0 #E2E7EE}"
           ".k.d{border-top-color:#D99A1E}.k.t{border-top-color:#2A9D8F}"
           ".kt{font-size:12px;color:#5B6B7D;text-transform:uppercase;letter-spacing:.5px;font-weight:600;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}"
           ".kv{font-size:30px;font-weight:700;color:#0E2F4F;margin-top:8px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}"
           ".kv.m{font-size:19px;line-height:22px;margin-top:8px;white-space:normal;max-height:44px;overflow:hidden}"
           ".ks{font-size:13px;color:#5B6B7D;margin-top:8px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}"
           ".up{color:#2E8B57;font-weight:700}.dn{color:#C0392B;font-weight:700}.nt{color:#8A97A6}"
           "</style>")

def card(titulo, valor_dax, sub_dax, cls="", medio=False):
    kv = "kv m" if medio else "kv"
    return (f'"<div class=\'k {cls}\'><div class=\'kt\'>{titulo}</div><div class=\'{kv}\'>" & {valor_dax} & '
            f'"</div><div class=\'ks\'>" & {sub_dax} & "</div></div>"')
