"""S4 Wood of Dead Souls - the drowned south of the Dead Wood (2026-12-19, deadwood tileset 25 over tileset 3).

Story: on the road from Sulras Garett and Baldarov cross the bog in the south of the old dead wood (the same wood as
S39, twenty years after Alfador's war).  They take refuge on the island of the drowned chapel; the slimes crawl out of
the black water from every side, more bubble up on turns 2 and 5, and the man in the white mask watches from the
ruined tower in the north-east, herding them.  Thorne and Mina come along the west causeway on turn 4.  Hold 9 turns.

Passport:
  1 the chapel island (centre)  - the roofless chapel (17..23, 9..13) and its yard where the heroes stand, graves
  2 the black water             - a ring of still bog round the island, deep in the middle of each pool
  3 the four causeways (gati)   - log walkways over the water: W (the friends' way), N, E, S
  4 the west bank               - the waystone and the trail the friends come by (1, 18..20)
  5 the Herald's tower (NE)     - a ruined watchtower of the old army; the white mask (30,1)
  6 the drowned edges           - dead thickets, stumps and fallen trunks, bones in the reeds; the spawn pools
                                  in the north-west (2,2) and south-east (29,29)"""
import copy
from mapgen import Sketch
import deadwood_art as DA
from deadwood import ruin, trail4
from vanguard import river9

UNITS = {(19, 15), (21, 15), (20, 17), (12, 10), (24, 10), (14, 22), (26, 22), (8, 16), (1, 18), (1, 20), (2, 2),
         (29, 29), (30, 1)}
BAN = set(DA.PROPS) | {19, 23, 24, 33, 34, 38, 39, 44, 40, 41, 45, 46, 43}
W = H = 32


def design(R0):
    R = copy.copy(R0)
    R.ban = BAN; R.tiles = [t for t in R0.tiles if t not in BAN]
    m = Sketch(R, W, H); m.fill('trees')
    fx = lambda x, y, t, cls='any': (m.fixed.__setitem__((x, y), t), m.cls[y].__setitem__(x, cls))
    # 2 the black water: a ring of round pools about the island, joined into one bog
    import random
    rnd = random.Random(4)
    wet = set()
    for (cx, cy, rx, ry) in ((9, 7, 5, 3), (25, 6, 4, 3), (7, 17, 4, 4), (27, 15, 3, 4), (9, 24, 5, 3),
                             (20, 25, 6, 3), (15, 6, 3, 2), (1, 1, 3, 3), (30, 30, 3, 3), (13, 21, 3, 2)):
        for y in range(H):
            for x in range(W):
                d = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
                if d <= 1 + 0.35 * (rnd.random() - 0.5): wet.add((x, y))
    # 1 the island: the yard and the chapel
    m.fill('grass', 14, 9, 26, 21); m.fill('grass', 12, 16, 15, 19)
    ruin(m, 17, 9, 23, 13, gate=[(20, 13), (20, 9)], rubble=[(16, 12)])
    for (x, y, t) in ((15, 10, DA.STONE1), (25, 10, DA.STONE2), (15, 20, DA.STONE2), (25, 20, DA.STONE1),
                      (24, 18, DA.STONE1), (16, 18, DA.STONE2)):
        fx(x, y, t, 'peak')
    fx(23, 19, DA.STUMP, 'peak')
    # 3 the causeways: trails to the water, log walkways over it
    trail4(m, [(20, 14), (20, 21)]); trail4(m, [(19, 17), (12, 17)]); trail4(m, [(21, 16), (24, 16)])
    trail4(m, [(20, 9), (20, 3)]); trail4(m, [(20, 21), (20, 31)])
    trail4(m, [(3, 17), (0, 18)]); trail4(m, [(31, 3), (28, 3)]); trail4(m, [(24, 16), (31, 16)])
    trail4(m, [(20, 3), (26, 2)])
    gati = {}
    for x in range(3, 13): gati[(x, 17)] = 34                                # W: from the waystone to the island
    for y in range(3, 9): gati[(20, y)] = 33                                 # N: to the north wood and the tower path
    for x in range(24, 31): gati[(x, 16)] = 34                               # E
    for y in range(22, 29): gati[(20, y)] = 33                               # S
    for p in gati: wet.add(p)
    # 4 the west bank: the waystone, a fallen trunk
    m.fill('grass', 0, 16, 3, 21); fx(2, 16, DA.WAY, 'peak'); fx(1, 22, DA.LOGW, 'peak'); fx(2, 22, DA.LOGE, 'peak')
    # 5 the Herald's tower
    m.fill('grass', 26, 0, 31, 3)
    ruin(m, 27, 0, 31, 3, gate=[(28, 3)])
    fx(26, 1, 38, 'rubble')
    # 6 stumps, trunks, bones and armour in the reeds
    for (x, y) in ((4, 4), (16, 3), (28, 22), (10, 28), (24, 30)): fx(x, y, DA.STUMP, 'peak')
    for (x, y) in ((8, 29), (22, 1)): fx(x, y, DA.LOGW, 'peak'); fx(x + 1, y, DA.LOGE, 'peak')
    for (x, y, t) in ((13, 13, 38), (27, 21, 39), (3, 24, 39), (17, 20, 38), (11, 19, 39), (25, 2, 39)):
        fx(x, y, t, 'rubble')
    fx(12, 12, DA.BANNER, 'peak')                                            # a war banner sunk in the reeds
    for p in wet:
        if p not in m.fixed: m.cls[p[1]][p[0]] = 'water'
    for (x, y) in UNITS:
        assert (x, y) not in m.fixed or m.fixed[(x, y)] in (43, 48, 14), (x, y)
        if m.cls[y][x] in ('forest', 'peak', 'trees'): m.cls[y][x] = 'grass'

    def post(grid):
        T = lambda x, y: R0.terr[grid[y][x]]
        deep = {(x, y) for (x, y) in wet if all((x + dx, y + dy) in wet for dx in (-1, 0, 1) for dy in (-1, 0, 1))
                and (x, y) not in gati and not any((x + dx, y + dy) in gati for dx in (-1, 0, 1) for dy in (-1, 0, 1))
                and (x, y) not in UNITS}
        wet2 = river9(grid, {p for p in wet if p not in gati and p not in m.fixed}, W, H, keep=set(gati), deep=deep,
               block={p for p, t in m.fixed.items() if t in (19, 43, 48)} | UNITS)
        for p, t in gati.items(): grid[p[1]][p[0]] = t
        for y in range(H):
            for x in range(W):
                if (x, y) in wet2 or ((x, y) in m.fixed and grid[y][x] not in (0, 1, 2, 3, 4, 5, 6, 7, 8, 9)): continue
                if T(x, y) in (6, 7): grid[y][x] = 13
                if grid[y][x] in BAN: grid[y][x] = 14 if m.cls[y][x] == 'road' else 13
                if m.cls[y][x] == 'grass' and T(x, y) in (1, 4): grid[y][x] = 13
                if m.cls[y][x] == 'road' and T(x, y) != 3: grid[y][x] = 14
                if m.cls[y][x] in ('grass', 'trees') and T(x, y) == 3: grid[y][x] = 13
                if T(x, y) in (5, 8, 9, 10, 13): grid[y][x] = 13
    m.post = post
    return 3, m
