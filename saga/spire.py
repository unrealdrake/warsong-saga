"""S40 Song of Ashes - the shrine of Chaos at the top of the Spire of Seneferia (2026-12-17, chaos tileset 22 over
castle tileset 7).  Drawn tile by tile like melody.py (S37): one-cell walls, columns, idols, braziers; the storm
around the Spire is the void.

Passport: the Pale King waits on the bone throne; when he falls, Chaos tears out of the rift in the apse.
  1 the south porch            - deploy (23..40, 49..59): the heroes came up the Spire stairs (the gap in the south)
  2 the great hall (centre)    - the Pale King (32,29) on the eye-sigil before the bone throne, on a dais of blood mosaic
                                 with steps, braziers and idols; two rows of obsidian columns; the blood runner
  3 the apse (N)               - the rift (32,12) where Chaos appears; braziers, rib-pillars of bone, the altar
  4 the west chapel            - the grave knight (7,26), a dread knight (5,32), a blood pool
  5 the east chapel            - the Hollow Knight (57,26), a dread knight (57,32), a blood pool
  6 the broken terrace (SW)    - the dragon (6,56) on a terrace whose walls fell into the storm; rubble
  7 the crypt (SE)             - the Lich (57,56) among idols and gargoyles
  Ways: porch -> hall (runner), porch -> terrace and porch -> crypt (side passages), chapels -> terrace / crypt."""

W = H = 64
CORNER, WALL_H, WALL_V = 0, 15, 5
WIN_H, WIN_V, EYE = 17, 7, 2
RIBS = (28, 38)
FLAGS, BASALT, MOSAIC, SIGIL, RIFT = 13, 23, 39, 29, 18
RUN_W, RUN_E = 36, 41
COLUMN, IDOL, IDOL_W, IDOL_E, BRAZIER, POOL, ALTAR, THRONE, GARGOYLE, RUBBLE, STEPS, BANNER = \
    49, 4, 1, 6, 37, 31, 8, 48, 32, 27, 44, 26
VOID = 3


def layout():
    g = [[VOID] * W for _ in range(H)]
    kind = [['v'] * W for _ in range(H)]          # v void, f floor, w wall, x prop

    def room(t, x0, y0, x1, y1, walls='nesw'):
        for y in range(y0 - 1, y1 + 2):
            for x in range(x0 - 1, x1 + 2):
                if not (0 <= x < W and 0 <= y < H): continue
                side = 'n' if y == y0 - 1 else 's' if y == y1 + 1 else 'w' if x == x0 - 1 else 'e' if x == x1 + 1 else ''
                if not side:
                    g[y][x] = t; kind[y][x] = 'f'
                elif kind[y][x] == 'v' and (side in walls or (x in (x0 - 1, x1 + 1) and y in (y0 - 1, y1 + 1)
                                                                and any(s in walls for s in side))):
                    if side in walls: kind[y][x] = 'w'

    def fill(t, x0, y0, x1, y1):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1): g[y][x] = t; kind[y][x] = 'f'

    def put(t, *cells):
        for (x, y) in cells: g[y][x] = t; kind[y][x] = 'x'

    # rooms
    room(BASALT, 24, 3, 39, 15)                   # the apse
    room(FLAGS, 29, 17, 34, 17)                   # the neck
    room(FLAGS, 14, 19, 49, 40)                   # the great hall
    room(BASALT, 1, 20, 12, 39)                   # west chapel
    room(BASALT, 51, 20, 62, 39)                  # east chapel
    room(FLAGS, 20, 44, 43, 62)                   # the porch
    room(FLAGS, 50, 48, 62, 62)                   # the crypt
    room(BASALT, 1, 48, 13, 62, walls='ne')       # the broken terrace: its west and south walls fell
    # passages through the walls
    fill(FLAGS, 29, 16, 34, 18)                   # apse - neck - hall
    fill(BASALT, 13, 28, 13, 31); fill(BASALT, 50, 28, 50, 31)       # hall - chapels
    fill(FLAGS, 29, 41, 34, 43)                   # hall - porch
    fill(BASALT, 6, 40, 8, 47); fill(BASALT, 55, 40, 57, 47)        # chapels - terrace / crypt
    for x in (5, 9): kind[41][x] = kind[47][x] = 'w'
    for y in range(40, 48):
        for x in (5, 9, 54, 58):
            if kind[y][x] == 'v': kind[y][x] = 'w'
    fill(BASALT, 14, 55, 19, 56); fill(FLAGS, 44, 55, 49, 56)       # porch - terrace / crypt
    for x in list(range(14, 20)) + list(range(44, 50)):
        for y in (54, 57):
            if kind[y][x] == 'v': kind[y][x] = 'w'
    fill(STEPS, 30, 63, 33, 63)                   # the Spire stairs the heroes came up
    # the blood runner, porch to throne, and on to the apse
    for y in list(range(35, 64)) + list(range(15, 25)):
        if kind[y][31] == 'f' or y == 63: g[y][31], g[y][32] = RUN_W, RUN_E; kind[y][31] = kind[y][32] = 'f'
    # the dais
    fill(MOSAIC, 26, 25, 37, 33)
    fill(STEPS, 26, 34, 37, 34); g[34][31], g[34][32] = RUN_W, RUN_E
    put(THRONE, (32, 27)); put(SIGIL, (32, 29))
    put(BRAZIER, (26, 25), (37, 25), (26, 33), (37, 33))
    put(IDOL, (28, 27), (35, 27))
    put(RIBS[0], (30, 25)); put(RIBS[1], (33, 25))
    # columns of the hall
    for x in (18, 22, 26, 37, 41, 45):
        put(COLUMN, (x, 22), (x, 37))
    put(BANNER, (14, 19), (49, 19), (14, 40), (49, 40))
    put(BRAZIER, (20, 30), (43, 30))
    put(RUBBLE, (17, 26), (24, 39), (46, 25), (40, 20), (19, 34), (44, 35))   # the floor breaks where Chaos pushes up
    put(POOL, (16, 30), (47, 30))
    put(IDOL_W, (14, 24), (14, 35)); put(IDOL_E, (49, 24), (49, 35))
    # the apse
    fill(MOSAIC, 30, 10, 34, 14); put(RIFT, (32, 12))
    put(BRAZIER, (29, 9), (35, 9), (29, 15), (35, 15))
    put(ALTAR, (32, 4)); put(BRAZIER, (30, 4), (34, 4))
    for i, x in enumerate((25, 26, 27, 36, 37, 38)): put(RIBS[i % 2], (x, 3))
    put(IDOL_W, (24, 7), (24, 12)); put(IDOL_E, (39, 7), (39, 12))
    # chapels
    for (cx, a, b) in ((6, IDOL_W, IDOL_E), (57, IDOL_W, IDOL_E)):
        put(POOL, (cx, 29)); put(BRAZIER, (cx - 3, 21), (cx + 3, 21), (cx - 3, 37), (cx + 3, 37))
        put(a, (cx - 5, 24), (cx - 5, 34)); put(b, (cx + 5, 24), (cx + 5, 34))
        put(ALTAR, (cx, 20))
    # the crypt: rows of idols over the tombs
    for x in (51, 54, 60):
        put(IDOL, (x, 50), (x, 60))
    put(GARGOYLE, (50, 48), (62, 48), (50, 62), (62, 62)); put(BRAZIER, (53, 55), (61, 55))
    # the broken terrace: rubble, the storm bites into its open edges
    import random
    rnd = random.Random(401)
    for (x, y) in ((3, 50), (10, 52), (4, 59), (11, 60), (8, 49), (2, 55)):
        put(RUBBLE, (x, y))
    for y in range(48, 63):
        for x in range(1, 14):
            edge = min(x - 1, 62 - y)
            if edge <= 1 and rnd.random() < (0.55 if edge == 0 else 0.2) and abs(x - 6) + abs(y - 56) > 3:
                g[y][x] = VOID; kind[y][x] = 'v'
    # the porch: columns, braziers by the stairs
    put(COLUMN, (22, 46), (41, 46), (22, 54), (41, 54), (22, 61), (41, 61))
    put(POOL, (26, 47), (37, 47)); put(RUBBLE, (21, 50), (42, 58), (33, 46))
    put(BRAZIER, (29, 62), (34, 62)); put(BANNER, (20, 44), (43, 44))

    # walls -> tiles; windows where the wall faces the storm
    isw = lambda x, y: 0 <= x < W and 0 <= y < H and kind[y][x] == 'w'
    isv = lambda x, y: not (0 <= x < W and 0 <= y < H) or kind[y][x] == 'v'
    for y in range(H):
        for x in range(W):
            if kind[y][x] != 'w': continue
            hz = isw(x - 1, y) or isw(x + 1, y)
            vt = isw(x, y - 1) or isw(x, y + 1)
            t = CORNER if (hz and vt) or not (hz or vt) else WALL_H if hz else WALL_V
            outside = isv(x, y - 1) or isv(x, y + 1) if t == WALL_H else isv(x - 1, y) or isv(x + 1, y)
            if t != CORNER and outside and (x * 7 + y * 3) % 5 == 0:
                t = WIN_H if t == WALL_H else WIN_V
            g[y][x] = t
    for (x, y) in ((32, 2), (0 + 23, 9), (40, 9)):           # the Eye of Chaos over the altar and in the apse
        if kind[y][x] == 'w': g[y][x] = EYE
    return g


def design(R):
    from mapgen import Sketch
    m = Sketch(R, W, H)
    g = layout()
    cls = {9: 'wall', 8: 'fort', 14: 'void'}
    for y in range(H):
        for x in range(W):
            m.cls[y][x] = cls.get(R.terr[g[y][x]], 'floor')
            m.fixed[(x, y)] = g[y][x]

    def post(grid):
        for y in range(H):
            grid[y][:] = g[y]
    m.post = post
    return 7, m
