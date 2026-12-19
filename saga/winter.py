"""S2 The Road to Sulras - the winter pass (2026-12-19 draft, snow tileset 16 over tileset 3, 32x64).

Story: Garett and Baldarov flee north with Mina over the mountains.  The road climbs from a waystation in the south
valley, over the lower col, down into the gorge - where the bridge burns on turn 2, so they cross at the west ford -
and up the serpentine of the upper pass to the outer gate of Sulras.  Malvese waits in a side valley east of the lower
col (turn 5); the Duke's riders come out of the gate on turn 7.  Mina wins by reaching the gate (6..26 x 0..6).

Passport:
  1 the outer gate of Sulras (y0..3)  - the city wall with two gate towers; the guard house by the gate; Carleon (8,5)
  2 the upper pass (y8..26)           - a serpentine between grey crags, fir stands; the barbarians (12,18), (18,10)
  3 the gorge (y29..34)               - the frozen river: the bridge burned (charred stumps on both banks), the
                                        shaman (24,27) above it; the west ford (x3..6) and the ford track
  4 the lower col (y36..50)           - a ruined watch post on the col, the shaman (20,46); the fighter (8,38) on the
                                        ford track; the side valley in the east where Malvese hides (28,41)
  5 the waystation (y52..63)          - the inn and its stable by a frozen pond, wood stacks; deploy (15..18,58),
                                        Mina (16,61); the road from the south edge"""
import copy
import random
from mapgen import Sketch
from vanguard import river9, stream, scrub, massif, settle
from pursuit import cottage

W, H = 32, 64
UNITS = {(15, 58), (18, 58), (16, 61), (20, 46), (8, 38), (24, 27), (12, 18), (18, 10), (28, 41), (8, 5)}
BAN = {19, 23, 24, 33, 34, 38, 39}


def design(R0):
    R = copy.copy(R0)
    R.ban = BAN | {40, 41, 43, 45, 46}; R.tiles = [t for t in R0.tiles if t not in R.ban]
    m = Sketch(R, W, H); m.fill('grass')
    fx = lambda x, y, t, cls='any': (m.fixed.__setitem__((x, y), t), m.cls[y].__setitem__(x, cls))
    rnd = random.Random(2)

    def road(pts):
        for (ax, ay), (bx, by) in zip(pts, pts[1:]): m.fill('road', min(ax, bx), min(ay, by), max(ax, bx), max(ay, by))

    # 2/4 the mountains: crags on both sides of the road, a few hills at their feet
    massif(m, [(3, 13, 5), (4, 19, 4), (27, 14, 5), (28, 9, 3), (5, 24, 3), (27, 22, 3), (2, 44, 4), (2, 50, 3),
               (27, 53, 3), (29, 38, 2), (9, 17, 2), (23, 14, 2), (10, 46, 1)], seed=2, ring=2)
    for (x, y, r, s) in ((8, 16, 2, 21), (23, 19, 2, 22), (7, 46, 2, 23), (21, 53, 2, 24), (26, 45, 1, 25),
                         (14, 26, 1, 26), (2, 3, 2, 27)):
        m.blob('hills', x, y, r, seed=s)
    # fir stands
    for (x, y, r, s) in ((26, 4, 3, 31), (10, 8, 2, 32), (20, 22, 2, 33), (4, 36, 2, 34), (16, 44, 2, 35),
                         (6, 60, 3, 36), (27, 59, 3, 37), (24, 32, 1, 38), (12, 55, 1, 39)):
        m.blob('trees', x, y, r, seed=s)
    # 3 the gorge: the frozen river, deep in its bed, the ford in the west
    m.fill('grass', 0, 29, 31, 35)
    stream(m, [(0, 31), (10, 32), (20, 30), (31, 32)], width=3, seed=5, c='water', wobble=1)
    wet = {(x, y) for y in range(H) for x in range(W) if m.cls[y][x] == 'water'}
    ford = {(x, y) for (x, y) in wet if 3 <= x <= 6}
    # the burned bridge: charred stumps where it stood
    by = [y for (x, y) in wet if x == 16]
    fx(16, min(by) - 1, 38, 'rubble'); fx(16, max(by) + 1, 39, 'rubble'); fx(17, max(by) + 1, 38, 'rubble')
    # the road: from the south edge up through the waystation, over the col, down to the bridge; the ford track; the
    # serpentine of the upper pass to the gate
    road([(16, 63), (16, 52), (13, 52), (13, 47), (17, 47), (17, 36), (16, 36), (16, max(by) + 2)])
    road([(16, min(by) - 2), (16, 27), (19, 27), (19, 23), (14, 23), (14, 18), (18, 18), (18, 13), (14, 13),
          (14, 9), (16, 9), (16, 3)])
    road([(17, 40), (9, 40), (9, 37), (5, 37), (5, max(y for (x, y) in ford) + 1)])     # the ford track
    road([(5, min(y for (x, y) in ford) - 1), (5, 28), (11, 28), (11, 27), (16, 27)])
    road([(28, 41), (24, 41), (24, 43), (17, 43)])                                       # the side valley path
    # 1 the outer gate: the wall of Sulras across the north edge, two gate towers, the gate (15..17)
    for x in range(W):
        if x in range(11, 22): continue
        fx(x, 2, 46, 'fort')
        fx(x, 0, 43, 'floor'); fx(x, 1, 43, 'floor')
    for x0 in (11, 18):                                                     # the towers, 4x4
        for dy in range(4):
            for dx in range(4):
                e = dx in (0, 3) or dy in (0, 3)
                t = (40 if dy == 0 else 41) if dx in (0, 3) and dy in (0, 3) else (46 if dy in (0, 3) else 45) if e else 43
                fx(x0 + dx, dy, t, 'fort' if e else 'floor')
    for x in (15, 16, 17):
        for y in range(4): fx(x, y, 14, 'road')
    cottage(fx, 3, 4); fx(5, 7, 14, 'road')                                 # the guard house
    road([(5, 7), (8, 7), (8, 5)]); road([(8, 7), (15, 7)])
    # 4 the ruined watch post on the col
    for (dx, dy, t) in ((0, 0, 40), (1, 0, 46), (2, 0, 38), (3, 0, 46), (4, 0, 40), (0, 1, 45), (4, 1, 45),
                        (0, 2, 45), (4, 2, 38), (0, 3, 41), (1, 3, 46), (2, 3, 43), (3, 3, 46), (4, 3, 41)):
        fx(19 + dx, 44 + dy, t, 'fort' if t != 43 else 'floor')
    for (x, y) in ((20, 45), (21, 45), (22, 45), (20, 46), (21, 46), (22, 46)): fx(x, y, 43, 'floor')
    fx(21, 47, 43, 'floor'); road([(21, 48), (21, 47)]); road([(17, 48), (21, 48)])
    # 5 the waystation: the inn, the stable, the frozen pond, wood stacks
    cottage(fx, 9, 54); cottage(fx, 19, 55, burned=False)
    road([(11, 57), (11, 58), (16, 58)]); road([(20, 58), (17, 58)])
    for y in range(59, 62):
        for x in range(22, 26): m.cls[y][x] = 'water'; wet.add((x, y))
    for (x, y) in ((14, 55), (23, 56)): fx(x, y, 39, 'rubble')              # wood stacks under snow
    for y in range(H):
        for x in range(W):
            if m.cls[y][x] == 'grass' and (x, y) not in m.fixed and rnd.random() < 0.10: m.cls[y][x] = 'trees'
    for (x, y) in UNITS:
        assert (x, y) not in m.fixed or m.fixed[(x, y)] in (43, 14), (x, y)
        if m.cls[y][x] not in ('road',): m.cls[y][x] = 'grass'

    def post(grid):
        deep = {(x, y) for (x, y) in wet if (x, y) not in ford and 29 <= y <= 35
                and all((x + dx, y + dy) in wet for dx in (-1, 0, 1) for dy in (-1, 0, 1))}
        wet2 = river9(grid, wet, W, H, deep=deep, block=set(m.fixed) | UNITS)
        scrub(grid, m, R0.terr, wet2)
        for y in range(H):
            for x in range(W):
                if (x, y) in m.fixed or (x, y) in wet2: continue
                if m.cls[y][x] == 'road': grid[y][x] = 14
                elif grid[y][x] in (44, 47, 48, 49) or R0.terr[grid[y][x]] == 3: grid[y][x] = 13
        settle(R0, grid, keep=set(m.fixed) | wet2)
    m.post = post
    return 3, m
