"""S9 Torrents of Worth - the spring flood in the delta of the Worth (2026-12-18, summer tileset 28 over tileset 3).

Story: the road to Dalsis crosses the Worth where it splits into three arms.  The spring flood has the fords up to the
saddle and Pythion's river-guard holds the islands: serpent knights in the arms, a toll post on the middle island,
a picket on the east island; on turn 6 krakens rise in the main stream, on turn 7 Lance rides down the north road.
Garett wins by reaching the north bank (y 0..4).

Passport:
  1 the south bank (deploy y28)  - the Worth farms: a mill on the south arm with its race, a farm with wheat and hay,
                                   the hamlet in the west; the Dalsis road comes up from the south edge
  2 the south arm (y22..24)       - narrow; the road's stone bridge (34), the west ford (3..7) and the east ford (56..60)
  3 the fishermen's island (W)    - huts, a drying yard, nets on stakes; the fighters (12,20)
  4 the orchard island (E)        - a flooded farmstead, haystacks, the fighters (50,20)
  5 the main stream (y15..17)     - wide and deep; the krakens (30,16); a single wooden bridge (34) to the toll island;
                                   the old stone bridge west of it fell in the flood (rubble on both banks)
  6 the toll island (y11..14)     - Pythion's toll post (fort) with tents and the standard, the dark elves (32,12)
  7 the picket island (NE)        - a palisade stockade of the river-guard, the knights (50,12)
  8 the north arm (y8..10)        - the serpents (12,12) where it bends south round the west reed beds; wooden
                                   bridge to the north bank (34), the fords at both ends
  9 the north bank                - the road to Dalsis between a wood (W) and rocky hills (E); the river-guard camp
                                   (NE) where Lance comes down the road (60,2)"""
import copy
from mapgen import Sketch
import summer_art as A
from vanguard import trail4, river9, stream, scrub
from pursuit import cottage

UNITS = {(22, 28), (26, 28), (30, 28), (34, 28), (38, 28), (42, 28), (46, 28), (12, 12), (50, 12), (12, 20), (50, 20),
         (32, 12), (30, 16), (42, 9), (60, 2)}


def design(R0):
    R = copy.copy(R0)
    R.tiles = [t for t in R0.tiles if t not in A.BAN]
    W, H = 64, 32
    m = Sketch(R, W, H); m.fill('grass')
    fx = lambda x, y, t, cls='any': (m.fixed.__setitem__((x, y), t), m.cls[y].__setitem__(x, cls))
    # 9 the north bank: a wood in the west, rocky hills in the east, the river-guard camp
    m.blob('trees', 6, 2, 4, seed=900); m.blob('trees', 15, 1, 3, seed=901); m.blob('trees', 25, 3, 2, seed=902)
    m.blob('trees', 45, 1, 2, seed=903); m.blob('hills', 51, 3, 2, seed=905)
    m.blob('trees', 40, 5, 1, seed=906)
    # 8 the north arm, bending south round the west reed beds
    stream(m, [(0, 9), (8, 10), (12, 12), (17, 11), (24, 9), (40, 9), (52, 8), (63, 9)], 1, seed=910)
    # 5 the main stream: wide and deep
    stream(m, [(0, 16), (14, 16), (24, 15), (40, 16), (52, 17), (63, 16)], 3, seed=911)
    for x in list(range(8, 33)) + list(range(36, 54)): m.fill('deep', x, 16, x, 16)   # the deep channel: fords at both ends
    # 2 the south arm
    stream(m, [(0, 23), (18, 23), (30, 22), (46, 23), (63, 23)], 1, seed=913)
    # cross-cuts that make the islands
    m.path('water', [(42, 9), (42, 16)], 1, seed=915, wobble=0)                   # toll island / picket island
    # the two fords: west of the islands and far in the east
    # 1 the south bank: the Dalsis road, the farm, the mill, the hamlet
    trail4(m, [(34, 31), (34, 25)]); trail4(m, [(34, 21), (34, 18)]); trail4(m, [(34, 14), (34, 11)])
    trail4(m, [(34, 7), (33, 3), (34, 0)])
    trail4(m, [(5, 26), (15, 27), (33, 27)]); trail4(m, [(35, 27), (52, 27), (58, 26)])
    trail4(m, [(5, 6), (12, 5), (32, 4)]); trail4(m, [(57, 5), (60, 2), (63, 2)]); trail4(m, [(36, 4), (56, 5)])
    trail4(m, [(5, 20), (12, 19)]); trail4(m, [(5, 13), (10, 14), (18, 13)])
    trail4(m, [(35, 20), (49, 20), (57, 20)]); trail4(m, [(35, 13), (40, 13)]); trail4(m, [(44, 13), (57, 12)])
    m.fill('bridge', 34, 22, 34, 24); m.fill('bridge', 34, 15, 34, 17); m.fill('bridge', 34, 8, 34, 10)
    for (x, y) in ((26, 14), (26, 18), (27, 18)): fx(x, y, 38, 'rubble')   # the old stone bridge the flood took
    # the two fords: tracks down to the water on every bank, the water shallow there
    for fx0 in (5, 58):
        for y in range(5, 28):
            m.cls[y][fx0] = 'shallow' if m.cls[y][fx0] in ('water', 'deep', 'shallow') else 'road'
    # the inn on the north road, its orchard
    cottage(fx, 37, 0); fx(41, 1, A.HAY, 'plain'); m.blob('trees', 29, 1, 1, seed=926)
    # the farm and the mill on the south bank
    for y in range(29, 32):
        for x in range(36, 46): fx(x, y, A.WHEAT, 'plain')
        for x in range(23, 32): fx(x, y, A.FURROW, 'plain')
    cottage(fx, 47, 28); fx(52, 29, A.HAY, 'plain'); fx(51, 31, A.HAY, 'plain')
    for x in range(46, 56): fx(x, 31, A.PALISADE, 'wall') if x not in (50,) else None
    cottage(fx, 14, 26)                                                     # the mill below the arm, its race
    m.fill('water', 16, 24, 16, 25); fx(12, 27, A.HAY, 'plain')
    cottage(fx, 8, 28); cottage(fx, 1, 29, burned=True)                    # the hamlet
    m.blob('trees', 16, 30, 2, seed=920); m.blob('trees', 61, 29, 2, seed=921)
    # 3 the fishermen's island: huts, the drying yard, the nets on stakes
    cottage(fx, 14, 18); cottage(fx, 25, 19)
    for x in range(20, 24): fx(x, 18, A.PALISADE, 'wall')
    fx(9, 19, A.HAY, 'plain'); fx(22, 20, A.HAY, 'plain')
    # 4 the orchard island: the flooded farmstead
    cottage(fx, 44, 18, burned=True); m.blob('trees', 53, 19, 1, seed=922)
    fx(48, 21, A.HAY, 'plain'); fx(51, 19, A.HAY, 'plain')
    # 6 the toll island: the post, the tents, the standard
    for (dx, dy, t) in ((0, 0, 40), (1, 0, 46), (2, 0, 46), (3, 0, 46), (4, 0, 40), (0, 1, 45), (1, 1, 43), (2, 1, 43),
                        (3, 1, 43), (4, 1, 45), (0, 2, 41), (1, 2, 46), (2, 2, 43), (3, 2, 46), (4, 2, 41)):
        fx(26 + dx, 11 + dy, t, 'floor' if t == 43 else 'fort')
    for (x, y) in ((37, 12), (39, 13)): fx(x, y, A.TENT, 'plain')
    fx(33, 12, A.BANNER, 'rubble'); fx(31, 14, A.HAY, 'plain')
    # 7 the picket island: the stockade
    for x in range(45, 54):
        if x not in (49,): fx(x, 11, A.PALISADE, 'wall')
    for y in range(11, 15): fx(45, y, A.PALISADE, 'wall') if y != 13 else None
    fx(47, 12, A.TENT, 'plain'); fx(52, 12, A.TENT, 'plain'); fx(50, 14, A.BANNER, 'rubble')
    # the reed beds of the west (trees on the shore) and the river-guard camp in the north-east
    m.blob('trees', 1, 13, 1, seed=924); m.blob('trees', 1, 19, 1, seed=925)
    for x in range(53, 64):
        if x not in (58, 59): fx(x, 6, A.PALISADE, 'wall')
    for y in range(0, 6): fx(53, y, A.PALISADE, 'wall') if y not in (4, 5) else None
    for (x, y) in ((55, 1), (57, 4), (62, 4), (61, 0)): fx(x, y, A.TENT, 'plain')
    fx(58, 1, A.BANNER, 'rubble'); fx(55, 3, A.HAY, 'plain')
    # orchards (rows of trees), hedgerows along the lanes, knolls
    for (x0, y0, x1, y1) in ((52, 18, 56, 21), (40, 0, 46, 3), (18, 28, 21, 31)):
        for y in range(y0, y1 + 1, 2):
            for x in range(x0 + (y // 2) % 2, x1 + 1, 2):
                if (x, y) not in m.fixed and m.cls[y][x] == 'grass': fx(x, y, 18, 'trees')
    for x in range(36, 47, 3): m.fill('trees', x, 26, x, 26)
    for x in range(8, 30, 4): m.fill('trees', x, 4, x, 4)
    m.blob('trees', 38, 13, 1, seed=933); m.blob('trees', 9, 21, 1, seed=934); m.blob('trees', 61, 26, 2, seed=935)
    for c in list(m.fixed):
        assert c not in UNITS or m.fixed[c] in (A.FURROW, A.WHEAT, 43), c
    for (x, y) in UNITS:
        if (x, y) in ((12, 12), (30, 16), (42, 9)): m.cls[y][x] = 'water'
        elif m.cls[y][x] in ('peak', 'water', 'deep', 'shallow', 'wall', 'trees'): m.cls[y][x] = 'grass'

    WET = ('water', 'deep', 'shallow')

    def post(grid):
        T = lambda x, y: R0.terr[grid[y][x]]
        wet = {(x, y) for y in range(H) for x in range(W) if m.cls[y][x] in WET}
        wet |= {(x, y) for y in range(H) for x in range(1, W - 1) if (x - 1, y) in wet and (x + 1, y) in wet}   # fords
        keep = {(x, y) for y in range(H) for x in range(W) if m.cls[y][x] == 'bridge'}
        deep = {(x, y) for y in range(H) for x in range(W) if m.cls[y][x] == 'deep'}
        wet = river9(grid, wet, W, H, keep, deep, block=set(m.fixed))
        for y in range(H):
            for x in range(W):
                if (x, y) not in wet and (x, y) not in m.fixed and T(x, y) in (6, 7): grid[y][x] = 13
        for y in range(H):
            for x in range(W):
                if (x, y) in m.fixed or (x, y) in wet: continue
                if grid[y][x] in (38, 39) and m.cls[y][x] != 'rubble': grid[y][x] = 13
                if grid[y][x] in A.BAN: grid[y][x] = 14 if m.cls[y][x] == 'road' else 13
                if m.cls[y][x] == 'road' and T(x, y) not in (3, 11, 6): grid[y][x] = 14
                if m.cls[y][x] in ('grass', 'plain') and T(x, y) == 3: grid[y][x] = 13
        scrub(grid, m, R0.terr, wet)
    m.post = post
    return 3, m
