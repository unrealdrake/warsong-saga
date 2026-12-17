"""SNOW: tileset 16, the winter lands of Part I (S2 The Road to Sulras, S28 The Mercenary's Price).  2026-12-17.

Its own map palette (mappal.PALETTES[16] = PAL): white, lavender snow shades, greys for rock, two fir greens,
wood, ice blue, deep water blue, tan.  The original shared palette has no light tones, so snow could not be drawn
in it; with a palette of its own every tile keeps the detail of the original Warsong tile (tileset 3) and only
its colours are moved into the winter ramp:

  grass, earth       -> snowfield, the original patchwork becomes a faint lavender dusting
  hills (t4)         -> snowy foothills, grey only in the folds
  mountains (t5, t9) -> grey crags lit with snow, by the brightness of the original pixel
  forest (t1)        -> new drawings: snow-laden firs, snow on the lit (upper-left) side, lavender shadow
  road (t3)          -> trodden lavender ruts
  water (t6, t7)     -> dark blue under thin ice, light dashes, white banks
  paved ground       -> grey cobbles dusted with snow
  works / bridges    -> grey stone, wood stays wood

Shining Force II's snow maps were the reference for the look (white field, lavender shade, blue ice); no tile is
copied from it."""
from terrain_art import h, vn, GREEN, EARTH, STONE, WATER

TID, SRC = 16, 3
THEME = {2: TID, 28: TID}                         # scenario -> tileset
PAL = [(0, 0, 0), (252, 252, 252), (216, 216, 252), (180, 180, 216), (144, 144, 180), (180, 180, 180),
       (144, 144, 144), (108, 108, 108), (72, 72, 72), (36, 36, 36), (36, 72, 36), (72, 108, 72),
       (108, 72, 36), (144, 216, 252), (36, 72, 180), (180, 144, 72)]

BIG = '''
.....k.....
....kwk....
...kwgGk...
..kwwgGGk..
...kwwgGk..
..kwwggGGk.
.kwwgggGGk.
..kkwwgGkk.
..kwwggGGk.
.kwwgggGGGk
kwwggggGGGk
.kkkkbkkkk.
.....b.....'''
HUGE = '''
.......k.......
......kwk......
.....kwgGk.....
....kwwgGGk....
.....kwgGk.....
....kwwggGk....
...kwwgggGGk...
..kwwggggGGGk..
...kkwwggGkk...
...kwwgggGGk...
..kwwggggGGGk..
.kwwgggggGGGGk.
.kkkwwgggGGkkk.
..kwwggggGGGk..
.kwwgggggGGGGk.
kwwggggggGGGGGk
.kkkkkkbkkkkkk.
.......b.......'''           # 24px tiles only
SMALL = '''
...k...
..kwk..
.kwgGk.
.kwwgGk
kwwggGk
.kkbkk.
...b...'''
LET = {'w': 1, 'g': 11, 'G': 10, 'k': 9, 'b': 12}
RAMP = {15: 1, 5: 1, 9: 1, 6: 1, 8: 2, 1: 2, 7: 2, 2: 4, 3: 4, 12: 6, 4: 7, 13: 8, 0: 9, 14: 9, 10: 4, 11: 8}
HILL = {15: 1, 9: 1, 1: 1, 6: 1, 8: 2, 7: 2, 5: 2, 2: 3, 3: 3, 12: 4, 4: 4, 13: 7, 0: 7, 14: 7, 10: 3, 11: 7}
COBBLE = {0: 9, 14: 9, 13: 7, 12: 6, 5: 5, 15: 1, 7: 5, 6: 2, 1: 5, 9: 2, 2: 12, 4: 8}
WORKS = {0: 0, 14: 0, 15: 1, 5: 5, 12: 7, 13: 9, 1: 5, 9: 5, 2: 12, 3: 12, 4: 8, 10: 13, 11: 14, 8: 4, 6: 11, 7: 10}


def ground(x, y, N):
    v = 0.6 * vn(x, y, N, 8, 5) + 0.4 * vn(x, y, N, 4, 9)
    return 1 if v >= 0.30 else 2 if v >= 0.18 or (x + y) % 2 == 0 else 3


def put(out, sp, X, Y, N):
    sp = sp.strip('\n').split('\n'); H = len(sp)
    for y, r in enumerate(sp):                    # soft shadow on the snow, lower right of the foot
        for x, ch in enumerate(r):
            if ch != '.' and y >= H - 4:
                for dx in (1, 2):
                    xx, yy = X + x + dx, Y + y + 1
                    if 0 <= xx < N and 0 <= yy < N and out[yy][xx] in (1, 2): out[yy][xx] = 3
    for y, r in enumerate(sp):
        for x, ch in enumerate(r):
            if ch != '.' and 0 <= X + x < N and 0 <= Y + y < N: out[Y + y][X + x] = LET[ch]


def edge(px, N, f):
    for i in range(N):
        for (x, y) in ((N - 1, i), (i, N - 1)):
            if px[y][x] in (13, 14): f(x, y)


def paint(m, t, px, N):
    out = [[1] * N for _ in range(N)]
    if t == 1:                                    # forest: firs on the snow
        out = [[ground(x, y, N) for x in range(N)] for y in range(N)]
        k = N / 16
        dense = sum(r.count(14) for r in px) > 110 * k * k
        v = int(h(m, 4, 7) * 3)
        if dense: trees = [(SMALL, 9, 0), (BIG, 0, 2), (SMALL, 9, 8)]
        else:
            v = int(h(m, 4, 7) * 3)
            trees = [(BIG, [0, 3, 5][v], [2, 3, 1][v]), (SMALL, [10, 0, 0][v], [8, 1, 9][v])]
        if N > 16:
            trees = [(SMALL, 16, 1), (HUGE, 0, 4), (BIG, 12, 9)] if dense else \
                    [(HUGE, [1, 5, 8][v], [3, 5, 2][v]), (SMALL, [16, 0, 1][v], [14, 2, 15][v])]
        for sp, X, Y in sorted(trees, key=lambda q: q[2]): put(out, sp, X if N > 16 else int(X * k), Y if N > 16 else int(Y * k), N)
        return out
    cobble = t in (0, 2) and sum(1 for r in px for c in r if c in (5, 12)) > 60 * N * N // 256
    for y in range(N):
        for x in range(N):
            c = px[y][x]; up = px[y - 1][x] if y else c
            if t in (4, 5, 9) and not (t == 9 and c in GREEN):
                o = (HILL if t == 4 else RAMP).get(c, 6)
            elif cobble:
                o = COBBLE.get(c, 6)
                if o in (5, 6) and h(x, y, m + 7) > 0.75: o = 2
            elif t in (0, 2) and c == 13: o = 2 if h(x, y, m + 2) > 0.6 else 1      # speckled grass (24px tiles)
            elif t == 3 and c == 12: o = 4 if h(x, y, m + 4) > 0.7 else 3
            elif t in (0, 2) and c in GREEN | EARTH:
                o = 2 if c == 7 and h(x, y, m) > 0.9 else 1
                if o == 1 and ground(x, y, N) > 1 and h(x, y, m + 1) > 0.5: o = 2
            elif t == 3 and c in EARTH | GREEN:
                o = 3 if vn(x, y + m * 16, N, 8, 11) < 0.5 else 2
                if h(x, y, m + 3) > 0.93: o = 4
            elif t in (6, 7) and (c in WATER or c == 15):
                o = 14
                if h(x // 3, y, m + 5) > 0.88: o = 13
                if h(x, y, m + 9) > 0.985: o = 1
                near = [px[y + dy][x + dx] for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)) if 0 <= x + dx < N and 0 <= y + dy < N]
                if any(q in EARTH | GREEN for q in near): o = 1
            elif t in (6, 7) and c in EARTH | GREEN: o = 3 if c in (2, 4, 7) else 2
            elif t in (8, 10, 12, 13): o = WORKS.get(c, 6)
            elif t == 11: o = {2: 12, 4: 8, 9: 15, 1: 15, 3: 12, 0: 0, 14: 0, 12: 7, 5: 5, 13: 9}.get(c, 6)
            elif c in GREEN or c in EARTH: o = ground(x, y, N)
            elif c in (0, 14): o = 14 if t in (6, 7) else 3
            else: o = WORKS.get(c, 6)
            out[y][x] = o
    if t == 4: edge(px, N, lambda x, y: out[y].__setitem__(x, 3))
    elif t in (5, 9):
        def soft(x, y): out[y][x] = 6 if out[y - 1 if y else 0][x] not in (1, 2) else 4
        edge(px, N, soft)
    return out
