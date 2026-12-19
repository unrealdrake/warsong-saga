"""S6 Baltia Reborn - the Prince comes home (2026-12-19 draft, castle tileset 1).

Story: Geryon sits on the throne of Baltia.  Garett comes back from the south with the army of Sulras; Geryon's men
have been rebuilding the burned castle as their own stronghold - a new east wing in scaffolds, fresh walls in the
lower town.  Tiberon breaks out of the cellar of the west wing on turn 2; on turn 5 Geryon's horse comes down the
east bank behind the army.  Win by killing Geryon in the throne hall.

The same castle as S1 (the original keep of map 0), seen from the south-east: it stands west, its north curtain
closed, the river close below it; S1 showed it from the south-west with the rock and the ford.

Passport:
  1 the castle (W)              - the keep and throne hall, Geryon (12,5); the west wing where Tiberon (7,11) is
                                  hunted; the yards cleared of the S1 rubble, a few heaps left
  2 the south gate and moat     - the drawbridge (12,16..17) the army must take; the knight (12,19) before it
  3 the new east wing (E)       - Geryon's building site over the east bridge: walls going up, stone stacks,
                                  the mortar well; the knight (26,12)
  4 the lower town (y18..21)    - rebuilt houses (roofed) beside burned shells still waiting
  5 the river and the bridge    - the King's bridge (17), the only crossing; reeds and the east bank meadows,
                                  where the riders come (30,30)
  6 the south bank              - the army's camp: deploy (14..26,27), the road south, orchards, a hill"""
from mapgen import Sketch
from baltia import stamp_keep, YARD, RUB1, RUB2, STONE, BR_NS, BR_EW, POST, BEAM
import random

W = H = 32
HALL = 29
UNITS = {(12, 5), (7, 11), (11, 10), (9, 13), (17, 13), (12, 19), (26, 12), (30, 26), (14, 27), (18, 27), (22, 27),
         (25, 29)}


def design(R):
    m = Sketch(R, W, H); m.fill('grass')
    fx = lambda x, y, t: (m.fixed.__setitem__((x, y), t), m.cls[y].__setitem__(x, 'any'))
    rnd = random.Random(6)
    # 1 the castle at (-2, +2): x4..20, y2..15; north curtain at y1
    wet, bridges = stamp_keep(m, fx, R, -2, 2)
    for (x, y) in ((7, 3), (18, 4), (6, 14), (19, 12)): fx(x, y, RUB1)      # the last heaps of S1's fire
    fx(11, 15, POST); fx(12, 15, YARD); fx(13, 15, POST)                     # the south gate (as built in S1)
    for x in range(2, 22): wet.add((x, 0))                                   # the north moat
    for y in range(0, 18): wet.add((2, y)); wet.add((3, y))
    for x in range(2, 24):
        for y in (16, 17): wet.add((x, y))
    for y in range(0, 18): wet.add((21, y)); wet.add((22, y)) if 2 <= y <= 15 else None
    for y in (16, 17): bridges[(12, y)] = BR_NS
    for y in (7, 8):
        for x in (21, 22, 23): bridges[(x, y)] = BR_EW
    for (x, y), t in list(bridges.items()):
        if x <= 3: del bridges[(x, y)]; wet.add((x, y))                      # the west bridge is down: Tiberon is trapped
    for p in bridges: wet.discard(p)

    def ring(x0, y0, x1, y1, inside, gap=None):
        for x in range(x0, x1 + 1):
            for y in range(y0, y1 + 1):
                if (x, y) == gap: fx(x, y, inside[0]); continue
                fx(x, y, STONE if x in (x0, x1) or y in (y0, y1) else inside[(x * 3 + y) % len(inside)])

    def road(pts):
        for (ax, ay), (bx, by) in zip(pts, pts[1:]): m.fill('road', min(ax, bx), min(ay, by), max(ax, bx), max(ay, by))

    # 3 the new east wing: walls going up round a building site, stone stacks, the mortar well
    ring(24, 2, 31, 10, (YARD, YARD, RUB1, YARD), gap=(24, 7))
    for x in range(25, 31): fx(x, 2, BEAM if x % 4 else POST)               # the new curtain already stands on the north
    fx(24, 2, POST); fx(31, 2, POST)
    fx(29, 5, 31); fx(27, 4, RUB2); fx(26, 8, RUB2)                          # the well, stone stacks
    road([(24, 8), (24, 13), (28, 13), (28, 15)])
    ring(27, 14, 31, 18, (HALL,), gap=(28, 14))                              # the masons' lodge, roofed
    # 4 the lower town between the moat and the river: houses roofed again, two shells still burned
    ring(4, 18, 8, 21, (HALL,), gap=(8, 19)); ring(14, 18, 16, 21, (RUB2, RUB1), gap=(14, 19))
    ring(19, 18, 23, 20, (HALL,), gap=(19, 19)); ring(0, 19, 2, 21, (RUB1,), gap=(2, 20))
    road([(12, 18), (12, 22)]); road([(9, 19), (17, 19)]); road([(17, 19), (17, 21)]); road([(3, 20), (3, 20)])
    road([(18, 19), (18, 19)])
    # 5 the river: from the west under the town, bending south to the east edge; the King's bridge at x17
    cy, wt = 23.0, set()
    for x in range(W):
        if x > 20: cy += 0.45
        else: cy += rnd.choice((-.3, 0, .3)); cy = max(22.6, min(23.6, cy))
        top = int(round(cy))
        for y in range(top, top + 3): wt.add((x, y))
    for y in range(20, 28):
        if (17, y) in wt: bridges[(17, y)] = BR_NS; wt.discard((17, y))
    wet |= wt
    road([(17, 22), (17, 31)]); road([(13, 28), (27, 28)])
    # 6 the south bank: the camp, orchards, a hill; the east bank meadows
    m.blob('trees', 4, 28, 3, seed=61); m.blob('trees', 9, 31, 2, seed=62); m.blob('hills', 1, 25, 2, seed=63)
    m.blob('trees', 25, 22, 2, seed=64); m.blob('trees', 30, 21, 1, seed=65)
    m.blob('hills', 23, 31, 1, seed=66)
    for y in range(H):
        for x in range(W):
            if m.cls[y][x] == 'grass' and (x, y) not in m.fixed and rnd.random() < 0.15: m.cls[y][x] = 'trees'
    for (x, y) in UNITS:
        if (x, y) not in m.fixed and m.cls[y][x] != 'road': m.cls[y][x] = 'grass'
    for p in wet:
        if p not in m.fixed: m.cls[p[1]][p[0]] = 'water'
    for p in bridges: m.cls[p[1]][p[0]] = 'any'

    def post(grid):
        from vanguard import river9, settle
        T = lambda x, y: R.terr[grid[y][x]]
        deep = {(x, y) for (x, y) in wet if y >= 21
                and all((x + dx, y + dy) in wet or (x + dx, y + dy) in bridges for dx in (-1, 0, 1) for dy in (-1, 0, 1))}
        wet2 = river9(grid, wet, W, H, keep=set(bridges), deep=deep, block=set(m.fixed) | UNITS)
        for p, t in bridges.items(): grid[p[1]][p[0]] = t
        for y in range(H):
            for x in range(W):
                if (x, y) in wet2 or (x, y) in m.fixed or (x, y) in bridges: continue
                if T(x, y) in (6, 7, 8, 9, 10, 11, 13): grid[y][x] = 14 if m.cls[y][x] == 'road' else 13
                elif m.cls[y][x] == 'road' and T(x, y) != 3: grid[y][x] = 14
                elif m.cls[y][x] != 'road' and T(x, y) == 3: grid[y][x] = 13
                elif m.cls[y][x] == 'grass' and T(x, y) in (1, 4, 5): grid[y][x] = 13
        settle(R, grid, keep=set(m.fixed) | wet2 | set(bridges))
    m.post = post
    return 1, m
