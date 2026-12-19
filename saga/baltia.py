"""S1 Fall of Baltia - the castle burns (2026-12-19 draft, castle tileset 1).

Story: Geryon's army takes Baltia by night; the old breaches in the west and east walls were betrayed.  The King holds
the throne hall while Garett must break out to the south road (12..26 x 29..31) - over the drawbridge, through the
burning lower town and across the river by the King's bridge, where Geryon waits behind his redoubt; or down the
rock to the west ford.  The man in the white mask watches from the old north-east tower.

Passport:
  1 the castle of Baltia (N)     - the original keep and throne hall (King (19,2)), the burning yards, the west and
                                   east bridges over the moat; a new south gate with a drawbridge (19,13..15)
  2 the rock (W, E)              - the castle stands on a crag: cliffs and scree west and east of the moat
  3 the lower town (y16..20)     - stone-walled yards and houses below the gate, burned out, rubble and embers
  4 the river (y21..25)          - deep in the middle; the King's bridge (19) on the south road; the west ford (x3..6)
  5 Geryon's redoubt (S)         - a stone breastwork across the road beyond the bridge, Geryon (19,27)
  6 the woods and the ford road  - the path down the west rock to the ford, the knight (6,26) on the far bank;
                                   oak woods south-west and south-east, the farms' field walls
  7 the old tower (NE)           - a round tower ruin on the crag, the white mask (30,3)"""
import copy
from mapgen import Sketch
from deadwood import trail4
from vanguard import river9

W = H = 32
YARD, RUB1, RUB2, FIRE, STONE, BR_NS, BR_EW, POST, BEAM, WALLV, TOWER = 39, 27, 32, 37, 19, 23, 24, 42, 40, 30, 47
UNITS = {(19, 2), (19, 4), (21, 4), (12, 9), (26, 9), (19, 13), (19, 27), (4, 8), (30, 11), (6, 26), (1, 2),
         (30, 15), (30, 3)}


def stamp_keep(m, fx, R, ox, oy):
    """the original castle of Baltia (map 0, x6..22 y0..13) at an offset; with oy > 0 its north curtain is closed
    (beam with posts, as the south one).  Returns (wet cells, bridges) of its moat and the bridges' original cells."""
    wet, bridges = set(), {}
    mi = R.maps[0]
    for y in range(0, 14):
        for x in range(5, 26):
            v = mi.g[y * mi.W + x] & 0x7F; X, Y = x + ox, y + oy
            if v in (23, 24): bridges[(X, Y)] = v
            elif R.terr[v] in (6, 7): wet.add((X, Y))
            elif 6 <= x <= 22: fx(X, Y, v)
    if oy > 0:
        for x in range(6, 23): fx(x + ox, oy - 1, POST if (x - 6) % 4 == 0 or x == 22 else BEAM)
    return wet, bridges


def design(R0):
    R = R0
    m = Sketch(R, W, H); m.fill('grass')
    fx = lambda x, y, t: (m.fixed.__setitem__((x, y), t), m.cls[y].__setitem__(x, 'any'))
    wet, bridges = set(), {}
    # 1 the castle: the original keep (map 0, x6..22 y0..13), moved to x11..27
    wet, bridges = stamp_keep(m, fx, R, 5, 0)
    for (x, y) in list(m.fixed):                                            # the castle burns
        if m.fixed[(x, y)] == YARD and (x, y) not in UNITS and (x * 7 + y * 13) % 9 in (0, 4):
            fx(x, y, RUB1 if (x + y) % 2 else RUB2)
    for (x, y) in ((13, 1), (14, 12), (25, 1), (26, 7), (24, 12)): fx(x, y, RUB2)
    fx(18, 13, POST); fx(19, 13, YARD); fx(20, 13, POST)
    fx(21, 4, 29); fx(12, 9, YARD)                                           # room for the Prince's men and Calais
    for y in (14, 15): bridges[(19, y)] = BR_NS
    for x in range(11, 29):                                                  # the south moat
        for y in (14, 15): wet.add((x, y))
    for y in range(0, 16): wet.add((10, y)); wet.add((9, y)) if y < 14 else None
    for y in range(0, 16): wet.add((28, y)); wet.add((29, y)) if 2 <= y <= 13 else None
    for y in (5, 6):                                                         # the bridges reach the banks
        for x in (9, 10, 11, 12, 13): bridges[(x, y)] = BR_EW
        for x in (28, 29, 30): bridges[(x, y)] = BR_EW
    for p in bridges: wet.discard(p)
    # 2 the rock: cliffs west and east of the moat
    m.blob('peak', 1, 11, 3, seed=11); m.blob('hills', 7, 1, 2, seed=12); m.blob('peak', 7, 10, 2, seed=15)
    m.blob('hills', 7, 14, 2, seed=13); m.blob('peak', 30, 13, 2, seed=14); m.blob('hills', 27, 17, 1, seed=16)
    m.blob('hills', 0, 6, 1, seed=17)
    # 7 the old tower on the crag (NE)
    m.fill('grass', 30, 0, 31, 4); fx(31, 2, TOWER); fx(31, 4, RUB1); fx(30, 4, RUB2)
    # 3 the lower town: stone-walled yards below the gate, burned
    def yard(x0, y0, x1, y1, gap, burn):
        for x in range(x0, x1 + 1):
            for y in range(y0, y1 + 1):
                edge = x in (x0, x1) or y in (y0, y1)
                if (x, y) == gap: continue
                if edge: fx(x, y, STONE)
                else: fx(x, y, burn[(x + y) % len(burn)])
    yard(12, 16, 16, 19, (16, 18), (RUB2, RUB1, RUB2))
    yard(22, 16, 26, 19, (22, 18), (RUB1, RUB2, 13))
    yard(8, 17, 11, 20, (11, 19), (RUB2, RUB1))
    for (x, y) in ((21, 20), (17, 16), (21, 16)): fx(x, y, RUB2)  # fallen stones by the street
    # 4 the river: west to east, deep in the middle
    import random
    rnd = random.Random(1)
    cy = 22.5
    for x in range(W):
        cy += rnd.choice((-.6, 0, .6)); cy = max(21.5, min(23.5, cy))
        top = int(round(cy)) - 1
        for y in range(top, top + 3): wet.add((x, y))
    for y in range(20, 26):
        if (19, y) in wet: bridges[(19, y)] = BR_NS; wet.discard((19, y))
    ford = {(x, y) for (x, y) in wet if 3 <= x <= 6 and y >= 19}
    # 5 Geryon's redoubt: a stone breastwork across the road, a gap for the road
    for x in list(range(16, 19)) + list(range(21, 25)): fx(x, 28, STONE)
    fx(24, 27, STONE)
    fx(17, 27, RUB1); fx(22, 27, RUB2)                                       # siege stores, a broken cart
    # roads: straight runs with corners, as the originals
    def road(pts):
        for (ax, ay), (bx, by) in zip(pts, pts[1:]): m.fill('road', min(ax, bx), min(ay, by), max(ax, bx), max(ay, by))
    road([(19, 16), (19, 31)]); road([(20, 29), (20, 31)])
    road([(8, 5), (5, 5), (5, 8), (3, 8), (3, 13)]); road([(3, 13), (3, 17), (5, 17), (5, 19)])  # down the west rock
    road([(5, 26), (5, 27), (9, 27), (9, 30), (13, 30)])                                      # the ford road south
    road([(31, 7), (31, 9)]); road([(30, 9), (30, 18), (26, 18)])
    road([(16, 18), (22, 18)]); road([(12, 20), (18, 20)]); road([(11, 19), (12, 19)])
    road([(1, 2), (1, 4), (5, 4), (5, 5)])
    # 6 woods and fields: oak woods, single trees over the meadows (as the originals), the farms' field walls
    m.blob('trees', 3, 29, 3, seed=61); m.blob('trees', 24, 24, 1, seed=62); m.blob('trees', 28, 29, 3, seed=63)
    m.blob('trees', 24, 23, 2, seed=64); m.blob('trees', 1, 21, 2, seed=65); m.blob('trees', 15, 31, 2, seed=66)
    m.blob('hills', 30, 24, 2, seed=67); m.blob('hills', 8, 23, 1, seed=68); m.blob('peak', 23, 30, 1, seed=69)
    for y in range(H):
        for x in range(W):
            if m.cls[y][x] == 'grass' and (x, y) not in m.fixed and rnd.random() < 0.18: m.cls[y][x] = 'trees'
    for x in range(4, 9): fx(x, 15, STONE)                                    # an old field wall on the ford road
    yard(12, 25, 16, 28, (16, 26), (RUB1, 13, RUB2))                       # a burned farm by the road
    road([(17, 26), (18, 26)])
    for (x, y) in UNITS:
        if (x, y) not in m.fixed: m.cls[y][x] = 'road' if m.cls[y][x] == 'road' else 'grass'
    for p in wet:
        if p not in m.fixed: m.cls[p[1]][p[0]] = 'water'
    for p in bridges: m.cls[p[1]][p[0]] = 'any'

    def post(grid):
        T = lambda x, y: R0.terr[grid[y][x]]
        deep = {(x, y) for (x, y) in wet if 20 <= y and (x, y) not in ford
                and all((x + dx, y + dy) in wet or (x + dx, y + dy) in bridges for dx in (-1, 0, 1) for dy in (-1, 0, 1))}
        wet2 = river9(grid, wet, W, H, keep=set(bridges), deep=deep,
                      block={p for p in m.fixed} | UNITS)
        for p, t in bridges.items(): grid[p[1]][p[0]] = t
        for y in range(H):
            for x in range(W):
                if (x, y) in wet2 or (x, y) in m.fixed or (x, y) in bridges: continue
                if T(x, y) in (6, 7, 8, 9, 10, 11, 13): grid[y][x] = 14 if m.cls[y][x] == 'road' else 13
                elif m.cls[y][x] == 'road' and T(x, y) != 3: grid[y][x] = 14
                elif m.cls[y][x] == 'grass' and T(x, y) in (1, 3, 4, 5): grid[y][x] = 13
                elif m.cls[y][x] != 'road' and T(x, y) == 3: grid[y][x] = 13
    m.post = post
    return 1, m
