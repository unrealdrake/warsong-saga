"""AUTUMN: tileset 27, the autumn lands of Part I (S5 The Imperial Vanguard, S8 Pursuit, S22 Riders in the Rain).
2026-12-18.  Its own map palette (mappal.PALETTES[27] = PAL); every tile keeps the drawing of the original Warsong
tile (tileset 3), only its colours move into autumn:

  grass, earth       -> ochre and olive grass, dry gold patches
  forest (t1)        -> mixed crowns: gold birches, orange maples, red oaks and a few dark olive pines, chosen in
                        patches the size of one crown, so a wood is a patchwork of colours and not one recoloured blob
  hills (t4)         -> brown heath
  mountains (t5, t9) -> warm grey rock
  road               -> dark brown earth;  water -> steel blue;  works keep their stone and wood"""
from terrain_art import h, vn

TID, SRC = 27, 3
import os
THEME = {5: TID, 8: TID, 22: TID} if os.environ.get('SAGA_DRAFT') else {}
PAL = [(0, 0, 0), (252, 216, 144), (216, 180, 72), (216, 108, 36), (180, 36, 36), (108, 36, 36), (180, 144, 72),
       (144, 108, 36), (108, 72, 36), (72, 36, 0), (72, 108, 180), (36, 36, 108), (180, 180, 180), (108, 108, 108),
       (36, 36, 36), (108, 108, 36)]
BASE = {0: 0, 1: 1, 2: 8, 3: 3, 4: 9, 5: 12, 6: 15, 7: 15, 8: 13, 9: 2, 10: 10, 11: 11, 12: 13, 13: 14, 14: 0, 15: 12}
GRASS = {7: 7, 13: 8, 4: 9, 12: 6, 2: 8, 5: 6, 14: 9, 6: 6, 9: 2, 1: 6, 8: 6}
# crown families: (light, mid, dark) for the original's green 6, dark green 7, charcoal 13
CROWNS = ((1, 2, 8), (2, 3, 5), (3, 4, 5), (2, 3, 8), (15, 15, 9))
HILL = {4: 8, 13: 9, 2: 7, 14: 0, 1: 6, 7: 15, 9: 2, 12: 7}
ROCK = {12: 12, 13: 13, 8: 13, 4: 8, 5: 12, 15: 12, 2: 8, 14: 14, 1: 6, 0: 0, 7: 15, 9: 6}
WATER = {11: 11, 10: 10, 13: 14, 7: 15, 14: 0, 1: 6, 8: 10, 4: 8, 15: 12, 5: 10, 12: 10}


TENT, HAY, BANNER, PALISADE, FURROW, WHEAT = 49, 44, 39, 19, 47, 48     # tent, hay: plain; banner: rubble
PROPS = (TENT, HAY, BANNER)
PXSRC = {TENT: 13, HAY: 13, BANNER: 13, PALISADE: 13, FURROW: 13, WHEAT: 13}
BAN = set(PROPS) | {PALISADE, FURROW, WHEAT}        # drawn only where a design puts them


def _shape(N, parts):
    """rasterise parts [(kind, colour, args)] on a 24-unit grid -> {(x, y): colour}, auto outline black"""
    S = N / 24
    pix = {}
    for kind, col, a in parts:
        for y in range(N):
            for x in range(N):
                X, Y = (x + 0.5) / S, (y + 0.5) / S
                if kind == 'ell':
                    cx, cy, rx, ry = a; inside = ((X - cx) / rx) ** 2 + ((Y - cy) / ry) ** 2 <= 1
                elif kind == 'rect':
                    x0, y0, x1, y1 = a; inside = x0 <= X < x1 and y0 <= Y < y1
                elif kind == 'tri':                      # apex (ax, ay), base y1 from bx0 to bx1
                    ax, ay, y1, bx0, bx1 = a
                    t = (Y - ay) / (y1 - ay) if y1 != ay else 0
                    inside = 0 <= t <= 1 and ax + (bx0 - ax) * t <= X <= ax + (bx1 - ax) * t
                if inside: pix[(x, y)] = col(X, Y) if callable(col) else col
    out = dict(pix)
    for (x, y) in pix:
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            q = (x + dx, y + dy)
            if q not in pix and 0 <= q[0] < N and 0 <= q[1] < N: out[q] = 0
    return out


def tent(N):
    """a soldier's tent: cream canvas lit on the left, a dark door, guy ropes, a red pennant on the pole"""
    canvas = lambda X, Y: 1 if X < 12 - (Y - 6) * 0.2 else 6
    return _shape(N, [('rect', 9, (11.5, 2, 12.5, 7)), ('rect', 4, (12.5, 2, 17, 4.5)),
                      ('tri', canvas, (12, 6, 19, 3, 21)), ('tri', 9, (12, 11, 19, 10, 14)),
                      ('rect', 8, (3, 19, 21, 20))])


def haystack(N):
    """a haystack: a gold dome, straw strokes, darker on the right, a stake on top"""
    hay = lambda X, Y: 1 if X + Y < 20 else 2 if X < 15 else 8
    return _shape(N, [('ell', hay, (12, 14, 8, 7)), ('rect', hay, (4, 14, 20, 20)), ('rect', 9, (11.5, 4, 12.5, 8))])


def wagon(N):
    """a supply wagon seen from the side: a plank box heaped with sacks, two spoked wheels"""
    return _shape(N, [('ell', 1, (9, 9, 4, 3)), ('ell', 6, (15, 9, 4, 3)), ('rect', 8, (3, 10, 21, 15)),
                      ('rect', 7, (3, 10, 21, 11)), ('ell', 9, (7, 17, 3, 3)), ('ell', 9, (17, 17, 3, 3)),
                      ('ell', 8, (7, 17, 1, 1)), ('ell', 8, (17, 17, 1, 1)), ('rect', 9, (20, 12, 23, 13))])


def banner(N):
    """the Imperial standard: a pole, a red banner with a gold eagle-like mark, a gold finial"""
    return _shape(N, [('rect', 8, (6, 3, 7.5, 21)), ('ell', 2, (6.7, 2.5, 1.5, 1.5)),
                      ('rect', 4, (7.5, 4, 18, 13)), ('tri', 4, (12.7, 17, 13, 7.5, 18)),
                      ('ell', 2, (12.7, 8.5, 2.5, 2)), ('rect', 5, (7.5, 4, 18, 5)),
                      ('ell', 9, (6.7, 21, 3, 1))])


_cache = {}
DRAW = {TENT: tent, HAY: haystack, BANNER: banner}


def ground(x, y, N, m=0):
    v = vn(x, y, N, 6, 13)
    return 6 if v > 0.7 else 15 if v < 0.28 else 7


def palisade(x, y, N):
    """sharpened logs side by side: lit left, dark right, pointed tops, a crossbar"""
    w = max(3, N // 6)
    i, lx = x // w, x % w
    top = (N // 10) + 2 * abs(lx - (w - 1) / 2)
    if y < top: return ground(x, y, N)
    if lx == w - 1: return 0
    if y == N - 1: return 9
    o = 6 if lx == 0 else 7 if lx < w - 2 else 8
    if abs(y - N * 0.62) < 1: o = 9
    if h(i, y // 3, 71) > 0.9: o = 8
    return o


def field(x, y, N, wheat):
    """furrows of a ploughed field (dark earth rows) or a wheat field (gold rows with dark stalk lines)"""
    k = max(3, N // 6)
    r = y % k
    if wheat:
        o = 1 if r == 0 else 2 if r < k - 1 else 8
        if r and h(x, y, 81) > 0.85: o = 6
    else:
        o = 7 if r == 0 else 8 if r < k - 1 else 9
        if h(x, y, 83) > 0.9: o = 9
    return o


def paint(m, t, px, N):
    out = [[0] * N for _ in range(N)]
    if m in DRAW:
        key = (m, N)
        if key not in _cache: _cache[key] = DRAW[m](N)
        return [[_cache[key].get((x, y), ground(x, y, N, m)) for x in range(N)] for y in range(N)]
    if m == PALISADE: return [[palisade(x, y, N) for x in range(N)] for y in range(N)]
    if m in (FURROW, WHEAT): return [[field(x, y, N, m == WHEAT) for x in range(N)] for y in range(N)]
    for y in range(N):
        for x in range(N):
            c = px[y][x]
            if t == 1 and c in (6, 7, 13):                  # autumn crowns, one family per crown-sized patch
                k = max(5, N // 3)
                fam = CROWNS[int(h((x + 2) // k, (y + 1) // k, 50 + m) * len(CROWNS))]
                o = fam[0] if c == 6 else fam[1] if c == 7 else fam[2]
            elif t in (0, 2, 1) and c in GRASS:
                o = GRASS[c]
                if c == 7:                                          # dry pale and olive patches in the grass
                    v = vn(x, y, N, 6, 13)
                    o = 6 if v > 0.7 else 15 if v < 0.28 else 7
            elif t == 4: o = HILL.get(c, BASE.get(c, 8))
            elif t in (5, 9): o = ROCK.get(c, BASE.get(c, 13))
            elif t in (6, 7): o = WATER.get(c, BASE.get(c, 10))
            elif t == 3: o = {2: 8, 12: 7, 4: 9}.get(c, BASE.get(c, 8))
            elif t in (8, 10, 12, 13): o = {10: 12, 11: 13, 8: 13}.get(c, BASE.get(c, 13))   # stone works: grey, not blue
            else: o = BASE.get(c, 13)
            out[y][x] = o
    return out
