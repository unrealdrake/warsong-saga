"""S10 The Lake Fortress of Valk (2026-12-19 draft, castle tileset 1).

Story: Valk stands on an island in its lake; Pythion's lord holds it with serpent knights in the water.  Garett comes
from the south shore and the west shore at once; the two causeways are the only dry ways in.  On turn 9 the relief
rides down the north-west road.  Defeat the lord in his hall before turn 14.

Passport:
  1 Valk (centre)            - the curtain on the water with four round towers; the hall with the throne, carpet and
                               banners where the lord (16,10) stands; the yard with the well and braziers, the bishop
                               (14,15) and the archmage (18,15)
  2 the south causeway       - a long stone bridge from the south shore to the water gate, a guard islet half-way
                               with the pikes (16,22)
  3 the west causeway        - the west bridge from the shore (deploy (2,12..18)) to the west gate
  4 the lake                 - deep in the middle, the serpents (25,10) and (26,21); a reed islet with a ruined
                               signal tower in the north-east
  5 the shores               - the fishers' village on the south shore (deploy (8..20,28)), the boat yard, woods;
                               the north-west road where the relief comes (1,2), (3,5)"""
from mapgen import Sketch
import random

W = H = 32
YARD, HALL, CARPET, THRONE, BANNER, TORCH, WELL, PILLAR, RUB1, RUB2, STONE = 39, 29, 41, 48, 26, 37, 31, 49, 27, 32, 19
BEAM, SIDE, POST, TOWER = 40, 30, 42, 47
CAP, KSIDE, KTOP, KBOT, STAIR = 43, 33, 28, 38, 44
UNITS = {(8, 28), (12, 28), (16, 28), (20, 28), (2, 12), (2, 15), (2, 18), (16, 10), (25, 10), (26, 21), (14, 15),
         (18, 15), (16, 22), (1, 2), (3, 5)}


def design(R):
    m = Sketch(R, W, H); m.fill('grass')
    fx = lambda x, y, t: (m.fixed.__setitem__((x, y), t), m.cls[y].__setitem__(x, 'any'))
    rnd = random.Random(10)
    # 4 the lake
    wet = set()
    for y in range(H):
        for x in range(W):
            d = ((x - 16) / 16.5) ** 2 + ((y - 12.5) / 13.5) ** 2
            if d <= 1 + 0.25 * (rnd.random() - 0.5): wet.add((x, y))
    wet = {(x, y) for (x, y) in wet if x > 3 and y < 27}
    # 1 Valk: curtain x9..23, y4..18, round towers at the corners, the hall x12..20 y6..12
    x0, y0, x1, y1 = 10, 4, 22, 16
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            wet.discard((x, y))
            if x in (x0, x1) and y in (y0, y1): fx(x, y, TOWER)
            elif y in (y0, y1): fx(x, y, POST if (x - x0) % 4 == 0 else BEAM)
            elif x in (x0, x1): fx(x, y, POST if (y - y0) % 4 == 0 else SIDE)
            else: fx(x, y, YARD)
    for (x, y) in ((16, y1), (x0, 12)): fx(x, y, YARD)                     # the water gate (S), the west gate
    for (x, y) in ((15, y1), (17, y1), (x0, 11), (x0, 13)): fx(x, y, POST)
    hx0, hy0, hx1, hy1 = 12, 5, 20, 11
    for y in range(hy0, hy1 + 1):
        for x in range(hx0, hx1 + 1):
            if x in (hx0, hx1) and y == hy0: fx(x, y, KTOP)
            elif x in (hx0, hx1) and y == hy1: fx(x, y, KBOT)
            elif y == hy0: fx(x, y, CAP)
            elif x in (hx0, hx1): fx(x, y, KSIDE)
            elif y == hy1: fx(x, y, PILLAR if x in (hx0 + 1, hx1 - 1) else CAP if x not in (15, 16, 17) else STAIR)
            else: fx(x, y, HALL)
    fx(15, 6, BANNER); fx(16, 6, THRONE); fx(17, 6, BANNER)
    for y in range(7, 11): fx(15, y, CARPET); fx(16, y, CARPET); fx(17, y, CARPET)
    for (x, y) in ((13, 7), (19, 7)): fx(x, y, TORCH)
    for (x, y) in ((13, 9), (19, 9)): fx(x, y, PILLAR)
    for (x, y) in ((11, 6), (21, 6), (11, 15), (21, 15)): fx(x, y, TORCH)  # braziers in the yard
    fx(12, 14, WELL); fx(20, 14, RUB1); fx(21, 14, RUB2)                    # the well, stores
    # 2 the south causeway and its guard islet; 3 the west causeway
    bridges = {}
    for y in range(y1 + 1, 27): bridges[(16, y)] = 23
    for x in range(0, x0): bridges[(x, 12)] = 24
    isl = {(x, y) for x in range(14, 19) for y in range(21, 24)}
    for y in range(y1 + 1, 30): wet.add((16, y)) if y < 27 else None
    for p in isl: bridges.pop(p, None); wet.discard(p)
    m.fill('road', 16, 21, 16, 23)
    for (x, y) in isl:                                                       # the guard post: a stone breastwork
        if (x in (14, 18) or y in (21, 23)) and x != 16: fx(x, y, STONE)
    # 4 the reed islet with the ruined signal tower (NE)
    for p in ((26, 5), (27, 5), (26, 6), (27, 6), (25, 6), (26, 7), (27, 7)): wet.discard(p)
    fx(26, 6, RUB1); fx(27, 6, RUB2)
    # 5 the shores: the fishers' village (S), the boat yard (SW), the north-west road, woods
    def ring(a, b, c, d, inside, gap):
        for x in range(a, c + 1):
            for y in range(b, d + 1):
                if (x, y) == gap: m.fill('road', x, y, x, y); continue
                fx(x, y, STONE if x in (a, c) or y in (b, d) else inside)
    for (a, b, c, d, g) in ((2, 27, 5, 30, (5, 28)), (22, 27, 26, 30, (22, 28)), (27, 25, 30, 28, (27, 26))):
        for p in [(x, y) for x in range(a - 1, c + 2) for y in range(b - 1, d + 2)]: wet.discard(p)
        ring(a, b, c, d, HALL, g)
    m.fill('road', 6, 28, 21, 28); m.fill('road', 16, 27, 16, 31); m.fill('road', 0, 12, 2, 12)
    m.fill('road', 1, 0, 1, 2); m.fill('road', 1, 2, 3, 2); m.fill('road', 3, 2, 3, 11)
    m.fill('road', 23, 26, 26, 26); m.fill('road', 23, 26, 23, 27)
    for (cx, cy, r, s) in ((29, 29, 2, 1), (8, 31, 1, 2), (0, 22, 2, 3), (30, 15, 1, 4), (6, 1, 2, 5), (28, 1, 2, 6)):
        m.blob('trees', cx, cy, r, seed=s)
    for (cx, cy, r, s) in ((30, 9, 1, 7), (0, 6, 1, 8)): m.blob('hills', cx, cy, r, seed=s)
    for y in range(H):
        for x in range(W):
            if (x, y) not in wet and m.cls[y][x] == 'grass' and (x, y) not in m.fixed and rnd.random() < 0.15:
                m.cls[y][x] = 'trees'
    for (x, y) in UNITS:
        if (x, y) not in m.fixed and (x, y) not in wet and m.cls[y][x] != 'road': m.cls[y][x] = 'grass'
    for p in bridges: wet.discard(p)
    for p in wet:
        if p not in m.fixed: m.cls[p[1]][p[0]] = 'water'
    for p in bridges: m.cls[p[1]][p[0]] = 'any'

    def post(grid):
        from vanguard import river9, settle
        T = lambda x, y: R.terr[grid[y][x]]
        deep = {(x, y) for (x, y) in wet if all((x + dx, y + dy) in wet for dx in (-2, -1, 0, 1, 2) for dy in (-1, 0, 1))}
        wet2 = river9(grid, wet, W, H, keep=set(bridges), deep=deep,
                      block=set(m.fixed) | (UNITS - {(25, 10), (26, 21)}))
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
