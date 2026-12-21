"""Half face / half hacker-mask pixel portrait (needs Pillow; run once locally).

The mask is drawn on the right half of the face in avatar.jpg (460x460 GitHub
avatar). Coordinates below are tuned to that photo; change them if you swap it.
"""
from PIL import Image, ImageDraw

SRC_CELL = 7          # source pixels per cell
CROP = (75, 40, 397, 460)  # x0, y0, x1, y1 in the 460px avatar
MID_X = 231           # vertical split line (nose centre)

# mask layer values
NONE, SURF, DARK, EYE, GLOW = 0, 1, 2, 3, 4


def _jagged_center(y0, y1, step=14, amp=5):
    pts = []
    y = y1
    flip = 1
    while y > y0:
        pts.append((MID_X + amp * flip, y))
        flip *= -1
        y -= step
    pts.append((MID_X, y0))
    return pts


def draw_mask(size=460):
    m = Image.new("L", (size, size), NONE)
    d = ImageDraw.Draw(m)
    outline = [(MID_X, 118), (268, 122), (300, 138), (322, 172), (328, 222),
               (322, 268), (304, 306), (276, 333), (246, 346), (MID_X, 348)]
    d.polygon(outline + _jagged_center(118, 348), fill=SURF)
    # robot ear / audio sensor sticking out of the head
    d.rectangle([(318, 196), (338, 252)], fill=SURF)
    d.rectangle([(324, 206), (332, 242)], fill=DARK)
    d.rectangle([(326, 214), (330, 220)], fill=GLOW)
    # antenna
    d.line([(296, 140), (318, 92)], fill=SURF, width=7)
    d.ellipse([(310, 80), (326, 96)], fill=EYE)
    # forehead + cheek panel seams
    d.line([(MID_X + 6, 160), (316, 160)], fill=DARK, width=5)
    d.line([(MID_X + 6, 236), (300, 236), (318, 262)], fill=DARK, width=5)
    d.line([(296, 160), (296, 182)], fill=DARK, width=5)
    # rivets
    for x, y in ((246, 145), (306, 172), (250, 250), (304, 290), (250, 330)):
        d.ellipse([(x - 4, y - 4), (x + 4, y + 4)], fill=DARK)
    # camera eye: dark housing, glowing lens
    d.ellipse([(242, 186), (296, 222)], fill=DARK)
    d.ellipse([(256, 193), (282, 215)], fill=EYE)
    # mouth speaker grille
    for y in (270, 282, 294):
        d.line([(MID_X + 4, y), (290 - (y - 270), y)], fill=DARK, width=5)
    # status LEDs on the jaw
    for x in (264, 278):
        d.rectangle([(x, 314), (x + 7, 320)], fill=GLOW)
    return m


def build_cells(avatar_path):
    img = Image.open(avatar_path).convert("RGB").resize((460, 460))
    mask = draw_mask()
    x0, y0, x1, y1 = CROP
    cols = (x1 - x0) // SRC_CELL
    rows = (y1 - y0) // SRC_CELL
    cells = []  # (col, row, kind, level 0..1, is_right)
    for r in range(rows):
        for c in range(cols):
            bx, by = x0 + c * SRC_CELL, y0 + r * SRC_CELL
            box = (bx, by, bx + SRC_CELL, by + SRC_CELL)
            tile = img.crop(box)
            px = list(tile.getdata())
            bg = sum(1 for (R, G, B) in px if B > R + 50 and B > G + 25)
            mv = mask.getpixel((bx + SRC_CELL // 2, by + SRC_CELL // 2))
            if mv == NONE and bg > len(px) * 0.5:
                continue
            fg = [p for p in px if not (p[2] > p[0] + 50 and p[2] > p[1] + 25)] or px
            lum = sum(0.299 * R + 0.587 * G + 0.114 * B for R, G, B in fg) / len(fg) / 255
            kind = {NONE: "face", SURF: "mask", DARK: "dark", EYE: "eye", GLOW: "glow"}[mv]
            cells.append((c, r, kind, lum, bx + SRC_CELL / 2 > MID_X))
    return cols, rows, cells


if __name__ == "__main__":  # debug preview
    import sys
    m = draw_mask()
    img = Image.open(sys.argv[1]).convert("RGB")
    over = img.copy()
    pal = {SURF: (200, 210, 215), DARK: (10, 10, 10), EYE: (0, 229, 255), GLOW: (0, 255, 156)}
    for y in range(460):
        for x in range(460):
            v = m.getpixel((x, y))
            if v:
                over.putpixel((x, y), pal[v])
    over.save(sys.argv[2])
