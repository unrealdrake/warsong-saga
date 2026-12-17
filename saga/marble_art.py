"""MARBLE: tileset 21, the inner shrine where Calais sings the Last Melody (S37).  2026-12-17.

Made like crystal_art.py: an own map palette (mappal.PALETTES[21] = PAL); every tile keeps the shape of the original
castle tile (tileset 7) and moves it into a cathedral of white marble:

  grey stone walls (t9)      -> white marble masonry, lavender shade, slate mortar
  blue brick (t9)            -> stained-glass lancets: crimson, blue, gold, violet panes in black leading
  window frames 2/12         -> rose windows
  floors 13/23/29/39 (t10)   -> checkered marble, polished slabs, a gold rosette inlay, blue mosaic
  red carpet 36/41           -> a crimson runner with a gold edge
  rug 18                     -> the ritual circle: violet runes, Chaos welling up in the middle
  ladders 28/38              -> organ pipes (the Last Melody is sung to the organ)
  brazier 37                 -> a golden candelabrum;  well 31 -> a baptismal font;  statues -> marble saints
"""
from terrain_art import h, vn

TID, SRC = 21, 7
THEME = {37: TID}
PAL = [(0, 0, 0), (252, 252, 252), (252, 252, 216), (216, 216, 216), (180, 180, 216), (108, 108, 144), (72, 72, 108),
       (36, 36, 72), (252, 216, 72), (180, 108, 36), (108, 72, 36), (216, 36, 36), (108, 0, 36), (36, 72, 216),
       (0, 0, 108), (144, 72, 216)]

STONE = {15: 1, 5: 3, 12: 4, 13: 5, 14: 0, 0: 0, 8: 4, 11: 6, 10: 13, 9: 4, 3: 11, 4: 6, 2: 5, 1: 3, 6: 13, 7: 14}
WOOD = {9: 8, 2: 9, 4: 10, 1: 9, 3: 11, 13: 7, 12: 6, 5: 4, 15: 2, 8: 15, 14: 0, 0: 0, 11: 14}
GLASS = (11, 13, 8, 15, 13, 11, 1, 13, 8, 15)

FLOOR_CHECK, FLOOR_SLAB, FLOOR_ROSE, FLOOR_MOSAIC = 13, 23, 29, 39
CARPETS = (36, 41)
CIRCLE, ORGAN, CANDLE, FONT, NICHES, ROSE_WIN, LANCETS = 18, (28, 38), 37, 31, (1, 4, 6), (2, 12), (7, 17)


def marble_px(x, y, N, s=0):
    """polished white marble: ivory with thin lavender veins"""
    v = vn(x + s, y, N, 6, 40 + s)
    return 4 if abs(v - 0.5) < 0.012 else 3 if v < 0.3 else 2


def floor(m, x, y, N):
    q = N // 2
    if m == FLOOR_CHECK:                                   # soft checkers, two per cell side, gold-studded joints
        dark = ((x // q) + (y // q)) % 2
        o = 4 if dark else marble_px(x, y, N)
        if dark and abs(vn(x, y, N, 5, 7) - 0.5) < 0.03: o = 5
        if (x % q, y % q) == (0, 0): o = 8
        elif x == 0 or y == 0: o = 5 if dark else 4
        return o
    if m == FLOOR_SLAB:                                    # large polished slabs, one per cell
        o = marble_px(x, y, N, 3)
        if x == 0 or y == 0: o = 4
        if x == N - 1 or y == N - 1: o = 5
        return o
    if m == FLOOR_ROSE:                                    # an inlaid rosette: gold ring, crimson star, blue ground
        cx = cy = (N - 1) / 2
        d = ((x - cx) ** 2 + (y - cy) ** 2) ** 0.5
        R = N / 2 - 1
        if d > R: o = marble_px(x, y, N, 5)
        elif d > R - 1.5: o = 8
        elif d > R - 2.5: o = 9
        else:
            a = abs(x - cx) + abs(y - cy)
            o = 11 if a < R * 0.55 else 13 if d < R - 3.5 else 14
            if d < 1.6: o = 8
        if x == 0 or y == 0: o = 4
        return o
    if m == FLOOR_MOSAIC:                                  # small blue and white mosaic tiles
        k = max(3, N // 6)
        if x % k == 0 or y % k == 0: return 6
        r = h(x // k, y // k, 61)
        return 13 if r < 0.35 else 14 if r < 0.5 else 4 if r < 0.8 else 3
    return marble_px(x, y, N)


def glass(x, y, N, m, x0, y0, x1, y1):
    """stained glass inside a box: leading every k pixels, coloured panes"""
    k = max(3, N // 6)
    if x in (x0, x1) or y in (y0, y1) or (x - x0) % k == 0 or (y - y0) % k == 0: return 0
    return GLASS[int(h((x - x0) // k, (y - y0) // k, m + 3) * len(GLASS))]


def circle(x, y, N, m):
    """Calais's ritual circle: a violet rune ring on black marble, Chaos welling up in the middle"""
    cx = cy = (N - 1) / 2
    d = ((x - cx) ** 2 + (y - cy) ** 2) ** 0.5
    R = N / 2 - 1
    if d > R + 0.5: return 6
    if d > R - 1: return 15
    if d > R - 2.5:
        return 1 if h(x, y, 77) > 0.7 else 7                  # runes glow on the ring
    if d > R - 3.5: return 15
    v = vn(x, y, N, 4, 78)
    return 0 if v < 0.45 else 7 if v < 0.7 else 15 if d < R * 0.4 else 14


def organ(x, y, N, m):
    """organ pipes: silver pipes with gold mouths, dark between"""
    w = max(2, N // 8)
    i = x // w
    if x % w == 0: return 0
    top = int(N * (0.1 + 0.25 * abs(((i % 5) - 2) / 2.0)))
    if y < top: return 7
    if y == top: return 1
    mouth = top + (N - top) * 2 // 3
    if y in (mouth, mouth + 1): return 8 if y == mouth else 9
    return 1 if x % w == 1 else 3 if x % w < w - 1 else 4


CHANCEL, THRESH, SHAFT = 30, 35, 14      # free fort slots (t8): the raised chancel, the marble door steps; 14 a column shaft


def chancel(x, y, N):
    """the raised chancel: polished slabs, one per cell, a gold fillet round each, lit top-left"""
    o = marble_px(x, y, N, 7)
    if x == 0 or y == 0: o = 1
    elif x == N - 1 or y == N - 1: o = 5
    elif x == 1 or y == 1 or x == N - 2 or y == N - 2: o = 8 if (x + y) % 3 else 9
    return o


def threshold(x, y, N):
    """a marble door step: a pale slab, a thin gold inlay a few pixels in, a soft shadow on its lower edges"""
    o = marble_px(x, y, N, 9)
    k = max(2, N // 6)
    if x == 0 or y == 0: o = 1
    elif x == N - 1 or y == N - 1: o = 4
    elif (x in (k, N - 1 - k) and k <= y <= N - 1 - k) or (y in (k, N - 1 - k) and k <= x <= N - 1 - k): o = 8
    return o


def shaft(x, y, N):
    """the upper part of a tall marble column standing on its drum (49) below"""
    a, b = N // 4, N - N // 4
    if a <= x < b:
        if y < N // 6: return 8 if y == N // 6 - 1 else 1 if x < (a + b) // 2 else 3     # gilt capital
        if x == a or x == b - 1: return 5
        if x == a + 1: return 1
        return 2 if x < (a + b) // 2 else 3 if x < b - 2 else 4
    return floor(FLOOR_CHECK, x, y, N)


def paint(m, t, px, N):
    out = [[0] * N for _ in range(N)]
    for y in range(N):
        for x in range(N):
            c = px[y][x]
            if m == CHANCEL: o = chancel(x, y, N)
            elif m == THRESH: o = threshold(x, y, N)
            elif m == SHAFT: o = shaft(x, y, N)
            elif t == 14:                                    # beyond the walls: black, a rare violet wisp of Chaos
                o = 7 if abs(vn(x, y, N, 4, 90 + m) - 0.5) < 0.02 else 0
            elif m in (FLOOR_CHECK, FLOOR_SLAB, FLOOR_ROSE, FLOOR_MOSAIC):
                o = floor(m, x, y, N)
            elif m in CARPETS:                             # an east-west runner: 36 its north half, 41 its south half
                e = y if m == 36 else N - 1 - y                     # distance from the outer edge
                o = 9 if e == 0 else 8 if e == 1 else 12 if e == 2 else 11
                if e > 2 and ((x + (y if m == 36 else N - y)) % 8 in (0, 1) and (y // 2) % 2 == 0): o = 12
                if e > 2 and h(x, y, 33 + m) > 0.97: o = 12
            elif m == CIRCLE: o = circle(x, y, N, m)
            elif m in ORGAN: o = organ(x, y, N, m)
            elif m in LANCETS:                             # stained glass where the source had blue brick
                o = glass(x, y, N, m, -1, -1, N, N) if c in (8, 11) else STONE.get(c, 3)
            elif m in ROSE_WIN:                            # the window frame becomes a rose window
                cx = cy = (N - 1) / 2
                d = ((x - cx) ** 2 + (y - cy) ** 2) ** 0.5
                R = N / 2 - N // 6
                if d < R:
                    o = 8 if d < 1.6 else 0 if abs(d - R * 0.55) < 0.6 or (abs(x - cx) < 0.6 or abs(y - cy) < 0.6) and d > 1.6 \
                        else GLASS[int(h(int((x - cx) // 3), int((y - cy) // 3), m) * len(GLASS))]
                elif d < R + 1.2: o = 1 if x + y < N else 5
                else: o = STONE.get(c, 3)
            elif m in NICHES:                              # marble saints in niches on a blue mosaic with gold stars
                if c in (11, 8, 4):
                    o = 14 if h(x, y, 5) > 0.12 else 8
                else: o = STONE.get(c, 3)
            elif m == CANDLE:                              # golden candelabrum, white flames
                o = {3: 1, 9: 8, 2: 9, 13: 6, 12: 5, 5: 8, 15: 1, 8: 9}.get(c, STONE.get(c, 3))
            elif m == FONT:                                # baptismal font: marble bowl, clear blue water
                o = {7: 13, 10: 13, 11: 14, 2: 4}.get(c, STONE.get(c, 3))
            elif m in (8, 9, 19, 20, 21, 22, 24, 48, 16, 26):   # wood, gold, banners: warm colours kept
                o = WOOD.get(c, STONE.get(c, 3))
                if m in (16, 26) and c == 3: o = 11
            else:
                o = STONE.get(c, 3)
            out[y][x] = o
    return out
