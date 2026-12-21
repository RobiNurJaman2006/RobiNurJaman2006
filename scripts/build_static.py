"""Build the static animated SVGs: header (portrait + name), about, stack, socials, footer.

Run locally once (needs Pillow for the portrait):  python scripts/build_static.py
"""
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))
from theme import *  # noqa: F401,F403
from portrait import build_cells

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "assets")


def write(name, svg):
    with open(os.path.join(OUT, name), "w", encoding="utf-8") as f:
        f.write(svg)
    print("wrote", name, f"{len(svg) // 1024} KB")


def typing_line(x, y, prompt, text, start, cps=28, cls="t"):
    """Typed text: a background-coloured cover shrinks in steps from left to right."""
    n = len(text)
    dur = n / cps
    w = n * 7.85 + 4
    tx = x + len(prompt) * 7.85 + 8
    return (
        f'<g class="fade" style="animation-delay:{start:.2f}s">'
        f'<text x="{x}" y="{y}" class="g" font-size="13">{esc(prompt)}</text>'
        f'<text x="{tx}" y="{y}" class="{cls}">{esc(text)}</text>'
        f'<rect x="{tx - 1}" y="{y - 13}" width="{w:.0f}" height="18" fill="{BG}" '
        f'style="transform-origin:{tx + w:.0f}px 0;animation:type {dur:.2f}s steps({n}) {start:.2f}s forwards"/>'
        f"</g>"
    )


# --------------------------------------------------------------------------- header
def header():
    W, H = 920, 530
    rnd = random.Random(2006)
    cols, rows, cells = build_cells(os.path.join(OUT, "src", "avatar.jpg"), os.path.join(OUT, "src", "mask.jpg"))
    C = 7  # display px per cell
    px0, py0 = 34, 52
    bands = 10
    band_rows = rows // bands + 1

    rain_css, rain = matrix_rain(W, H, 26, opacity=0.13)

    css = BASE_CSS + rain_css + f"""
.px{{opacity:0;animation:pin .35s ease-out forwards}}
@keyframes pin{{from{{opacity:0;transform:translateY(-14px)}}to{{opacity:1;transform:none}}}}
.eye{{animation:pin .35s ease-out forwards,eye 1.4s ease-in-out 3.2s infinite}}
@keyframes eye{{0%,100%{{fill:{RED}}}50%{{fill:#ffc2cc}}}}
.halo{{opacity:0;animation:halo 1.4s ease-in-out 3.2s infinite}}
@keyframes halo{{0%,100%{{opacity:.25}}50%{{opacity:.85}}}}
.ring{{transform-box:fill-box;transform-origin:center;animation:spin 6s linear infinite}}
.ring2{{transform-box:fill-box;transform-origin:center;animation:spin 9s linear infinite reverse}}
@keyframes spin{{to{{transform:rotate(360deg)}}}}
.lock{{opacity:0;animation:lock 4s steps(1) 3.5s infinite}}
@keyframes lock{{0%,100%{{opacity:1}}50%{{opacity:.25}}}}
.reticle{{opacity:0;transform-box:fill-box;transform-origin:center;animation:zoomin .6s cubic-bezier(.2,1.4,.4,1) 3s forwards}}
@keyframes zoomin{{from{{opacity:0;transform:scale(2.4)}}to{{opacity:1;transform:scale(1)}}}}
.brk{{animation:brk 2s ease-in-out infinite}}
@keyframes brk{{50%{{opacity:.35}}}}
.hex{{animation:hex 7s linear infinite}}
@keyframes hex{{from{{transform:translateY(0)}}to{{transform:translateY(-360px)}}}}
.ticker{{animation:tick 22s linear infinite}}
@keyframes tick{{from{{transform:translateX(0)}}to{{transform:translateX(-1100px)}}}}
.boot{{animation:boot 1.6s steps(1) forwards}}
@keyframes boot{{0%{{opacity:1}}100%{{opacity:0;visibility:hidden}}}}
.bootline{{opacity:0;animation:fade .01s forwards}}
.cyan{{fill:#00e5ff;opacity:0;animation:ghost 4.5s steps(1) 2.6s infinite}}
.band{{animation:glitch 6s steps(1) infinite}}
@keyframes glitch{{0%,90%,100%{{transform:none}}91%{{transform:translateX(7px)}}93%{{transform:translateX(-5px)}}95%{{transform:translateX(3px)}}97%{{transform:none}}}}
.scan{{animation:scan 3.5s linear infinite}}
@keyframes scan{{from{{transform:translateY(-40px)}}to{{transform:translateY(470px)}}}}
.split{{animation:flick 2.2s steps(1) infinite}}
@keyframes flick{{0%,100%{{opacity:.9}}40%{{opacity:.2}}44%{{opacity:1}}70%{{opacity:.5}}}}
.big{{fill:{GREEN};opacity:0;animation:pin .3s ease-out forwards}}
.sub{{fill:{TEXT};opacity:0;animation:pin .3s ease-out forwards}}
.nameglitch{{animation:nglitch 4.5s steps(1) 2.5s infinite}}
@keyframes nglitch{{0%,86%,100%{{transform:none;filter:none}}87%{{transform:translate(-4px,1px)}}89%{{transform:translate(5px,-2px)}}91%{{transform:translate(-2px,0)}}93%{{transform:none}}}}
.ghost{{fill:{RED};opacity:0;animation:ghost 4.5s steps(1) 2.5s infinite}}
@keyframes ghost{{0%,86%,94%,100%{{opacity:0}}87%{{opacity:.7;transform:translate(6px,0)}}90%{{opacity:.5;transform:translate(-6px,2px)}}}}
@keyframes type{{to{{transform:scaleX(0)}}}}
.badge{{fill:none;stroke:{RED};stroke-width:1.5}}
"""

    # contrast-stretch luminance separately for face and mask (percentiles)
    def stretch(kind):
        vals = sorted(l for _, _, k, l in cells if k == kind) or [0, 1]
        lo, hi = vals[int(len(vals) * 0.04)], vals[int(len(vals) * 0.97)]
        return lambda l: min(1.0, max(0.0, (l - lo) / ((hi - lo) or 1)))

    fs, ms = stretch("face"), stretch("mask")

    def face_fill(lum):
        shades = ["#03140d", "#06291c", "#0a4a31", "#0d6b46", "#0f8f5c", "#16b373", "#2ee08f", "#8dffcb"]
        v = fs(lum) ** 1.15
        return shades[min(len(shades) - 1, int(v * len(shades)))]

    def mask_fill(lum):
        shades = ["#6f7778", "#9aa2a3", "#c3c9c9", "#e2e6e6", "#f4f6f6", "#ffffff"]
        v = ms(lum)
        return shades[min(len(shades) - 1, int(v * len(shades)))]

    band_svg = [[] for _ in range(bands)]
    eyes = []
    for c, r, kind, lum in cells:
        x, y = px0 + c * C, py0 + r * C
        delay = 1.3 + r * 0.03 + rnd.random() * 0.5
        if kind == "face":
            fill, cls = face_fill(lum), "px"
        elif kind == "mask":
            fill, cls = mask_fill(lum), "px"
        elif kind == "dark":
            fill, cls = "#020403", "px"
        elif kind == "blush":
            fill, cls = "#f3c4cb", "px"
        else:
            fill, cls = RED, "px eye"
            eyes.append((x, y))
        size = C - 1
        band_svg[min(bands - 1, r // band_rows)].append(
            f'<rect class="{cls}" x="{x}" y="{y}" width="{size}" height="{size}" fill="{fill}" '
            f'style="animation-delay:{delay:.2f}s{",3.2s" if kind == "eye" else ""}"/>'
        )
    pw, ph = cols * C, rows * C
    portrait = []
    for i, b in enumerate(band_svg):
        portrait.append(
            f'<g class="band" style="animation-delay:{3 + i * 0.37:.2f}s">' + "\n".join(b) + "</g>"
        )
    split_x = px0 + (231 - 75) / 7 * C

    # ---- HUD: target reticle on the masked eye, corner brackets, hex stream
    ex = sum(e[0] for e in eyes) / max(1, len(eyes)) + C / 2
    ey = sum(e[1] for e in eyes) / max(1, len(eyes)) + C / 2
    hud = [
        '<defs><filter id="blur" x="-1" y="-1" width="3" height="3"><feGaussianBlur stdDeviation="7"/></filter></defs>',
        f'<ellipse class="halo" cx="{ex:.0f}" cy="{ey:.0f}" rx="30" ry="12" fill="{RED}" filter="url(#blur)"/>',
        f'<g class="reticle">',
        f'<circle class="ring" cx="{ex:.0f}" cy="{ey:.0f}" r="44" fill="none" stroke="{RED}" stroke-width="1.5" stroke-dasharray="10 6 2 6"/>',
        f'<circle class="ring2" cx="{ex:.0f}" cy="{ey:.0f}" r="56" fill="none" stroke="{RED}" stroke-opacity=".5" stroke-dasharray="30 12"/>',
        f'<path d="M{ex - 66:.0f} {ey:.0f}h16M{ex + 50:.0f} {ey:.0f}h16M{ex:.0f} {ey - 66:.0f}v16M{ex:.0f} {ey + 50:.0f}v16" stroke="{RED}" stroke-width="2"/>',
        "</g>",
        f'<g class="lock"><rect x="{ex + 30:.0f}" y="{ey - 84:.0f}" width="118" height="18" fill="{BG}" stroke="{RED}"/>'
        f'<text x="{ex + 89:.0f}" y="{ey - 71:.0f}" text-anchor="middle" class="r" font-size="10" font-weight="700">TARGET LOCKED</text>'
        f'<text x="{ex + 30:.0f}" y="{ey - 90:.0f}" class="m" font-size="9">id: anon_{USER.lower()[-4:]}</text></g>',
    ]
    for bx, by, dx, dy in ((px0 - 10, py0 - 8, 1, 1), (px0 + pw + 10, py0 - 8, -1, 1),
                           (px0 - 10, py0 + ph - 18, 1, -1), (px0 + pw + 10, py0 + ph - 18, -1, -1)):
        hud.append(f'<path class="brk" d="M{bx} {by + 22 * dy}V{by}H{bx + 22 * dx}" fill="none" stroke="{GREEN}" stroke-width="2.5"/>')
    hexrows = "".join(
        f'<text x="372" y="{60 + i * 14}" font-size="9" fill="{GREEN_DIM}">{rnd.randrange(16**4):04x} {rnd.randrange(16**4):04x}</text>'
        for i in range(54)
    )
    hud.append(f'<clipPath id="hexclip"><rect x="368" y="48" width="56" height="400"/></clipPath>'
               f'<g clip-path="url(#hexclip)" opacity=".55"><g class="hex">{hexrows}</g></g>')
    tick_txt = ("[SYS] uplink secure  ::  [NET] tor circuit established  ::  [SCAN] 1337 hosts mapped  ::  "
                "[VPN] node: kuningan-01  ::  [AUTH] 2FA ok  ::  [LOG] traces wiped  ::  ")
    ticker = [
        f'<rect x="1" y="{H - 30}" width="{W - 2}" height="29" fill="{PANEL}"/>',
        f'<line x1="1" y1="{H - 30}" x2="{W - 1}" y2="{H - 30}" stroke="{BORDER}"/>',
        f'<clipPath id="tk"><rect x="190" y="{H - 30}" width="{W - 400}" height="29"/></clipPath>',
        f'<g clip-path="url(#tk)"><text class="ticker" x="190" y="{H - 11}" font-size="11" fill="{GREEN_DIM}">{esc(tick_txt * 3)}</text></g>',
        f'<circle class="blink" cx="22" cy="{H - 15}" r="4" fill="{RED}"/><text x="32" y="{H - 11}" class="r" font-size="11" font-weight="700">REC</text>',
        f'<text x="62" y="{H - 11}" class="m" font-size="11">● LIVE  ::</text>',
    ]
    boot_lines = ["> booting kali-rolling 2026.4 ...", "> loading kernel modules ......... [ok]",
                  "> mounting /dev/identity ......... [ok]", "> decrypting face.bin ............ [ok]",
                  "> spawning shell :: welcome, operator"]
    boot = [f'<g class="boot"><rect width="{W}" height="{H}" fill="{BG}"/>']
    for i, l in enumerate(boot_lines):
        boot.append(f'<text class="bootline" style="animation-delay:{i * 0.25:.2f}s" x="40" y="{200 + i * 22}" font-size="14" fill="{GREEN if i < 4 else RED}">{esc(l)}</text>')
    boot.append("</g>")

    nx, ny, ncell = 410, 92, 16
    name_w = pixel_text_width(NAME, ncell)
    sub_cell = 6

    body = [
        svg_open(W, H, css, f"{USER} – human/hacker profile header"),
        '<defs><clipPath id="clip"><rect x="0" y="0" width="920" height="530" rx="14"/></clipPath>'
        f'<linearGradient id="scan" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{GREEN}" stop-opacity="0"/>'
        f'<stop offset=".5" stop-color="{GREEN}" stop-opacity=".22"/><stop offset="1" stop-color="{GREEN}" stop-opacity="0"/></linearGradient>'
        '<pattern id="lines" width="4" height="4" patternUnits="userSpaceOnUse"><rect width="4" height="1" fill="#000" opacity=".35"/></pattern></defs>',
        f'<rect class="frame" x="1" y="1" width="{W - 2}" height="{H - 2}" rx="14"/>',
        '<g clip-path="url(#clip)">',
        rain,
        # title bar
        f'<rect x="1" y="1" width="{W - 2}" height="30" fill="{PANEL}"/>',
        f'<circle cx="22" cy="16" r="5.5" fill="{RED}"/><circle cx="40" cy="16" r="5.5" fill="#ffbd2e"/><circle cx="58" cy="16" r="5.5" fill="{GREEN}"/>',
        f'<text x="{W / 2}" y="21" text-anchor="middle" class="m" font-size="12">robi@kuningan: ~/profile — ssh root@github.com</text>',
        # portrait
        *portrait,
        f'<rect class="split r" x="{split_x - 1:.0f}" y="{py0 + 60}" width="2" height="{ph - 120}"/>',
        f'<rect class="scan" x="{px0 - 6}" y="{py0}" width="{pw + 12}" height="40" fill="url(#scan)"/>',
        f'<rect x="{px0}" y="{py0}" width="{pw}" height="{ph}" fill="url(#lines)"/>',
        f'<text x="{px0 + pw * 0.25:.0f}" y="{H - 42}" text-anchor="middle" class="g" font-size="11">[ HUMAN ]</text>',
        f'<text x="{px0 + pw * 0.75:.0f}" y="{H - 42}" text-anchor="middle" class="r" font-size="11">[ HACKER ]</text>',
        *hud,
        # name
        '<g class="nameglitch">',
        f'<g class="ghost">{pixel_text(NAME, nx, ny, ncell, cls="r", size_ratio=0.88)}</g>',
        f'<g class="cyan">{pixel_text(NAME, nx - 5, ny + 2, ncell, cls="pt", size_ratio=0.88)}</g>',
        pixel_text(NAME, nx, ny, ncell, cls="big", size_ratio=0.88, delay_step=1.4, rnd=rnd, base=1.4),
        "</g>",
        pixel_text(SUBNAME, nx + 2, ny + 7 * ncell + 26, sub_cell, cls="sub", size_ratio=0.85, delay_step=1.0, rnd=rnd, base=1.6),
        f'<rect x="{nx + 2}" y="{ny + 7 * ncell + 82}" width="{name_w - 2}" height="2" fill="{GREEN_DARK}"/>',
        typing_line(nx, 330, "$ whoami", "Robi Nur Jaman // Sistem Informasi", 2.2),
        typing_line(nx, 356, "$ cat school", "Universitas Kuningan", 3.6),
        typing_line(nx, 382, "$ locate me", "Kuningan, Jawa Barat, ID", 4.6),
        typing_line(nx, 408, "$ ./status", "half human, half hacker. ethical by choice.", 5.6),
        f'<g class="fade" style="animation-delay:7.4s"><text x="{nx}" y="440" class="g" font-size="13">$</text>'
        f'<rect class="blink" x="{nx + 14}" y="429" width="9" height="15" fill="{GREEN}"/></g>',
        f'<g class="fade" style="animation-delay:7s"><rect class="badge" x="{W - 196}" y="456" width="170" height="24" rx="3"/>'
        f'<text x="{W - 111}" y="473" text-anchor="middle" class="r" font-size="12" font-weight="700">ACCESS GRANTED</text></g>',
        *ticker,
        *boot,
        "</g></svg>",
    ]
    write("header.svg", "\n".join(body))


# --------------------------------------------------------------------------- about (git log --graph)
COMMITS = [
    ("e4c1a9f", "HEAD -> main", "hacking my way into full-stack development"),
    ("9b7d2c1", None, "learning Python, Java, PHP & Linux (Kali · Arch)"),
    ("51fa0e3", None, "shipped 14+ web projects (HTML · SCSS · JavaScript)"),
    ("c08d7b2", None, "joined Prodi Sistem Informasi"),
    ("7a3e6f4", None, "enrolled at Universitas Kuningan"),
    ("2006ab1", None, "init: born & raised in Kuningan, Jawa Barat"),
]


def about():
    W = 920
    H = 70 + len(COMMITS) * 34 + 18
    css = BASE_CSS + f"""
.node{{fill:{BG};stroke:{RED};stroke-width:2.5}}
.line{{stroke:{RED};stroke-width:2.5;stroke-dasharray:400;stroke-dashoffset:400;animation:draw 2.2s ease forwards .2s}}
@keyframes draw{{to{{stroke-dashoffset:0}}}}
.ref{{fill:{RED};font-weight:700}}
.hash{{fill:#ffbd2e}}
"""
    out = [svg_open(W, H, css, "about – git log --graph"), f'<rect class="frame" x="1" y="1" width="{W - 2}" height="{H - 2}" rx="12"/>']
    out.append(section_header(26, 36, "about", "git log --graph --oneline"))
    y0 = 74
    out.append(f'<line class="line" x1="40" y1="{y0}" x2="40" y2="{y0 + (len(COMMITS) - 1) * 34}"/>')
    for i, (h, ref, msg) in enumerate(COMMITS):
        y = y0 + i * 34
        d = 0.3 + i * 0.35
        refs = f'<tspan class="ref">({esc(ref)}) </tspan>' if ref else ""
        out.append(
            f'<g class="fade" style="animation-delay:{d:.2f}s"><circle class="node" cx="40" cy="{y}" r="6"/>'
            f'<text x="62" y="{y + 5}" class="t"><tspan class="hash">{h}</tspan>  {refs}{esc(msg)}</text>'
            f'<text x="{W - 26}" y="{y + 5}" text-anchor="end" class="m" font-size="11">{["now", "2026", "2025", "2024", "2024", "2006"][i]}</text></g>'
        )
    out.append("</svg>")
    write("about.svg", "\n".join(out))


# --------------------------------------------------------------------------- stack (real logos, embedded)
import base64
import re as _re

ICONS = os.path.join(OUT, "src", "icons")
LANG_OS = [
    ("Python", "python-original.svg", "#3776ab"),
    ("Java", "java-original.svg", "#e76f00"),
    ("PHP", "php-original.svg", "#777bb4"),
    ("JavaScript", "javascript-original.svg", "#f7df1e"),
    ("Linux", "tux.png", "#fcc624"),
    ("Kali Linux", "kalilinux-original.svg", "#2777ff"),
    ("Arch Linux", "archlinux-original.svg", "#1793d1"),
]
TOOLS = [
    ("Git", "git-original.svg", "#f05032"),
    ("Bash", "bash-original.svg", "#4eaa25"),
    ("VS Code", "vscode-original.svg", "#007acc"),
    ("Docker", "docker-original.svg", "#2496ed"),
    ("Vim", "vim-original.svg", "#019733"),
    ("Tor", "si-torproject.svg", "#a86fd1"),
    ("OWASP", "si-owasp.svg", "#e8e8e8"),
]
ARSENAL = [
    ("Nmap", "px:eye", "#4fc3f7"),
    ("Wireshark", "si-wireshark.svg", "#1679a7"),
    ("Metasploit", "si-metasploit.svg", "#2596cd"),
    ("Burp Suite", "si-burpsuite.svg", "#ff6633"),
    ("sqlmap", "px:db", "#ffca28"),
    ("John the Ripper", "px:lock", "#ff2a4d"),
    ("Hydra", "px:hydra", "#66bb6a"),
    ("Hashcat", "px:cat", "#e0e0e0"),
]
ARSENAL2 = [
    ("Aircrack-ng", "px:wifi", "#29b6f6"),
    ("Nikto", "px:bug", "#ef5350"),
    ("Gobuster", "px:loupe", "#26c6da"),
    ("Netcat", "px:nc", "#00ff9c"),
    ("HackTheBox", "si-hackthebox.svg", "#9fef00"),
    ("TryHackMe", "si-tryhackme.svg", "#c11111"),
]

# 12x12 pixel icons for tools that have no official logo
PIXEL_ICONS = {
    "eye": ["............", "...######...", ".##......##.", "#....##....#", "#...####...#", "#...####...#",
            "#....##....#", ".##......##.", "...######...", "............"],
    "db": ["..########..", ".#........#.", ".##########.", ".#........#.", ".##########.", ".#........#.",
           ".##########.", ".#........#.", "..########..", "........#...", ".......#....", "......##...."],
    "lock": ["...####.....", "..#....#....", "..#....#....", "..#.....#...", ".##########.", ".#...##...#.",
             ".#..#..#..#.", ".#...##...#.", ".#...#....#.", ".##########."],
    "hydra": ["##...##...##", "##...##...##", ".#...##...#.", "..#..##..#..", "...#.##.#...", "....####....",
              "...######...", "..########..", "..########..", ".##########."],
    "cat": ["#..........#", "##........##", "#.#......#.#", "#..######..#", "#..........#", "#..#....#..#",
            "#..........#", "#...#..#...#", ".#...##...#.", "..########.."],
    "wifi": ["..########..", ".#........#.", "#..######..#", "..#......#..", ".#..####..#.", "...#....#...",
             "....#..#....", ".....##.....", ".....##....."],
    "bug": ["#...####...#", ".#.######.#.", "..########..", "###.####.###", "..########..", ".#.######.#.",
            "#..######..#", "....####...."],
    "loupe": ["..####......", ".#....#.....", "#......#....", "#......#....", "#......#....", ".#....#.....",
              "..####.#....", ".......##...", "........##..", ".........##."],
    "nc": ["############", "#..........#", "#.#........#", "#..#.......#", "#...#......#", "#..#.......#",
           "#.#...####.#", "#..........#", "############"],
}


def pixel_icon(key, x, y, size, color):
    rows = PIXEL_ICONS[key]
    cell = size / 12
    oy = y + (12 - len(rows)) * cell / 2
    out = [f'<g class="pxi" fill="{color}">']
    for r, row in enumerate(rows):
        for c, ch in enumerate(row):
            if ch == "#":
                out.append(f'<rect x="{x + c * cell:.1f}" y="{oy + r * cell:.1f}" width="{cell - .6:.1f}" height="{cell - .6:.1f}"/>')
    out.append("</g>")
    return "".join(out)


def icon_uri(fname, color):
    path = os.path.join(ICONS, fname)
    raw = open(path, "rb").read()
    if fname.endswith(".png"):
        return "data:image/png;base64," + base64.b64encode(raw).decode()
    svg = raw.decode("utf-8")
    if fname.startswith("si-"):  # simple-icons are monochrome black: paint them in brand colour
        svg = svg.replace("<path ", f'<path fill="{color}" ', 1)
    svg = _re.sub(r"\s+", " ", svg)
    return "data:image/svg+xml;base64," + base64.b64encode(svg.encode()).decode()


def stack():
    W = 920
    th, gap = 108, 12
    groups = [
        ("stack", "ls ~/langs ~/os | wc -l", LANG_OS),
        ("tools", "which $(cat ~/.toolbox)", TOOLS),
        ("arsenal", "msfconsole -q -x 'show tools'", ARSENAL),
        (None, None, ARSENAL2),
    ]
    H = 30 + sum((th + (44 if lbl else 14)) for lbl, _, _ in groups) + 20
    css = BASE_CSS + f"""
.tile{{fill:{PANEL};stroke:{BORDER};stroke-width:1.5}}
.pop{{opacity:0;transform-box:fill-box;transform-origin:center;animation:pop .45s cubic-bezier(.2,1.6,.4,1) forwards}}
@keyframes pop{{from{{opacity:0;transform:scale(.4)}}to{{opacity:1;transform:scale(1)}}}}
.hover{{animation:float 3s ease-in-out infinite}}
@keyframes float{{50%{{transform:translateY(-4px)}}}}
.glowbar{{animation:gb 2.4s ease-in-out infinite}}
@keyframes gb{{50%{{opacity:.35}}}}
.armed{{animation:armed 1.2s steps(1) infinite}}
@keyframes armed{{50%{{fill:#2a0a10}}}}
.beam{{animation:beam 4s ease-in-out infinite}}
@keyframes beam{{0%{{transform:translateX(0)}}50%{{transform:translateX(880px)}}100%{{transform:translateX(0)}}}}
.pxi{{animation:pxg 5s steps(1) infinite}}
@keyframes pxg{{0%,92%,100%{{transform:none;opacity:1}}93%{{transform:translateX(3px);opacity:.6}}95%{{transform:translateX(-2px)}}97%{{transform:none;opacity:1}}}}
"""
    names = [n for _, _, items in groups for n, _, _ in items]
    out = [svg_open(W, H, css, "stack, tools & arsenal: " + ", ".join(names)),
           f'<rect class="frame" x="1" y="1" width="{W - 2}" height="{H - 2}" rx="12"/>',
           f'<defs><linearGradient id="bm" x1="0" x2="1"><stop offset="0" stop-color="{RED}" stop-opacity="0"/>'
           f'<stop offset=".5" stop-color="{RED}" stop-opacity=".16"/><stop offset="1" stop-color="{RED}" stop-opacity="0"/></linearGradient></defs>']
    y = 22
    k = 0
    arsenal_top = None
    for lbl, cmd, items in groups:
        if lbl:
            y += 22
            out.append(section_header(26, y, lbl, f"{cmd}  →  {len(items) + (len(ARSENAL2) if lbl == 'arsenal' else 0)}"))
            y += 14
            if lbl == "arsenal":
                arsenal_top = y
        else:
            y += 4
        n = len(items)
        w_tile = 98 if n >= 8 else 104
        x0 = (W - (n * w_tile + (n - 1) * gap)) / 2
        sec = lbl in (None, "arsenal")
        for i, (name, fname, col) in enumerate(items):
            x = x0 + i * (w_tile + gap)
            d = 0.3 + k * 0.08
            k += 1
            if fname.startswith("px:"):
                icon = pixel_icon(fname[3:], x + (w_tile - 48) / 2, y + 16, 48, col)
            else:
                icon = f'<image x="{x + (w_tile - 50) / 2:.0f}" y="{y + 16}" width="50" height="50" href="{icon_uri(fname, col)}"/>'
            led = (f'<rect class="armed" style="animation-delay:{(k % 5) * 0.2:.1f}s" x="{x + w_tile - 14:.0f}" y="{y + 9}" width="6" height="6" fill="{RED}"/>'
                   if sec else "")
            label_size = 10.5 if len(name) > 11 else 11.5
            out.append(
                f'<g class="hover" style="animation-delay:{k * 0.25:.1f}s"><g class="pop" style="animation-delay:{d:.2f}s">'
                f'<rect class="tile" x="{x:.0f}" y="{y}" width="{w_tile}" height="{th}" rx="8"/>'
                f'<rect class="glowbar" x="{x:.0f}" y="{y}" width="{w_tile}" height="3" fill="{col}"/>'
                f'{icon}{led}'
                f'<text x="{x + w_tile / 2:.0f}" y="{y + th - 14}" text-anchor="middle" class="t" font-size="{label_size}">{esc(name)}</text></g></g>'
            )
        y += th
    # red scanner beam sweeping over the arsenal
    out.append(f'<rect class="beam" x="0" y="{arsenal_top}" width="60" height="{y - arsenal_top}" fill="url(#bm)"/>')
    out.append("</svg>")
    write("stack.svg", "\n".join(out))


# --------------------------------------------------------------------------- workstation (hacker at the computer)
def workstation():
    W, H = 920, 360
    rnd = random.Random(42)
    rain_css, rain = matrix_rain(W, H, 30, seed=11, opacity=0.07)
    css = BASE_CSS + rain_css + f"""
.scroll{{animation:scroll 9s linear infinite}}
@keyframes scroll{{from{{transform:translateY(0)}}to{{transform:translateY(-{18 * 14}px)}}}}
.prog{{transform-origin:0 0;animation:prog 7s steps(28) infinite}}
@keyframes prog{{0%{{transform:scaleX(0)}}80%,100%{{transform:scaleX(1)}}}}
.granted{{opacity:0;animation:granted 7s steps(1) infinite}}
@keyframes granted{{0%,80%{{opacity:0}}82%,86%,90%,94%{{opacity:1}}84%,88%,92%{{opacity:.2}}}}
.pct{{animation:pct 7s steps(1) infinite}}
@keyframes pct{{0%,80%{{opacity:1}}81%,100%{{opacity:0}}}}
.bob{{animation:bob 2.6s ease-in-out infinite}}
@keyframes bob{{50%{{transform:translateY(2px)}}}}
.handL{{animation:tap .32s steps(1) infinite}}
.handR{{animation:tap .32s steps(1) .16s infinite}}
@keyframes tap{{50%{{transform:translateY(-4px)}}}}
.key{{fill:#0f1f19}}
.kf{{animation:kf 1.3s steps(1) infinite}}
@keyframes kf{{0%,70%{{fill:#0f1f19}}72%,100%{{fill:{GREEN}}}}}
.led{{animation:led 1s steps(1) infinite}}
@keyframes led{{50%{{fill:#03140d}}}}
.glow{{animation:flick 3s ease-in-out infinite}}
@keyframes flick{{0%,100%{{opacity:.55}}47%{{opacity:.7}}50%{{opacity:.4}}53%{{opacity:.65}}}}
.steam{{opacity:0;animation:steam 3s ease-out infinite}}
@keyframes steam{{0%{{opacity:0;transform:translateY(0)}}30%{{opacity:.6}}100%{{opacity:0;transform:translateY(-26px)}}}}
.reye{{animation:reye 2.2s steps(1) infinite}}
@keyframes reye{{0%,90%{{fill:#00e5ff}}92%,96%{{fill:#03140d}}}}
.radar{{transform-origin:118px 88px;animation:spin 3s linear infinite}}
@keyframes spin{{to{{transform:rotate(360deg)}}}}
"""
    # fake terminal lines on the big screen
    lines = [
        "root@kali:~# nmap -sV -T4 target.local",
        "[+] 22/tcp   open  ssh      OpenSSH 9.6",
        "[+] 80/tcp   open  http     nginx 1.25",
        "[+] 443/tcp  open  https    TLS 1.3",
        "root@kali:~# python3 exploit.py --mode=learn",
        "[*] loading payload ........ ok",
        "[*] bypassing firewall ..... ok",
        "0x7f3a 4f 42 49 20 4e 55 52 20 4a 41 4d 41",
        "0x7f46 4e 20 53 49 20 55 4e 49 4b 55 20 21",
        "root@kali:~# ssh robi@kuningan",
        "[+] welcome back, RobiNurJaman2006",
        "root@kali:~# cat skills.txt | grep -i hack",
        "[*] ethical hacking :: still learning",
        "[*] linux :: arch / kali / ubuntu",
    ]
    sx, sy, sw, sh = 430, 46, 360, 196
    block = "".join(
        f'<text x="{sx + 14}" y="{sy + 44 + j * 18}" font-size="11" '
        f'fill="{RED if l.startswith("root") else (GREEN if l.startswith("[+]") else TEXT)}">{esc(l)}</text>'
        for j, l in enumerate(lines + lines)
    )
    keys = []
    for r in range(3):
        for c in range(14):
            cls = "key kf" if rnd.random() < 0.25 else "key"
            st = f' style="animation-delay:{rnd.random() * 1.3:.2f}s"' if "kf" in cls else ""
            keys.append(f'<rect class="{cls}"{st} x="{352 + c * 11 + r * 3}" y="{281 + r * 5}" width="9" height="3.5" rx="1"/>')
    rack_leds = "".join(
        f'<rect class="led" style="animation-delay:{rnd.random():.2f}s;animation-duration:{0.6 + rnd.random() * 1.4:.2f}s" '
        f'x="{50 + (i % 4) * 9}" y="{150 + (i // 4) * 26}" width="5" height="4" fill="{GREEN if rnd.random() < .7 else RED}"/>'
        for i in range(24)
    )
    out = [
        svg_open(W, H, css, "hacker at the workstation"),
        f'<defs><clipPath id="screen"><rect x="{sx}" y="{sy + 26}" width="{sw}" height="{sh - 56}"/></clipPath>'
        f'<radialGradient id="glow" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="{GREEN}" stop-opacity=".35"/><stop offset="1" stop-color="{GREEN}" stop-opacity="0"/></radialGradient>'
        f'<clipPath id="ws"><rect width="{W}" height="{H}" rx="12"/></clipPath></defs>',
        f'<rect class="frame" x="1" y="1" width="{W - 2}" height="{H - 2}" rx="12"/>',
        '<g clip-path="url(#ws)">',
        rain,
        section_header(26, 36, "workstation", "ssh robi@kuningan -- ./hack --ethical"),
        # screen light spilling into the room
        f'<ellipse class="glow" cx="{sx + sw / 2}" cy="{sy + sh / 2 + 20}" rx="330" ry="170" fill="url(#glow)"/>',
        # server rack (left)
        f'<rect x="36" y="128" width="64" height="176" rx="4" fill="#0a1411" stroke="{BORDER}"/>',
        *[f'<rect x="42" y="{140 + i * 26}" width="52" height="20" rx="2" fill="#07100d" stroke="#14382a"/>' for i in range(6)],
        rack_leds,
        # small radar monitor on the rack
        f'<rect x="86" y="58" width="64" height="60" rx="4" fill="#07100d" stroke="{BORDER}"/>',
        f'<circle cx="118" cy="88" r="22" fill="none" stroke="{GREEN_DARK}"/><circle cx="118" cy="88" r="12" fill="none" stroke="{GREEN_DARK}"/>',
        f'<path class="radar" d="M118 88 L140 88 A22 22 0 0 0 133 72 Z" fill="{GREEN}" opacity=".45"/>',
        f'<circle class="led" cx="128" cy="80" r="2" fill="{RED}"/>',
        # desk
        f'<rect x="150" y="300" width="740" height="12" rx="2" fill="#13241d"/>',
        f'<rect x="170" y="312" width="10" height="48" fill="#0d1a15"/><rect x="860" y="312" width="10" height="48" fill="#0d1a15"/>',
        # monitor
        f'<rect x="{sx - 12}" y="{sy - 12}" width="{sw + 24}" height="{sh + 24}" rx="10" fill="#0c1512" stroke="{BORDER}" stroke-width="2"/>',
        f'<rect x="{sx}" y="{sy}" width="{sw}" height="{sh}" fill="#020806"/>',
        f'<rect x="{sx}" y="{sy}" width="{sw}" height="22" fill="#0b1c15"/>',
        f'<circle cx="{sx + 12}" cy="{sy + 11}" r="4" fill="{RED}"/><circle cx="{sx + 26}" cy="{sy + 11}" r="4" fill="#ffbd2e"/><circle cx="{sx + 40}" cy="{sy + 11}" r="4" fill="{GREEN}"/>',
        f'<text x="{sx + sw / 2}" y="{sy + 15}" text-anchor="middle" class="m" font-size="10">root@kali — target: github.com/{USER}</text>',
        f'<g clip-path="url(#screen)"><g class="scroll">{block}</g></g>',
        f'<rect x="{sx + 14}" y="{sy + sh - 22}" width="{sw - 28}" height="10" fill="{GREEN_DARK}"/>',
        f'<rect class="prog" style="transform-origin:{sx + 14}px 0" x="{sx + 14}" y="{sy + sh - 22}" width="{sw - 28}" height="10" fill="{GREEN}"/>',
        f'<text class="pct" x="{sx + 14}" y="{sy + sh - 28}" font-size="10" fill="{TEXT}">breaching profile...</text>',
        f'<g class="granted"><rect x="{sx + 70}" y="{sy + 56}" width="220" height="74" fill="#020806" stroke="{GREEN}" stroke-width="2"/>'
        f'<text x="{sx + 180}" y="{sy + 84}" text-anchor="middle" font-size="16" font-weight="700" fill="{GREEN}">ACCESS GRANTED</text>'
        f'<text x="{sx + 180}" y="{sy + 106}" text-anchor="middle" font-size="12" fill="{TEXT}">welcome, ROBI NUR JAMAN</text>'
        f'<text x="{sx + 180}" y="{sy + 121}" text-anchor="middle" font-size="9" fill="{MUTED}">half human · half hacker</text></g>',
        f'<rect x="{sx + sw / 2 - 10}" y="{sy + sh + 12}" width="20" height="40" fill="#0c1512"/>',
        f'<rect x="{sx + sw / 2 - 50}" y="292" width="100" height="8" rx="3" fill="#0c1512"/>',
        # keyboard
        f'<rect x="346" y="276" width="166" height="22" rx="3" fill="#07100d" stroke="{BORDER}"/>',
        *keys,
        # mug with steam
        f'<rect x="232" y="270" width="26" height="30" rx="4" fill="#1a2a24" stroke="{BORDER}"/>',
        f'<path d="M258 278 q10 0 10 8 q0 8 -10 8" fill="none" stroke="#1a2a24" stroke-width="4"/>',
        f'<text x="245" y="290" text-anchor="middle" font-size="9" fill="{GREEN}">&lt;/&gt;</text>',
        *[f'<path class="steam" style="animation-delay:{i * 1:.1f}s" d="M{240 + i * 6} 264 q-5 -6 0 -12 q5 -6 0 -12" fill="none" stroke="{MUTED}" stroke-width="2"/>' for i in range(3)],
        # the hacker: hooded figure, side view, facing the monitor
        '<g class="bob">',
        f'<path d="M150 300 C 146 240, 168 196, 214 184 C 250 176, 282 196, 300 226 L 330 268 L 322 280 L 290 250 C 288 272, 286 288, 280 300 Z" fill="#08110e" stroke="{GREEN_DIM}" stroke-width="1.5" stroke-opacity=".5"/>',
        # hood + head
        f'<path d="M190 182 C 180 132, 214 102, 254 110 C 286 116, 300 146, 294 178 C 290 196, 270 206, 246 204 C 222 204, 198 200, 190 182 Z" fill="#0a1512" stroke="{GREEN}" stroke-width="1.5" stroke-opacity=".7"/>',
        f'<path d="M262 140 C 280 142, 290 160, 286 180 C 276 186, 264 184, 258 176 Z" fill="#020403"/>',
        # face glow from the monitor + goggles
        f'<path d="M278 152 C 286 160, 288 172, 284 180" fill="none" stroke="{GREEN}" stroke-width="2" opacity=".8"/>',
        f'<rect x="270" y="156" width="16" height="6" rx="2" fill="{GREEN}" class="glow"/>',
        "</g>",
        # hands on the keyboard
        f'<rect class="handL" x="334" y="268" width="18" height="10" rx="4" fill="#0f1c17" stroke="{GREEN_DIM}" stroke-opacity=".6"/>',
        f'<rect class="handR" x="366" y="268" width="18" height="10" rx="4" fill="#0f1c17" stroke="{GREEN_DIM}" stroke-opacity=".6"/>',
        # little robot buddy on the desk (right)
        f'<g class="bob" style="animation-duration:1.8s">',
        f'<line x1="852" y1="214" x2="852" y2="228" stroke="{MUTED}" stroke-width="2"/><circle class="led" cx="852" cy="212" r="3" fill="{RED}"/>',
        f'<rect x="826" y="228" width="52" height="38" rx="6" fill="#8796a0" stroke="#d3dee5"/>',
        f'<rect x="832" y="236" width="40" height="18" rx="3" fill="#020403"/>',
        f'<rect class="reye" x="838" y="241" width="9" height="8" rx="2" fill="#00e5ff"/><rect class="reye" x="857" y="241" width="9" height="8" rx="2" fill="#00e5ff"/>',
        f'<rect x="832" y="266" width="40" height="30" rx="4" fill="#5f6e78" stroke="#aebcc5"/>',
        f'<rect class="led" x="840" y="276" width="6" height="5" fill="{GREEN}"/><rect class="led" style="animation-delay:.5s" x="852" y="276" width="6" height="5" fill="{GREEN}"/>',
        "</g>",
        "</g></svg>",
    ]
    write("workstation.svg", "\n".join(out))


# --------------------------------------------------------------------------- socials (one svg per button so each is clickable)
SOCIALS = [("instagram", "@robinj_1503", "#e4405f"), ("tiktok", "@rooobi.12", "#25f4ee"), ("email", "send mail", "#d14836"), ("github", "@" + USER, GREEN)]


def socials():
    for key, handle, col in SOCIALS:
        W, H = 220, 52
        css = BASE_CSS + f".hov{{animation:pulse 2.4s ease-in-out infinite}}@keyframes pulse{{50%{{stroke:{col}}}}}"
        out = [
            svg_open(W, H, css, key),
            f'<rect class="frame hov" x="1" y="1" width="{W - 2}" height="{H - 2}" rx="8"/>',
            f'<rect x="14" y="19" width="12" height="12" fill="{col}"/>',
            f'<text x="36" y="23" class="h" font-size="12" style="fill:{col}">{key}</text>',
            f'<text x="36" y="40" class="m" font-size="11">{esc(handle)}</text>',
            f'<text x="{W - 14}" y="31" text-anchor="end" class="g" font-size="14">→</text>',
            "</svg>",
        ]
        write(f"social-{key}.svg", "\n".join(out))


# --------------------------------------------------------------------------- footer
def footer():
    W, H = 920, 120
    css = BASE_CSS + f"""
.bar{{transform-origin:28px 0;transform:scaleX(0);animation:fill 3.2s steps(40) .8s forwards}}
@keyframes fill{{to{{transform:scaleX(1)}}}}
@keyframes type{{to{{transform:scaleX(0)}}}}
"""
    out = [svg_open(W, H, css, "git push origin main"), f'<rect class="frame" x="1" y="1" width="{W - 2}" height="{H - 2}" rx="12"/>']
    out.append(typing_line(28, 36, "$", "git push origin main", 0.1))
    out.append(f'<rect x="28" y="52" width="{W - 56}" height="12" fill="{GREEN_DARK}"/>')
    out.append(f'<rect class="bar" x="28" y="52" width="{W - 56}" height="12" fill="{GREEN}"/>')
    out.append(f'<text x="28" y="90" class="m fade" font-size="12" style="animation-delay:4s">Writing objects: 100% (2006/2006), done. → thanks for visiting, stay curious.</text>')
    out.append(f'<text x="{W - 28}" y="90" text-anchor="end" class="r fade" font-size="12" style="animation-delay:4.2s">[ connection closed ]</text>')
    out.append("</svg>")
    write("footer.svg", "\n".join(out))


def projects_header():
    W, H = 920, 56
    css = BASE_CSS + "@keyframes type{to{transform:scaleX(0)}}"
    out = [svg_open(W, H, css, "projects"), f'<rect class="frame" x="1" y="1" width="{W - 2}" height="{H - 2}" rx="12"/>',
           section_header(26, 33, "projects", ""),
           typing_line(118, 33, "$", "gh repo list --limit 4  ›  decrypting... access granted ✔", 0.4),
           "</svg>"]
    write("projects.svg", "\n".join(out))


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    projects_header()
    workstation()
    header()
    about()
    stack()
    socials()
    footer()
