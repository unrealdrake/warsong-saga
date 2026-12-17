"""CINDER (the ASH world): tileset 24, the Ash Peaks (S35 Wings of Ash, a sky level).  2026-12-17.

Made like ember_art.py: an own map palette (mappal.PALETTES[24] = PAL) over the outdoor tileset 3 as the sky maps use it
(saga/skymaps.py: which slot plays sky, ledge, cliff, turf, tree, bridge, structure).  Black basalt isles hang over an
abyss of smoke with a lava sea glowing far below; the wyrms' crater in the north is a lake of fire.

  sky (t5) 26 27 28 35    -> drifting smoke over the abyss: one seamless texture, ash puffs and embers inside a tile
           30 31 32 36    -> the same smoke torn open on the lava sea far below (glow fades out before the tile edge)
           37             -> the crater: molten lava close below (seamless, the crater's hole is tiled with it)
  cliff 25                -> the island's underside: basalt columns, an orange rim lit from the lava below
  ledge (t4)              -> black basalt rim, ash in the cracks, a rare glowing seam
  turf 13 47 48 49        -> grey ash and cinders; 49 has a smouldering crack
  trees 18 42             -> charred dead trees; 42 still smoulders
  boulder 44, road 14     -> a volcanic bomb; a causeway of basalt slabs
  bridges 23/24 33/34     -> basalt slab bridges; charred plank bridges
  structures 40 41 45 46 43 19 38 39 -> obsidian shrines with red runes, slab floors, obelisks, rubble"""
import math, os
from terrain_art import h, vn, dead_tree, LUM

TID, SRC = 24, 3
THEME = {35: TID} if os.environ.get('SAGA_DRAFT') else {}    # a draft until the user approves it
PAL = [(0, 0, 0), (252, 252, 180), (252, 216, 72), (252, 144, 0), (216, 72, 0), (144, 36, 0), (72, 0, 0),
       (36, 36, 36), (72, 72, 72), (108, 108, 108), (144, 144, 144), (180, 180, 180), (72, 36, 36), (108, 72, 72),
       (36, 36, 72), (180, 144, 108)]
K, CREST, YEL, ORA, RED, DRED, MAROON, CHAR, BAS, BASM, ASH, ASHP, SMOKE, SMOKEM, NIGHT, TAN = range(16)
SKY_UP, SKY_LOW, CRATER, CLIFF = (26, 27, 28, 35), (30, 31, 32, 36), 37, 25


def smoke(x, y, N):
    """the abyss under the smoke: night-blue and charcoal in soft bands, seamless, almost no grain"""
    v = .6 * vn(x, y, N, 6, 11) + .4 * vn(x, y, N, 3, 13)
    o = NIGHT if v < .55 else CHAR if v < .82 else SMOKE
    if h(x, y, 15) > .992: o = DRED
    return o


def smoke_low(x, y, N):
    """the lower abyss: the same smoke, its light bands tinged red by the lava sea below"""
    o = smoke(x, y, N)
    return SMOKE if o == CHAR and vn(x, y, N, 6, 19) > .62 else o


def lava(x, y, N, s=0):
    w = vn(x, y, N, 8, 41 + s) - .5
    ph = 2 * math.pi * (x / N + 2 * y / N) + 5 * w
    v = .5 + .4 * math.sin(ph) + .25 * (vn(x, y, N, 4, 43 + s) - .5)
    crust = vn(x, y, N, 6, 47 + s)
    if crust > .62: return K if crust > .72 else MAROON
    return CREST if v > .96 else YEL if v > .86 else ORA if v > .6 else RED if v > .25 else DRED


def sky(m, N):
    out = [[(smoke_low if m in SKY_LOW else smoke)(x, y, N) for x in range(N)] for y in range(N)]
    if m in (31, 32):                        # far below, a lava river glows through a tear in the smoke (inside the tile)
        L = int(.7 * N)
        x, y = N * (.2 + .2 * h(m, 1, 5)), N * (.25 + .5 * h(m, 2, 5))
        dy = (h(m, 3, 5) - .5) * .8
        pts = []
        for i in range(L):
            x += 1; dy = max(-.9, min(.9, dy + (h(i, m, 6) - .5) * .5)); y = max(3, min(N - 4, y + dy))
            if x > N - 3: break
            pts.append((int(x), int(round(y))))
        for (px, py) in pts:                 # a halo of dark red smoke, then the glowing thread
            for a in (-2, -1, 0, 1, 2):
                for b in (-2, -1, 0, 1, 2):
                    if abs(a) + abs(b) <= 3 and 1 <= px + a < N - 1 and 1 <= py + b < N - 1 and out[py + b][px + a] != RED:
                        out[py + b][px + a] = MAROON if abs(a) + abs(b) <= 2 else SMOKE
        for i, (px, py) in enumerate(pts):
            out[py][px] = ORA if 2 < i < len(pts) - 3 else RED
            if 0 < i < len(pts) - 1 and h(i, m, 8) > .5: out[py + 1][px] = RED
    else:                                    # an ash puff, a few embers rising
        if m in (27, 35):
            w, hh = N * .4, N * .16
            cx, cy = N * (.3 + .4 * h(m, 3, 5)), N * (.3 + .4 * h(m, 4, 5))
            for y in range(2, N - 2):
                for x in range(2, N - 2):
                    for k in (-1, 0, 1):
                        if ((x - cx - k * w / 3) / (w / 2.6)) ** 2 + ((y - cy + (k % 2)) / hh) ** 2 <= 1:
                            low = ((x - cx - k * w / 3) / (w / 2.6)) ** 2 + ((y + 1 - cy + (k % 2)) / hh) ** 2 > 1
                            out[y][x] = CHAR if low else BAS
        for i in range(2 if m in (26, 35) else 0):
            x, y = 2 + int(h(m, i, 7) * (N - 4)), 2 + int(h(i, m, 7) * (N - 5))
            out[y][x] = ORA if i else YEL
            out[y + 1][x] = RED
    return out


def cliff(N):
    """the underside of an island: basalt columns, lit from the lava below; smoke beneath the jagged foot"""
    out = [[smoke(x, y, N) for x in range(N)] for y in range(N)]
    cw = max(3, N // 5)
    for x in range(N):
        col = x // cw
        foot = int(N * (.55 + .28 * h(col, 0, 41)))
        for y in range(foot):
            u = x % cw
            o = BASM if u == 0 else BAS if u < cw - 1 else CHAR
            if y < 2: o = ASH if y == 0 else BASM                   # the ash lip where the island begins
            elif (y + col * 2) % (N // 3) == 0: o = CHAR             # column joints
            if y >= foot - 2: o = ORA if y == foot - 1 and u < cw - 1 else RED if u < cw - 1 else DRED
            out[y][x] = o
        if foot < N: out[foot][x] = K if out[foot][x] in (NIGHT, SMOKE, CHAR) else out[foot][x]
    return out


def ledge(m, N):
    out = [[0] * N for _ in range(N)]
    for y in range(N):
        for x in range(N):
            v = .5 * vn(x, y, N, 6, 5 + m) + .5 * vn(x, y, N, 3, 9 + m)
            o = CHAR if v < .32 else BAS if v < .62 else BASM if v < .82 else ASH
            if h(x, y, 77 + m) > .95: o = ASHP
            out[y][x] = o
    if m in (12, 21, 29):                    # a rare glowing seam
        x = int(h(m, 1, 3) * N)
        for y in range(N // 4, 3 * N // 4):
            x = max(1, min(N - 2, x + (1 if h(y, m, 4) > .6 else -1 if h(y, m, 4) < .3 else 0)))
            out[y][x] = ORA if y % 3 else RED
    return out


def ash(m, N):
    """grey ash with cinders: calm grain only (the tile repeats), dark clinker bits, a few embers"""
    out = [[0] * N for _ in range(N)]
    for y in range(N):
        for x in range(N):
            v = vn(x, y, N, 4, 21 + (m == 48) * 3)
            o = BAS if v < .3 else BASM if v < .75 else ASH
            r = h(x, y, 22 + m)
            if r > .93: o = ASHP
            elif r < .05: o = BAS
            elif r < .065 and m != 13: o = CHAR
            out[y][x] = o
    if m == 47:
        for i in range(3):
            x, y = 1 + int(h(i, 1, 23) * (N - 3)), 1 + int(h(i, 2, 23) * (N - 3))
            out[y][x] = CHAR; out[y][x + 1] = BAS; out[y + 1][x] = BAS
    if m == 49:                              # a smouldering crack
        x = N // 3
        for y in range(1, N - 1):
            x = max(1, min(N - 2, x + (1 if h(y, 5, 24) > .6 else -1 if h(y, 5, 24) < .25 else 0)))
            out[y][x] = K; out[y][x + 1] = RED if y % 3 else ORA
    return out


def slabs(x, y, N):
    """the causeway: basalt slabs, ash in the joints"""
    q = N // 2
    row = y // q
    xx = (x + (q // 2 if row % 2 else 0)) % N
    if y % q == q - 1 or xx % q == q - 1: return ASH if h(x, y, 31) > .4 else BASM
    if y % q == 0: return BASM
    return BAS if h(xx // q, row, 32) > .4 else CHAR


def bridge(m, N):
    out = [[smoke(x, y, N) for x in range(N)] for y in range(N)]
    vert = m in (23, 33)
    a, b = int(.14 * N), int(.86 * N)
    for y in range(N):
        for x in range(N):
            u, v = (y, x) if vert else (x, y)
            if a <= v <= b:
                if m in (23, 24): o = K if v in (a, b) else slabs(u, v, N) if a + 1 < v < b - 1 else BASM
                else:
                    o = K if v in (a, b) or u % 4 == 3 else TAN if v == a + 1 else (SMOKEM if h(u // 4, 0, 33) > .5 else SMOKE)
                    if h(x, y, 34) > .95 and u % 4 != 3: o = ORA                      # an ember in the char
                out[y][x] = o
            elif v in (a - 1, b + 1): out[y][x] = K
    return out


def tree(m, N):
    out = ash(13, N)
    spots = ((.3, .82), (.72, .9)) if m == 18 else ((.5, .88),)
    for i, (fx, fy) in enumerate(spots):
        dead_tree(out, N, int(fx * N), int(fy * N), K, BASM, CHAR, m * 5 + i)
    if m == 42:                              # smouldering: embers on the branch tips and in the trunk's split
        for y in range(N):
            for x in range(N):
                if out[y][x] == BASM and h(x, y, 35) > .55: out[y][x] = ORA if h(x, y, 36) > .5 else RED
    return out


def boulder(N):
    out = ash(13, N)
    cx, cy, r = N / 2, N * .55, N * .34
    for y in range(N):
        for x in range(N):
            if ((x - cx - 2) / r) ** 2 + ((y - cy - 2) / (.7 * r)) ** 2 <= 1: out[y][x] = CHAR
    for y in range(N):
        for x in range(N):
            d = ((x - cx) / r) ** 2 + ((y - cy) / (.8 * r)) ** 2
            if d <= 1:
                lit = (x - cx) + (y - cy)
                o = K if d > .8 else BASM if lit < -r * .4 else BAS if lit < r * .4 else CHAR
                if vn(x, y, N, 3, 37) > .75 and d < .7: o = RED if lit > 0 else BAS        # cracks of the cooling crust
                out[y][x] = o
    return out


def masonry(m, px, N):
    """obsidian shrines: the fort blocks' own detail in a basalt ramp; their mortar lines glow red"""
    L = [K, CHAR, BAS, BAS, BASM, ASH, ASHP]
    out = [[L[LUM.get(c, 3)] for c in row] for row in px]
    if m == 43:                              # floor: obsidian tiles, red joints
        q = N // 2
        return [[(BAS if (x % q == 0 or y % q == 0) else K if (x % q == q - 1 or y % q == q - 1) else (DRED if h(x, y, 40) > .9 else CHAR) if h(x // q, y // q, 38) > .4 else BAS) for x in range(N)] for y in range(N)]
    if m == 19:                              # obelisk: a tall black stone, a glowing rune
        out = ash(13, N)
        x0, x1 = int(.34 * N), int(.66 * N)
        for y in range(int(.08 * N), int(.92 * N)):
            for x in range(x0, x1 + 1):
                out[y][x] = K if x in (x0, x1) or y == int(.92 * N) - 1 else BASM if x < x0 + 3 else BAS if x < x1 - 2 else CHAR
        for i in range(int(.3 * N), int(.62 * N)):
            out[i][(x0 + x1) // 2] = ORA if i % 4 else YEL
        for x in range(x0, x1 + 1): out[int(.08 * N)][x] = K
        return out
    for y in range(N):
        for x in range(N):
            if px[y][x] in (13, 14) and h(x, y, 39) > .6 and m in (40, 41, 45, 46): out[y][x] = DRED
    return out


def paint(m, t, px, N):
    if m == CRATER: return [[lava(x, y, N) for x in range(N)] for y in range(N)]
    if m == CLIFF: return cliff(N)
    if t == 5: return sky(m, N)
    if t == 4: return ledge(m, N)
    if m in (18, 42): return tree(m, N)
    if m == 44: return boulder(N)
    if m == 14: return [[slabs(x, y, N) for x in range(N)] for y in range(N)]
    if m in (23, 24, 33, 34): return bridge(m, N)
    if m in (13, 47, 48, 49): return ash(m, N)
    if m in (40, 41, 45, 46, 43, 19, 38, 39): return masonry(m, px, N)
    L = [K, CHAR, BAS, BAS, BASM, ASH, ASHP]
    return [[L[LUM.get(c, 3)] for c in row] for row in px]
