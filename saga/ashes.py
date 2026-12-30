"""S27 Ashes of Anzel - the burned town (2026-12-19 draft, ash theme 10 over tileset 3).

Story: Anzel fell.  The dead hold the burned square - Hadrian, the death knight (21,21), with his knights and the
bone captain - and the survivors with the heroes cling to the east ridge and the south lane (deploy (30,16..25),
(17..29,30)).  On turn 6 a second wave comes from the west corners.  Survive 12 turns.

Passport:
  1 the burned square         - the market square of S26/S7 in ashes: the fallen lion standard, the well, Hadrian
                                and his knights (20,24), (23,19), (24,21), the bone captain (23,23)
  2 the house shells          - the stone houses round the square burned to their walls, roofs fallen in
  3 the broken wall           - the town wall in the west and north: towers knocked down, breaches
  4 the citadel ruin (NW)     - Bayard's hall gutted, its walls standing
  5 the east ridge            - a rocky ridge with the last survivors' barricades, the way down to the south lane
  6 the west fields           - burned orchards and farmsteads; the second wave's corners (2,2), (2,28)"""
import copy
import os
import random
from mapgen import Sketch
from pursuit import cottage
from vanguard import scrub, massif, settle

W = H = 32
UNITS = {(30, 16), (30, 21), (30, 25), (29, 29), (25, 30), (21, 30), (17, 30), (21, 21), (20, 24), (23, 19),
         (24, 21), (23, 23), (2, 2), (2, 28)}
BAN = {19, 23, 24, 33, 34, 38, 39, 40, 41, 43, 45, 46}

DRAFT = '27' in os.environ.get('SAGA_DRAFT', '').split(',')      # waits for the user's word (2026-12-30)


def design(R0):
    R = copy.copy(R0)
    R.tiles = [t for t in R0.tiles if t not in BAN]
    m = Sketch(R, W, H); m.fill('grass')
    fx = lambda x, y, t, cls='any': (m.fixed.__setitem__((x, y), t), m.cls[y].__setitem__(x, cls))
    rnd = random.Random(27)

    def road(pts):
        for (ax, ay), (bx, by) in zip(pts, pts[1:]): m.fill('road', min(ax, bx), min(ay, by), max(ax, bx), max(ay, by))

    def box(x0, y0, x1, y1, inside=43, gaps=(), rubble=()):
        for x in range(x0, x1 + 1):
            for y in range(y0, y1 + 1):
                if (x, y) in gaps: m.fixed.pop((x, y), None); m.cls[y][x] = 'road'; continue
                cx, cy = x in (x0, x1), y in (y0, y1)
                if (x, y) in rubble: fx(x, y, 38 if (x + y) % 2 else 39, 'rubble')
                elif cx and cy: fx(x, y, 40 if y == y0 else 41, 'fort')
                elif cy: fx(x, y, 46, 'fort')
                elif cx: fx(x, y, 45, 'fort')
                elif inside: fx(x, y, inside if (x * 3 + y) % 4 else 39, 'floor' if (x * 3 + y) % 4 else 'rubble')

    # 5 the east ridge
    massif(m, [(30, 6, 3), (29, 11, 2)], seed=27, ring=2)
    for y in range(13, 29):
        for x in range(27, 32):
            if (x, y) not in m.fixed and m.cls[y][x] == 'grass' and (x - 27) + (y % 3 == 0) >= 2: m.cls[y][x] = 'hills'
    # 3 the broken wall: north (y2) and west (x3), towers down, breaches
    for x in range(4, 26):
        if x in (14, 15, 16): continue                                       # the north gate
        fx(x, 2, 38 if x in (8, 9, 20) else 46, 'rubble' if x in (8, 9, 20) else 'fort')
    for y in range(3, 26):
        if y in (16, 17, 18): continue                                       # the west gate
        fx(3, y, 39 if y in (7, 22, 23) else 45, 'rubble' if y in (7, 22, 23) else 'fort')
    fx(3, 2, 40, 'fort'); fx(26, 2, 40, 'fort'); fx(3, 26, 41, 'fort')
    for (x, y) in ((13, 2), (17, 2)): fx(x, y, 40, 'fort')
    for (x, y) in ((3, 15), (3, 19)): fx(x, y, 41 if y == 15 else 40, 'fort')
    # 4 the citadel ruin
    box(5, 4, 11, 9, gaps={(8, 9)}, rubble={(11, 6), (6, 4)})
    # 1 the burned square
    m.fill('road', 17, 18, 25, 25)
    fx(19, 20, 38, 'rubble'); fx(22, 22, 39, 'rubble')                       # the fallen standard, the well's stones
    # 2 the house shells
    if DRAFT:                                     # each house has its own size, gap and fallen wall
        box(13, 4, 17, 7, gaps={(16, 7)}, rubble={(14, 4), (17, 5)}); box(20, 4, 24, 6, gaps={(22, 6)}, rubble={(24, 4)})
        box(12, 10, 14, 14, gaps={(14, 12)}, rubble={(12, 11), (12, 12)}); box(18, 9, 23, 13, gaps={(20, 13)}, rubble={(22, 9), (23, 11), (23, 12)})
        box(5, 12, 8, 15, gaps={(8, 14)}, rubble={(5, 13)}); box(5, 20, 9, 23, gaps={(9, 21)}, rubble={(6, 23), (7, 23)})
        box(11, 27, 14, 30, gaps={(14, 28)}, rubble={(11, 28)}); box(22, 27, 24, 29, gaps={(22, 28)}, rubble={(24, 28)})
    for (x, y) in () if DRAFT else ((13, 4), (19, 4), (13, 11), (19, 11), (6, 12), (6, 19), (12, 26), (19, 27), (24, 13)):
        cottage(fx, x, y, burned=True)
    box(12, 18, 15, 23, gaps={(15, 20)}, rubble={(12, 21)})
    # streets
    if DRAFT:
        road([(15, 0), (15, 3)]); road([(16, 8), (16, 17)]); road([(15, 3), (18, 3), (18, 8)]); road([(16, 8), (25, 8), (25, 17)])
        road([(22, 7), (22, 8)]); road([(20, 14), (20, 17)]); road([(15, 12), (16, 12)]); road([(9, 14), (9, 17)]); road([(8, 10), (10, 10), (10, 17)])
        road([(10, 21), (11, 21), (11, 24), (11, 25), (17, 25)]); road([(11, 17), (11, 21)]); road([(15, 28), (21, 28)]); road([(21, 28), (22, 28)])
    else: road([(15, 0), (15, 17)])
    road([(0, 17), (17, 17)]); road([(17, 17), (26, 17), (26, 26)]); road([(21, 25), (21, 31)])
    road([(26, 26), (31, 26)] if DRAFT else [(26, 26), (30, 26)])
    if not DRAFT:
        road([(16, 7), (24, 7)]); road([(10, 15), (24, 15)]); road([(9, 10), (9, 15)]); road([(14, 25), (25, 25)])
    # 6 the west fields: burned orchards
    for (x0, y0, x1, y1) in ((0, 27, 9, 31), (0, 0, 2, 14)):
        for y in range(y0, y1 + 1, 2):
            for x in range(x0 + (y // 2) % 2, x1 + 1, 2):
                if (x, y) not in UNITS and (x, y) not in m.fixed: fx(x, y, 18, 'trees')
    for y in range(H):
        for x in range(W):
            if m.cls[y][x] == 'grass' and (x, y) not in m.fixed and rnd.random() < 0.06: m.cls[y][x] = 'trees'
    for (x, y) in ((28, 17), (28, 22), (27, 27)): fx(x, y, 39, 'rubble')     # the survivors' barricades
    for (x, y) in UNITS:
        assert (x, y) not in m.fixed or m.fixed[(x, y)] in (43, 14), ((x, y), m.fixed[(x, y)])
        if m.cls[y][x] in ('trees', 'peak', 'wall'): m.cls[y][x] = 'grass'

    def post(grid):
        T = lambda x, y: R0.terr[grid[y][x]]
        for y in range(H):
            for x in range(W):
                if (x, y) in m.fixed: continue
                if T(x, y) in (6, 7): grid[y][x] = 13
                if grid[y][x] in BAN: grid[y][x] = 14 if m.cls[y][x] == 'road' else 13
                if m.cls[y][x] == 'road' and T(x, y) != 3: grid[y][x] = 14
                if m.cls[y][x] != 'road' and T(x, y) == 3: grid[y][x] = 13
        scrub(grid, m, R0.terr)
        settle(R0, grid, keep=set(m.fixed))
    m.post = post
    return 3, m
