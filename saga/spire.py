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
SHAFT, FLAGS2, PORCH, BASALT2, SHARDS = 14, 24, 19, 11, (20, 21, 22, 9)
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
    for i, x in enumerate((29, 30, 31, 33, 34, 35)): put(RIBS[i % 2], (x, 26))   # a screen of ribs behind the throne
    put(RIBS[1], (32, 26)); put(BRAZIER, (28, 26), (36, 26))
    put(IDOL, (27, 28), (36, 28))
    # columns of the hall
    for x in (18, 22, 26, 37, 41, 45):                   # tall columns: the shaft (14) over the drum (49)
        put(SHAFT, (x, 21), (x, 36)); put(COLUMN, (x, 22), (x, 37))
    put(BANNER, (14, 19), (49, 19), (14, 40), (49, 40))
    # the floor breaks where Chaos pushes up: two fissures open to the storm below, heaps of broken flags
    for (x, y) in ((18, 29), (19, 29), (18, 30), (19, 30), (20, 30), (20, 31), (21, 31),
                   (45, 29), (44, 29), (45, 30), (44, 30), (43, 30), (43, 31), (42, 31)):
        g[y][x] = VOID; kind[y][x] = 'v'
    put(RUBBLE, (17, 26), (17, 27), (18, 26), (46, 25), (46, 26), (45, 25), (40, 20), (41, 20),
        (24, 39), (25, 39), (22, 31), (17, 31), (17, 32), (46, 31), (46, 32), (41, 32), (42, 32))
    put(POOL, (17, 29), (46, 29))
    put(IDOL_W, (14, 24), (14, 35)); put(IDOL_E, (49, 24), (49, 35))
    # the apse
    fill(MOSAIC, 30, 10, 34, 14); put(RIFT, (32, 12))
    put(BRAZIER, (24, 9), (39, 9), (28, 15), (35, 15))
    put(ALTAR, (32, 4)); put(BRAZIER, (31, 4), (33, 4))
    for i, x in enumerate((25, 26, 27, 36, 37, 38)): put(RIBS[i % 2], (x, 3))
    put(IDOL_W, (24, 7), (24, 12)); put(IDOL_E, (39, 7), (39, 12))
    # chapels
    for (cx, a, b) in ((6, IDOL_W, IDOL_E), (57, IDOL_W, IDOL_E)):
        put(POOL, (cx, 29), (cx + 1, 29)); put(BRAZIER, (cx - 1, 20), (cx + 1, 20), (cx - 3, 39), (cx + 3, 39))
        put(a, (cx - 5, 24), (cx - 5, 34)); put(b, (cx + 5, 24), (cx + 5, 34))
        put(ALTAR, (cx, 20))
    # the crypt: rows of idols over the tombs
    for x in (51, 54, 60):
        put(IDOL, (x, 50), (x, 61))
    put(GARGOYLE, (50, 48), (62, 48), (50, 62), (62, 62)); put(BRAZIER, (50, 55), (62, 55))
    # the Lich's tomb inside the crypt: a walled chamber, its north wall broken in
    for y in range(52, 61):
        for x in range(54, 62):
            if x in (54, 61) or y in (52, 60): kind[y][x] = 'w'
    put(RUBBLE, (57, 52), (58, 52)); put(ALTAR, (57, 54)); put(BRAZIER, (56, 54), (58, 54))
    put(IDOL_W, (55, 58)); put(IDOL_E, (60, 58))
    # the broken terrace: rubble, the storm bites into its open edges
    import random
    rnd = random.Random(401)
    for (x, y) in ((3, 50), (4, 50), (10, 52), (10, 53), (11, 52), (4, 59), (5, 59), (11, 60), (12, 60), (8, 49), (9, 49), (2, 55), (2, 54)):
        put(RUBBLE, (x, y))
    for y in range(48, 63):
        for x in range(1, 14):
            edge = min(x - 1, 62 - y)
            if edge <= 1 and rnd.random() < (0.55 if edge == 0 else 0.2) and abs(x - 6) + abs(y - 56) > 3:
                g[y][x] = VOID; kind[y][x] = 'v'
    for y in range(48, 63):                           # no lone holes: a hole is where the edge broke off
        for x in range(1, 14):
            if kind[y][x] == 'v' and sum(kind[y + dy][x + dx] != 'v' for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))
                                         if 0 <= y + dy < H and 0 <= x + dx < W) >= 3:
                g[y][x] = BASALT; kind[y][x] = 'f'
    # the porch: columns, braziers by the stairs
    for x in (22, 41):
        for y in (46, 54, 61): put(SHAFT, (x, y - 1)); put(COLUMN, (x, y))
    put(POOL, (26, 47), (27, 47), (36, 47), (37, 47)); put(RUBBLE, (21, 50), (21, 51), (42, 58), (42, 57), (33, 46), (34, 46))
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
    # floor variety: ember fissures in the hall and crypt flags, cracked basalt, the porch's big worn slabs
    for y in range(H):
        for x in range(W):
            r = ((x * 73 + y * 151 + x * y * 7) % 97) / 97.0
            if g[y][x] == FLAGS:
                if 20 <= x <= 43 and 44 <= y <= 62: g[y][x] = PORCH if r > 0.12 else FLAGS2
                elif r < 0.10: g[y][x] = FLAGS2
            elif g[y][x] == BASALT and r < 0.25: g[y][x] = BASALT2
    # pieces of the Spire hang in the storm: small clusters, well clear of the walls
    from terrain_art import h
    free = lambda x, y: 0 <= x < W and 0 <= y < H and kind[y][x] == 'v' and g[y][x] == VOID and not any(
        0 <= x + dx < W and 0 <= y + dy < H and kind[y + dy][x + dx] != 'v' for dx in range(-2, 3) for dy in range(-2, 3))
    for by in range(0, H, 6):
        for bx in range(0, W, 6):
            if h(bx, by, 404) > 0.45: continue
            x, y = bx + int(h(bx, by, 405) * 5), by + int(h(bx, by, 406) * 5)
            cells = [(x, y), (x + 1, y)] + ([(x, y + 1)] if h(bx, by, 407) > 0.5 else [])
            if all(free(*c) for c in cells):
                for i, (cx, cy) in enumerate(cells): g[cy][cx] = SHARDS[(i + int(h(bx, by, 408) * 4)) % 4]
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
