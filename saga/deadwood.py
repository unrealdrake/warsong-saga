"""S39 The Dead Wood - a forest of white trees on the old battlefield (2026-12-17, deadwood tileset 25 over tileset 3).

Passport: twenty years ago Alfador's army held this wood; Lance's father fell here. The dead of that war hold the trails
now.  The heroes camp in the clearing of standing stones in the middle; every trail out leads to one of the dead.
  1 the stone ring (centre)    - the heroes' clearing (17..25, 13..19), four menhirs, Lance and Vesna
  2 the old battlefield (NW)   - graves, fallen banners, bones and rusted armour; the cairn of Lance's father with his
                                 sword; Gravek (12,5), the father's shade, waits by it
  3 the watchtower (N)         - a ruined tower of the old army, a dread knight inside (23,5)
  4 the black pool (E)         - still black water, a dread knight on its shore (29,13)
  5 the waystone (W)           - where the dead stream is forded; a dread knight (6,18); the captain (4,8) north of it
  6 the chapel (SW)            - a roofless chapel and its graveyard, the bone captain (9,25) in the nave
  7 the hollow giants (SE)     - huge hollow trees round a second pool where the Lich rises (30,30)
  8 the dead stream            - from the north edge down the west of the wood to a pool in the south"""
from mapgen import Sketch
import deadwood_art as DA
from terrain_art import h

UNITS = {(21, 13), (19, 15), (17, 17), (23, 15), (21, 17), (19, 19), (25, 17), (21, 15), (20, 14), (12, 5), (23, 5),
         (29, 13), (6, 18), (9, 25), (4, 8), (30, 30), (2, 30)}
BAN = set(DA.PROPS) | {19, 23, 24, 33, 34, 38, 39, 40, 41, 43, 45, 46, 44}


def design(R0):
    import copy
    R = copy.copy(R0)
    R.ban = BAN; R.tiles = [t for t in R0.tiles if t not in BAN]
    W = H = 32
    m = Sketch(R, W, H); m.fill('trees')
    fx = lambda x, y, t, cls='any': (m.fixed.__setitem__((x, y), t), m.cls[y].__setitem__(x, cls))
    # dense dead thickets between the places
    for i, (x, y, r) in enumerate(((2, 2, 2), (29, 3, 2), (17, 6, 2), (28, 21, 3), (2, 13, 2), (13, 19, 2),
                                   (21, 25, 2), (5, 31, 2), (17, 31, 2), (31, 9, 1))):
        m.blob('forest', x, y, r, seed=390 + i)
    # clearings
    m.blob('grass', 21, 16, 5, seed=391)
    m.fill('grass', 7, 1, 15, 8)                                   # the battlefield
    m.fill('grass', 19, 1, 27, 8)                                  # the watchtower's clearing
    m.blob('grass', 27, 12, 3, seed=392)                           # the pool's shore
    m.fill('grass', 2, 15, 8, 21); m.fill('grass', 2, 6, 6, 10)    # the ford, the captain's glade
    m.fill('grass', 5, 22, 13, 29)                                 # the chapel and its graveyard
    m.blob('grass', 27, 28, 3, seed=393); m.fill('grass', 0, 28, 3, 31)
    # trails out of the stone ring
    trail = []
    for pts in ([(21, 16), (17, 10), (12, 6)], [(21, 16), (22, 9), (23, 7)], [(21, 16), (26, 14), (28, 13)],
                [(21, 16), (13, 17), (7, 18)], [(21, 16), (15, 21), (10, 23)], [(21, 16), (25, 22), (28, 27)],
                [(7, 18), (5, 13), (4, 10)], [(9, 27), (4, 29), (2, 30)]):
        m.path('road', pts, 1, seed=len(trail))
        trail.append(pts)
    # the dead stream and the pools
    m.blob('water', 14, 28, 2, seed=395); m.blob('water', 29, 9, 2, seed=396); m.blob('water', 3, 2, 2, seed=397)
    # 1 the stone ring
    for (x, y) in ((16, 12), (26, 12), (15, 20), (27, 20)): fx(x, y, DA.MENHIR, 'peak')
    # 2 the battlefield: the cairn, banners, graves, bones
    fx(10, 3, DA.CAIRN, 'peak')
    for (x, y) in ((14, 2), (8, 7)): fx(x, y, DA.BANNER, 'peak')
    for (x, y, t) in ((8, 2, DA.STONE1), (12, 2, DA.STONE2), (14, 7, DA.STONE1), (10, 7, DA.STONE2)): fx(x, y, t, 'peak')
    for (x, y, t) in ((9, 4, 38), (13, 4, 39), (11, 6, 38), (15, 5, 39), (8, 5, 39), (13, 7, 38)): fx(x, y, t, 'rubble')
    # 3 the watchtower, ruined (fort blocks as the sky maps build them)
    for x in range(20, 27):
        for y in (2, 7):
            fx(x, y, 40 if y == 2 else 41, 'fort')
    for y in range(2, 8): fx(20, y, 45, 'fort'); fx(26, y, 46, 'fort')
    for y in range(3, 7):
        for x in range(21, 26): fx(x, y, 43, 'floor')
    for c in ((23, 7), (22, 7)): fx(*c, 43, 'floor')                                     # the gate
    fx(21, 7, 39, 'rubble'); fx(25, 3, 38, 'rubble')
    # 4 the black pool: dead stumps on its shore
    for (x, y) in ((26, 9), (31, 13)): fx(x, y, DA.STUMP, 'peak')
    # 5 the waystone by the ford, a fallen trunk
    fx(5, 16, DA.WAY, 'peak'); fx(3, 20, DA.LOGW, 'peak'); fx(4, 20, DA.LOGE, 'peak'); fx(3, 7, DA.STUMP, 'peak')
    # 6 the chapel: a roofless nave, the graveyard south of it
    for x in range(6, 13):
        fx(x, 22, 40, 'fort')
    for y in range(22, 27): fx(6, y, 45, 'fort'); fx(12, y, 46, 'fort')
    for x in (6, 7, 11, 12): fx(x, 27, 41, 'fort')
    for y in range(23, 27):
        for x in range(7, 12): fx(x, y, 43, 'floor')
    for c in ((8, 27), (9, 27), (10, 27), (12, 24)): fx(*c, 43, 'floor')                # the doorway, a breach
    fx(8, 22, 38, 'rubble')
    for (x, y, t) in ((6, 29, DA.STONE1), (8, 29, DA.STONE2), (11, 29, DA.STONE1), (13, 28, DA.STONE2), (5, 28, DA.STONE1)):
        fx(x, y, t, 'peak')
    # 7 the hollow giants
    for (x, y) in ((25, 29), (29, 25), (31, 28), (24, 26)): fx(x, y, DA.GIANT, 'peak')
    # fallen trunks across the wood
    for (x, y) in ((17, 23), (24, 10)): fx(x, y, DA.LOGW, 'peak'); fx(x + 1, y, DA.LOGE, 'peak')
    for (x, y) in ((1, 25), (18, 3), (30, 18)): fx(x, y, DA.STUMP, 'peak')
    for c in list(m.fixed):
        assert c not in UNITS or m.fixed[c] == 43, c

    def post(grid):
        T = lambda x, y: R0.terr[grid[y][x]]
        for y in range(H):
            for x in range(W):
                if (x, y) in m.fixed: continue
                if grid[y][x] in BAN:
                    grid[y][x] = 14 if m.cls[y][x] == 'road' else 13
                if m.cls[y][x] == 'grass' and T(x, y) in (1, 4):              # the clearings stay clear: a lone tree here and there
                    grid[y][x] = 18 if h(x, y, 398) > .94 and (x, y) not in UNITS else 13
    m.post = post
    return 3, m
