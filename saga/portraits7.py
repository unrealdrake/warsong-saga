"""Portraits from the user's sheet (saga/art/portraits_ai.png, 11 portraits generated from docs/claude/portrait-prompts.md,
2026-12-17): crop each cell, reduce to 48x48, pick 14 colours + black in the Mega Drive 3-bit space, map pixels.
Slot 0 is unused (transparent), slot 1 is black ink, as in the original portrait palettes."""
import os
import numpy as np
from PIL import Image, ImageFilter

from prender import md, to_image

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, 'art', 'portraits_ai.png')

COLS = [(13, 372), (396, 755), (780, 1138), (1162, 1520)]
ROWS = [(13, 343), (355, 677), (690, 1012)]
# char id -> (row, col), and a crop tweak (dx, dy, side) in source pixels
CELLS = {24: (0, 0), 23: (0, 1), 28: (0, 2), 33: (0, 3),
         34: (1, 0), 35: (1, 1), 36: (1, 2), 59: (1, 3),
         60: (2, 0), 46: (2, 1), 49: (2, 2)}
NAMES = {24: 'Vesna', 23: 'Pale King', 28: 'Masked Herald', 33: 'Hadrian', 34: 'Abbot Crane', 35: 'Kord',
         36: 'Seraphine', 59: 'Kestrel', 60: 'Lich', 46: 'Ash Wyrm', 49: 'Leviathan'}
# tight close-up like the game's own portraits: by default the top-centre ~76% of the cell; (dx, dy, side) overrides
CROP = {34: (25, 0, None), 46: (10, 10, 300), 49: (-25, 10, 300), 60: (0, 10, None)}
TIGHT = 0.76


def cell(cid, src=None):
    src = src or Image.open(SRC).convert('RGB')
    r, c = CELLS[cid]
    (x0, x1), (y0, y1) = COLS[c], ROWS[r]
    dx, dy, side = CROP.get(cid, (0, 0, None))
    side = side or int(min(x1 - x0, y1 - y0) * TIGHT)
    xs = x0 + (x1 - x0 - side) // 2 + dx
    return src.crop((xs, y0 + dy, xs + side, y0 + dy + side)).filter(ImageFilter.UnsharpMask(1.2, 50, 2))


LEV = np.arange(8) * 36.0                                         # Mega Drive levels, as the emulator shows them


def snap(rgb):
    return tuple(int(np.abs(LEV - v).argmin()) for v in rgb)


def kmeans(px, k, it=30, seed=0):
    rng = np.random.default_rng(seed)
    # k-means++ init
    c = [px[rng.integers(len(px))]]
    for _ in range(k - 1):
        d = np.min(((px[:, None] - np.array(c)[None]) ** 2).sum(2), 1)
        c.append(px[rng.choice(len(px), p=d / d.sum())])
    c = np.array(c)
    for _ in range(it):
        lab = ((px[:, None] - c[None]) ** 2).sum(2).argmin(1)
        for j in range(k):
            if (lab == j).any():
                c[j] = px[lab == j].mean(0)
    return c


W = np.array([1.0, 1.25, 0.8])                                   # rough perceptual weights


def convert(cid, src=None):
    im = cell(cid, src)
    small = np.asarray(im.resize((48, 48), Image.LANCZOS), float).clip(0, 255)
    px = small.reshape(-1, 3)
    dark = px.max(1) < 34                                       # near black goes to the ink slot
    cents = kmeans(px[~dark] * W, 14, seed=cid) / W
    pal = [(0, 0, 0), (0, 0, 0)]
    for cc in cents:
        s = snap(cc)
        if s not in pal[1:]:
            pal.append(s)
    while len(pal) < 16:
        pal.append((0, 0, 0))
    P = np.array([[LEV[v] for v in p] for p in pal], float)
    d = (((px[:, None] - P[None, 1:]) * W) ** 2).sum(2)
    g = (d.argmin(1) + 1).reshape(48, 48)
    return g, pal


def build(src=None):
    src = src or Image.open(SRC).convert('RGB')
    return {cid: convert(cid, src) for cid in CELLS}


if __name__ == '__main__':
    import sys
    out = sys.argv[1]
    Z = int(sys.argv[2]) if len(sys.argv) > 2 else 4
    src = Image.open(SRC).convert('RGB')
    ids = list(CELLS)
    sheet = Image.new('RGB', (len(ids) * 48 * Z, 2 * 48 * Z), (30, 30, 30))
    for i, cid in enumerate(ids):
        g, pal = convert(cid, src)
        sheet.paste(cell(cid, src).resize((48 * Z, 48 * Z), Image.LANCZOS), (i * 48 * Z, 0))
        sheet.paste(to_image(g, pal, Z), (i * 48 * Z, 48 * Z))
    sheet.save(out)
