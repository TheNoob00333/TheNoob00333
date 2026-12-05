import tomllib, pathlib, re, base64, urllib.request
from html import escape as esc
from urllib.parse import quote

ROOT = pathlib.Path(__file__).parent
P = tomllib.loads((ROOT / "profile.toml").read_text(encoding="utf-8"))
BLUE, DIM, OFF, WHITE, GREY = P.get("accent", "#2F6BFF"), "#0E1A33", "#101624", "#F2F2F2", "#7A8499"
FENCE = "~" * 3
MONO = "font-family=\"'JetBrains Mono','Courier New',monospace\""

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
LOGOS = {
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
        if ctype.startswith("image/") and len(body) > 300:
            return f"data:{ctype};base64," + base64.b64encode(body).decode()
    except Exception:
        pass
    return None


CAMERA = "data:image/svg+xml;base64," + base64.b64encode(
    b'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#F2F2F2" stroke-width="1.6" stroke-linejoin="round">'
    b'<path d="M8 7l1.4-2.6h5.2L16 7"/><rect x="2.5" y="7" width="19" height="13" rx="3"/><circle cx="12" cy="13.5" r="4"/>'
    b'<circle cx="12" cy="13.5" r="1.6" fill="#2F6BFF" stroke="none"/><circle cx="18" cy="10" r=".9" fill="#F2F2F2" stroke="none"/></svg>').decode()


def logo(tool):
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


def slideshow(key, files, title=""):
    from PIL import Image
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
            + (f'<rect x="{W - 40 - len(title) * 19 - 48}" y="40" width="{len(title) * 19 + 48}" height="52" rx="26" fill="#000" opacity=".6"/>'
            f'<text x="{W - 64}" y="75" fill="{WHITE}" font-size="26" text-anchor="end" {MONO}>{esc(title)}</text>' if title else "") +
            f'{corners(24, 24, W-24, H-24)}</svg>')


LINKS = {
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
    todo = [w for w in P.get("works", []) if not w.get("image")]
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
        groups.setdefault(re.sub(r"-\d+$", "", f.stem), []).append(f)
    covers = {re.sub(r"-\d+$", "", pathlib.Path(w["image"]).stem): ROOT / w["image"] for w in P.get("works", []) if w.get("image")}
    for k, fs in groups.items():
        cover = [covers[k]] if k in covers and covers[k].exists() else []
        (ROOT / "assets" / f"slides-{k}.svg").write_text(slideshow(k, cover + fs, names.get(k, k)), encoding="utf-8")
    left = "<br/>".join(f'<img src="assets/{c}.svg" width="100%" alt="{c}"/>' for c in ("skills", "activity"))
    right = "<br/>".join(f'<img src="assets/slides-{k}.svg" width="100%" alt="{esc(names.get(k, k))}"/>' for k in groups)
    gallery = f'<table><tr><td width="50%" valign="top">{left}</td><td width="50%" valign="top">{right}</td></tr></table>'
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
        "gato": '<a name="gato"><img src="assets/gato.svg" width="100%" alt="Gato - click for more info"/></a>',
        "scan": '<img src="assets/scan.svg" width="100%" alt="Profile scan: ' + esc(P["name"]) + '"/>' if P.get("scan") else "",
        "about": f"{FENCE}text\n> whoami\n{about}\n\n> status\n  {P['status']}  ·  {P['location']}\n{FENCE}",
        "stack": f'### <code>[#]</code> TOOLKIT\n<img src="assets/stack.svg" width="100%" alt="{esc(tools)}"/>',
        "works": "### <code>[#]</code> SELECTED WORKS\n" + grid_table(works, 2) if works else "",
        "gallery": "### <code>[#]</code> OVERVIEW\n" + gallery if gallery else "",
        "allimages": "### <code>[#]</code> ALL IMAGES\n" + allimages if allimages else "",
        "process": "### <code>[#]</code> DESIGN PROCESS\n" + process if process else "",
        "inprogress": "### <code>[#]</code> IN PROGRESS\n" + "\n".join(
            f"- **{esc(w['title'])}** — {esc(w.get('desc', ''))} <sub><code>{esc(w.get('tools', ''))}</code></sub>" for w in todo) if todo else "",
        "links": "### <code>[#]</code> LINKS\n<p>\n" + ("\n".join(links) or "<sub><code>LINKS LOADING…</code></sub>") + "\n</p>",
    }
    hidden, g_on = [], "gato" in P.get("sections", []) and bool(blocks.get("gato"))
    body, n = [], 0
    for sec in P.get("sections", list(blocks)):
        b = blocks.get(sec, "")
        if b:
            if "[#]" in b:
                n += 1
                b = b.replace("[#]", f"[{n:02d}]")
            if sec in P.get("collapse", []) and g_on:
                hidden.append(b)
                continue
            if sec in P.get("collapse", []) and b.startswith("### "):
                head, _, rest = b.partition("\n")
                b = f"<details>\n<summary><b>{head[4:]}</b> &nbsp;<sub>▸ CLICK TO EXPAND</sub></summary>\n\n{rest}\n\n</details>"
            body.append(b)
    if g_on and hidden:
        hidden.insert(0, '<img src="assets/stats.svg" width="100%" alt="stats"/>')
        i = body.index(blocks["gato"])
        body[i] = f'<details>\n<summary>{blocks["gato"]}</summary>\n\n' + "\n\n".join(hidden) + "\n\n</details>"
    chips = "&nbsp;·&nbsp;".join(f"<code>{esc(c)}</code>" for c in P.get("chips", []))
    banner_src = P.get("banner_image") or "assets/banner.svg"
    return (            f'<p align="center"><img src="{esc(banner_src)}" width="100%" alt="{esc(P["name"])}"/></p>\n\n'
            f'<p align="center">\n{chips}\n</p>\n\n' + ("" if g_on and hidden else '<img src="assets/stats.svg" width="100%" alt="stats"/>\n\n') + "\n\n".join(body) +
            '\n\n<p align="center"><sub><code>● ● ● &nbsp;END OF TRANSMISSION&nbsp; ● ● ●</code></sub></p>\n')


def scan():
    from PIL import Image, ImageOps, ImageDraw
    import io
    S = P.get("scan", {})
    W = 1200
    auto = {"projects": sum(1 for w in P.get("works", []) if w.get("image")),
            "renders": sum(1 for f in (ROOT / "works").glob("*") if f.suffix.lower() in IMG),
            "tools": sum(len(g) for g in P["stack"].values())}
    rows = [(k, str(v).format(**auto)) for k, v in S.get("rows", {}).items()]
    usage = list(S.get("usage", {}).items())
    src = S.get("image", "")
    try:
        raw = (ROOT / src).read_bytes() if src else urllib.request.urlopen(
            urllib.request.Request(f"https://github.com/{S.get('github', 'TheNoob00333')}.png?size=200",
                                   headers={"User-Agent": "profile-gen"}), timeout=15).read()
        rgba = Image.open(io.BytesIO(raw)).convert("RGBA")
        bg = Image.new("RGBA", rgba.size, "white")
        im = ImageOps.autocontrast(ImageOps.fit(Image.alpha_composite(bg, rgba).convert("L"), (46, 46)))
        mask = Image.new("L", (46, 46), 0)
        ImageDraw.Draw(mask).ellipse((0, 0, 45, 45), fill=255)
    except Exception:
        im = None
    px, x0, y0 = 9, 64, 108
    dots_ = []
    for j in range(46):
        for i in range(46):
            cx, cy = x0 + i * px, y0 + j * px
            v = 0 if im is None or not mask.getpixel((i, j)) else 1 - im.getpixel((i, j)) / 255
            if v < 0.12:
                dots_.append(f'<circle cx="{cx}" cy="{cy}" r="1.1" fill="{OFF}"/>')
            else:
                dots_.append(f'<circle cx="{cx}" cy="{cy}" r="{1.2 + v * 2.8:.1f}" fill="{WHITE if v > 0.55 else BLUE}"/>')
    ph = 46 * px
    beam = (f'<rect x="{x0-10}" y="{y0-10}" width="{ph+10}" height="36" fill="url(#bm)">'
            f'<animate attributeName="y" values="{y0-40};{y0+ph-10};{y0-40}" dur="4s" repeatCount="indefinite"/></rect>')
    rx, out, t = 600, [], 0.4
    for k, (key_, val) in enumerate(rows):
        y = 122 + k * 30
        out.append(f'<g opacity="0"><animate attributeName="opacity" from="0" to="1" begin="{t:.2f}s" dur="0.15s" fill="freeze"/>'
                   f'<text x="{rx}" y="{y}" fill="{GREY}" font-size="13" letter-spacing="1.5" {MONO}>{esc(key_.upper())}</text>'
                   f'<text x="{rx+170}" y="{y}" fill="{WHITE}" font-size="13" {MONO}>{esc(val)}</text></g>')
        t += 0.22
    yb = 122 + len(rows) * 30 + 18
    if usage:
        out.append(f'<text x="{rx}" y="{yb}" fill="{BLUE}" font-size="12" letter-spacing="2" {MONO}>USAGE.LOG</text>')
    for k, (name, pct) in enumerate(usage):
        y, pct = yb + 26 + k * 26, max(0, min(100, int(pct)))
        bw = 300 * pct / 100
        out.append(f'<text x="{rx}" y="{y}" fill="{GREY}" font-size="12" {MONO}>{esc(name)}</text>'
                   f'<rect x="{rx+170}" y="{y-10}" width="300" height="10" rx="5" fill="{OFF}"/>'
                   f'<rect x="{rx+170}" y="{y-10}" width="0" height="10" rx="5" fill="{BLUE}">'
                   f'<animate attributeName="width" from="0" to="{bw:.0f}" begin="{t:.2f}s" dur="0.9s" fill="freeze"/></rect>'
                   f'<text x="{rx+484}" y="{y}" fill="{WHITE}" font-size="12" {MONO}>{pct}%</text>')
        t += 0.15
    H = max(560, yb + 26 + len(usage) * 26 + 40)
    cmd = esc(S.get("command", "./profile-scan --live"))
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">'
            f'<defs><linearGradient id="bm" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{BLUE}" stop-opacity="0"/>'
            f'<stop offset=".5" stop-color="{BLUE}" stop-opacity=".45"/><stop offset="1" stop-color="{BLUE}" stop-opacity="0"/></linearGradient></defs>'
            f'<rect width="{W}" height="{H}" rx="24" fill="#000"/><rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="24" fill="none" stroke="#1C2A4D"/>'
            + "".join(f'<circle cx="{34+i*20}" cy="30" r="5" fill="{c}"/>' for i, c in enumerate([BLUE, GREY, OFF])) +
            f'<text x="{W/2}" y="35" fill="{GREY}" font-size="13" text-anchor="middle" {MONO}>{esc(P["name"].lower().replace(" ", "-"))}@kmutnb:~$ {cmd}</text>'
            f'<rect x="0" y="56" width="{W}" height="1" fill="#1C2A4D"/>'
            f'<rect x="40" y="76" width="520" height="{H-116}" rx="16" fill="none" stroke="#1C2A4D"/>'
            f'<text x="60" y="96" fill="{BLUE}" font-size="12" letter-spacing="2" {MONO}>VISUAL.MAP</text>'
            f'<rect x="580" y="76" width="580" height="{H-116}" rx="16" fill="none" stroke="#1C2A4D"/>'
            f'<text x="600" y="96" fill="{BLUE}" font-size="12" letter-spacing="2" {MONO}>STATUS.LOG</text>'
            f'<text x="1140" y="96" fill="{GREY}" font-size="12" text-anchor="end" {MONO}>● LIVE<animate attributeName="opacity" values="1;.3;1" dur="1.4s" repeatCount="indefinite"/></text>'
            f'<g>{"".join(dots_)}</g><g clip-path="none">{beam}</g>{"".join(out)}'
            f'<text x="40" y="{H-14}" fill="{GREY}" font-size="11" letter-spacing="2" {MONO}>&gt; SCAN COMPLETE · {len(rows)} FIELDS'
            f'<tspan fill="{BLUE}"> ▮<animate attributeName="opacity" values="1;0;1" dur="1s" repeatCount="indefinite"/></tspan></text></svg>')


def skills():
    import math
    W, H, cx, cy, R = 1200, 1350, 600, 560, 290
    cats = [(k, sum(v.values()) / max(1, len(v))) for k, v in P["stack"].items()]
    n = len(cats)
    pt = lambda i, r: (r * math.sin(2 * math.pi * i / n), -r * math.cos(2 * math.pi * i / n))
    rings = "".join(f'<polygon points="{" ".join(f"{x:.1f},{y:.1f}" for x, y in (pt(i, R * s / 5) for i in range(n)))}" fill="none" stroke="#1C2A4D" stroke-width="2" stroke-dasharray="1 8" stroke-linecap="round"/>' for s in range(1, 6))
    axes = "".join(f'<line x1="0" y1="0" x2="{pt(i, R)[0]:.1f}" y2="{pt(i, R)[1]:.1f}" stroke="#1C2A4D"/>' for i in range(n))
    shape = " ".join(f"{x:.1f},{y:.1f}" for x, y in (pt(i, R * v / 10) for i, (_, v) in enumerate(cats)))
    nodes = "".join(f'<circle cx="{pt(i, R * v / 10)[0]:.1f}" cy="{pt(i, R * v / 10)[1]:.1f}" r="7" fill="{WHITE}"/>' for i, (_, v) in enumerate(cats))
    labels = ""
    for i, (k, v) in enumerate(cats):
        x, y = pt(i, R + 50)
        a = "middle" if abs(x) < 20 else ("start" if x > 0 else "end")
        labels += f'<text x="{x:.1f}" y="{y + 10:.1f}" fill="{GREY}" font-size="30" letter-spacing="2" text-anchor="{a}" {MONO}>{esc(k)}</text>'
    bars, y = "", 1000
    for i, (k, v) in enumerate(cats):
        yy = y + i * 64
        bars += (f'<text x="80" y="{yy}" fill="{GREY}" font-size="28" letter-spacing="2" {MONO}>{esc(k)}</text>'
                 + "".join(f'<circle cx="{560 + d * 48}" cy="{yy - 10}" r="12" fill="{BLUE if d < round(v) else OFF}"/>' for d in range(10))
                 + f'<text x="1120" y="{yy}" fill="{WHITE}" font-size="30" text-anchor="end" {MONO}>{v:.1f}</text>')
    title, _ = dots("SKILL MAP", 0, 0, 9, 3.4, WHITE)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">'
            f'<defs>{grid("sg", 16)}</defs><rect width="{W}" height="{H}" fill="#000"/><rect width="{W}" height="900" fill="url(#sg)" opacity=".5"/>'
            f'{corners(24, 24, W-24, H-24)}<g transform="translate(64,64)">{title}</g>'
            f'<g transform="translate({cx},{cy})">{rings}{axes}<g transform="scale(0)">'
            f'<animateTransform attributeName="transform" type="scale" from="0" to="1" begin="0.3s" dur="1.2s" fill="freeze" calcMode="spline" keyTimes="0;1" keySplines=".2 .8 .2 1"/>'
            f'<polygon points="{shape}" fill="{BLUE}" fill-opacity=".22" stroke="{BLUE}" stroke-width="4" stroke-linejoin="round"/>{nodes}</g>{labels}</g>'
            f'<rect x="64" y="920" width="{W-128}" height="1" fill="#1C2A4D"/>{bars}</svg>')


def activity():
    import datetime
    user = P.get("scan", {}).get("github", "TheNoob00333")
    days, total = [], 0
    try:
        html = urllib.request.urlopen(urllib.request.Request(f"https://github.com/users/{user}/contributions",
                                      headers={"User-Agent": "profile-gen"}), timeout=20).read().decode("utf-8", "replace")
        for td in re.findall(r"<td[^>]*ContributionCalendar-day[^>]*>", html):
            d, lv = re.search(r'data-date="([\d-]+)"', td), re.search(r'data-level="(\d)"', td)
            if d and lv:
                days.append((d.group(1), int(lv.group(1))))
        m = re.search(r"([\d,]+)\s+contributions?\s+in the last year", html)
        total = int(m.group(1).replace(",", "")) if m else 0
    except Exception:
        pass
    days.sort()
    W, H, p, r = 1200, 1350, 20, 7.5
    lv_c = [OFF, "#14306A", "#1F4FB8", BLUE, "#9DB8FF"]
    if not days:
        today = datetime.date.today()
        days = [((today - datetime.timedelta(days=i)).isoformat(), 0) for i in range(370, -1, -1)]
    first = datetime.date.fromisoformat(days[0][0])
    off = (first.weekday() + 1) % 7
    x0, y0 = (W - 53 * p) / 2, 400
    cols, months, seen, per = {}, [], set(), {}
    for d, lv in days:
        dt = datetime.date.fromisoformat(d)
        k = off + (dt - first).days
        c, row = k // 7, k % 7
        cols.setdefault(c, []).append(f'<circle cx="{x0 + c * p + p / 2:.1f}" cy="{y0 + row * p + p / 2:.1f}" r="{r}" fill="{lv_c[lv]}"/>')
        per[(dt.year, dt.month)] = per.get((dt.year, dt.month), 0) + (1 if lv else 0)
        if dt.day <= 7 and row == 0 and (dt.year, dt.month) not in seen:
            seen.add((dt.year, dt.month))
            months.append(f'<text x="{x0 + c * p:.1f}" y="{y0 - 18}" fill="{GREY}" font-size="22" {MONO}>{dt.strftime("%b").upper()}</text>')
    cells = "".join(f'<g opacity="0"><animate attributeName="opacity" from="0" to="1" begin="{0.3 + c * 0.025:.3f}s" dur="0.2s" fill="freeze"/>{"".join(v)}</g>' for c, v in sorted(cols.items()))
    streak = best = 0
    for _, lv in days:
        streak = streak + 1 if lv else 0
        best = max(best, streak)
    cur = 0
    for _, lv in reversed(days):
        if not lv:
            break
        cur += 1
    stat = "".join(f'<text x="{x}" y="680" fill="{GREY}" font-size="26" letter-spacing="2" text-anchor="middle" {MONO}>{a}</text>'
                   f'<text x="{x}" y="748" fill="{WHITE}" font-size="54" text-anchor="middle" {MONO}>{b}</text>'
                   for x, a, b in [(W / 2 - 370, "CURRENT STREAK", f"{cur}D"), (W / 2, "BEST STREAK", f"{best}D"),
                                   (W / 2 + 370, "ACTIVE DAYS", sum(1 for _, lv in days if lv))])
    last = sorted(per.items())[-12:]
    top, bw, bx, base = max([1] + [v for _, v in last]), 64, 100, 1230
    bars = ""
    for i, ((yr, mo), v) in enumerate(last):
        h = 300 * v / top
        x = bx + i * 86
        bars += (f'<rect x="{x}" y="{base - 300}" width="{bw}" height="300" rx="10" fill="{OFF}"/>'
                 f'<rect x="{x}" y="{base}" width="{bw}" height="0" rx="10" fill="{BLUE}">'
                 f'<animate attributeName="height" from="0" to="{h:.0f}" begin="{1 + i * 0.06:.2f}s" dur="0.6s" fill="freeze"/>'
                 f'<animate attributeName="y" from="{base}" to="{base - h:.0f}" begin="{1 + i * 0.06:.2f}s" dur="0.6s" fill="freeze"/></rect>'
                 f'<text x="{x + bw / 2}" y="{base + 40}" fill="{GREY}" font-size="22" text-anchor="middle" {MONO}>{datetime.date(yr, mo, 1).strftime("%b").upper()}</text>'
                 f'<text x="{x + bw / 2}" y="{base - 312}" fill="{WHITE}" font-size="22" text-anchor="middle" {MONO}>{v}</text>')
    title, _ = dots("ACTIVITY", 0, 0, 9, 3.4, WHITE)
    num, nw = dots(str(total), 0, 0, 15, 5.8, WHITE, OFF)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">'
            f'<rect width="{W}" height="{H}" fill="#000"/>{corners(24, 24, W-24, H-24)}<g transform="translate(64,64)">{title}</g>'
            f'<g transform="translate(64,170)">{num}</g><text x="{100 + nw}" y="266" fill="{BLUE}" font-size="30" letter-spacing="2" {MONO}>CONTRIBUTIONS / YEAR</text>'
            f'{"".join(months)}{cells}<rect x="64" y="600" width="{W-128}" height="1" fill="#1C2A4D"/>{stat}'
            f'<rect x="64" y="810" width="{W-128}" height="1" fill="#1C2A4D"/>'
            f'<text x="100" y="870" fill="{BLUE}" font-size="26" letter-spacing="2" {MONO}>ACTIVE DAYS / MONTH</text>{bars}</svg>')


def gato_sprite(path, size=760, cells=88):
    from PIL import Image, ImageDraw
    import io
    im = Image.open(path).convert("RGBA")
    bb = im.getbbox()
    im = im.crop(bb)
    side = max(im.size)
    sq = Image.new("RGBA", (side, side), (0, 0, 0, 0))
    sq.paste(im, ((side - im.width) // 2, side - im.height))
    small = sq.resize((cells, cells), Image.BOX)
    S = 3
    p = size * S / cells
    out = Image.new("RGBA", (size * S, size * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(out)
    acc = tuple(int(BLUE[i:i + 2], 16) for i in (1, 3, 5))
    px = small.load()
    a = lambda x, y: px[x, y][3] if 0 <= x < cells and 0 <= y < cells else 0
    import colorsys
    for y in range(cells):
        for x in range(cells):
            r, g, b, al = px[x, y]
            cx, cy, rr = (x + .5) * p, (y + .5) * p, p * .4
            if al < 110:
                if (x - cells / 2) ** 2 + (y - cells * .55) ** 2 < (cells * .47) ** 2:
                    d.ellipse((cx - rr, cy - rr, cx + rr, cy + rr), fill=(20, 32, 70, 255))
                continue
            h, l, s = colorsys.rgb_to_hls(r / 255, g / 255, b / 255)
            if min(a(x - 1, y), a(x + 1, y), a(x, y - 1), a(x, y + 1)) < 110:
                c = acc
            elif l < .3 and s < .35:
                c = (6, 8, 14) if l < .16 else (70, 76, 92)
            else:
                c = tuple(int(v * 255) for v in colorsys.hls_to_rgb(h, max(l, .45), max(s, .6)))
            d.ellipse((cx - rr, cy - rr, cx + rr, cy + rr), fill=c + (255,))
    out = out.resize((size, size), Image.LANCZOS)
    buf = io.BytesIO()
    out.save(buf, "PNG", optimize=True)
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()


def gato():
    G = P.get("gato", {})
    idle, talk = ROOT / G.get("idle", "assets/gato-idle.png"), ROOT / G.get("talk", "assets/gato-talk.png")
    if not idle.exists():
        return ""
    W, H, sz = 1200, 560, 400
    a = gato_sprite(idle, sz)
    b = gato_sprite(talk, sz) if talk.exists() else a
    x, y = (W - sz) / 2, 70
    T = 4
    say, sw = dots(G.get("say", "MEOW"), 0, 0, 7, 2.7, WHITE)
    btxt, bw = dots(G.get("button", "MORE INFO"), 0, 0, 4, 1.6, WHITE)
    heart = '<path d="M0 6C0 -2 10 -2 10 4C10 -2 20 -2 20 6C20 12 10 18 10 20C10 18 0 12 0 6Z" fill="' + BLUE + '"/>'
    bub_x = x + sz - 40
    swap = f'dur="{T}s" repeatCount="indefinite" calcMode="discrete" keyTimes="0;0.72;0.9;1"'
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">'
            f'<defs>{grid("gg", 14)}</defs><rect width="{W}" height="{H}" rx="24" fill="#000"/><rect width="{W}" height="{H}" rx="24" fill="url(#gg)"/>'
            f'{corners(24, 24, W-24, H-24)}'
            f'<ellipse cx="{W/2}" cy="{y + sz + 4}" rx="120" ry="14" fill="{BLUE}" opacity=".18">'
            f'<animate attributeName="rx" values="120;104;120" dur="1.6s" repeatCount="indefinite"/></ellipse>'
            f'<g><animateTransform attributeName="transform" type="translate" values="0 0;0 -10;0 0" dur="1.6s" repeatCount="indefinite" calcMode="spline" keyTimes="0;.5;1" keySplines=".4 0 .6 1;.4 0 .6 1"/>'
            f'<image href="{a}" x="{x}" y="{y}" width="{sz}" height="{sz}"><animate attributeName="opacity" values="1;0;1;1" {swap}/></image>'
            f'<image href="{b}" x="{x}" y="{y}" width="{sz}" height="{sz}" opacity="0"><animate attributeName="opacity" values="0;1;0;0" {swap}/></image></g>'
            f'<g opacity="0"><animate attributeName="opacity" values="0;1;0;0" {swap}/>'
            f'<rect x="{bub_x}" y="96" width="{sw + 84}" height="76" rx="38" fill="#000" stroke="{BLUE}" stroke-width="2"/>'
            f'<g transform="translate({bub_x + 26},114)">{say}</g><g transform="translate({bub_x + sw + 40},124)">{heart}</g></g>'
            f'<g><animate attributeName="opacity" values="1;.45;1" dur="1.4s" repeatCount="indefinite"/>'
            f'<rect x="{x + sz + 40}" y="318" width="{bw + 84}" height="60" rx="30" fill="#000" stroke="{BLUE}" stroke-width="2.5"/>'
            f'<path d="M{x + sz + 64} 336l18 12l-18 12z" fill="{BLUE}"/><g transform="translate({x + sz + 96},335)">{btxt}</g></g>'
            f'<text x="{W/2}" y="{H - 40}" fill="{GREY}" font-size="16" letter-spacing="4" text-anchor="middle" {MONO}>{esc(G.get("caption", "GATO // DESKTOP CAT"))}</text>'
            f'</svg>')


def watermark():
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
        S = 4
        p = max(3.0, im.width / 300) * S
        r, pad = p * 0.40, p * 2.0
        chars = [c for c in mark if c in G]
        tw, th = (6 * len(chars) - 1) * p, 7 * p
        w, h = pad * 2 + p * 4 + tw, pad * 2 + th
        rgb, a = Image.new("RGB", (int(w), int(h))), Image.new("L", (int(w), int(h)), 0)
        dc, da = ImageDraw.Draw(rgb), ImageDraw.Draw(a)
        for dd, fill, edge in ((dc, (6, 8, 14), acc), (da, 165, 210)):
            dd.rounded_rectangle((0, 0, w - 1, h - 1), radius=h / 2, fill=fill, outline=edge, width=int(S))
        cy, cx = h / 2, pad + p * 0.6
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
    watermark()
    (a / "banner.svg").write_text(banner(), encoding="utf-8")
    (a / "stack.svg").write_text(stack(), encoding="utf-8")
    (a / "stats.svg").write_text(stats(), encoding="utf-8")
    (a / "gato.svg").write_text(gato(), encoding="utf-8")
    (a / "skills.svg").write_text(skills(), encoding="utf-8")
    (a / "activity.svg").write_text(activity(), encoding="utf-8")
    (a / "scan.svg").write_text(scan(), encoding="utf-8")
    (a / "no-signal.svg").write_text(no_signal(), encoding="utf-8")
    (ROOT / "README.md").write_text(readme(), encoding="utf-8")
    assert key("C++") == "cplusplus" and monogram("V-Ray") == "VR"
    assert all(len(g) == 35 for g in F.values()), "font glyph must be 35 dots"
    print("built:", P["name"])
