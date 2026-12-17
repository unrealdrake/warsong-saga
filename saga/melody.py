"""S37 The Last Melody - the inner shrine of Chaos, a marble cathedral (2026-12-17, marble tileset 21 over castle
tileset 7).  Drawn tile by tile like the original castle maps 12 and 19 (one-cell walls, columns, statues in niches,
carpets, braziers), not quilted.

Passport: Calais sings the ritual in the sanctuary; the heroes come in by the great east doors.
  1 the narthex (E)            - deploy (28..30, 19..28), Seraphine (30,16); holy-water fonts, saints in niches
  2 the nave (centre)          - columns, pews, the crimson runner to the sanctuary; the Hollow Knight (19,22) on
                                 the runner, the Dread Knight (24,17) by the doors, the necromancer (15,26)
  3 the sanctuary (W)          - Calais (8,19) in the ritual circle on a blue mosaic, four candelabra, the altar and
                                 the west rose window behind her, choir stalls, the organ in the north wall
  4 the chapter hall (N)       - the bishops (20,9) and (15,15 at its door): an inlaid rosette, saints, banners
  5 the sacristy (NE)          - the golem (28,9) guards the treasures; a side way into the narthex
  6 the baptistery (NW)        - a font on a mosaic floor, a way round from the chapter hall to the sanctuary
  7 the crypt stairs (SW)      - steps down beside the sanctuary, gargoyles"""

# ts7 slots (painted by marble_art)
CORNER, OUT_H, OUT_V, IN_V, IN_H, JOIN = 0, 15, 5, 33, 43, 10
GLASS_H, GLASS_V, ROSE = 17, 7, 2
ORGAN = (28, 38)
CHECK, SLAB, MOSAIC, ROSETTE = 13, 23, 39, 29
CARPET, CARPET_TOP = 41, 36
COLUMN, PEW, NICHE_W, NICHE_E, STATUE = 49, 19, 1, 6, 4
CANDLE, FONT, ALTAR, TABLE, DESK = 37, 31, 8, 9, 24
BANNER, BANNER_W, CIRCLE, STAIRS, THRONE, GARGOYLE = 26, 16, 18, 44, 48, 32
CHANCEL, THRESH, SHAFT = 30, 35, 14        # the raised chancel and the door steps (fort slots), a column's shaft

W = H = 32
DOORS = ((12, 5, 12, 6), (9, 11, 10, 11), (18, 13, 20, 13), (23, 13, 24, 13), (26, 7, 26, 8), (28, 13, 29, 13),
         (26, 19, 26, 23), (26, 27, 26, 28), (12, 18, 12, 23), (12, 28, 12, 29), (31, 20, 31, 23))


def layout():
    g = [[CHECK] * W for _ in range(H)]
    kind = [['f'] * W for _ in range(H)]          # f floor, o outer wall, i inner wall, x fixed prop

    def fill(t, x0, y0, x1, y1):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1): g[y][x] = t; kind[y][x] = 'f'

    def wall(k, x0, y0, x1, y1):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1): kind[y][x] = k

    def put(t, *cells):
        for (x, y) in cells: g[y][x] = t; kind[y][x] = 'x'

    # rooms' floors
    fill(SLAB, 1, 1, 11, 10); fill(MOSAIC, 3, 2, 9, 9)   # baptistery: a mosaic round the font
    fill(SLAB, 13, 1, 25, 12)                     # chapter hall
    fill(SLAB, 27, 1, 30, 12)                     # sacristy
    fill(CHECK, 1, 12, 11, 30)                    # sanctuary
    fill(CHECK, 13, 14, 25, 30)                   # nave
    fill(CHECK, 27, 14, 30, 30)                   # narthex
    # walls
    wall('o', 0, 0, 31, 0); wall('o', 0, 31, 31, 31); wall('o', 0, 0, 0, 31); wall('o', 31, 0, 31, 31)
    wall('i', 0, 11, 12, 11); wall('i', 12, 0, 12, 31); wall('i', 12, 13, 31, 13); wall('i', 26, 0, 26, 31)
    # doors and arches
    fill(MOSAIC, 12, 5, 12, 6)                    # baptistery <-> chapter hall
    fill(CHECK, 9, 11, 10, 11)                    # baptistery <-> sanctuary
    fill(SLAB, 18, 13, 20, 13); fill(SLAB, 23, 13, 24, 13)   # chapter hall <-> nave
    fill(SLAB, 26, 7, 26, 8)                      # chapter hall <-> sacristy
    fill(SLAB, 28, 13, 29, 13)                    # sacristy <-> narthex
    fill(CHECK, 26, 19, 26, 23); fill(CHECK, 26, 27, 26, 28)  # narthex <-> nave: the great inner doors
    fill(CHECK, 12, 18, 12, 23); fill(CHECK, 12, 28, 12, 29)  # nave <-> sanctuary: the choir arch
    fill(CHECK, 31, 20, 31, 23)                   # the great east doors the heroes came by
    # the crimson runner, east doors to the sanctuary
    fill(CARPET_TOP, 11, 21, 31, 21); fill(CARPET, 11, 22, 31, 22)
    # nave: two rows of columns, pews between, saints along the aisles
    for x in (14, 17, 20, 23):
        put(SHAFT, (x, 15), (x, 26)); put(COLUMN, (x, 16), (x, 27))
    for y in (18, 19, 24, 25):
        for x in list(range(14, 19)) + list(range(21, 25)):
            g[y][x] = PEW
    put(CANDLE, (13, 14), (25, 14), (13, 30), (25, 30))
    for x in (15, 19, 22): put(STATUE, (x, 30))   # saints in the south wall niches
    # sanctuary
    fill(MOSAIC, 6, 17, 10, 21)
    put(CIRCLE, (8, 19))                          # Calais's ritual circle
    put(CANDLE, (6, 17), (6, 18), (10, 17), (10, 18), (6, 20), (6, 21), (10, 20), (10, 21))   # tall candle stands
    put(ALTAR, (3, 19)); put(CANDLE, (3, 18), (3, 20))
    put(ROSE, (0, 19))                            # the west rose window behind the altar
    for x in range(2, 10):
        for y in (14, 24): g[y][x] = PEW         # choir stalls
    for i, x in enumerate(range(2, 8)): put(ORGAN[i % 2], (x, 11))   # the organ in the north wall
    put(BANNER, (1, 12), (11, 12))
    put(NICHE_W, (1, 15), (1, 23)); put(NICHE_E, (11, 15), (11, 25))
    fill(SLAB, 1, 27, 5, 30); put(STAIRS, (2, 29), (3, 29)); put(GARGOYLE, (1, 27), (1, 30))   # the crypt stairs
    # chapter hall
    put(ROSETTE, (19, 7))
    for x in (15, 23): put(SHAFT, (x, 3), (x, 9)); put(COLUMN, (x, 4), (x, 10))
    put(NICHE_W, (13, 3), (13, 9)); put(NICHE_E, (25, 3), (25, 10))
    put(BANNER, (16, 1), (22, 1)); put(THRONE, (19, 1)); put(CANDLE, (18, 1), (20, 1))
    # sacristy: the treasures
    put(ALTAR, (28, 1), (29, 1)); put(TABLE, (27, 4), (30, 4)); put(DESK, (29, 11))
    put(BANNER, (27, 1), (30, 1))
    # baptistery
    put(FONT, (6, 5)); put(CANDLE, (5, 5), (7, 5))
    put(NICHE_W, (1, 4)); put(NICHE_E, (11, 3))
    # narthex: holy-water fonts by the doors, saints
    put(FONT, (27, 17), (28, 30)); put(NICHE_E, (30, 15)); put(NICHE_E, (30, 30))
    put(BANNER, (27, 14), (30, 14))
    # glass in the outer walls
    glass_h = [(x, 0) for x in (3, 5, 7, 9, 15, 17, 21, 23, 28)] + [(x, 31) for x in (3, 5, 7, 9, 16, 19, 22, 28)]
    glass_v = [(0, y) for y in (3, 7, 14, 24)] + [(31, y) for y in (4, 9, 16, 27)]

    # resolve walls into tiles
    def isw(x, y):
        return 0 <= x < W and 0 <= y < H and kind[y][x] in ('o', 'i')
    for y in range(H):
        for x in range(W):
            k = kind[y][x]
            if k not in ('o', 'i'): continue
            hz = isw(x - 1, y) or isw(x + 1, y)
            vt = isw(x, y - 1) or isw(x, y + 1)
            if k == 'o':
                t = CORNER if (hz and vt and (x in (0, 31)) and (y in (0, 31))) else OUT_H if y in (0, 31) else OUT_V
                if (x in (0, 31)) and (y in (0, 31)): t = CORNER
                elif hz and vt: t = CORNER if (isw(x - 1, y) + isw(x + 1, y) + isw(x, y - 1) + isw(x, y + 1)) >= 3 else t
            else:
                n = isw(x - 1, y) + isw(x + 1, y) + isw(x, y - 1) + isw(x, y + 1)
                t = JOIN if (hz and vt) or n <= 1 else IN_H if hz else IN_V
            if g[y][x] not in (ROSE,) and kind[y][x] != 'x': g[y][x] = t
    for p in glass_h: g[p[1]][p[0]] = GLASS_H
    for p in glass_v: g[p[1]][p[0]] = GLASS_V
    put(ROSE, (0, 19))
    for x, y in ((x, 11) for x in range(2, 8)): pass
    for i, x in enumerate(range(2, 8)): g[11][x] = ORGAN[i % 2]
    # the chancel is raised: its checkered floor becomes the dais slabs (Calais holds the high ground)
    for y in range(12, 27):
        for x in range(1, 12):
            if g[y][x] == CHECK: g[y][x] = CHANCEL
    # marble steps in every doorway: each room is a hall of its own
    for (x0, y0, x1, y1) in DOORS:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1): g[y][x] = THRESH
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
