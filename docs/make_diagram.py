"""Writes docs/architecture.svg. Run: python docs/make_diagram.py (no dependencies)."""
from pathlib import Path

W, H = 1200, 470
FONT = "-apple-system, 'Segoe UI', Helvetica, Arial, sans-serif"
INK, MUTED = "#1F2937", "#6B7280"
CLAUDE = ("#F3EEFF", "#8B5CF6", "#6D28D9")
KITE = ("#EAF2FE", "#3B82F6", "#1D4ED8")
MINE = ("#E9F8EF", "#22A05B", "#15803D")
EXT = ("#F1F5F9", "#64748B", "#334155")
ALERT = ("#FFF6E0", "#E0A100", "#A16207")

ICONS = {
    "chat": '<path d="M4 5h16v10H9l-5 4z"/>',
    "chart": '<path d="M4 20V4M4 20h16"/><path d="m7 15 4-5 3 3 5-7"/>',
    "cpu": '<rect x="6" y="6" width="12" height="12" rx="2"/><path d="M9 2v4M15 2v4M9 18v4M15 18v4M2 9h4M2 15h4M18 9h4M18 15h4"/>',
    "bank": '<path d="M3 10 12 4l9 6"/><path d="M5 10v8M9.5 10v8M14.5 10v8M19 10v8M3 20h18"/>',
    "bell": '<path d="M6 16V11a6 6 0 0 1 12 0v5l2 2H4z"/><path d="M10 20a2 2 0 0 0 4 0"/>',
}


def icon(name, x, y, color):
    return (f'<g transform="translate({x},{y}) scale(0.85)" fill="none" stroke="{color}" stroke-width="2" '
            f'stroke-linecap="round" stroke-linejoin="round">{ICONS[name]}</g>')


def box(x, y, w, h, c, ico, title, sub, lines, dashed=False):
    f, s, a = c
    d = ' stroke-dasharray="7 5"' if dashed else ""
    out = [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="12" fill="{f}" stroke="{s}" stroke-width="2"{d}/>',
           f'<circle cx="{x+28}" cy="{y+30}" r="18" fill="#fff" stroke="{s}" stroke-width="1.5"/>',
           icon(ico, x + 18, y + 20, a),
           f'<text x="{x+56}" y="{y+28}" font-size="15" font-weight="700" fill="{INK}">{title}</text>',
           f'<text x="{x+56}" y="{y+46}" font-size="12" font-weight="600" fill="{a}">{sub}</text>']
    for i, l in enumerate(lines):
        out.append(f'<text x="{x+18}" y="{y+76+i*19}" font-size="13" fill="{MUTED}">{l}</text>')
    return "\n".join(out)


def arrow(pts, label=None, lx=0, ly=0, num=None):
    d = "M" + " L".join(f"{x},{y}" for x, y in pts)
    o = f'<path d="{d}" fill="none" stroke="#94A3B8" stroke-width="2" marker-end="url(#a)"/>'
    if label:
        o += f'<text x="{lx}" y="{ly}" font-size="12.5" fill="{MUTED}" text-anchor="middle">{label}</text>'
    if num:
        o += (f'<circle cx="{lx}" cy="{ly-20}" r="11" fill="{INK}"/>'
              f'<text x="{lx}" y="{ly-16}" font-size="12" font-weight="700" fill="#fff" text-anchor="middle">{num}</text>')
    return o


p = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="{FONT}">',
     '<defs><marker id="a" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0 10 5 0 10z" fill="#94A3B8"/></marker></defs>',
     f'<rect width="{W}" height="{H}" rx="18" fill="#fff"/>',
     f'<text x="30" y="44" font-size="20" font-weight="800" fill="{INK}">Two MCP servers, one conversation</text>',
     f'<text x="30" y="68" font-size="14" fill="{MUTED}">Zerodha\'s server fetches the data. This server does the maths and the alerts. Claude moves data between them.</text>']

p.append(box(445, 110, 310, 120, CLAUDE, "chat", "Claude Code", "the orchestrator",
             ["You ask: \"scan my watchlist and", "alert me on anything actionable\""]))
p.append(box(40, 290, 330, 140, KITE, "chart", "Kite MCP", "official, by Zerodha",
             ["prices, history, holdings, positions", "handles the Zerodha login (2FA)", "mcp.kite.trade/mcp"]))
p.append(box(445, 290, 310, 140, MINE, "cpu", "trading-signals MCP", "this repo, 11 tools",
             ["6-strategy scan, pairs z-score,", "market regime, position size,", "pure functions, 17 tests"]))
p.append(box(40, 110, 230, 120, EXT, "bank", "Zerodha", "your broker account", ["live NSE prices", "and your portfolio"]))
p.append(box(830, 290, 330, 140, ALERT, "bell", "Telegram", "your phone", ["formatted BUY / SELL alerts", "bot token in .env, never in code"]))

p += [
    arrow([(150, 232), (150, 288)], "data", 177, 264),
    # Claude asks Kite for data and gets OHLCV back
    arrow([(443, 190), (300, 190), (300, 288)], None),
    arrow([(330, 288), (330, 205), (443, 205)], None),
    f'<text x="378" y="182" font-size="12.5" fill="{MUTED}" text-anchor="middle">get_historical_data</text>',
    f'<text x="386" y="224" font-size="12.5" fill="{MUTED}" text-anchor="middle">OHLCV back</text>',
    f'<circle cx="300" cy="160" r="11" fill="{INK}"/><text x="300" y="164" font-size="12" font-weight="700" fill="#fff" text-anchor="middle">1</text>',
    # Claude passes the arrays to this server and gets signals back
    arrow([(560, 232), (560, 288)], None),
    arrow([(640, 288), (640, 232)], None),
    f'<text x="548" y="266" font-size="12.5" fill="{MUTED}" text-anchor="end">arrays in</text>',
    f'<circle cx="532" cy="246" r="11" fill="{INK}"/><text x="532" y="250" font-size="12" font-weight="700" fill="#fff" text-anchor="middle">2</text>',
    f'<text x="652" y="266" font-size="12.5" fill="{MUTED}">signals + scores</text>',
    f'<circle cx="668" cy="246" r="11" fill="{INK}"/><text x="668" y="250" font-size="12" font-weight="700" fill="#fff" text-anchor="middle">3</text>',
    arrow([(757, 360), (828, 360)], "send_alert", 792, 384, "4"),
]
p.append(f'<text x="30" y="458" font-size="12" fill="{MUTED}">This server never calls the Kite API and never places orders. It only computes on data it is given.</text>')
p.append("</svg>")
Path(__file__).with_name("architecture.svg").write_text("\n".join(p), encoding="utf-8")
print("wrote docs/architecture.svg")
