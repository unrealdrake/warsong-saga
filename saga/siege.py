"""S7 The Lion of Anzel - the town under siege (2026-12-19 draft, summer tileset 28 over tileset 3, 64x32).

Story: Momus and Kord besiege Anzel from two camps; the town wall is breached, the east gate forced, and Bayard holds
the citadel alone (31,10).  Garett's army comes up the south road; on turn 8 Lance rides in from the north-west
over the brook.  Defeat Momus as he advances from the west.  (The same Anzel as S26, years before; the brook here is the
millstream north of the town.)

Passport:
  1 Anzel (centre)          - the wall ring with corner towers, the west, east and south gates; the citadel with
                                Bayard (31,10); houses, the market square with the lion standard, a well
  2 the breaches            - the west wall knocked in, the east gate forced: the fighters (20,9) at the west gate,
                                (42,9) already inside the east gate
  3 Momus' camp (W)         - a palisade on the west fields, tents, the black standard, hay for the horses;
                                Momus (6,14)
  4 Kord's camp (E)         - the second camp across the east road, Kord (58,15)
  5 the brook (N)           - the millstream from the north edge east along the town; the serpent (30,3) in it;
                                the mill, the plank bridge of the north-west road (Lance (2,2))
  6 the south fields        - wheat and ploughland, orchards, the south gate road, the knight guarding the eastern road (48,20);
                                the heroes' road from the south (28..35, 19..25); hills in the south-west"""
import copy
import random
from mapgen import Sketch
import summer_art as A
from vanguard import river9, stream, scrub, massif, settle
from pursuit import cottage

W, H = 64, 32
UNITS = {(30, 19), (33, 19), (28, 22), (35, 22), (30, 25), (33, 25), (31, 10), (6, 14), (20, 9), (42, 9), (48, 20),
         (30, 3), (58, 15), (2, 2), (4, 4)}


def design(R0):
    R = copy.copy(R0)
    R.tiles = [t for t in R0.tiles if t not in A.BAN]
    m = Sketch(R, W, H); m.fill('grass')
    fx = lambda x, y, t, cls='any': (m.fixed.__setitem__((x, y), t), m.cls[y].__setitem__(x, cls))
    rnd = random.Random(7)

    def road(pts):
        for (ax, ay), (bx, by) in zip(pts, pts[1:]): m.fill('road', min(ax, bx), min(ay, by), max(ax, bx), max(ay, by))

    def box(x0, y0, x1, y1, inside=43, gaps=()):
        for x in range(x0, x1 + 1):
            for y in range(y0, y1 + 1):
                if (x, y) in gaps: m.fixed.pop((x, y), None); m.cls[y][x] = 'road'; continue
                cx, cy = x in (x0, x1), y in (y0, y1)
                if cx and cy: fx(x, y, 40 if y == y0 else 41, 'fort')
                elif cy: fx(x, y, 46, 'fort')
                elif cx: fx(x, y, 45, 'fort')
                elif inside: fx(x, y, inside, 'floor')

    # 6 hills in the south-west and the woods (first, so that the rest draws over them)
    massif(m, [(4, 28, 3), (10, 30, 3), (60, 30, 2)], seed=7, ring=1)
    m.blob('trees', 61, 3, 3, seed=71); m.blob('trees', 18, 27, 2, seed=72); m.blob('trees', 62, 24, 2, seed=73)
    m.blob('trees', 47, 15, 2, seed=74); m.blob('trees', 14, 5, 2, seed=75)
    # 5 the brook: from the north edge, east along the town
    stream(m, [(9, 0), (16, 3), (40, 2), (63, 3)], 2, seed=75, wobble=1)
    wet = {(x, y) for y in range(H) for x in range(W) if m.cls[y][x] == 'water'}
    for p in [p for p in wet if p[0] < 9 or p[1] > 5]: wet.discard(p); m.cls[p[1]][p[0]] = 'grass'
    # 1 Anzel: the wall ring x21..43, y5..17; gates west (21,10..11), east (43,10..11), south (31..32,17)
    box(21, 5, 43, 17, inside=None, gaps={(21, 10), (21, 11), (43, 10), (43, 11), (31, 17), (32, 17)})
    m.fill('grass', 22, 6, 42, 16)
    for (tx, ty) in ((20, 4), (42, 4), (20, 16), (42, 16)): box(tx, ty, tx + 2, ty + 2)      # corner towers
    for (x, y) in ((21, 13), (21, 14), (26, 5), (43, 8)): fx(x, y, 38, 'rubble')            # 2 the breaches
    fx(43, 12, 39, 'rubble')
    box(28, 7, 34, 12, gaps={(31, 12)})                                                      # the citadel
    fx(29, 8, A.BANNER, 'rubble')
    for (x, y) in ((23, 7), (37, 7), (36, 13)): cottage(fx, x, y)
    cottage(fx, 23, 13, burned=True)
    road([(22, 10), (42, 10)]); road([(22, 11), (27, 11)]); road([(35, 11), (42, 11)])
    road([(31, 13), (31, 16)]); road([(32, 13), (32, 16)]); m.fill('road', 28, 14, 35, 15)       # the market square
    fx(34, 15, A.BANNER, 'rubble'); fx(27, 15, 38, 'rubble')                                 # the lion standard, the well
    for (x, y) in ((25, 9), (40, 15), (39, 9)): fx(x, y, A.HAY, 'plain')
    # roads outside: the west road, the south gate road, the heroes' road, the north-west road and its bridge
    road([(0, 11), (20, 11)]); road([(31, 18), (31, 31)]); road([(44, 10), (48, 10), (48, 24), (52, 24), (52, 31)])
    road([(4, 4), (4, 7), (12, 7), (12, 11)]); road([(4, 0), (4, 4)])
    road([(44, 11), (54, 11)]); road([(32, 21), (44, 21), (44, 24), (48, 24)])
    road([(45, 4), (45, 9)])
    # 5 the mill on the brook
    cottage(fx, 46, 5); fx(44, 4, 38, 'rubble')
    # 3 Momus' camp: palisade, tents, the black standard
    for x in range(2, 15):
        if x not in (13,): fx(x, 9, A.PALISADE, 'wall'); fx(x, 19, A.PALISADE, 'wall')
    for y in range(10, 19):
        if y not in (11, 14, 15): fx(2, y, A.PALISADE, 'wall')
    fx(13, 9, 14, 'road')
    for (x, y) in ((8, 10), (8, 12), (4, 16), (9, 17), (11, 16)): fx(x, y, A.TENT, 'plain')
    fx(6, 13, A.BANNER, 'rubble'); fx(12, 17, A.HAY, 'plain'); fx(3, 13, A.HAY, 'plain')
    road([(3, 14), (12, 14)]); road([(13, 11), (13, 14)])
    # 4 Kord's camp
    for x in range(53, 64):
        fx(x, 12, A.PALISADE, 'wall') if x not in (54, 55) else None
        fx(x, 19, A.PALISADE, 'wall') if x not in (58, 59) else None
    for y in range(13, 19): fx(53, y, A.PALISADE, 'wall') if y not in (15, 16) else None
    for (x, y) in ((56, 14), (61, 14), (56, 17), (61, 17)): fx(x, y, A.TENT, 'plain')
    fx(59, 13, A.BANNER, 'rubble'); road([(51, 15), (60, 15)]); road([(54, 11), (54, 12)])
    road([(58, 19), (58, 22), (52, 22)])
    # 6 the south fields
    for y in range(21, 27):
        for x in range(16, 27):
            if y != 23: fx(x, y, A.WHEAT, 'plain')
        for x in range(35, 42):
            if y > 22: fx(x, y, A.FURROW, 'plain')
    for (x, y) in ((27, 24), (34, 26), (15, 22)): fx(x, y, A.HAY, 'plain')
    cottage(fx, 33, 27); cottage(fx, 22, 28); road([(25, 30), (31, 30)])
    for (x0, y0, x1, y1) in ((36, 17, 46, 19), (8, 23, 14, 25)):                           # orchards
        for y in range(y0, y1 + 1, 2):
            for x in range(x0 + (y // 2) % 2, x1 + 1, 2):
                if (x, y) not in UNITS and (x, y) not in m.fixed and m.cls[y][x] == 'grass': fx(x, y, 18, 'trees')
    for y in range(H):
        for x in range(W):
            if m.cls[y][x] == 'grass' and (x, y) not in m.fixed and rnd.random() < 0.08 and not 21 <= x <= 43 or \
                    (m.cls[y][x] == 'grass' and 5 <= y <= 17 and 21 <= x <= 43 and False):
                m.cls[y][x] = 'trees'
    for c in list(m.fixed):
        assert c not in UNITS or m.fixed[c] in (A.FURROW, A.WHEAT, 43, 14), c
    for (x, y) in UNITS:
        if m.cls[y][x] in ('peak', 'hills', 'wall', 'trees'): m.cls[y][x] = 'grass'
    bridge = {(4, y) for y in range(H) if (4, y) in wet}

    def post(grid):
        T = lambda x, y: R0.terr[grid[y][x]]
        w2 = river9(grid, wet - bridge, W, H, keep=bridge, block=set(m.fixed) | (UNITS - {(30, 3)}))
        for (x, y) in bridge: grid[y][x] = 33
        for y in range(H):
            for x in range(W):
                if (x, y) in m.fixed or (x, y) in w2 or (x, y) in bridge: continue
                if T(x, y) in (6, 7): grid[y][x] = 13
                if grid[y][x] in A.BAN or grid[y][x] in (38, 39): grid[y][x] = 14 if m.cls[y][x] == 'road' else 13
                if m.cls[y][x] == 'road' and T(x, y) != 3: grid[y][x] = 14
                if m.cls[y][x] != 'road' and T(x, y) == 3: grid[y][x] = 13
        scrub(grid, m, R0.terr, w2)
        settle(R0, grid, keep=set(m.fixed) | w2 | bridge)
    m.post = post
    return 3, m
