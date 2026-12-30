"""S20 The Confinement - the shrine where Chaos was sealed (2026-12-18, castle tileset 7, original look).
Drawn tile by tile like melody.py and crypt.py; the sanctum with the seal at the top is the original scenario's own
(Part I keeps its original places), everything below it is new.

Story: Garett comes down the stair from Mortimus's catacombs (S19) into the shrine where Chaos was confined.
Ganelon, its keeper, stands at the seal; the guardians' armour the heroes break gets up again (turn 3).

Passport:
  1 the stair from the catacombs (S)  - deploy (27..37, 57..60) in the processional hall: columns, braziers
  2 the guardians' hall (centre)       - the great cross-shaped hall: the nave and transept in blue, a lesser seal in
                                         the crossing, broken guardians along the walls; LARMORs (24,32), (40,32),
                                         (30,46) at its doors
  3 the archive of the keepers (W)     - shelves, desks and banners; LARMOR (8,36)
  4 the armoury of the guard (E)       - racks, tables, banners; LARMOR (56,36)
  5 the two side ways (SW, SE)         - narrow corridors from the stair to the side halls: the way round
  6 the vestibule and the throne (N)   - the keeper's throne before the long corridor between grates; LARMOR (32,24)
  8 the keepers' crypt (NW)            - behind the archive: two rows of tombs, side place (2026-12-30, as 9 and 10)
  9 the forge of the armours (NE)      - behind the armoury: the furnace, unfinished guardians
  10 the burial vaults (SW, SE)        - off the side ways, a pocket to pull a chase into
  7 the sanctum (N, original)          - the seal under the altar, Ganelon (32,12); Chaos rises at (32,6)"""


W = H = 64
VOID, FLOOR, DARK, BLUE, RUG, STAIRS, STEP, CARPET_TOP, CARPET = 3, 13, 23, 29, 18, 11, 34, 36, 41
COLUMN, BRAZIER, NICHE_W, NICHE_E, STATUE, SHELF, CHEST, TABLE, BANNER_W, BANNER, THRONE = 49, 37, 1, 6, 4, 9, 8, 24, 16, 26, 48
SARC = CHEST
CORNER, H_WALL, V_WALL, CAP = 0, 43, 33, 38


def layout(R):
    mi = R.maps[19]                                 # the original scenario 20
    orig = [[mi.g[y * mi.W + x] & 0x7F for x in range(mi.W)] for y in range(mi.H)]
    g = [[VOID] * W for _ in range(H)]
    kind = [['v'] * W for _ in range(H)]       # v void, f floor, w wall, s stamped (the original sanctum)

    for (x0, y0, x1, y1) in ((20, 0, 43, 21), (24, 22, 40, 31)):      # 7 the sanctum, 6 the vestibule
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1): g[y][x] = orig[y][x]; kind[y][x] = 's'

    def room(t, x0, y0, x1, y1):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1): g[y][x] = t; kind[y][x] = 'f'

    def wall(x0, y0, x1, y1):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1): kind[y][x] = 'w'

    def put(t, *cells):
        for (x, y) in cells: g[y][x] = t; kind[y][x] = 'x'

    # floors
    room(DARK, 14, 32, 50, 45)                      # 2 the guardians' hall: dark aisles, checkered bays
    room(FLOOR, 16, 33, 25, 35); room(FLOOR, 39, 33, 48, 35); room(FLOOR, 16, 41, 25, 44); room(FLOOR, 39, 41, 48, 44)
    room(BLUE, 28, 32, 36, 45); room(BLUE, 14, 37, 50, 39)
    room(DARK, 27, 32, 27, 45); room(DARK, 37, 32, 37, 45)
    room(DARK, 2, 29, 12, 47)                       # 3 the archive
    room(FLOOR, 4, 31, 10, 35); room(FLOOR, 4, 41, 10, 45)
    room(DARK, 52, 29, 61, 47)                      # 4 the armoury
    room(FLOOR, 54, 31, 59, 35); room(FLOOR, 54, 41, 59, 45)
    room(FLOOR, 22, 47, 42, 62)                     # 1 the processional hall
    room(DARK, 22, 47, 23, 62); room(DARK, 41, 47, 42, 62)
    room(BLUE, 30, 47, 34, 62); room(FLOOR, 31, 47, 33, 62); room(BLUE, 32, 47, 32, 62)
    room(DARK, 5, 48, 7, 58); room(DARK, 5, 56, 21, 58)      # 5 the side ways
    room(DARK, 57, 48, 59, 58); room(DARK, 43, 56, 59, 58)
    # walls between rooms that touch, with doors
    wall(13, 30, 13, 47); room(BLUE, 13, 37, 13, 39)         # archive | hall: a door on the transept
    wall(51, 30, 51, 47); room(BLUE, 51, 37, 51, 39)         # hall | armoury
    wall(13, 46, 51, 46); room(BLUE, 30, 46, 34, 46)         # hall | processional hall: the great doors
    wall(21, 46, 21, 63); room(DARK, 21, 56, 21, 58)         # side way -> processional hall
    wall(43, 46, 43, 63); room(DARK, 43, 56, 43, 58)
    wall(2, 48, 12, 48); room(DARK, 5, 48, 7, 48)            # archive -> side way
    wall(52, 48, 61, 48); room(DARK, 57, 48, 59, 48)

    # 1 the processional hall: the stair up to the catacombs, columns, braziers
    put(STAIRS, (31, 62), (32, 62), (33, 62))
    for y in (49, 52, 55, 58, 61):
        put(COLUMN, (24, y), (40, y))
    put(BRAZIER, (29, 48), (35, 48), (22, 62), (42, 62))
    put(NICHE_W, (22, 50), (22, 53)); put(NICHE_E, (42, 50), (42, 53))
    # 2 the guardians' hall: columns along the nave, a lesser seal in the crossing, broken guardians on the walls
    for y in (33, 36, 41, 44):
        put(COLUMN, (26, y), (38, y))
    for x in (18, 22, 42, 46):
        put(COLUMN, (x, 35), (x, 41))
    for (x, y) in ((31, 37), (32, 37), (33, 37), (31, 38), (33, 38), (31, 39), (32, 39), (33, 39)): put(RUG, (x, y))
    put(RUG, (32, 38))
    for y in (33, 35, 41, 43): put(NICHE_W, (14, y)); put(NICHE_E, (50, y))
    put(BRAZIER, (14, 45), (50, 45), (27, 38), (37, 38))
    put(STATUE, (20, 33), (44, 33), (20, 44), (44, 44))
    # 3 the archive of the keepers
    for x in range(3, 12, 2): put(SHELF, (x, 29))
    put(CHEST, (4, 29), (8, 29))
    for (x, y) in ((4, 33), (7, 33), (10, 33), (4, 41), (7, 41), (10, 41)): put(TABLE, (x, y))
    put(BANNER, (2, 36), (2, 40)); put(BRAZIER, (2, 31), (12, 31), (2, 45), (12, 45))
    room(BLUE, 3, 37, 12, 39)
    # 4 the armoury of the guard
    for x in range(53, 61, 2): put(CHEST, (x, 29))
    put(SHELF, (54, 29), (58, 29))
    for (x, y) in ((54, 33), (58, 33), (54, 42), (58, 42)): put(TABLE, (x, y))
    put(BANNER, (61, 36), (61, 40)); put(BRAZIER, (52, 31), (61, 31), (52, 45), (61, 45))
    room(BLUE, 52, 37, 60, 39)
    put(STATUE, (60, 33), (60, 43))
    # broken guardians: rubble where the armour fell
    put(27, (15, 34), (49, 42), (21, 44), (43, 34), (29, 43)); put(32, (16, 43), (48, 33))
    # 5 the side ways: a brazier at each bend, a fallen guard, a niche
    put(BRAZIER, (5, 58), (59, 58)); put(27, (12, 57), (50, 56)); put(32, (6, 52))
    put(NICHE_W, (5, 50)); put(NICHE_E, (59, 50))

    # 8 the keepers' crypt (NW): behind the archive, the old keepers lie in two rows round a sealed font
    room(DARK, 2, 8, 14, 27); room(FLOOR, 4, 10, 12, 25); room(BLUE, 7, 8, 9, 28)
    wall(1, 28, 13, 28); room(BLUE, 7, 28, 8, 28)
    for y in (11, 14, 17, 20, 23): put(SARC, (4, y), (12, y))
    for y in (10, 16, 22): put(COLUMN, (6, y), (10, y))
    put(STATUE, (8, 9)); put(BRAZIER, (2, 8), (14, 8), (2, 27), (14, 27)); put(27, (11, 18)); put(32, (5, 24))
    # 9 the forge of the armours (NE): where the guardians were made, half of them never finished
    room(DARK, 48, 8, 61, 27); room(FLOOR, 50, 10, 59, 17); room(FLOOR, 50, 20, 59, 25); room(BLUE, 55, 18, 57, 28)
    wall(51, 28, 62, 28); room(BLUE, 55, 28, 56, 28)
    wall(48, 18, 53, 18); wall(59, 18, 61, 18)
    put(BRAZIER, (53, 9), (54, 9), (55, 9), (48, 8), (61, 8), (48, 27), (61, 27))
    for x in (51, 54, 58): put(STATUE, (x, 13)); put(TABLE, (x, 16))
    put(CHEST, (49, 21), (49, 23)); put(SHELF, (52, 19), (53, 19), (60, 19)); put(27, (52, 22), (59, 14)); put(32, (57, 23))
    # 10 the two burial vaults (SW, SE), off the side ways
    for x0, x1, door in ((9, 20, 8), (44, 55, 56)):
        room(DARK, x0, 49, x1, 54); room(FLOOR, x0 + 2, 50, x1 - 2, 53)
        wall(x0, 48, x1, 48); wall(x0, 55, x1, 55)
        wall(door, 49, door, 54); room(DARK, door, 51, door, 52)
        for x in range(x0 + 2, x1 - 1, 3): put(SARC, (x, 49), (x, 54))
        put(COLUMN, (x0 + 4, 52), (x1 - 4, 52)); put(STATUE, (x1 if door < x0 else x0, 51))
        put(BRAZIER, (x0, 49), (x1, 49), (x0, 54), (x1, 54)); put(27, (x0 + 7, 51))

    # walls round every floor, then each wall cell takes its tile from its wall neighbours
    for y in range(H):
        for x in range(W):
            if kind[y][x] != 'v': continue
            if any(0 <= x + dx < W and 0 <= y + dy < H and kind[y + dy][x + dx] in ('f', 'x')
                   for dx in (-1, 0, 1) for dy in (-1, 0, 1)):
                kind[y][x] = 'w'

    def isw(x, y):
        return 0 <= x < W and 0 <= y < H and (kind[y][x] == 'w' or (kind[y][x] == 's' and g[y][x] in (0, 33, 43, 38, 49, 5, 15, 10)))
    for y in range(H):
        for x in range(W):
            if kind[y][x] != 'w': continue
            l, r, u, d = isw(x - 1, y), isw(x + 1, y), isw(x, y - 1), isw(x, y + 1)
            if (l or r) and (u or d): t = CORNER
            elif l and r: t = H_WALL
            elif u and d: t = V_WALL
            elif l or r: t = CAP
            elif u or d: t = CORNER
            else: t = COLUMN
            g[y][x] = t
    return g


def design(R):
    from mapgen import Sketch
    m = Sketch(R, W, H)
    g = layout(R)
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
