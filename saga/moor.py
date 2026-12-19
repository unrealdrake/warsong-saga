"""S24 Fog of Allenst - the barrow moor (2026-12-19 draft, deadwood tileset 25 over tileset 3).

Story: on the way to Allenst the heroes cross the old moor of the barrows in a fog.  Vorn the grave-lord has raised
the dead of the barrows: he waits on the great barrow by the black tarn (29,20) with a bone dragon, the dead of the
fields and a wight in the stone circle; on turn 4 the dread riders come out of the fog over the north ridge.
Defeat Vorn.

Passport:
  1 the heroes' camp (SW)     - the old drove road comes in from the south-west; the heroes and Vesna (3,24)
  2 the barrow field          - round barrows of the old kings in rows along the road, cairns, bones in the heather;
                                the dead (20,20), (18,28)
  3 the stone circle (centre) - menhirs in a ring round a flat stone; the wight (12,10) north of it
  4 the ridges                - a crag ridge in the north-west and one in the north-east, the riders' way (8,3),
                                (28,3)
  5 the great barrow (E)      - a big mound with its stone door, Vorn on top (29,20); the bone dragon (25,24)
  6 the black tarn (SE)       - dark still water under the barrow, the necromancer (25,30) on its shore"""
import copy
import random
from mapgen import Sketch
import deadwood_art as DA
from deadwood import ruin
from vanguard import river9, scrub, massif, settle, mound

UNITS = {(7, 20), (8, 26), (1, 27), (2, 30), (5, 23), (4, 28), (3, 24), (29, 20), (25, 24), (25, 30), (20, 20),
         (18, 28), (12, 10), (8, 3), (28, 3)}
BAN = set(DA.PROPS) | {19, 23, 24, 33, 34, 38, 39, 44, 40, 41, 45, 46, 43}
W = H = 32


def design(R0):
    R = copy.copy(R0)
    R.ban = set(DA.PROPS) | {38, 39}; R.tiles = [t for t in R0.tiles if t not in BAN]
    m = Sketch(R, W, H); m.fill('grass')
    fx = lambda x, y, t, cls='any': (m.fixed.__setitem__((x, y), t), m.cls[y].__setitem__(x, cls))
    rnd = random.Random(24)
    # 4 the ridges
    massif(m, [(3, 5, 3), (9, 1, 2), (22, 8, 2), (27, 9, 2)], seed=24, ring=1)
    # 6 the black tarn
    wet = set()
    for y in range(H):
        for x in range(W):
            if ((x - 28) / 5.5) ** 2 + ((y - 28) / 3.8) ** 2 <= 1 + 0.3 * (rnd.random() - .5): wet.add((x, y))
    wet -= {(25, 30), (24, 30), (25, 31), (24, 31)}
    # 5 the great barrow: a broad mound with Vorn's cairn on its top and a stone door
    mound(fx, 26, 17, 6, 5)
    fx(29, 20, 16, 'hills'); fx(28, 18, DA.CAIRN, 'peak'); fx(30, 18, DA.MENHIR, 'peak')
    # 3 the stone circle round a flat stone
    for (x, y) in ((12, 13), (14, 12), (16, 13), (17, 15), (16, 17), (14, 18), (12, 17), (11, 15)):
        fx(x, y, DA.MENHIR if (x + y) % 2 else DA.STONE1, 'peak')
    fx(14, 15, DA.GIANT, 'peak')
    # 2 the barrow field: round mounds along the road, cairns and bones
    for (cx, cy, w, h) in ((9, 23, 3, 2), (15, 24, 3, 3), (19, 23, 2, 2), (21, 28, 3, 2), (7, 12, 3, 2), (19, 15, 2, 2),
                           (2, 9, 2, 2), (24, 6, 3, 2)):
        mound(fx, cx, cy, w, h)
    for (x, y) in ((12, 21), (17, 22), (24, 27), (6, 17), (21, 13)): fx(x, y, DA.CAIRN, 'peak')
    for (x, y, t) in ((14, 27, 38), (19, 26, 39), (23, 21, 38), (9, 18, 39), (26, 14, 38), (4, 13, 39)):
        fx(x, y, t, 'rubble')
    # roads: the drove road from the south-west to the north-east, the path to the circle and to the great barrow
    def road(pts):
        for (ax, ay), (bx, by) in zip(pts, pts[1:]): m.fill('road', min(ax, bx), min(ay, by), max(ax, bx), max(ay, by))
    road([(0, 27), (6, 27), (6, 21), (13, 21), (13, 19)]); road([(13, 21), (22, 21), (22, 19), (25, 19), (25, 16)])
    road([(25, 16), (25, 12), (31, 12)]); road([(14, 11), (14, 6), (18, 6), (18, 0)]); road([(13, 19), (13, 19)])
    road([(14, 19), (14, 19)])
    # 1 the heroes' camp: a way-stone, a fallen trunk, the cart
    fx(2, 26, DA.WAY, 'peak'); fx(0, 22, DA.LOGW, 'peak'); fx(1, 22, DA.LOGE, 'peak'); fx(6, 30, DA.STUMP, 'peak')
    # the dead heather: stumps, logs, thickets
    for (x, y) in ((18, 3), (3, 18), (9, 29), (27, 0), (20, 11), (30, 15)): fx(x, y, DA.STUMP, 'peak')
    for (x, y) in ((11, 6), (21, 26)): fx(x, y, DA.LOGW, 'peak'); fx(x + 1, y, DA.LOGE, 'peak')
    for (x, y, r, s) in ((1, 13, 2, 1), (10, 30, 1, 2), (17, 9, 1, 3), (30, 25, 1, 4), (23, 2, 1, 5)):
        m.blob('trees', x, y, r, seed=s)
    for y in range(H):
        for x in range(W):
            if m.cls[y][x] == 'grass' and (x, y) not in m.fixed and rnd.random() < 0.05: m.cls[y][x] = 'trees'
    fx(24, 12, DA.BANNER, 'peak')                                           # the black standard of the riders
    for (x, y) in UNITS:
        assert (x, y) not in m.fixed or m.fixed[(x, y)] in (13, 14, 43, 16), (x, y)
        if m.cls[y][x] in ('trees', 'peak', 'hills', 'water'): m.cls[y][x] = 'grass'
    for p in wet:
        if p not in m.fixed: m.cls[p[1]][p[0]] = 'water'

    def post(grid):
        T = lambda x, y: R0.terr[grid[y][x]]
        deep = {(x, y) for (x, y) in wet if all((x + dx, y + dy) in wet for dx in (-1, 0, 1) for dy in (-1, 0, 1))}
        w2 = river9(grid, wet, W, H, deep=deep, block=set(m.fixed) | UNITS)
        for y in range(H):
            for x in range(W):
                if (x, y) in w2 or (x, y) in m.fixed: continue
                if T(x, y) in (6, 7): grid[y][x] = 13
                if grid[y][x] in BAN: grid[y][x] = 14 if m.cls[y][x] == 'road' else 13
                if m.cls[y][x] == 'road' and T(x, y) != 3: grid[y][x] = 14
                if m.cls[y][x] != 'road' and T(x, y) == 3: grid[y][x] = 13
        scrub(grid, m, R0.terr, w2)
        settle(R0, grid, keep=set(m.fixed) | w2)
    m.post = post
    return 3, m
