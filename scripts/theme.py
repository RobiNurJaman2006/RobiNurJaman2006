"""Shared theme + helpers for the cyber/hacker profile SVGs (stdlib only)."""
import random
from xml.sax.saxutils import escape

USER = "RobiNurJaman2006"
NAME = "ROBI"
SUBNAME = "NUR JAMAN"

# ---- palette (hacker green + red accent) ----
BG = "#05080a"
PANEL = "#0a1210"
BORDER = "#123a2a"
GREEN = "#00ff9c"
GREEN_DIM = "#00a866"
GREEN_DARK = "#0b3d2a"
RED = "#ff2a4d"
TEXT = "#b8ffdf"
MUTED = "#4f7d69"
# contribution levels 0..4
LEVELS = ["#0e1a16", "#0b4d33", "#00804f", "#00c277", "#00ff9c"]

FONT = "'JetBrains Mono','Fira Code','Cascadia Code',Consolas,'Courier New',monospace"

# ---- 5x7 pixel font ----
_G = {
    "A": "01110 10001 10001 11111 10001 10001 10001",
    "B": "11110 10001 10001 11110 10001 10001 11110",
    "C": "01111 10000 10000 10000 10000 10000 01111",
    "D": "11110 10001 10001 10001 10001 10001 11110",
    "E": "11111 10000 10000 11110 10000 10000 11111",
    "F": "11111 10000 10000 11110 10000 10000 10000",
    "G": "01111 10000 10000 10011 10001 10001 01111",
    "H": "10001 10001 10001 11111 10001 10001 10001",
    "I": "11111 00100 00100 00100 00100 00100 11111",
    "J": "00111 00010 00010 00010 00010 10010 01100",
    "K": "10001 10010 10100 11000 10100 10010 10001",
    "L": "10000 10000 10000 10000 10000 10000 11111",
    "M": "10001 11011 10101 10101 10001 10001 10001",
    "N": "10001 11001 10101 10011 10001 10001 10001",
    "O": "01110 10001 10001 10001 10001 10001 01110",
    "P": "11110 10001 10001 11110 10000 10000 10000",
    "Q": "01110 10001 10001 10001 10101 10010 01101",
    "R": "11110 10001 10001 11110 10100 10010 10001",
    "S": "01111 10000 10000 01110 00001 00001 11110",
    "T": "11111 00100 00100 00100 00100 00100 00100",
    "U": "10001 10001 10001 10001 10001 10001 01110",
    "V": "10001 10001 10001 10001 10001 01010 00100",
    "W": "10001 10001 10001 10101 10101 10101 01010",
    "X": "10001 10001 01010 00100 01010 10001 10001",
    "Y": "10001 10001 01010 00100 00100 00100 00100",
    "Z": "11111 00001 00010 00100 01000 10000 11111",
    "0": "01110 10011 10101 10101 10101 11001 01110",
    "1": "00100 01100 00100 00100 00100 00100 01110",
    "2": "01110 10001 00001 00010 00100 01000 11111",
    "3": "11110 00001 00001 01110 00001 00001 11110",
    "4": "00010 00110 01010 10010 11111 00010 00010",
    "5": "11111 10000 11110 00001 00001 10001 01110",
    "6": "00110 01000 10000 11110 10001 10001 01110",
    "7": "11111 00001 00010 00100 01000 01000 01000",
    "8": "01110 10001 10001 01110 10001 10001 01110",
    "9": "01110 10001 10001 01111 00001 00010 01100",
    "+": "00000 00100 00100 11111 00100 00100 00000",
    "#": "01010 11111 01010 01010 01010 11111 01010",
    "<": "00010 00100 01000 10000 01000 00100 00010",
    ">": "01000 00100 00010 00001 00010 00100 01000",
    "/": "00001 00010 00010 00100 01000 01000 10000",
    "-": "00000 00000 00000 11111 00000 00000 00000",
    "_": "00000 00000 00000 00000 00000 00000 11111",
    ".": "00000 00000 00000 00000 00000 01100 01100",
    " ": "00000 00000 00000 00000 00000 00000 00000",
}


def pixel_text_cells(text, cell, gap=1):
    """Yield (x, y) cell coordinates (in px) for every lit pixel of text."""
    x0 = 0
    for ch in text.upper():
        rows = _G.get(ch, _G[" "]).split()
        for ry, row in enumerate(rows):
            for rx, bit in enumerate(row):
                if bit == "1":
                    yield x0 + rx * cell, ry * cell
        x0 += (5 + gap) * cell


def pixel_text_width(text, cell, gap=1):
    return len(text) * (5 + gap) * cell - gap * cell


def pixel_text(text, x, y, cell, cls="pt", gap=1, size_ratio=0.86, delay_step=None, rnd=None, base=0.0):
    """Pixel text as <rect>s. Optional staggered reveal via inline animation-delay."""
    out = []
    s = cell * size_ratio
    for i, (cx, cy) in enumerate(pixel_text_cells(text, cell, gap)):
        style = ""
        if delay_step is not None:
            d = base + (rnd.random() if rnd else 0) * delay_step
            style = f' style="animation-delay:{d:.2f}s"'
        out.append(f'<rect class="{cls}" x="{x + cx}" y="{y + cy}" width="{s:.1f}" height="{s:.1f}"{style}/>')
    return "\n".join(out)


def esc(s):
    return escape(str(s))


def svg_open(w, h, style, title):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
        f'role="img" aria-label="{esc(title)}">\n<title>{esc(title)}</title>\n<style>{style}</style>\n'
    )


BASE_CSS = f"""
text{{font-family:{FONT};}}
.frame{{fill:{BG};stroke:{BORDER};stroke-width:1.5}}
.t{{fill:{TEXT};font-size:13px}}
.g{{fill:{GREEN}}}
.m{{fill:{MUTED}}}
.r{{fill:{RED}}}
.h{{fill:{GREEN};font-size:13px;font-weight:700}}
.fade{{opacity:0;animation:fade .5s ease forwards}}
@keyframes fade{{to{{opacity:1}}}}
.blink{{animation:blink 1s steps(1) infinite}}
@keyframes blink{{50%{{opacity:0}}}}
"""


def section_header(x, y, label, cmd):
    """The `■ label  cmd` heading used on every card (like the reference video)."""
    return (
        f'<rect x="{x}" y="{y - 9}" width="9" height="9" class="r"/>'
        f'<text x="{x + 16}" y="{y}" class="h">{esc(label)}</text>'
        f'<text x="{x + 16 + len(label) * 8.2 + 12}" y="{y}" class="m" font-size="12">{esc(cmd)}</text>'
    )


def matrix_rain(w, h, cols, seed=7, opacity=0.18):
    """Falling 0/1 columns, pure CSS animation."""
    rnd = random.Random(seed)
    css = []
    g = []
    for i in range(cols):
        x = int((i + 0.5) * w / cols) + rnd.randint(-6, 6)
        n = rnd.randint(10, 22)
        dur = rnd.uniform(5, 11)
        delay = -rnd.uniform(0, dur)
        chars = "".join(rnd.choice("01アイウエオカキクケコ#$%") for _ in range(n))
        tsp = "".join(
            f'<tspan x="{x}" dy="15" fill-opacity="{0.25 + 0.75 * (k + 1) / n:.2f}">{esc(c)}</tspan>'
            for k, c in enumerate(chars)
        )
        g.append(
            f'<text class="rain" style="animation-duration:{dur:.1f}s;animation-delay:{delay:.1f}s" '
            f'y="{-n * 15}" font-size="12">{tsp}</text>'
        )
    css.append(
        f".rain{{fill:{GREEN};opacity:{opacity};animation:rain linear infinite}}"
        f"@keyframes rain{{from{{transform:translateY(0)}}to{{transform:translateY({h + 360}px)}}}}"
    )
    return "".join(css), "\n".join(g)
