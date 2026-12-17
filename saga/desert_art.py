"""DESERT: tileset 17, the sands of Seneferia (S18 Seneferia).  2026-12-17.

Made the way snow_art.py is: its own map palette (mappal.PALETTES[17] = PAL) and every tile keeps the detail of the
original tile (here tileset 1: fields, brown hills, walls and keeps) with its colours moved into a desert ramp:

  grass, earth       -> sand: pale and warm, the original patchwork as faint ripples
  hills (t4)         -> red sandstone crags, lit on the upper-left faces
  road (t3)          -> a dark, trodden caravan track
  water (t6, t7)     -> a deep oasis blue with sand banks
  walls, keeps, works-> sandstone: pale gold faces, rust shade; lavender slate becomes turquoise tile, red stays red
  forest (t1)        -> new drawings: date palms (16 px) and a tall palm with a young one (24 px)

Shining Force II's desert maps were the reference for the look; no tile is copied from it."""
from terrain_art import h, vn, GREEN, EARTH, STONE, WATER

TID, SRC = 17, 1
THEME = {18: TID}                                 # scenario -> tileset
PAL = [(0, 0, 0), (252, 252, 216), (252, 216, 144), (216, 180, 108), (180, 144, 72), (216, 144, 72),
       (144, 72, 36), (72, 36, 0), (36, 36, 36), (108, 108, 108), (36, 108, 216), (0, 36, 108),
       (72, 144, 36), (36, 72, 0), (180, 36, 36), (108, 180, 216)]

PALM = '''
..kkk..kkk...
.kgggkkgggk..
kggGgggggGGk.
kgkkGgyGkkGk.
kk..kyBbk.kk.
....kbBk.....
....kbBk.....
...kbBk......
...kbBk......
...kbBk......
..kbbBk......
..kkkkk......'''
BIGPALM = '''
...kkk...kkk.....
..kgggk.kgggk....
.kggggGkgggGGk...
kggGkkggggkkGGk..
kgGk.kgggGk.kGk..
kgk..kggyGGk.kGk.
kk..kgk.yBbkk.kk.
....kk..kbBk.....
.......kbbBk.....
.......kbBk......
.......kbBk......
......kbbBk......
......kbBk.......
......kbBk.......
......kbBk.......
.....kbbBk.......
.....kkkkk.......'''
LET = {'k': 0, 'g': 12, 'G': 13, 'b': 5, 'B': 6, 'y': 4}

HILL = {9: 2, 1: 3, 2: 5, 4: 6, 13: 7, 14: 8, 0: 8, 7: 4, 6: 3, 15: 1, 5: 3, 12: 6, 8: 15, 3: 14, 10: 10, 11: 11}
STONEW = {15: 1, 5: 2, 1: 3, 12: 5, 13: 6, 14: 0, 0: 0, 8: 15, 11: 6, 10: 10, 3: 14, 9: 5, 4: 7, 2: 6, 6: 12, 7: 13}
WATERC = {10: 10, 11: 11, 14: 11, 8: 15, 15: 1, 7: 3, 13: 4, 6: 2, 1: 2, 4: 5, 2: 4, 9: 2, 0: 0, 5: 3, 12: 4}


def sand(x, y, N, m, c=7):
    """calm sand: fine grain only (a tile repeats over the whole map, so no blobs), the original's dark speckle
    becomes sparse shade grains, a few bright grains catch the light"""
    o = 3
    r = h(x, y, m * 7 + 1)
    if c == 13 and h(x, y, m + 2) > 0.8: o = 4
    elif r > 0.93: o = 2
    elif r < 0.04: o = 4
    return o


def put(out, sp, X, Y, N):
    sp = sp.strip('\n').split('\n'); H = len(sp)
    for y, r in enumerate(sp):                    # shadow on the sand, lower right of the trunk foot
        for x, ch in enumerate(r):
            if ch != '.' and y >= H - 3:
                for dx in (1, 2, 3):
                    xx, yy = X + x + dx, Y + y + 1
                    if 0 <= xx < N and 0 <= yy < N and out[yy][xx] in (2, 3): out[yy][xx] = 4
    for y, r in enumerate(sp):
        for x, ch in enumerate(r):
            if ch != '.' and 0 <= X + x < N and 0 <= Y + y < N: out[Y + y][X + x] = LET[ch]


def paint(m, t, px, N):
    out = [[sand(x, y, N, m, px[y][x]) for x in range(N)] for y in range(N)]
    if t == 1:                                    # palms on the sand
        v = int(h(m, 4, 7) * 3)
        if N > 16: trees = [(BIGPALM, [1, 4, 6][v], [2, 4, 1][v]), (PALM, [11, 0, 0][v], [12, 1, 13][v])]
        else: trees = [(PALM, [0, 2, 3][v], [3, 4, 2][v])]
        for sp, X, Y in sorted(trees, key=lambda q: q[2] + len(q[0].split())): put(out, sp, X, Y, N)
        return out
    for y in range(N):
        for x in range(N):
            c = px[y][x]
            if t in (0, 2) and c in GREEN | {13}: o = out[y][x]
            elif t == 4: o = HILL.get(c, 5)
            elif t == 3:
                o = {2: 4, 12: 5, 4: 6, 1: 3, 9: 3}.get(c, 4)
                if o == 4 and h(x, y, m + 3) > 0.8: o = 3
            elif t in (6, 7): o = WATERC.get(c, 11)
            elif c in GREEN: o = out[y][x]
            else: o = STONEW.get(c, 5)
            out[y][x] = o
    return out
