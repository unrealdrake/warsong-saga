"""S32 Into the City of Stone - the petrified city (2026-12-17, stone tileset 23 drawn over town tileset 2).

Passport: the basilisks' gaze turned the whole city to stone in one night; its people stand where they were caught,
fleeing south to the great square. Calais holds Mina at the north gate; the heroes come in at the south square, and
Mina has to run the length of the city to them (story2 S32: she must reach y >= 40).
  1 the north wall and gate (N)  - the city wall along the north edge, the gate in the middle
  2 the gate square (N)          - flagstones, a frozen crowd round Mina (16,8); lantern pillars at the gate
  3 the Herald's hall (NE)       - the town hall where Calais (28,4) waits; the ash wyrm lands behind it (28,1)
  4 the stone garden (NW)        - petrified firs, a child's statue, a small house
  5 the high street              - from the gate square south, it jogs twice (the city is old)
  6 the market street (y 20)     - stalls frozen with their wares, the necromancer (10,20); a beast at its east end
  7 the stone park (W)           - petrified trees, lantern pillars, the second beast (2,30)
  8 the basilisks' lair (E)      - a gutted house, shattered statues round it (23,28)
  9 the shattered row (SW)       - rubble and broken statues where the second basilisk (7,39) fed
 10 the great square (S)         - the cursed fountain, the townsfolk's statues, the heroes' camp (12..20, 43..53)
 11 the south houses and gate    - a row of houses, the south road out of the map"""
from mapgen import Sketch
import structures
import stone_art as SA
from terrain_art import h

UNITS = {(12, 43), (18, 43), (15, 46), (12, 49), (13, 52), (16, 53), (20, 52), (16, 8), (18, 47), (28, 4), (7, 39),
         (23, 28), (2, 30), (30, 20), (10, 20), (28, 1)}   # deploy, Mina, Seraphine, the enemies, the wyrm (story2 S32)
WOMAN, MAN, GUARD, CHILD = 26, 27, 30, 32
import os
DRAFT = '32' in os.environ.get('SAGA_DRAFT', '').split(',')      # waits for the user's word (2026-12-30)


def laid(x, y):
    """the squares' flagstones: a border and the two crossing walks in brick, plain slabs between"""
    if y <= 10: return x in (9, 21) or y in (1, 10) or x in (15, 16)
    return x in (5, 27) or y in (40, 57) or x in (15, 16, 17) or y in (48, 49, 50)


def patch(x, y, seed):
    """smooth noise: patches four or five cells wide"""
    s = lambda a, b: h(a, b, seed)
    X, Y, u, v = x // 5, y // 5, x % 5 / 5, y % 5 / 5
    return (s(X, Y) * (1 - u) + s(X + 1, Y) * u) * (1 - v) + (s(X, Y + 1) * (1 - u) + s(X + 1, Y + 1) * u) * v


BROKEN, LANTERN, WALL = 33, SA.WELL, 19
STALL = (25, 40, 40, 35)
FOUNT = ((0, 1, 2), (3, 4, 5), (6, 7, 8))
BAN = {SA.FLAGS2, SA.CRACK, 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 15, 16, 17, 20, 21, 22, 23, 24, 25, 26, 27, 30, 31, 32, 33, 35, 36,
       37, 38, 40, 41, 19, SA.FLAGS, 34, 39, 42, 44, 28}


def house(m, x0, y0, x1, y1, door='s', seed=0, rooms=True):
    structures.house(m, x0, y0, x1, y1, door, rooms=rooms, ts=2, seed=seed)


def design(R0):
    import copy
    R = copy.copy(R0)
    R.ban = BAN; R.tiles = [t for t in R0.tiles if t not in BAN]
    W, H = 32, 64
    m = Sketch(R, W, H); m.fill('grass')
    fx = lambda x, y, t, cls='any': (m.fixed.__setitem__((x, y), t), m.cls[y].__setitem__(x, cls))
    sq = set()                                                     # cells paved in flagstones (the squares)

    def square(x0, y0, x1, y1):
        m.fill('road', x0, y0, x1, y1)
        sq.update((x, y) for y in range(y0, y1 + 1) for x in range(x0, x1 + 1))
    # 1 the north wall and its gate
    for x in range(W):
        if not 14 <= x <= 17: fx(x, 0, WALL, 'wall')
    # 2 the gate square, 3 the Herald's hall
    square(9, 1, 21, 10)
    house(m, 23, 2, 31, 8, 's', seed=1, rooms=False)
    fx(23, 5, 46, 'pave'); m.fill('road', 22, 5, 22, 8)               # a side door onto the square
    m.fill('road', 26, 9, 28, 10); m.fill('road', 22, 9, 25, 10)
    m.fill('grass', 23, 1, 31, 1)
    # 4 the stone garden and its house
    house(m, 1, 1, 6, 5, 's', seed=2)
    m.blob('trees', 3, 8, 2, seed=321)
    # 5 the high street, jogging twice
    m.fill('road', 15, 11, 17, 19)
    m.fill('road', 12, 22, 14, 31); m.fill('road', 12, 30, 18, 31)
    m.fill('road', 16, 32, 18, 39)
    # 6 the market street, its stalls; streets and lanes
    m.fill('road', 0, 20, 31, 21)
    m.fill('road', 0, 36, 31, 37)
    m.fill('road', 7, 11, 7, 19); m.fill('road', 25, 11, 25, 19)          # lanes from the market north
    m.fill('road', 22, 22, 22, 35)                                         # a lane past the lair
    for x0, y in ((1, 19), (19, 22)):
        for i, t in enumerate(STALL): fx(x0 + i, y, t, 'wall')
    # houses of the old town
    for i, (x0, y0, x1, y1, d) in enumerate(((1, 11, 6, 17, 's'), (9, 11, 14, 17, 's'), (18, 12, 24, 18, 's'),
                                             (26, 11, 31, 17, 's'), (27, 23, 31, 28, 'n'), (24, 31, 31, 35, 'n'),
                                             (5, 25, 10, 29, 'n'), (0, 40, 4, 46, 's'), (0, 49, 4, 55, 'n'),
                                             (28, 40, 31, 46, 's'), (28, 49, 31, 55, 'n'),
                                             (1, 58, 7, 63, 'n'), (9, 58, 14, 63, 'n'), (19, 58, 24, 63, 'n'),
                                             (26, 58, 31, 63, 'n'))):
        house(m, x0, y0, x1, y1, d, seed=10 + i)
    # 7 the stone park
    m.blob('trees', 3, 33, 2, seed=322); m.blob('trees', 9, 33, 1, seed=323)
    for (x, y) in ((1, 23), (10, 23), (8, 32)): fx(x, y, 18, 'trees')
    # 8 the basilisks' lair: a gutted house, its walls broken into rubble
    house(m, 19, 25, 26, 31, 's', seed=30, rooms=False)
    for c in ((19, 27), (19, 28), (19, 29), (22, 25), (26, 29)):
        fx(*c, 28, 'rubble')
    for y in range(26, 31):
        for x in range(20, 26):
            if (x, y) != (23, 28) and h(x, y, 325) > 0.7: fx(x, y, 28, 'rubble')
    # 9 the shattered row
    for (x, y) in ((4, 38), (9, 39), (5, 41), (10, 41)): fx(x, y, BROKEN, 'wall')
    for (x, y) in ((6, 38), (3, 39), (8, 41), (7, 42), (11, 39)): fx(x, y, 28, 'rubble')
    # 10 the great square, its fountain; 11 the south road
    square(5, 40, 27, 57)
    m.fill('road', 15, 58, 17, 63)
    for r, row in enumerate(FOUNT):
        for c, t in enumerate(row): fx(15 + c, 48 + r, t, 'deep' if t == 4 else 'shallow')
    # the great square is cut into quarters by planted rows of stone limes and frozen stalls
    for (x, y) in ((8, 42), (9, 42), (23, 42), (24, 42), (8, 56), (9, 56), (23, 56), (24, 56), (6, 48), (6, 50), (26, 48), (26, 50)):
        fx(x, y, 18, 'trees')
    for (x, y, t) in ((14, 46, MAN), (19, 46, CHILD), (14, 52, WOMAN), (19, 52, GUARD)):
        fx(x, y, t, 'wall')                                            # the crowd that reached the fountain
    for x0, y in ((11, 41), (18, 41)):
        for i, t in enumerate(STALL): fx(x0 + i, y, t, 'wall')
    # the gate square: a monument in its middle, limes along the hall
    fx(15, 5, GUARD, 'wall'); fx(17, 5, WOMAN, 'wall')
    for (x, y) in ((21, 2), (21, 6), (9, 6)): fx(x, y, 18, 'trees')
    # the frozen townsfolk: they ran south, to the square
    for (x, y, t) in ((11, 3, WOMAN), (19, 4, MAN), (12, 7, CHILD), (20, 8, GUARD), (10, 9, MAN),
                      (16, 14, WOMAN), (15, 17, MAN), (13, 24, CHILD), (14, 28, WOMAN), (17, 34, MAN), (18, 38, GUARD),
                      (3, 21, MAN), (27, 21, WOMAN), (24, 37, CHILD), (2, 36, WOMAN),
                      (8, 45, MAN), (24, 44, WOMAN), (7, 55, GUARD), (25, 55, CHILD), (22, 50, MAN), (10, 51, WOMAN),
                      (4, 8, CHILD), (2, 27, GUARD), (5, 31, MAN)):
        fx(x, y, t, 'wall')
    for (x, y) in ((14, 1), (18, 1), (14, 9), (18, 9), (11, 44), (21, 44), (11, 55), (21, 55), (7, 34), (19, 20)):
        fx(x, y, LANTERN, 'wall')

    def post(grid):
        T = lambda x, y: R0.terr[grid[y][x]]
        for y in range(H):
            for x in range(W):
                if (x, y) in m.fixed: continue
                if grid[y][x] in BAN: grid[y][x] = 14 if T(x, y) in (0, 3, 9, 8, 6, 7, 11, 13) and m.cls[y][x] == 'road' else 13
                if grid[y][x] == 18 and m.cls[y][x] != 'trees': grid[y][x] = 13
                if m.cls[y][x] == 'road' and T(x, y) not in (0, 3): grid[y][x] = 14
                if (x, y) in sq and T(x, y) in (0, 3):
                    r = h(x, y, 329)
                    grid[y][x] = SA.CRACK if r > 0.975 else SA.FLAGS2 if (laid(x, y) if DRAFT else r > 0.55) else SA.FLAGS
                elif m.cls[y][x] == 'road' and T(x, y) == 3 and h(x, y, 330) > 0.98: grid[y][x] = SA.CRACK
        for y in range(1, H - 1):                # a path of setts to every door
            for x in range(W):
                if grid[y][x] != 46: continue
                for q in (y - 1, y + 1):
                    if (x, q) not in m.fixed and T(x, q) == 2: grid[q][x] = 14
        for y in range(H):                       # the two grasses mixed, then each takes the edges the originals show
            for x in range(W):
                if (x, y) not in m.fixed and grid[y][x] in (13, 43): grid[y][x] = 43 if (patch(x, y, 327) if DRAFT else h(x, y, 327)) > (0.6 if DRAFT else 0.55) else 13
        import tilefit
        tilefit.settle(R, grid, (13, 43), [(x, y) for y in range(H) for x in range(W) if (x, y) not in m.fixed and grid[y][x] in (13, 43)])
        for _ in range(6):                       # no street ends in the turf
            cut = []
            for y in range(1, H - 1):
                for x in range(1, W - 1):
                    if (x, y) in m.fixed or T(x, y) != 3: continue
                    nb = [T(p, q) for p, q in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1))]
                    if sum(v in (3, 0, 11, 12, 10) for v in nb) <= 1 and not any(v in (8, 9, 6, 7, 10) for v in nb): cut.append((x, y))
            for (x, y) in cut: grid[y][x] = 13
            if not cut: break
    m.post = post
    return 2, m
