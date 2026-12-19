"""S8 Pursuit - the Imperial rearguard runs for the dark wood (2026-12-18, autumn tileset 27 over tileset 3).

Story: after the ridge, the beaten vanguard retreats north-west.  Its commander (24,14) makes for the dark pinewood in
the north-west corner (reaching it = defeat); his rearguard holds the river and the road.  Lance rides in from the
north-east on turn 5.

Passport:
  1 the dark wood (NW)            - dense old pines on a rocky knoll: the commander's goal (0..8, 0..8)
  2 the old road                  - from the south-east fields to the wood, the line the commander runs along
  3 the river and the burned bridge - the rearguard burned the road bridge (rubble on the banks); a ford upstream
  4 the rearguard camp (N)        - tents and the standard, archers (20,10), (27,9) behind a palisade
  5 the hamlet (W)                - the heroes' west group (3..6, 15..18): stone cottages, a fenced yard, an orchard
  6 the harvest fields (S)        - furrows and wheat with haystacks where the heroes' main body arrives (18..27, 28)
  7 the north-east road           - Lance's riders come down it on turn 5 (31,2), (31,5)
  8 the soldiers' line            - (22,18), (27,17) on the river meadow between hedges of trees"""
import copy
from mapgen import Sketch
import autumn_art as A
from vanguard import trail4

UNITS = {(18, 28), (21, 28), (24, 28), (3, 15), (3, 18), (6, 16), (27, 29), (24, 14), (20, 10), (27, 9), (22, 18),
         (27, 17), (31, 2), (31, 5)}


def cottage(fx, x, y, burned=False):
    """a small stone cottage of fort blocks (4x3), its door to the south"""
    for (dx, dy, t) in ((0, 0, 40), (1, 0, 46), (2, 0, 46), (3, 0, 40), (0, 1, 45), (1, 1, 43), (2, 1, 43), (3, 1, 45),
                        (0, 2, 41), (1, 2, 43), (2, 2, 46), (3, 2, 41)):
        fx(x + dx, y + dy, t, 'floor' if t == 43 else 'fort')
    if burned: fx(x + 2, y, 38, 'rubble')


def design(R0):
    R = copy.copy(R0)
    R.tiles = [t for t in R0.tiles if t not in A.BAN]
    W = H = 32
    m = Sketch(R, W, H); m.fill('grass')
    fx = lambda x, y, t, cls='any': (m.fixed.__setitem__((x, y), t), m.cls[y].__setitem__(x, cls))
    # 1 the dark wood on its rocky knoll
    m.blob('hills', 3, 3, 5, seed=800); m.blob('trees', 4, 4, 5, seed=801); m.fill('trees', 0, 0, 7, 7)
    m.blob('peak', 1, 1, 1, seed=802)
    m.blob('trees', 12, 2, 2, seed=803); m.blob('trees', 2, 11, 2, seed=804)
    # 3 the river from the north edge to the south, the burned bridge, the ford upstream
    m.path('water', [(18, 0), (17, 6), (15, 12), (15, 18), (14, 24), (13, 31)], 3, seed=805)
    m.fill('shallow', 15, 4, 20, 6)                                 # the ford: the commander's way to the wood
    for (x, y) in ((13, 15), (17, 15)): fx(x, y, 38, 'rubble')     # the burned bridge's stones on both banks
    # 2 the old road: from the south fields to the lost bridge, and on from it to the wood; the ford track
    trail4(m, [(23, 31), (23, 24), (20, 20), (18, 15)]); trail4(m, [(12, 15), (9, 11), (8, 8)])
    trail4(m, [(24, 14), (24, 12), (23, 8), (21, 7)]); trail4(m, [(14, 5), (10, 6), (8, 7)])
    trail4(m, [(31, 3), (27, 3), (21, 4)])                          # 7 the north-east road
    # 4 the rearguard camp behind a short palisade
    m.fill('plain', 22, 6, 29, 11)
    for x in range(22, 31):
        fx(x, 5, A.PALISADE, 'wall'); fx(x, 12, A.PALISADE, 'wall') if x not in (24, 25) else None
    for y in range(5, 13):
        fx(30, y, A.PALISADE, 'wall'); fx(22, y, A.PALISADE, 'wall') if y not in (7, 8) else None
    for (x, y) in ((24, 7), (26, 9), (28, 11), (23, 10)): fx(x, y, A.TENT, 'plain')
    fx(26, 6, A.BANNER, 'rubble'); fx(28, 7, A.HAY, 'plain')
    # 5 the hamlet: two cottages, one burned, a fenced yard, the orchard
    m.fill('plain', 1, 13, 9, 21)
    cottage(fx, 1, 12); cottage(fx, 6, 19, burned=True)
    for x in range(0, 6): fx(x, 23, A.PALISADE, 'wall')          # the fenced yard south of the cottages
    for y in range(20, 24): fx(0, y, A.PALISADE, 'wall')
    fx(5, 22, A.HAY, 'plain'); fx(2, 21, A.HAY, 'plain')
    m.blob('trees', 9, 14, 2, seed=806)
    trail4(m, [(2, 15), (6, 16), (11, 12)])
    # 6 the harvest fields with haystacks, the farm lane between them
    for y in range(23, 28):
        for x in range(17, 23): fx(x, y, A.WHEAT, 'plain')
        for x in range(25, 31): fx(x, y, A.FURROW, 'plain')
    for (x, y) in ((19, 24), (21, 27), (27, 25)): fx(x, y, A.HAY, 'plain')
    m.fill('road', 17, 29, 28, 29)
    # 8 hedgerows of autumn trees, the south-west wood, the east knoll
    m.blob('trees', 27, 20, 2, seed=807); m.blob('trees', 18, 20, 1, seed=808); m.blob('trees', 4, 27, 4, seed=809)
    m.blob('hills', 29, 14, 3, seed=810); m.blob('trees', 30, 12, 1, seed=811)
    m.blob('trees', 10, 22, 2, seed=812)
    for c in list(m.fixed):
        assert c not in UNITS or m.fixed[c] in (A.FURROW, A.WHEAT, 43), c
    for (x, y) in UNITS:
        if m.cls[y][x] in ('peak', 'water', 'wall', 'trees'): m.cls[y][x] = 'plain'

    def post(grid):
        T = lambda x, y: R0.terr[grid[y][x]]
        for y in range(H):
            for x in range(W):
                if (x, y) in m.fixed: continue
                if grid[y][x] in A.BAN: grid[y][x] = 14 if m.cls[y][x] == 'road' else 13
                if m.cls[y][x] == 'road' and T(x, y) not in (3, 11, 6): grid[y][x] = 14
                if m.cls[y][x] in ('grass', 'plain') and T(x, y) == 3: grid[y][x] = 13
    m.post = post
    return 3, m
