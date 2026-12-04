"""Builds assets/*.svg and README.md from profile.toml. Run: python gen.py"""
import tomllib, pathlib, re, base64, urllib.request
from html import escape as esc
from urllib.parse import quote

ROOT = pathlib.Path(__file__).parent
P = tomllib.loads((ROOT / "profile.toml").read_text(encoding="utf-8"))
BLUE, DIM, OFF, WHITE, GREY = P.get("accent", "#2F6BFF"), "#0E1A33", "#101624", "#F2F2F2", "#7A8499"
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


D = "https://cdn.jsdelivr.net/gh/devicons/devicon/icons/"
CH = "https://static.chaos.com/images/assets/000/024/"
FAV = "https://www.google.com/s2/favicons?sz=128&domain="
LOGOS = {  # official colour icons by tool name; other tools try simple-icons, then a pixel monogram
    "sketchup": FAV + "sketchup.com",
    "3dsmax": CH + "111/original/integrations-list-logo-3ds-max-32x32.svg",
    "vray": CH + "029/original/product-bar-icon-v-ray-color-40x40.svg",
    "corona": CH + "034/original/product-bar-icon-corona-color-40x40.svg",
    "enscape": CH + "038/original/product-bar-icon-enscape-color-40x40.svg",
    "d5render": FAV + "d5render.com", "d5": FAV + "d5render.com",
    "photoshop": D + "photoshop/photoshop-original.svg",
    "illustrator": D + "illustrator/illustrator-original.svg",
    "canva": D + "canva/canva-original.svg",
    "msoffice": FAV + "office.com", "microsoftoffice": FAV + "office.com",
    "robloxstudio": FAV + "create.roblox.com",
    "lightroom": FAV + "lightroom.adobe.com", "adobelightroom": FAV + "lightroom.adobe.com",
    "python": D + "python/python-original.svg",
    "html": D + "html5/html5-original.svg",
    "c": D + "csharp/csharp-original.svg",
    "cplusplus": D + "cplusplus/cplusplus-original.svg",
}
MIME = {".svg": "image/svg+xml", ".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".webp": "image/webp", ".gif": "image/gif"}


def key(s):
    return re.sub(r"[^a-z0-9]", "", s.lower().replace("++", "plusplus"))


def data_uri(path):
    return f"data:{MIME[path.suffix.lower()]};base64," + base64.b64encode(path.read_bytes()).decode()


def fetch(url):
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 profile-gen"})
        r = urllib.request.urlopen(req, timeout=15)
        body, ctype = r.read(), r.headers.get_content_type()
        if ctype.startswith("image/") and len(body) > 300:  # tiny = favicon placeholder
            return f"data:{ctype};base64," + base64.b64encode(body).decode()
    except Exception:
        pass  # offline / missing -> next source
    return None


# built-in camera icon (no brand logo for photography)
CAMERA = "data:image/svg+xml;base64," + base64.b64encode(
    b'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#F2F2F2" stroke-width="1.6" stroke-linejoin="round">'
    b'<path d="M8 7l1.4-2.6h5.2L16 7"/><rect x="2.5" y="7" width="19" height="13" rx="3"/><circle cx="12" cy="13.5" r="4"/>'
    b'<circle cx="12" cy="13.5" r="1.6" fill="#2F6BFF" stroke="none"/><circle cx="18" cy="10" r=".9" fill="#F2F2F2" stroke="none"/></svg>').decode()


def logo(tool):
    """logos/<tool>.* (your upload) > official icon > simple-icons > None (monogram)."""
    for f in sorted((ROOT / "logos").glob("*")):
        if f.suffix.lower() in MIME and key(f.stem) == key(tool):
            return data_uri(f)
    k = key(tool)
    if k in ("photography", "camera"):
        return CAMERA
    return (LOGOS.get(k) and fetch(LOGOS[k])) or fetch(f"https://cdn.simpleicons.org/{k}/F2F2F2")


def monogram(tool):
    words = re.findall(r"[A-Za-z0-9#+]+", tool)
    return (words[0][0] + words[1][0]) if len(words) > 1 else tool[:2]


def stack():
    TW, TH, GAP, PER = 218, 168, 12, 5
    out, y = [], 22
    for gi, (title, tools) in enumerate(P["stack"].items()):
        head, _ = dots(title, 0, 0, 3.2, 1.3, WHITE)
        out.append(f'<text x="24" y="{y+19}" fill="{BLUE}" font-size="13" {MONO}>{gi+1:02d}</text>'
                   f'<g transform="translate(58,{y+6})">{head}</g>'
                   f'<rect x="24" y="{y+36}" width="1152" height="1" fill="#1C2A4D"/>')
        y += 52
        for j, (tool, lvl) in enumerate(tools.items()):
            x, ty = 24 + (j % PER) * (TW + GAP), y + (j // PER) * (TH + GAP)
            lvl = max(0, min(10, int(lvl)))
            uri = logo(tool)
            if uri:
                icon = f'<image href="{uri}" x="{x+24}" y="{ty+24}" width="52" height="52" preserveAspectRatio="xMidYMid meet"/>'
            else:
                m, mw = dots(monogram(tool), 0, 0, 4, 1.6, BLUE)
                icon = (f'<rect x="{x+22}" y="{ty+22}" width="56" height="56" rx="12" fill="{OFF}"/>'
                        f'<g transform="translate({x+50-mw/2:.1f},{ty+38})">{m}</g>')
            meter = "".join(f'<circle cx="{x+30+k*12}" cy="{ty+TH-26}" r="3.4" fill="{BLUE if k < lvl else OFF}"/>' for k in range(10))
            out.append(f'<rect x="{x+.5}" y="{ty+.5}" width="{TW-1}" height="{TH-1}" rx="20" fill="#070707" stroke="#1C2A4D"/>{icon}'
                       f'<text x="{x+TW-22}" y="{ty+38}" fill="{GREY}" font-size="12" text-anchor="end" {MONO}>{lvl:02d}/10</text>'
                       f'<text x="{x+24}" y="{ty+112}" fill="{WHITE}" font-size="16" {MONO}>{esc(tool)}</text>{meter}')
        y += ((len(tools) - 1) // PER + 1) * (TH + GAP) + 16
    y += 8
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 {y}" width="1200" height="{y}"><rect width="1200" height="{y}" rx="24" fill="#000"/>{"".join(out)}</svg>'


def no_signal():
    t, w = dots("NO SIGNAL", 0, 0, 7, 2.6, "#3A4255")
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 600 380" width="600" height="380">
<defs>{grid("g", 10)}</defs><rect width="600" height="380" fill="#000"/><rect width="600" height="380" fill="url(#g)"/>
{corners(16, 16, 584, 364, 14)}<g transform="translate({(600-w)/2:.1f},160)">{t}</g>
<text x="300" y="250" fill="{GREY}" font-size="13" letter-spacing="2" text-anchor="middle" {MONO}>ADD IMAGE → works/</text></svg>'''


def caption(p):
    """Dot-matrix room name chip for a slide, from [captions] in profile.toml."""
    cap = P.get("captions", {}).get(pathlib.Path(p).stem, "")
    if not cap:
        return ""
    t, w = dots(cap, 0, 0, 4, 1.5, WHITE)
    return f'<rect x="40" y="40" width="{w+40:.0f}" height="52" rx="26" fill="#000" opacity=".6"/><g transform="translate(60,54)">{t}</g>'


def stats():
    n_proj = sum(1 for w in P.get("works", []) if w.get("image"))
    n_img = sum(1 for f in (ROOT / "works").glob("*") if f.suffix.lower() in IMG)
    n_tool = sum(len(g) for g in P["stack"].values())
    W, H = 1200, 150
    cw, out = W / 3, []
    for i, (v, label) in enumerate([(n_proj, "PROJECTS"), (n_img, "RENDERS"), (n_tool, "TOOLS")]):
        num, nw = dots(f"{v:02d}", 0, 0, 9, 3.4, WHITE, OFF)
        lab, lw = dots(label, 0, 0, 3.4, 1.3, BLUE)
        cx = i * cw + cw / 2
        out.append(f'<g transform="translate({cx-nw/2:.1f},28)">{num}</g><g transform="translate({cx-lw/2:.1f},108)">{lab}</g>')
        if i:
            out.append(f'<rect x="{i*cw:.0f}" y="30" width="1" height="90" fill="#1C2A4D"/>')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">'
            f'<rect width="{W}" height="{H}" rx="24" fill="#000"/>{corners(12, 12, W-12, H-12, 14)}{"".join(out)}</svg>')


def slideshow(key, files):
    """Animated crossfade SVG of a project's images (GitHub strips JS, SMIL still plays)."""
    from PIL import Image  # installed by the workflow
    import io
    W, H, T, n = 1200, 675, 3.5, len(files)
    s, f = 1 / n, 0.12 / n
    dots_ = "".join(f'<circle cx="{60+i*16}" cy="{H-34}" r="4" fill="#3A4255"/>' for i in range(n))
    slides = []
    for i, p in enumerate(files):
        im = Image.open(p).convert("RGB")
        im.thumbnail((960, 540))
        buf = io.BytesIO()
        im.save(buf, "JPEG", quality=58, optimize=True)
        uri = "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()
        anim = "" if n == 1 else (f'<animate attributeName="opacity" values="0;1;1;0;0" keyTimes="0;{f:.4f};{s:.4f};{s+f:.4f};1" '
                                  f'dur="{n*T}s" begin="{i*T}s" repeatCount="indefinite"/>')
        slides.append(f'<g opacity="{1 if n == 1 else 0}">{anim}'
                      f'<image href="{uri}" x="0" y="0" width="{W}" height="{H}" preserveAspectRatio="xMidYMid meet"/>'
                      + caption(p) +
                      f'<circle cx="{60+i*16}" cy="{H-34}" r="4" fill="{BLUE}"/>'
                      f'<text x="{W-60}" y="{H-28}" fill="{WHITE}" font-size="16" letter-spacing="3" text-anchor="end" {MONO}>{i+1:02d} / {n:02d}</text></g>')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">'
            f'<rect width="{W}" height="{H}" fill="#000"/>{"".join(slides)}'
            f'<rect x="40" y="{H-50}" width="{n*16+24}" height="32" rx="16" fill="#000" opacity=".55"/>{dots_}'
            f'{corners(24, 24, W-24, H-24)}</svg>')


LINKS = {  # key: (label, simple-icons logo)
    "instagram": ("Instagram", "instagram"), "behance": ("Behance", "behance"),
    "pinterest": ("Pinterest", "pinterest"), "linkedin": ("LinkedIn", "linkedin"),
    "facebook": ("Facebook", "facebook"), "tiktok": ("TikTok", "tiktok"),
    "youtube": ("YouTube", "youtube"), "line": ("LINE", "line"),
    "website": ("Website", "googlechrome"), "email": ("Email", "gmail"),
}


IMG = (".png", ".jpg", ".jpeg", ".gif", ".webp", ".svg")


def badge(label, logo, href):
    return (f'<a href="{esc(href)}"><img src="https://img.shields.io/badge/{quote(label)}-000000?style=for-the-badge'
            f'&logo={logo}&logoColor={BLUE.lstrip("#")}" alt="{esc(label)}"/></a>')


def grid_table(cells, per):
    return "<table>" + "".join(f"<tr>{''.join(cells[i:i+per])}</tr>" for i in range(0, len(cells), per)) + "</table>"


def readme():
    links = []
    for k, (label, lg) in LINKS.items():
        url = P.get("links", {}).get(k, "").strip()
        if url:
            links.append(badge(label, lg, f"mailto:{url}" if k == "email" and not url.startswith("mailto:") else url))
    links += [badge(l["label"], key(l["label"]), l["url"]) for l in P.get("more_links", []) if l.get("url")]

    works, used = [], {P.get("banner_image", "")}
    todo = [w for w in P.get("works", []) if not w.get("image")]  # no picture yet -> IN PROGRESS list
    for w in P.get("works", []):
        if not w.get("image"):
            continue
        img = w["image"]
        used.add(img)
        pic = f'<img src="{esc(img)}" width="100%"/>'
        if w.get("link"):
            pic = f'<a href="{esc(w["link"])}">{pic}</a>'
        works.append(f'<td width="50%" valign="top">{pic}<br/><b>{esc(w["title"])}</b><br/>'
                     f'<sub>{esc(w.get("desc", ""))}</sub><br/><sub><code>{esc(w.get("tools", ""))}</code></sub></td>')

    shots = [f for f in sorted((ROOT / "works").glob("*")) if f.suffix.lower() in IMG and f"works/{f.name}" not in used]
    names = {re.sub(r"-\d+$", "", pathlib.Path(w["image"]).stem): w["title"] for w in P.get("works", []) if w.get("image")}
    groups = {}
    for f in shots:
        groups.setdefault(re.sub(r"-\d+$", "", f.stem), []).append(f)  # banjob-02.webp -> banjob
    covers = {re.sub(r"-\d+$", "", pathlib.Path(w["image"]).stem): ROOT / w["image"] for w in P.get("works", []) if w.get("image")}
    for k, fs in groups.items():
        cover = [covers[k]] if k in covers and covers[k].exists() else []
        (ROOT / "assets" / f"slides-{k}.svg").write_text(slideshow(k, cover + fs), encoding="utf-8")
    gallery = "\n\n".join(f"#### {esc(names.get(k, k))}\n" + f'<img src="assets/slides-{k}.svg" width="100%" alt="{esc(names.get(k, k))} slideshow"/>' for k in groups)
    allimages = "\n\n".join(f"#### {esc(names.get(k, k))}\n" + grid_table(
        [f'<td width="33%"><a href="{quote("works/" + f.name)}"><img src="{quote("works/" + f.name)}" width="100%"/></a></td>' for f in fs], 3)
        for k, fs in groups.items())
    proc = [f for f in sorted((ROOT / "process").glob("*")) if f.suffix.lower() in IMG]
    pg = {}
    for f in proc:
        pg.setdefault(re.sub(r"-\d+$", "", f.stem), []).append(f)
    pcap = P.get("process_captions", {})
    process = "\n\n".join(f"#### {esc(names.get(k, k))}\n" + grid_table(
        [f'<td width="50%" valign="top"><a href="{quote("process/" + f.name)}"><img src="{quote("process/" + f.name)}" width="100%"/></a>'
         f'<br/><sub>{esc(pcap.get(f.stem, ""))}</sub></td>' for f in fs], 2)
        for k, fs in pg.items())

    about = "\n".join(f"  {l}" for l in P.get("about", []))
    tools = ", ".join(t for g in P["stack"].values() for t in g)
    blocks = {
        "plan": '<img src="assets/plan.svg" width="100%" alt="Animated floor plan drawing itself"/>',
        "about": f"{FENCE}text\n> whoami\n{about}\n\n> status\n  {P['status']}  ·  {P['location']}\n{FENCE}",
        "stack": f'### <code>[#]</code> TOOLKIT\n<img src="assets/stack.svg" width="100%" alt="{esc(tools)}"/>',
        "works": "### <code>[#]</code> SELECTED WORKS\n" + grid_table(works, 2) if works else "",
        "gallery": "### <code>[#]</code> MORE FROM EACH PROJECT\n" + gallery if gallery else "",
        "allimages": "### <code>[#]</code> ALL IMAGES\n" + allimages if allimages else "",
        "process": "### <code>[#]</code> DESIGN PROCESS\n" + process if process else "",
        "inprogress": "### <code>[#]</code> IN PROGRESS\n" + "\n".join(
            f"- **{esc(w['title'])}** — {esc(w.get('desc', ''))} <sub><code>{esc(w.get('tools', ''))}</code></sub>" for w in todo) if todo else "",
        "links": "### <code>[#]</code> LINKS\n<p>\n" + ("\n".join(links) or "<sub><code>LINKS LOADING…</code></sub>") + "\n</p>",
    }
    body, n = [], 0
    for sec in P.get("sections", list(blocks)):
        b = blocks.get(sec, "")
        if b:
            if "[#]" in b:
                n += 1
                b = b.replace("[#]", f"[{n:02d}]")
            body.append(b)
    chips = "&nbsp;·&nbsp;".join(f"<code>{esc(c)}</code>" for c in P.get("chips", []))
    banner_src = P.get("banner_image") or "assets/banner.svg"
    return (f'<!-- AUTO-GENERATED by gen.py — edit profile.toml instead -->\n'
            f'<p align="center"><img src="{esc(banner_src)}" width="100%" alt="{esc(P["name"])}"/></p>\n\n'
            f'<p align="center">\n{chips}\n</p>\n\n<img src="assets/stats.svg" width="100%" alt="stats"/>\n\n' + "\n\n".join(body) +
            '\n\n<p align="center"><sub><code>● ● ● &nbsp;END OF TRANSMISSION&nbsp; ● ● ●</code></sub></p>\n')


def plan():
    """Animated floor plan that draws itself (walls -> openings -> furniture), loops; title block on the right."""
    W, H, T = 1200, 300, 12
    walls = ["M240 260H60V40H660V260H300", "M240 252H68V48H652V252H300", "M400 48V170", "M408 48V170"]
    opens = ["M120 40H220M120 48H220M120 44H220", "M300 260V200", "M300 200A60 60 0 0 0 240 260"]
    furn = ["M500 60H640V160H500Z", "M560 60V160", "M610 72H630V102H610ZM610 118H630V148H610Z",
            "M90 180H230V230H90Z", "M90 192H230", "M132 130A28 28 0 1 0 188 130A28 28 0 1 0 132 130",
            "M290 84H350V136H290Z", "M300 72H340V80H300ZM300 140H340V148H300Z",
            "M440 252V204H652", "M560 228A10 10 0 1 0 580 228A10 10 0 1 0 560 228"]
    dim = ["M60 22H660M60 16V28M660 16V28"]
    seq = [(p, BLUE, 2.4) for p in walls] + [(p, BLUE, 1.6) for p in opens] + [(p, WHITE, 1.3) for p in furn] + [(p, GREY, 1) for p in dim]
    out, n = [], len(seq)
    for i, (d, c, w) in enumerate(seq):
        a = 0.04 + 0.55 * i / n
        b = a + 0.08
        out.append(f'<path d="{d}" pathLength="1" stroke-dasharray="1" stroke-dashoffset="1" fill="none" stroke="{c}" stroke-width="{w}" stroke-linecap="round">'
                   f'<animate attributeName="stroke-dashoffset" values="1;1;0;0;1" keyTimes="0;{a:.3f};{b:.3f};0.9;1" dur="{T}s" repeatCount="indefinite"/></path>')
    fade = f'<animate attributeName="opacity" values="0;0;1;1;0" keyTimes="0;0.6;0.66;0.9;1" dur="{T}s" repeatCount="indefinite"/>'
    lab = "".join(f'<text x="{x}" y="{y}" fill="{GREY}" font-size="11" letter-spacing="2" {MONO}>{t}</text>'
                  for x, y, t in [(250, 210, "LIVING"), (440, 110, "BED"), (300, 70, "DINING"), (470, 245, "KITCHEN")])
    lab += f'<text x="360" y="16" fill="{GREY}" font-size="10" text-anchor="middle" {MONO}>15000</text>'
    title, tw = dots("PLAN 01", 0, 0, 5, 1.9, WHITE)
    rows = [("PROJECT", "STUDIO UNIT"), ("SCALE", "1:50"), ("DRAWN BY", P["name"]), ("STATUS", "DRAWING...")]
    tb = "".join(f'<rect x="740" y="{120+k*36}" width="420" height="1" fill="#1C2A4D"/>'
                 f'<text x="756" y="{143+k*36}" fill="{GREY}" font-size="12" letter-spacing="2" {MONO}>{esc(a)}</text>'
                 f'<text x="1144" y="{143+k*36}" fill="{WHITE}" font-size="12" letter-spacing="2" text-anchor="end" {MONO}>{esc(b)}</text>'
                 for k, (a, b) in enumerate(rows))
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">'
            f'<defs>{grid("pg", 20, "#0B1428")}</defs><rect width="{W}" height="{H}" rx="24" fill="#000"/>'
            f'<rect x="24" y="0" width="680" height="{H}" fill="url(#pg)"/>{corners(12, 12, W-12, H-12, 14)}'
            f'<g transform="translate(10,0)">{"".join(out)}<g opacity="0">{fade}{lab}</g></g>'
            f'<rect x="724" y="40" width="452" height="220" rx="14" fill="none" stroke="#1C2A4D"/>'
            f'<g transform="translate(756,66)">{title}</g>'
            f'<circle cx="1140" cy="82" r="6" fill="{BLUE}"><animate attributeName="opacity" values="1;0.15;1" dur="1.6s" repeatCount="indefinite"/></circle>'
            f'{tb}</svg>')


def watermark():
    """Stamp P["watermark"] as a dot-matrix pill (Nothing style) on each image in works/ and process/ once;
    assets/stamped.txt remembers stamped files so a rebuild never stamps twice."""
    from PIL import Image, ImageDraw
    import hashlib
    mark, log = P.get("watermark", "").upper(), ROOT / "assets" / "stamped.txt"
    done = set(log.read_text().split()) if log.exists() else set()
    G = dict(F, **{"@": "01110100011011110101101111000001111"})
    acc = tuple(int(BLUE[i:i + 2], 16) for i in (1, 3, 5))
    for f in sorted([*(ROOT / "works").glob("*"), *(ROOT / "process").glob("*")]):
        if not mark or f.suffix.lower() not in (".png", ".jpg", ".jpeg", ".webp"):
            continue
        if hashlib.sha1(f.read_bytes()).hexdigest() in done:
            continue
        im = Image.open(f).convert("RGBA")
        S = 4  # draw 4x then shrink = smooth dots
        p = max(3.0, im.width / 300) * S  # dot pitch
        r, pad = p * 0.40, p * 2.0
        chars = [c for c in mark if c in G]
        tw, th = (6 * len(chars) - 1) * p, 7 * p
        w, h = pad * 2 + p * 4 + tw, pad * 2 + th
        rgb, a = Image.new("RGB", (int(w), int(h))), Image.new("L", (int(w), int(h)), 0)  # colour + opacity drawn apart
        dc, da = ImageDraw.Draw(rgb), ImageDraw.Draw(a)
        for dd, fill, edge in ((dc, (6, 8, 14), acc), (da, 165, 210)):
            dd.rounded_rectangle((0, 0, w - 1, h - 1), radius=h / 2, fill=fill, outline=edge, width=int(S))
        cy, cx = h / 2, pad + p * 0.6  # blue REC dot
        dc.ellipse((cx - p * 0.9, cy - p * 0.9, cx + p * 0.9, cy + p * 0.9), fill=acc)
        da.ellipse((cx - p * 0.9, cy - p * 0.9, cx + p * 0.9, cy + p * 0.9), fill=255)
        x0 = pad + p * 4
        for k, ch in enumerate(chars):
            for i, b in enumerate(G[ch]):
                x, y = x0 + (k * 6 + i % 5) * p + p / 2, pad + (i // 5) * p + p / 2
                box = (x - r, y - r, x + r, y + r)
                dc.ellipse(box, fill=(242, 242, 242) if b == "1" else (28, 32, 44))
                da.ellipse(box, fill=240 if b == "1" else 165)
        lay = rgb.convert("RGBA")
        lay.putalpha(a)
        lay = lay.resize((int(w / S), int(h / S)), Image.LANCZOS)
        m = int(p / S * 6)
        im.alpha_composite(lay, (im.width - lay.width - m, im.height - lay.height - m))
        im.convert("RGB").save(f, quality=90)
        done.add(hashlib.sha1(f.read_bytes()).hexdigest())
    log.write_text("\n".join(sorted(done)) + "\n")

if __name__ == "__main__":
    a = ROOT / "assets"
    a.mkdir(exist_ok=True)
    (ROOT / "logos").mkdir(exist_ok=True)
    (ROOT / "works").mkdir(exist_ok=True)
    watermark()  # before slideshows/README so they use stamped images
    (a / "banner.svg").write_text(banner(), encoding="utf-8")
    (a / "stack.svg").write_text(stack(), encoding="utf-8")
    (a / "stats.svg").write_text(stats(), encoding="utf-8")
    (a / "plan.svg").write_text(plan(), encoding="utf-8")
    (a / "no-signal.svg").write_text(no_signal(), encoding="utf-8")
    (ROOT / "README.md").write_text(readme(), encoding="utf-8")
    assert key("C++") == "cplusplus" and monogram("V-Ray") == "VR"
    assert all(len(g) == 35 for g in F.values()), "font glyph must be 35 dots"
    print("built:", P["name"])
