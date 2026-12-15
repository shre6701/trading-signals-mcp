"""Writes docs/architecture.svg: a sequence diagram of one scan request.

Run: python docs/make_diagram.py  (no dependencies)
"""
from pathlib import Path

W, H = 1180, 690
SANS = "-apple-system, 'Segoe UI', Helvetica, Arial, sans-serif"
MONO = "ui-monospace, SFMono-Regular, Menlo, Consolas, monospace"
INK, MUTED, LINE = "#111827", "#6B7280", "#D1D5DB"
ACCENT = "#15803D"          # this repo
ACCENT_BG = "#F0FDF4"

# lifelines: (x, title, subtitle, is_this_repo)
LANES = [
    (90, "You", "", False),
    (330, "Claude Code", "orchestrator", False),
    (590, "Kite MCP", "Zerodha, official", False),
    (850, "trading-signals MCP", "this repo", True),
    (1080, "Telegram", "Bot API", False),
]
X = {name: x for x, name, _, _ in LANES}
TOP, BOTTOM = 92, 628


def esc(t):
    return t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def head(x, title, sub, mine):
    w = 190 if mine else 150
    stroke, fill, col = (ACCENT, ACCENT_BG, ACCENT) if mine else ("#9CA3AF", "#FFFFFF", INK)
    out = [f'<rect x="{x - w / 2}" y="{TOP - 44}" width="{w}" height="{50 if sub else 38}" rx="6" '
           f'fill="{fill}" stroke="{stroke}" stroke-width="1.5"/>',
           f'<text x="{x}" y="{TOP - 22}" font-size="14" font-weight="700" fill="{col}" text-anchor="middle">{esc(title)}</text>']
    if sub:
        out.append(f'<text x="{x}" y="{TOP - 5}" font-size="11.5" fill="{MUTED}" text-anchor="middle">{esc(sub)}</text>')
    out.append(f'<line x1="{x}" y1="{TOP + 8}" x2="{x}" y2="{BOTTOM}" stroke="{LINE}" stroke-width="1.5" stroke-dasharray="4 4"/>')
    return "\n".join(out)


def msg(n, y, a, b, call, note=None, reply=False, color=INK):
    x1, x2 = X[a], X[b]
    dash = ' stroke-dasharray="6 4"' if reply else ""
    mid = (x1 + x2) / 2
    out = [f'<line x1="{x1}" y1="{y}" x2="{x2 - (8 if x2 > x1 else -8)}" y2="{y}" stroke="{color}" '
           f'stroke-width="1.6"{dash} marker-end="url(#{"r" if reply else "c"})"/>']
    label_x = min(x1, x2) + (26 if x2 < x1 else 14)
    out.append(f'<text x="{label_x}" y="{y - 8}" font-size="11" font-weight="700" fill="{MUTED}">{n}</text>')
    font = MONO if not reply and "(" in call else SANS
    out.append(f'<text x="{label_x + 16}" y="{y - 8}" font-size="12.5" font-family="{font}" fill="{color}">{esc(call)}</text>')
    if note:
        out.append(f'<text x="{label_x + 16}" y="{y + 16}" font-size="11.5" fill="{MUTED}">{esc(note)}</text>')
    return "\n".join(out)


def self_note(x, y, lines, mine=False):
    w = 210
    stroke = ACCENT if mine else "#D1D5DB"
    fill = ACCENT_BG if mine else "#F9FAFB"
    out = [f'<rect x="{x - w / 2}" y="{y}" width="{w}" height="{16 + 17 * len(lines)}" rx="4" fill="{fill}" stroke="{stroke}"/>']
    for i, l in enumerate(lines):
        out.append(f'<text x="{x - w / 2 + 10}" y="{y + 20 + 17 * i}" font-size="11.5" fill="{INK}">{esc(l)}</text>')
    return "\n".join(out)


p = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="{SANS}">',
     '<defs>'
     f'<marker id="c" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="8" markerHeight="8" orient="auto"><path d="M0 0 10 5 0 10z" fill="{INK}"/></marker>'
     f'<marker id="r" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="8" markerHeight="8" orient="auto"><path d="M0 0 10 5 0 10" fill="none" stroke="{MUTED}" stroke-width="1.5"/></marker>'
     f'<marker id="g" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="8" markerHeight="8" orient="auto"><path d="M0 0 10 5 0 10z" fill="{ACCENT}"/></marker>'
     '</defs>',
     f'<rect width="{W}" height="{H}" fill="#FFFFFF"/>',
     f'<text x="24" y="28" font-size="13" font-weight="700" fill="{INK}">One request: "scan my watchlist and alert me on anything actionable"</text>']

for x, t, s, m in LANES:
    p.append(head(x, t, s, m))

y = 140
p.append(msg(1, y, "You", "Claude Code", "scan my watchlist, alert me"))
p.append(msg(2, y + 48, "Claude Code", "trading-signals MCP", "get_watchlist()"))
p.append(msg(3, y + 90, "trading-signals MCP", "Claude Code", "15 tickers, 5 pairs", reply=True, color=MUTED))
p.append(msg(4, y + 142, "Claude Code", "Kite MCP", "get_historical_data()", "1 year of daily candles, per ticker"))
p.append(self_note(X["Kite MCP"], y + 168, ["Zerodha login (2FA) happens here.", "Only server with broker access."]))
p.append(msg(5, y + 240, "Kite MCP", "Claude Code", "daily OHLCV candles", reply=True, color=MUTED))
p.append(msg(6, y + 292, "Claude Code", "trading-signals MCP", "multi_scan(stocks)", "6 strategies per stock, one pass"))
p.append(self_note(X["trading-signals MCP"], y + 318, ["Pure functions on the arrays it gets.", "Never calls Kite, never places orders."], mine=True))
p.append(msg(7, y + 390, "trading-signals MCP", "Claude Code", "signals ranked by priority score", reply=True, color=MUTED))
p.append(msg(8, y + 430, "Claude Code", "trading-signals MCP", "send_alert(message)"))
p[-1] = p[-1]
# 9: this server -> Telegram, drawn in the repo colour
y9 = y + 430
p.append(f'<line x1="{X["trading-signals MCP"]}" y1="{y9}" x2="{X["Telegram"] - 8}" y2="{y9}" stroke="{ACCENT}" stroke-width="1.6" marker-end="url(#g)"/>')
p.append(f'<text x="{X["trading-signals MCP"] + 14}" y="{y9 - 8}" font-size="11" font-weight="700" fill="{MUTED}">9</text>')
p.append(f'<text x="{X["trading-signals MCP"] + 30}" y="{y9 - 8}" font-size="12.5" fill="{ACCENT}">BUY / SELL alert</text>')
p.append(msg(10, y + 476, "Claude Code", "You", "summary of what is actionable", reply=True, color=MUTED))

p.append(f'<line x1="24" y1="{BOTTOM + 14}" x2="{W - 24}" y2="{BOTTOM + 14}" stroke="#E5E7EB"/>')
p.append(f'<line x1="24" y1="{BOTTOM + 34}" x2="54" y2="{BOTTOM + 34}" stroke="{INK}" stroke-width="1.6" marker-end="url(#c)"/>')
p.append(f'<text x="62" y="{BOTTOM + 38}" font-size="11.5" fill="{MUTED}">tool call</text>')
p.append(f'<line x1="134" y1="{BOTTOM + 34}" x2="164" y2="{BOTTOM + 34}" stroke="{MUTED}" stroke-width="1.6" stroke-dasharray="6 4" marker-end="url(#r)"/>')
p.append(f'<text x="172" y="{BOTTOM + 38}" font-size="11.5" fill="{MUTED}">result</text>')
p.append(f'<rect x="232" y="{BOTTOM + 27}" width="14" height="14" rx="2" fill="{ACCENT_BG}" stroke="{ACCENT}"/>')
p.append(f'<text x="252" y="{BOTTOM + 38}" font-size="11.5" fill="{MUTED}">this repo</text>')
p.append("</svg>")

Path(__file__).with_name("architecture.svg").write_text("\n".join(p), encoding="utf-8")
print("wrote docs/architecture.svg")
