"""Half face / half mask pixel portrait (needs Pillow; run once locally).

Left half: the real face from avatar.jpg. Right half: the right half of the
mask in mask.jpg, scaled and aligned on the eyes. Coordinates are tuned to
those two pictures; change them if you swap either one.
"""
from collections import deque

from PIL import Image, ImageDraw

SRC_CELL = 7               # source pixels per cell
CROP = (75, 40, 397, 460)  # x0, y0, x1, y1 in the 460px avatar
MID_X = 231                # vertical split line (nose centre)

# alignment: face eye-centre (avatar px) <-> mask eye-centre (mask px), and scale
FACE_EYES = (231, 203)
MASK_EYES = (280, 222)
SCALE = 0.5                # face px per mask px
MASK_EYE_HOLE = (355, 224, 42, 14)  # right eye hole in mask px: cx, cy, rx, ry


def _jagged_region(size=460, step=14, amp=5):
    """Pixels right of a jagged split line are allowed to show the mask."""
    reg = Image.new("L", (size, size), 0)
    pts = [(size, 0), (MID_X, 0)]
    y, flip = 0, 1
    while y < size:
        pts.append((MID_X + amp * flip, y))
        flip *= -1
        y += step
    pts += [(MID_X, size), (size, size)]
    ImageDraw.Draw(reg).polygon(pts, fill=255)
    return reg


def _segment_mask(img):
    """Flood-fill the white background from the border, then fill each row solid."""
    W, H = img.size
    px = img.load()
    bg = bytearray(W * H)
    q = deque([(x, 0) for x in range(W)] + [(x, H - 1) for x in range(W)]
              + [(0, y) for y in range(H)] + [(W - 1, y) for y in range(H)])
    while q:
        x, y = q.popleft()
        i = y * W + x
        if bg[i] or min(px[x, y]) < 232:
            continue
        bg[i] = 1
        for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if 0 <= nx < W and 0 <= ny < H and not bg[ny * W + nx]:
                q.append((nx, ny))
    rows = {}
    for y in range(H):
        xs = [x for x in range(W) if not bg[y * W + x]]
        if len(xs) > 20:
            rows[y] = (xs[0] + 3, xs[-1] - 3)
    return rows


def build_cells(avatar_path, mask_path=None):
    """mask_path=None renders the whole face without the mask."""
    img = Image.open(avatar_path).convert("RGB").resize((460, 460))
    if mask_path is None:
        return _face_only(img)
    mimg = Image.open(mask_path).convert("RGB")
    mpx = mimg.load()
    MW, MH = mimg.size
    rows_in = _segment_mask(mimg)
    region = _jagged_region()
    ecx, ecy, erx, ery = MASK_EYE_HOLE

    def to_mask(fx, fy):
        return (MASK_EYES[0] + (fx - FACE_EYES[0]) / SCALE, MASK_EYES[1] + (fy - FACE_EYES[1]) / SCALE)

    def in_mask(mx, my):
        r = rows_in.get(int(my))
        return bool(r) and r[0] <= mx <= r[1] and mx < 449  # ignore the strap

    x0, y0, x1, y1 = CROP
    cols = (x1 - x0) // SRC_CELL
    rows = (y1 - y0) // SRC_CELL
    cells = []  # (col, row, kind, lum)
    for r in range(rows):
        for c in range(cols):
            bx, by = x0 + c * SRC_CELL, y0 + r * SRC_CELL
            cx, cy = bx + SRC_CELL / 2, by + SRC_CELL / 2
            mx, my = to_mask(cx, cy)
            if region.getpixel((int(cx), int(cy))) and in_mask(mx, my):
                if ((mx - ecx) / erx) ** 2 + ((my - ecy) / ery) ** 2 <= 1:
                    cells.append((c, r, "eye", 1.0))
                    continue
                span = SRC_CELL / SCALE  # average the mask picture over this cell
                samp = [mpx[max(0, min(MW - 1, int(mx - span / 2 + i * span / 4))),
                            max(0, min(MH - 1, int(my - span / 2 + j * span / 4)))]
                        for i in range(5) for j in range(5)]
                R = sum(p[0] for p in samp) / 25
                G = sum(p[1] for p in samp) / 25
                lum = sum(0.299 * p[0] + 0.587 * p[1] + 0.114 * p[2] for p in samp) / 25 / 255
                darkest = min(0.299 * p[0] + 0.587 * p[1] + 0.114 * p[2] for p in samp) / 255
                if lum < 0.5 or (darkest < 0.12 and lum < 0.68):
                    kind = "dark"
                elif R - G > 18:
                    kind = "blush"
                else:
                    kind = "mask"
                cells.append((c, r, kind, lum))
                continue
            tile = img.crop((bx, by, bx + SRC_CELL, by + SRC_CELL))
            px = list(tile.getdata())
            is_bg = lambda p: p[2] > p[0] + 50 and p[2] > p[1] + 25  # noqa: E731
            if sum(1 for p in px if is_bg(p)) > len(px) * 0.5:
                continue
            fg = [p for p in px if not is_bg(p)] or px
            lum = sum(0.299 * R + 0.587 * G + 0.114 * B for R, G, B in fg) / len(fg) / 255
            cells.append((c, r, "face", lum))
    return cols, rows, cells


def _face_only(img):
    x0, y0, x1, y1 = CROP
    cols, rows = (x1 - x0) // SRC_CELL, (y1 - y0) // SRC_CELL
    is_bg = lambda p: p[2] > p[0] + 50 and p[2] > p[1] + 25  # noqa: E731
    cells = []
    for r in range(rows):
        for c in range(cols):
            bx, by = x0 + c * SRC_CELL, y0 + r * SRC_CELL
            px = list(img.crop((bx, by, bx + SRC_CELL, by + SRC_CELL)).getdata())
            if sum(1 for p in px if is_bg(p)) > len(px) * 0.5:
                continue
            fg = [p for p in px if not is_bg(p)] or px
            lum = sum(0.299 * R + 0.587 * G + 0.114 * B for R, G, B in fg) / len(fg) / 255
            cells.append((c, r, "face", lum))
    return cols, rows, cells


if __name__ == "__main__":  # debug preview: python scripts/portrait.py avatar mask out.png
    import sys
    cols, rows, cells = build_cells(sys.argv[1], sys.argv[2])
    pal = {"dark": (5, 5, 5), "eye": (255, 40, 70), "blush": (255, 160, 170)}
    out = Image.new("RGB", (cols * 8, rows * 8), (5, 8, 10))
    d = ImageDraw.Draw(out)
    for c, r, k, l in cells:
        col = pal.get(k) or (int(255 * l),) * 3
        if k == "face":
            col = (0, int(60 + 195 * l), int(40 + 120 * l))
        d.rectangle([c * 8, r * 8, c * 8 + 6, r * 8 + 6], fill=col)
    out.save(sys.argv[3])
