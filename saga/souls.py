"""S29 River of Souls - the black river Worth (2026-12-19 draft, tileset 3, 64x32).

Story: the heroes come down to the Worth, black with ash, where the spirits of the drowned drift over the water.
The Lich (34,11) holds the north end of the old king's bridge; krakens lurk in the deep (20,15), (45,14); on the far
bank the dead keep the drowned men's graveyard and the old shrine, the serpent king coils in the north-east pool.
Garett must reach the north-east bank (40..63, 0..8); Calais leads the vanguard and must live.

Passport:
  1 the south bank (S)        - the heroes' road from the south to the bridge, the burned fishers' hamlet, nets
                                and boats on the strand (deploy (12..42, 23..29))
  2 the west ford (x8..13)    - the old ferry landing and the shallow crossing, the long way round
  3 the king's bridge (x33)   - stone bridge with broken bridgehead towers; the Lich at its north end (34,11)
  4 the black river           - deep water in the middle, shallows at the banks; krakens in the deep
  5 the east ford (x49..54)   - Momus' camp (49,24) on the south bank, the shallows under the hills
  6 the north bank            - the drowned men's graveyard, the ruined watch tower (Grave Knight (26,2)),
                                the shrine of the drowned, the road to the north-east (goal), the serpent's pool"""
import copy
import math
import random
from mapgen import Sketch
from vanguard import river9, scrub, massif, settle
from pursuit import cottage

W, H = 64, 32
UNITS = {(12, 23), (20, 24), (25, 27), (30, 29), (36, 29), (42, 29), (49, 24), (40, 30), (34, 11), (20, 15),
         (45, 14), (52, 3), (26, 2), (45, 3)}
BAN = {19, 23, 24, 33, 34, 38, 39}
FORDS = (range(8, 14), range(49, 55))


def design(R0):
    R = copy.copy(R0)
    R.ban = BAN | {40, 41, 43, 45, 46}; R.tiles = [t for t in R0.tiles if t not in R.ban]
    m = Sketch(R, W, H); m.fill('grass')
    fx = lambda x, y, t, cls='any': (m.fixed.__setitem__((x, y), t), m.cls[y].__setitem__(x, cls))
    rnd = random.Random(29)

    def road(pts):
        for (ax, ay), (bx, by) in zip(pts, pts[1:]): m.fill('road', min(ax, bx), min(ay, by), max(ax, bx), max(ay, by))

    # 4 the black river: a slow wave, seven cells across; deep in the middle except at the fords
    wet, deep, mid = set(), set(), {}
    for x in range(W):
        c = 15 + 1.3 * math.sin(x / 7.0) + 0.6 * math.sin(x / 3.1 + 1)
        if 30 <= x <= 37: c = 15
        mid[x] = c
        top, bot = int(round(c - 3)), int(round(c + 3))
        if any(x in f for f in FORDS): top, bot = top + 1, bot - 1          # the fords run narrower and shallow
        for y in range(top, bot + 1):
            wet.add((x, y))
            if not any(x in f for f in FORDS) and abs(y - c) <= 1.6: deep.add((x, y))
    for p in ((20, 15), (45, 14)): assert p in deep, p
    # 3 the king's bridge and its broken bridgehead towers
    bridge = {(x, y) for x in (33, 34) for y in range(12, 19)}
    for (x, y) in bridge: fx(x, y, 23, 'bridge'); deep.discard((x, y))
    for (x0, y0) in ((31, 9), (35, 9), (31, 19), (35, 19)):
        fx(x0, y0, 40, 'fort'); fx(x0 + 1, y0, 46 if y0 == 9 else 41, 'fort')
        if y0 == 9: fx(x0, y0 + 1, 41, 'fort')
    for p in list(bridge): wet.discard(p)
    road([(33, 31), (33, 19)]); road([(34, 31), (34, 19)])
    road([(33, 11), (33, 8), (40, 8), (40, 6), (52, 6), (52, 7), (63, 7)])
    road([(34, 11), (34, 9)])
    # 1 the south bank: the burned fishers' hamlet, the strand, the ferry landing at the west ford
    cottage(fx, 23, 24, burned=True); cottage(fx, 27, 21, burned=True); cottage(fx, 38, 22)
    road([(12, 23), (12, 21)]); road([(10, 22), (32, 22)]) if False else road([(12, 22), (21, 22)])
    road([(21, 22), (21, 28), (33, 28)]); road([(39, 25), (39, 27), (34, 27)])
    # 5 Momus' camp by the east ford, the hills of the south-east
    cottage(fx, 44, 25); road([(45, 27), (45, 28), (42, 28), (42, 29)]); road([(48, 24), (51, 24), (51, 20)])
    road([(34, 26), (44, 26)]) if False else None
    massif(m, [(58, 27, 3), (62, 22, 2), (3, 29, 2)], seed=29, ring=2)
    # 6 the north bank: the graveyard of the drowned, the watch tower, the shrine, the serpent's pool
    for x in range(14, 24, 2):
        for y in (4, 6, 8):
            if rnd.random() < 0.75: fx(x, y, 40, 'fort')                     # the headstones
    road([(13, 5), (24, 5)]) if False else road([(12, 9), (12, 3), (24, 3), (24, 8), (33, 8)])
    tower = ((24, 0, 40), (25, 0, 46), (26, 0, 46), (27, 0, 46), (28, 0, 40), (24, 1, 45), (28, 1, 45),
             (24, 2, 41), (25, 2, 43), (27, 2, 39), (28, 2, 41))
    for (x, y, t) in tower: fx(x, y, t, 'floor' if t == 43 else 'rubble' if t == 39 else 'fort')
    for (x, y) in ((25, 1), (26, 1), (27, 1), (26, 2)): fx(x, y, 43, 'floor')
    cottage(fx, 41, 2)                                                         # the shrine of the drowned
    fx(42, 4, 43, 'floor'); road([(42, 5), (42, 6)])
    for x in range(48, 58):
        for y in range(0, 5):
            if (x - 52.5) ** 2 / 20 + (y - 1.5) ** 2 / 7 < 1: wet.add((x, y))
    assert (52, 3) in wet
    # woods and the hills of the north
    for (x, y, r, s) in ((5, 5, 4, 1), (2, 13, 2, 2), (60, 12, 3, 3), (18, 28, 2, 4), (8, 27, 3, 5), (29, 4, 2, 6),
                         (47, 10, 2, 7), (37, 4, 2, 8), (58, 2, 2, 9)):
        m.blob('trees', x, y, r, seed=s)
    massif(m, [(2, 2, 2), (18, 1, 1), (62, 30, 1)], seed=291, ring=1)
    for y in range(H):
        for x in range(W):
            if m.cls[y][x] == 'grass' and (x, y) not in m.fixed and rnd.random() < 0.06: m.cls[y][x] = 'trees'
    for p in wet:
        if p not in m.fixed: m.cls[p[1]][p[0]] = 'water'
    for (x, y) in UNITS:
        assert (x, y) not in m.fixed or m.fixed[(x, y)] in (43, 14, 23), ((x, y), m.fixed[(x, y)])
        if (x, y) in wet: continue
        if m.cls[y][x] not in ('road',): m.cls[y][x] = 'grass'

    def post(grid):
        w2 = river9(grid, {p for p in wet if m.cls[p[1]][p[0]] == 'water'}, W, H, keep=bridge, deep=deep,
                    block=set(m.fixed) | (UNITS - wet))
        scrub(grid, m, R0.terr, w2)
        for y in range(H):
            for x in range(W):
                if (x, y) in m.fixed or (x, y) in w2: continue
                if R0.terr[grid[y][x]] in (6, 7): grid[y][x] = 13
                if m.cls[y][x] == 'road': grid[y][x] = 14
        settle(R0, grid, keep=set(m.fixed) | w2)
    m.post = post
    return 3, m
