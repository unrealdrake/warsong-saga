"""S28 The Mercenary's Price - the ruined hill fort in the snow (2026-12-19 draft, snow tileset 16 over tileset 3).

Story: Momus and his mercenaries, paid at last, lead the heroes up the wooded vale to the old hill fort on the crag
where the Grave Knight (26,2) keeps the dead of the north: knights on the walls (21,3), (27,6), dread riders at the
gates (15,2), (30,10), a basilisk on the serpentine (18,12).  Defeat the Grave Knight.

Passport:
  1 the mercenaries' camp (SW) - Momus (8,27) and Kestrel (9,22) by their fires, wood stacks, the heroes coming
                                 up the vale road (deploy (2..20, 18..29))
  2 the wooded vale            - firs along the frozen stream, the old mill, the ford
  3 the serpentine             - the road climbing the crag in turns, the basilisk (18,12) at a bend
  4 the hill fort (NE)         - a ruined curtain on the crag: the south gate, the keep where the Grave Knight
                                 stands, breaches, fallen towers; the west postern (15,2)
  5 the crags                  - grey rock round the fort and in the north-west, the east cliffs (30,10)"""
import copy
import random
from mapgen import Sketch
from vanguard import river9, stream, scrub, massif, settle
from pursuit import cottage

W = H = 32
UNITS = {(2, 18), (2, 24), (6, 28), (11, 29), (20, 29), (4, 21), (8, 27), (9, 22), (26, 2), (21, 3), (27, 6), (15, 2),
         (30, 10), (18, 12)}
BAN = {19, 23, 24, 33, 34, 38, 39}


def design(R0):
    R = copy.copy(R0)
    R.ban = BAN | {40, 41, 43, 45, 46}; R.tiles = [t for t in R0.tiles if t not in R.ban]
    m = Sketch(R, W, H); m.fill('grass')
    fx = lambda x, y, t, cls='any': (m.fixed.__setitem__((x, y), t), m.cls[y].__setitem__(x, cls))
    rnd = random.Random(28)

    def road(pts):
        for (ax, ay), (bx, by) in zip(pts, pts[1:]): m.fill('road', min(ax, bx), min(ay, by), max(ax, bx), max(ay, by))

    # 5 the crags
    massif(m, [(4, 3, 3), (10, 1, 2), (13, 9, 2), (31, 15, 2), (28, 21, 2), (30, 29, 2)], seed=28, ring=2)
    # 4 the hill fort x17..29, y0..8: ruined curtain, keep, gate (23..24, 8), postern (17, 2)
    x0, y0, x1, y1 = 17, 0, 29, 8
    gaps = {(23, y1), (24, y1), (x0, 2)}
    # the paved way gate -> keep, the postern lane, the knights' posts; the rest of the yard lies under snow
    yard = {(x, y) for x in (23, 24) for y in range(3, 8)} | {(x, 2) for x in range(18, 24)} | {(21, 3), (27, 6), (27, 5)}
    broken = {(20, y1), (x1, 4), (x1, 5), (26, y1)}
    for x in range(x0, x1 + 1):
        for y in range(y0, y1 + 1):
            if (x, y) in gaps: fx(x, y, 14, 'road'); continue
            e = x in (x0, x1) or y == y1
            if not e:
                if (x, y) in yard: fx(x, y, 43, 'floor')
                continue
            if (x, y) in broken: fx(x, y, 38 if (x + y) % 2 else 39, 'rubble'); continue
            if x in (x0, x1) and y == y1: fx(x, y, 41, 'fort')
            elif y == y1: fx(x, y, 46, 'fort')
            else: fx(x, y, 45, 'fort')
    for (x, y) in ((22, y1), (25, y1)): fx(x, y, 41, 'fort')
    for (x, y) in ((x0, 1), (x0, 3)): fx(x, y, 41 if y == 1 else 40, 'fort')
    # the keep: a small tower box
    for (dx, dy, t) in ((0, 0, 40), (1, 0, 46), (2, 0, 46), (3, 0, 40), (0, 1, 45), (3, 1, 45),
                        (0, 2, 41), (1, 2, 46), (2, 2, 43), (3, 2, 41)):
        fx(24 + dx, 0 + dy, t, 'floor' if t == 43 else 'fort')
    fx(25, 1, 43, 'floor'); fx(26, 1, 43, 'floor')
    for (x, y) in ((22, 5), (26, 4)): fx(x, y, 39, 'rubble')
    cottage(fx, 18, 4)                                                       # the old barracks
    fx(19, 6, 43, 'floor')
    # 3 the serpentine from the vale up to the gate
    road([(23, 9), (23, 10), (19, 10), (19, 13), (24, 13), (24, 16), (17, 16), (17, 19), (12, 19)])
    road([(15, 2), (15, 4), (16, 4), (16, 2)]) if False else road([(15, 2), (16, 2)])
    # 2 the wooded vale: the frozen stream, the ford, the mill
    m.fill('grass', 0, 16, 26, 31)
    wet = set()
    cx = 13.0
    for y in range(9, H):
        cx += rnd.choice((-.5, 0, .5)); cx = max(11, min(15, cx)) if y < 20 else max(12, min(17, cx + .15))
        for x in range(int(cx), int(cx) + 2): wet.add((x, y))
    ford = {(x, y) for (x, y) in wet if 18 <= y <= 20}
    road([(12, 19), (2, 19), (2, 26)]); road([(2, 24), (11, 24), (11, 29), (20, 29)]); road([(20, 29), (20, 31)])
    cottage(fx, 5, 12); road([(6, 15), (6, 19)])                            # the old mill
    for p in wet: m.cls[p[1]][p[0]] = 'water'
    for y in range(18, 21):
        for x in range(9, 20):
            if (x, y) in wet: wet.discard((x, y)); m.cls[y][x] = 'road' if y == 19 else 'grass'
    wet |= {(x, 18) for x in range(10, 19) if m.cls[18][x] == 'water'}
    # 1 the mercenaries' camp: fires (rubble rings), wood stacks, a hut
    cottage(fx, 3, 29) if False else None
    cottage(fx, 4, 29)                                                       # the mercenaries' hut
    cottage(fx, 14, 25)
    # firs
    for (x, y, r, s) in ((22, 24, 3, 1), (8, 16, 2, 2), (1, 9, 2, 3), (16, 21, 1, 4), (25, 30, 2, 5), (21, 19, 1, 6)):
        m.blob('trees', x, y, r, seed=s)
    for y in range(H):
        for x in range(W):
            if m.cls[y][x] == 'grass' and (x, y) not in m.fixed and rnd.random() < 0.12: m.cls[y][x] = 'trees'
    for (x, y) in UNITS:
        assert (x, y) not in m.fixed or m.fixed[(x, y)] in (43, 14), ((x, y), m.fixed[(x, y)])
        if m.cls[y][x] not in ('road',): m.cls[y][x] = 'grass'
        wet.discard((x, y))

    def post(grid):
        w2 = river9(grid, {p for p in wet if m.cls[p[1]][p[0]] == 'water'}, W, H, block=set(m.fixed) | UNITS)
        scrub(grid, m, R0.terr, w2)
        for y in range(H):
            for x in range(W):
                if (x, y) in m.fixed or (x, y) in w2: continue
                if R0.terr[grid[y][x]] in (6, 7): grid[y][x] = 13
                if m.cls[y][x] == 'road': grid[y][x] = 14
                elif grid[y][x] in (44, 47, 48, 49) or R0.terr[grid[y][x]] == 3: grid[y][x] = 13
        settle(R0, grid, keep=set(m.fixed) | w2)
    m.post = post
    return 3, m
