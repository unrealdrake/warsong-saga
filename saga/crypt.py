"""S19 The Elusive Knight - the catacombs under Seneferia (2026-12-18, crypt tileset 26 over castle tileset 7).
Drawn tile by tile like melody.py, not quilted.

Story: under the sand-swallowed ruins (S18) lies a labyrinth of shrines where Baltia buried the soldiers Alfador left
behind twenty years ago.  Mortimus, the Elusive Knight, has made it his court and raises them; when he falls, a stair
behind his throne leads down to the Confinement (S20).

Passport (9 halls, each with a role):
  1 the broken vault (NW)      - deploy (3..9, 3..8): the heroes climb down the stair from the ruins; sand poured in
                                 through the fallen vault, rubble, two dead soldiers in the dust
  2 the hall of the fallen (N) - the wizard (20,3) among rows of sarcophagi of Baltian knights, torn blue banners
  3 the knights' tombs (NE)    - broken-open sarcophagi: the dead knights rise here on turn 4 (29,2)
  4 the gallery of guardians (W)- stone knights on plinths between columns, the long way round to the south
  5 Mortimus's court (centre)  - Mortimus (17,16) in his green soul-fire circle on a black dais, four braziers,
                                 the bone throne and the stair down behind it; four doors, all guarded
  6 the colonnade (E)          - the lord (27,14) between two rows of columns, ossuary walls of skulls
  7 the ossuary (SW)           - the wizard (4,26) among bone heaps and a bone pit; the dead rise here too (2,29)
  8 the embalmers' hall (S)    - the lord (15,27) by embalming slabs and canopic urns
  9 the captain's tomb (SE)    - the Grave Lord (26,26) by the great sarcophagus of the Baltian captain"""

import crypt_art as A

CORNER, OUT_H, OUT_V, IN_V, IN_H, JOIN = 0, 15, 5, 33, 43, 10
FLOOR, DUST, SLAB, BONES, SAND, SAND_EDGE = A.FLOOR, A.DUST, A.SLAB, A.BONES, A.SAND_DRIFT, A.SAND_EDGE
CIRCLE, SARC, SARC_OPEN, OSS_V, OSS_H = A.CIRCLE, A.SARC, A.SARC_OPEN, A.OSS_V, A.OSS_H
FIRE, PIT, EMBALM, THRONE = A.FIRE, A.PIT, A.EMBALM, A.THRONE
STATUE, URNS, SKELETON = 4, 1, 6
BANNER_H, BANNER = 16, 26
DAIS, THRESH, SHAFT, COLUMN = A.DAIS, A.THRESH, A.SHAFT, 49
STAIRS_UP, STAIRS_DOWN = 11, 44
RUBBLE, RUBBLE2 = 27, 32

W = H = 32


def layout():
    g = [[FLOOR] * W for _ in range(H)]
    kind = [['f'] * W for _ in range(H)]          # f floor, o outer wall, i inner wall, x fixed prop, v void

    def fill(t, x0, y0, x1, y1):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1): g[y][x] = t; kind[y][x] = 'f'

    def wall(k, x0, y0, x1, y1):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1): kind[y][x] = k

    def put(t, *cells):
        for (x, y) in cells: g[y][x] = t; kind[y][x] = 'x'

    def block(x0, y0, x1, y1):
        """solid rock left between the halls: walls round it, earth inside"""
        wall('i', x0, y0, x1, y0); wall('i', x0, y1, x1, y1); wall('i', x0, y0, x0, y1); wall('i', x1, y0, x1, y1)
        for y in range(y0 + 1, y1):
            for x in range(x0 + 1, x1): g[y][x] = 3; kind[y][x] = 'v'

    def void(x0, y0, x1, y1):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1): g[y][x] = 3; kind[y][x] = 'v'

    # floors
    fill(FLOOR, 1, 1, 10, 9)                       # 1 the broken vault
    fill(DUST, 12, 1, 22, 8)                       # 2 the hall of the fallen
    fill(DUST, 24, 1, 30, 8)                       # 3 the knights' tombs
    fill(FLOOR, 1, 11, 10, 19)                     # 4 gallery
    fill(FLOOR, 12, 10, 22, 21)                    # 5 the court
    fill(FLOOR, 24, 10, 30, 20)                    # 6 colonnade
    fill(DUST, 1, 21, 10, 30)                      # 7 ossuary
    fill(FLOOR, 12, 23, 22, 30)                    # 8 embalmers
    fill(SLAB, 24, 22, 30, 30)                     # 9 captain's tomb
    # walls: the outer ring and irregular inner walls (the halls were dug at different times)
    wall('o', 0, 0, 31, 0); wall('o', 0, 31, 31, 31); wall('o', 0, 0, 0, 31); wall('o', 31, 0, 31, 31)
    wall('i', 0, 10, 11, 10); wall('i', 11, 0, 11, 31); wall('i', 11, 9, 31, 9); wall('i', 23, 0, 23, 21)
    wall('i', 23, 21, 31, 21); wall('i', 0, 20, 11, 20); wall('i', 11, 22, 23, 22); wall('i', 23, 21, 23, 31)
    # a collapsed corner beyond the vault: earth (void) behind broken walls
    void(28, 28, 31, 31); wall('o', 27, 27, 31, 27); wall('o', 27, 27, 27, 31)
    fill(SLAB, 24, 22, 26, 30); fill(SLAB, 27, 22, 30, 26)
    # rock left standing: the gallery is a long hall with a passage east, the ossuary a rough cave, the vault caved in
    block(7, 11, 11, 14); block(7, 17, 11, 20)
    block(8, 28, 11, 31); block(0, 21, 2, 24)
    block(20, 27, 23, 31)
    # doors (thresholds below)
    doors = [(5, 10, 6, 10),     # vault -> gallery
             (11, 4, 11, 5),     # vault -> hall of the fallen
             (23, 5, 23, 6),     # hall -> knights' tombs
             (16, 9, 18, 9),     # hall -> court (the great doors)
             (27, 9, 28, 9),     # tombs -> colonnade
             (11, 15, 11, 16),   # gallery -> court
             (23, 15, 23, 16),   # colonnade -> court
             (3, 20, 4, 20),     # gallery -> ossuary
             (17, 22, 17, 22),   # court -> embalmers (a narrow door behind the dais)
             (11, 26, 11, 27),   # ossuary -> embalmers
             (23, 25, 23, 26),   # embalmers -> captain's tomb
             (27, 21, 28, 21)]   # colonnade -> captain's tomb
    for (x0, y0, x1, y1) in doors: fill(THRESH, x0, y0, x1, y1)

    # 1 the broken vault: the stair up to the ruins, sand from the fallen vault, rubble, the dead in the dust
    put(STAIRS_UP, (1, 1), (2, 1))
    fill(SAND, 5, 1, 8, 1); fill(SAND, 4, 2, 9, 2); g[2][4] = SAND_EDGE; g[2][9] = SAND_EDGE
    for x in (5, 6, 7, 8): g[1][x] = SAND
    put(RUBBLE, (4, 1), (9, 1), (10, 2)); put(RUBBLE2, (10, 1))
    put(SKELETON, (1, 5), (10, 8)); put(URNS, (1, 9))
    g[4][5] = DUST; g[5][7] = DUST; g[7][2] = DUST

    # 2 the hall of the fallen: rows of sarcophagi, banners on the north wall
    for x in (13, 15, 17):
        put(SARC, (x, 2)); put(SARC, (x, 6))
    put(SARC, (19, 6)); put(SARC, (21, 6))
    put(FIRE, (12, 1)); put(FIRE, (22, 8))
    for x in (12, 14, 16, 18, 20, 22): g[4][x] = SLAB
    # 3 the knights' tombs: broken open, the risen walk from here
    put(SARC_OPEN, (25, 2), (27, 2), (25, 5), (27, 5), (29, 5))
    put(SKELETON, (24, 8)); put(FIRE, (30, 8))
    g[3][29] = BONES; g[1][28] = BONES

    # 4 the gallery of guardians: stone knights on plinths between columns
    for y in (12, 16):
        put(SHAFT, (5, y - 1 + 1)); put(COLUMN, (5, y + 1))
    put(STATUE, (1, 12), (1, 15), (1, 18))
    put(FIRE, (6, 19), (10, 15))
    g[19][6] = DUST; g[11][3] = DUST

    # 5 Mortimus's court: the dais and the circle, four braziers, the throne and the stair down
    fill(DAIS, 15, 14, 19, 18); put(CIRCLE, (17, 16)); kind[16][17] = 'x'
    put(THRONE, (17, 11)); put(STAIRS_DOWN, (16, 10), (18, 10))
    put(FIRE, (13, 12), (21, 12), (13, 20), (21, 20))
    for x in (12, 22):
        put(SHAFT, (x, 13)); put(COLUMN, (x, 14))
        put(SHAFT, (x, 18)); put(COLUMN, (x, 19))
    for (x, y) in ((14, 15), (20, 17), (16, 19), (18, 13)): g[y][x] = BONES
    put(SKELETON, (20, 15)); put(SKELETON, (14, 18))

    # 6 the colonnade: two rows of columns, skulls in the walls
    for x in (25, 29):
        for y in (11, 15, 19):
            put(SHAFT, (x, y - 1 + 0) if y > 11 else (x, 10)); put(COLUMN, (x, y))
    put(FIRE, (30, 13)); put(STATUE, (30, 17))

    # 7 the ossuary: bone heaps, the bone pit, skull walls
    fill(BONES, 1, 27, 4, 30); fill(BONES, 7, 22, 10, 23)
    put(PIT, (7, 27)); put(URNS, (7, 30)); put(SKELETON, (9, 25)); put(FIRE, (6, 21))
    g[29][2] = BONES

    # 8 the embalmers' hall: slabs, urns, coffins
    put(EMBALM, (13, 24), (19, 24), (21, 24), (17, 29), (19, 29))
    put(URNS, (12, 30), (22, 25), (14, 30))
    put(FIRE, (12, 23))
    for x in (16, 17, 18): g[23][x] = DUST

    # 9 the captain's tomb: the great sarcophagus on a slab floor, banners, braziers
    put(SARC, (29, 23), (30, 23)); put(FIRE, (28, 22), (24, 30)); put(STATUE, (30, 25))
    put(SKELETON, (24, 23))

    # resolve the walls into tiles; ossuary skulls and banners in some inner walls
    def isw(x, y):
        return 0 <= x < W and 0 <= y < H and kind[y][x] in ('o', 'i')
    for y in range(H):
        for x in range(W):
            k = kind[y][x]
            if k not in ('o', 'i'): continue
            hz = isw(x - 1, y) or isw(x + 1, y)
            vt = isw(x, y - 1) or isw(x, y + 1)
            n = isw(x - 1, y) + isw(x + 1, y) + isw(x, y - 1) + isw(x, y + 1)
            if k == 'o':
                t = CORNER if (hz and vt) else OUT_H if hz else OUT_V
            else:
                t = JOIN if (hz and vt) or n <= 1 else IN_H if hz else IN_V
            g[y][x] = t
    oss = [(x, 20) for x in (1, 2, 6, 7, 8, 9)] + [(11, y) for y in (23, 24, 28, 29, 30)] + \
          [(x, 9) for x in (25, 26, 29, 30)] + [(31, y) for y in (11, 12, 14, 16, 18, 19)] + [(x, 31) for x in (2, 3, 5, 6, 8)]
    for (x, y) in oss:
        if g[y][x] in (OUT_H, IN_H): g[y][x] = OSS_H
        elif g[y][x] in (OUT_V, IN_V): g[y][x] = OSS_V
    for (x, y) in ((14, 0), (16, 0), (18, 0), (20, 0)): g[y][x] = BANNER_H
    for (x, y) in ((15, 9), (19, 9), (14, 22), (20, 22)): g[y][x] = BANNER_H
    return g


def design(R):
    from mapgen import Sketch
    m = Sketch(R, W, H)
    g = layout()
    cls = {9: 'wall', 8: 'fort', 14: 'void'}
    for y in range(H):
        for x in range(W):
            t = R.terr[g[y][x]]
            m.cls[y][x] = cls.get(t, 'floor')
            m.fixed[(x, y)] = g[y][x]

    def post(grid):
        for y in range(H):
            grid[y][:] = g[y]
    m.post = post
    return 7, m
