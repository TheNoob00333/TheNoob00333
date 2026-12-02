"""Builds assets/*.svg and README.md from profile.toml. Run: python gen.py"""
import tomllib, pathlib
from html import escape as esc
from urllib.parse import quote

ROOT = pathlib.Path(__file__).parent
P = tomllib.loads((ROOT / "profile.toml").read_text(encoding="utf-8"))
BLUE, DIM, OFF, WHITE, GREY = "#2F6BFF", "#0E1A33", "#101624", "#F2F2F2", "#7A8499"
FENCE = "~" * 3  # code fence
MONO = "font-family=\"'JetBrains Mono','Courier New',monospace\""

# 5x7 dot-matrix font, rows top->bottom
F = dict(zip("ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789 .-_/:!+#", """
01110100011000111111100011000110001 11110100011000111110100011000111110 01110100011000010000100001000101110
11110100011000110001100011000111110 11111100001000011110100001000011111 11111100001000011110100001000010000
01110100011000010111100011000101111 10001100011000111111100011000110001 01110001000010000100001000010001110
00111000100001000010000101001001100 10001100101010011000101001001010001 10000100001000010000100001000011111
10001110111010110101100011000110001 10001100011100110101100111000110001 01110100011000110001100011000101110
11110100011000111110100001000010000 01110100011000110001101011001001101 11110100011000111110101001001010001
01111100001000001110000010000111110 11111001000010000100001000010000100 10001100011000110001100011000101110
10001100011000110001100010101000100 10001100011000110101101011010101010 10001100010101000100010101000110001
10001100010101000100001000010000100 11111000010001000100010001000011111 01110100011001110101110011000101110
00100011000010000100001000010001110 01110100010000100010001000100011111 11111000100010000010000011000101110
00010001100101010010111110001000010 11111100001111000001000011000101110 00110010001000011110100011000101110
11111000010001000100010000100001000 01110100011000101110100011000101110 01110100011000101111000010001001100
00000000000000000000000000000000000 00000000000000000000000000000000100 00000000000000001110000000000000000
00000000000000000000000000000011111 00001000100001000100010001000010000 00000011000110000000011000110000000
00100001000010000100001000000000100 00000001000010011111001000010000000 01010111110101001010111110101000000
""".split()))


def dots(text, x, y, pitch, r, on=WHITE, off=None):
    """Dot-matrix text; returns (svg, width). off= draws unlit dots too (Nothing look)."""
    out, cx = [], x
    for ch in text.upper():
        g = F.get(ch)
        if g is None:
            continue
        for i, b in enumerate(g):
            px, py = cx + (i % 5) * pitch, y + (i // 5) * pitch
            if b == "1":
                out.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="{r}" fill="{on}"/>')
            elif off:
                out.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="{r}" fill="{off}"/>')
        cx += 6 * pitch
    return "".join(out), cx - x - pitch


def grid(pid, step=12, color=DIM):
    return (f'<pattern id="{pid}" width="{step}" height="{step}" patternUnits="userSpaceOnUse">'
            f'<circle cx="{step/2}" cy="{step/2}" r="1" fill="{color}"/></pattern>')


def corners(x0, y0, x1, y1, s=18):
    d = (f"M{x0} {y0+s}V{y0}H{x0+s} M{x1-s} {y0}H{x1}V{y0+s} "
         f"M{x1} {y1-s}V{y1}H{x1-s} M{x0+s} {y1}H{x0}V{y1-s}")
    return f'<path d="{d}" stroke="{BLUE}" stroke-width="2" fill="none"/>'


def banner():
    W, H = 1200, 360
    name = P["name"]
    n = max(1, sum(c.upper() in F for c in name))
    pitch = min(14.0, 1040 / (6 * n))
    big, bw = dots(name, 0, 0, pitch, round(pitch * 0.36, 1), WHITE, OFF)
    nx, ny = (W - bw) / 2, 118
    role, rw = dots(P["role"], 0, 0, 5, 1.8, BLUE)
    segs = "".join(f'<rect x="{60+i*14}" y="318" width="10" height="6" fill="{BLUE if i < 13 else OFF}"/>' for i in range(20))
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">
<defs>{grid("g")}</defs>
<rect width="{W}" height="{H}" fill="#000"/><rect width="{W}" height="{H}" fill="url(#g)"/>
{corners(24, 24, W-24, H-24)}
<circle cx="66" cy="62" r="6" fill="{BLUE}"><animate attributeName="opacity" values="1;0.15;1" dur="1.6s" repeatCount="indefinite"/></circle>
<text x="82" y="67" fill="{GREY}" font-size="14" letter-spacing="3" {MONO}>REC  //  PORTFOLIO_2026</text>
<text x="{W-60}" y="67" fill="{GREY}" font-size="14" letter-spacing="3" text-anchor="end" {MONO}>[ {esc(P["location"])} ]</text>
<g transform="translate({nx:.1f},{ny})">{big}</g>
<g transform="translate({(W-rw)/2:.1f},{ny + 7*pitch + 26:.1f})">{role}</g>
{segs}
<text x="{60+20*14+12}" y="325" fill="{GREY}" font-size="13" letter-spacing="2" {MONO}>{esc(P["status"])}</text>
<text x="{W-60}" y="325" fill="{WHITE}" font-size="13" letter-spacing="3" text-anchor="end" {MONO}>{esc(P["tagline"])}<tspan fill="{BLUE}"> ▮<animate attributeName="opacity" values="1;0;1" dur="1s" repeatCount="indefinite"/></tspan></text>
<rect x="0" width="{W}" height="2" fill="{BLUE}" opacity="0.18"><animate attributeName="y" from="0" to="{H}" dur="5s" repeatCount="indefinite"/></rect>
</svg>'''


def stack():
    groups = list(P["stack"].items())
    PW, ROW, TOP = 580, 34, 82
    rows_per_line = [max(len(groups[i][1]), len(groups[i+1][1]) if i+1 < len(groups) else 0) for i in range(0, len(groups), 2)]
    heights = [TOP + r * ROW + 20 for r in rows_per_line]
    H = sum(heights) + 20 * (len(heights) - 1)
    out, y = [], 0
    for idx, (title, tools) in enumerate(groups):
        line = idx // 2
        x = 0 if idx % 2 == 0 else 620
        py = sum(heights[:line]) + 20 * line
        h = heights[line]
        head, _ = dots(title, 0, 0, 3.2, 1.3, WHITE)
        out.append(f'<rect x="{x}" y="{py}" width="{PW}" height="{h}" rx="22" fill="#070707" stroke="#1C2A4D"/>'
                   f'<text x="{x+28}" y="{py+42}" fill="{BLUE}" font-size="13" {MONO}>{idx+1:02d}</text>'
                   f'<g transform="translate({x+62},{py+28})">{head}</g>')
        for j, (tool, lvl) in enumerate(tools.items()):
            ty = py + TOP + j * ROW
            lvl = max(0, min(10, int(lvl)))
            bars = "".join(f'<rect x="{x+300+k*22}" y="{ty-12}" width="16" height="14" rx="2" fill="{BLUE if k < lvl else OFF}"/>' for k in range(10))
            out.append(f'<text x="{x+28}" y="{ty}" fill="{WHITE}" font-size="16" {MONO}>{esc(tool)}</text>{bars}')
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 {H}" width="1200" height="{H}">{"".join(out)}</svg>'


def no_signal():
    t, w = dots("NO SIGNAL", 0, 0, 7, 2.6, "#3A4255")
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 600 380" width="600" height="380">
<defs>{grid("g", 10)}</defs><rect width="600" height="380" fill="#000"/><rect width="600" height="380" fill="url(#g)"/>
{corners(16, 16, 584, 364, 14)}<g transform="translate({(600-w)/2:.1f},160)">{t}</g>
<text x="300" y="250" fill="{GREY}" font-size="13" letter-spacing="2" text-anchor="middle" {MONO}>ADD IMAGE → works/</text></svg>'''


LINKS = {  # key: (label, simple-icons logo)
    "instagram": ("Instagram", "instagram"), "behance": ("Behance", "behance"),
    "pinterest": ("Pinterest", "pinterest"), "linkedin": ("LinkedIn", "linkedin"),
    "facebook": ("Facebook", "facebook"), "tiktok": ("TikTok", "tiktok"),
    "youtube": ("YouTube", "youtube"), "line": ("LINE", "line"),
    "website": ("Website", "googlechrome"), "email": ("Email", "gmail"),
}


def readme():
    links = []
    for k, (label, logo) in LINKS.items():
        url = P.get("links", {}).get(k, "").strip()
        if url:
            href = f"mailto:{url}" if k == "email" and "@" in url and not url.startswith("mailto:") else url
            links.append(f'<a href="{esc(href)}"><img src="https://img.shields.io/badge/{quote(label)}-000000?style=for-the-badge&logo={logo}&logoColor=2F6BFF" alt="{label}"/></a>')
    links_md = "\n".join(links) or "<sub><code>LINKS LOADING…</code></sub>"

    works = P.get("works", [])
    cells = []
    for w in works:
        img = w.get("image") or "assets/no-signal.svg"
        pic = f'<img src="{esc(img)}" width="100%"/>'
        if w.get("link"):
            pic = f'<a href="{esc(w["link"])}">{pic}</a>'
        cells.append(f'<td width="50%" valign="top">{pic}<br/><b>{esc(w["title"])}</b><br/>'
                     f'<sub>{esc(w.get("desc", ""))}</sub><br/><sub><code>{esc(w.get("tools", ""))}</code></sub></td>')
    rows = "".join(f"<tr>{''.join(cells[i:i+2])}</tr>" for i in range(0, len(cells), 2))

    about = "\n".join(f"  {l}" for l in P.get("about", []))
    tools = ", ".join(t for g in P["stack"].values() for t in g)
    return f'''<!-- AUTO-GENERATED by gen.py — edit profile.toml instead -->
<p align="center"><img src="assets/banner.svg" width="100%" alt="{esc(P["name"])}"/></p>

<p align="center">
<code>{esc(P["role"])}</code>&nbsp;·&nbsp;<code>3D VISUALIZER</code>&nbsp;·&nbsp;<code>PART-TIME CODER</code>
</p>

{FENCE}text
> whoami
{about}

> status
  {P["status"]}  ·  {P["location"]}
{FENCE}

### <code>[01]</code> TOOLKIT
<img src="assets/stack.svg" width="100%" alt="{esc(tools)}"/>

### <code>[02]</code> SELECTED WORKS
<table>{rows}</table>

### <code>[03]</code> LINKS
<p>
{links_md}
</p>

<p align="center"><sub><code>● ● ● &nbsp;END OF TRANSMISSION&nbsp; ● ● ●</code></sub></p>
'''


if __name__ == "__main__":
    a = ROOT / "assets"
    a.mkdir(exist_ok=True)
    (a / "banner.svg").write_text(banner(), encoding="utf-8")
    (a / "stack.svg").write_text(stack(), encoding="utf-8")
    (a / "no-signal.svg").write_text(no_signal(), encoding="utf-8")
    (ROOT / "README.md").write_text(readme(), encoding="utf-8")
    assert all(len(g) == 35 for g in F.values()), "font glyph must be 35 dots"
    print("built:", P["name"])
