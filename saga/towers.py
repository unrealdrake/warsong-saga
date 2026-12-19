"""S12 The Twin Towers - Pythion's last stand (2026-12-18, castle tileset 7, original look; drawn tile by tile).

Story: the Emperor's two towers stand over a chasm.  The heroes break in at the foot of both; the towers are joined by
a lower gallery and a high bridge, and on turn 4 Pythion orders the gallery closed.  Each tower is three storeys:
the stairs between them are rows of steps the player climbs.

Passport:
  W1 the west gate hall (y23..30)  - deploy (4..10, 25..27): columns along the south wall, the gate
  W2 the barracks (y13..21)        - the wizard (5,14), the knight (10,18): bunks, tables, racks; the gallery door
  W3 the gatehouse (y1..11)        - Hadrian (8,4) holds the high bridge: braziers, banners, grates
  E1 the east store (y25..30)      - deploy (20..26, 25..27): chests and casks
  E2 the guard hall (y16..23)      - the knights (21,20), (27,20): columns; the lower gallery comes in from the west
  E3 the imperial chapel (y9..14)  - the archmage (22,12) and the bishop (27,12) by the altar rug and the library
  E4 the throne room (y1..7)       - Pythion (24,4) on the red carpet before his throne; the high bridge comes in
  the chasm (x14..17)              - black between the towers, crossed by the gallery (y19..20) and the bridge (y6..7)"""
from hallkit import Hall, sketch, FLOOR, DARK, BLUE, RUG, STAIRS, STEP, CARPET_TOP, CARPET, COLUMN, BRAZIER, \
    NICHE_W, NICHE_E, STATUE, SHELF, CHEST, TABLE, BANNER_W, BANNER, THRONE, GRATE, BLUE_H, RUBBLE, WELL, CHAIRS

BROWN, LONG_STAIRS = 39, 44


def layout(ruined=False):
    m = Hall(32, 32)
    # ---- the west tower
    m.room(FLOOR, 1, 23, 12, 30)                    # W1 the gate hall
    m.room(BLUE, 1, 23, 1, 30); m.room(BLUE, 12, 23, 12, 30)
    m.room(LONG_STAIRS, 1, 22, 12, 22)              # the stair up
    m.room(BROWN, 1, 12, 12, 21)                    # W2 the barracks
    m.room(STAIRS, 1, 11, 12, 11)
    m.room(DARK, 1, 1, 12, 10)                      # W3 the gatehouse
    m.room(BLUE, 3, 4, 10, 8)
    # ---- the east tower
    m.room(BROWN, 19, 25, 30, 30)                   # E1 the store
    m.room(LONG_STAIRS, 19, 24, 30, 24)
    m.room(FLOOR, 19, 16, 30, 23)                   # E2 the guard hall
    m.room(BLUE, 19, 16, 19, 23); m.room(BLUE, 30, 16, 30, 23)
    m.room(STEP, 19, 15, 30, 15)
    m.room(BLUE, 19, 9, 30, 14)                     # E3 the chapel
    m.room(STEP, 19, 8, 30, 8)
    m.room(BLUE, 19, 1, 30, 7)                      # E4 the throne room
    m.room(CARPET, 23, 1, 25, 23); m.put(CARPET_TOP, (23, 8), (24, 8), (25, 8), (23, 15), (24, 15), (25, 15))
    # ---- the chasm, the gallery and the bridge
    m.room(DARK, 13, 19, 18, 20)                    # the lower gallery
    m.room(CARPET, 13, 6, 18, 7)                    # the high bridge, carpeted for the Emperor

    # W1 the gate hall: columns along the south wall, braziers, statues by the stair
    for x in (3, 5, 7, 9): m.put(COLUMN, (x, 30))
    m.put(BRAZIER, (1, 23), (12, 23)); m.put(STATUE, (3, 24), (10, 24))
    m.put(NICHE_W, (1, 26), (1, 28)); m.put(NICHE_E, (12, 26), (12, 28))
    # W2 the barracks: bunks (chairs) and tables, racks along the north wall
    for y in (14, 17, 20):
        m.put(CHAIRS, (2, y), (3, y)); m.put(TABLE, (8, y))
    for x in (2, 4, 7, 9, 11): m.put(SHELF, (x, 12))
    m.put(CHEST, (12, 13), (12, 16)); m.put(BRAZIER, (1, 21)); m.put(RUBBLE, (6, 18))
    # W3 the gatehouse: braziers round the blue floor, banners, a well
    m.put(BRAZIER, (3, 3), (10, 3), (3, 9), (10, 9)); m.put(WELL, (2, 6))
    m.put(STATUE, (12, 4), (12, 9))
    # E1 the store: chests and casks
    for x in (21, 22, 27, 28): m.put(CHEST, (x, 30))
    m.put(SHELF, (30, 26), (30, 28)); m.put(TABLE, (21, 29)); m.put(RUBBLE, (28, 28))
    # E2 the guard hall: two rows of columns either side of the carpet
    for y in (17, 22):
        m.put(COLUMN, (21, y), (27, y))
    m.put(BRAZIER, (20, 16), (29, 16), (20, 23), (29, 23))
    m.put(NICHE_E, (30, 18), (30, 21))
    # E3 the chapel: the altar rug, the library, the font
    for (x, y) in ((20, 10), (20, 11), (21, 10)): m.put(RUG, (x, y))
    for x in (27, 28, 29): m.put(SHELF, (x, 9))
    m.put(WELL, (20, 13)); m.put(BRAZIER, (22, 9), (26, 9), (22, 14), (26, 14))
    m.put(NICHE_E, (30, 11), (30, 13))
    # E4 the throne room: the throne on the carpet, banners, braziers, statues
    m.put(THRONE, (24, 1))
    m.put(BRAZIER, (22, 1), (26, 1), (20, 4), (29, 4))
    m.put(STATUE, (20, 2), (29, 2))
    m.put(NICHE_W, (19, 3)); m.put(NICHE_E, (30, 3), (30, 6))
    if ruined: _ruin(m)
    # the towers are round-shouldered: their corners are chamfered
    # (the bottom corners stay square: chamfered from below, the corner pieces read as broken wall stubs)
    for (cx, cy, sx, sy) in ((1, 1, 1, 1), (12, 1, -1, 1), (19, 1, 1, 1), (30, 1, -1, 1)):
        for (dx, dy) in ((0, 0), (1, 0), (0, 1)):
            x, y = cx + sx * dx, cy + sy * dy
            m.g[y][x] = 3; m.kind[y][x] = 'v'
    g = m.finish()
    # banners on the north walls, grates in the chasm walls
    for x in (21, 27): g[0][x] = BANNER_W
    for x in (4, 6, 9): g[0][x] = BANNER_W
    return g


def _ruin(m):
    """S33: the same towers a year later, after Pythion's fall - the gallery has fallen into the chasm and its rubble
    piled up into a causeway lower down; the fires are out, the furniture smashed, the throne stands empty"""
    import random
    rnd = random.Random(33)
    for y in (19, 20):                              # the gallery is gone: only its stubs at the doors
        for x in range(14, 18): m.g[y][x] = 3; m.kind[y][x] = 'v'
    m.room(RUBBLE, 13, 22, 18, 24)                  # the rubble causeway, Hadrian's post (14,23)
    m.put(2 * 16, (15, 22), (17, 24))
    for y in range(len(m.g)):
        for x in range(len(m.g[0])):
            t = m.g[y][x]
            if t == BRAZIER: m.g[y][x] = RUBBLE if rnd.random() < 0.6 else BRAZIER        # most fires are out
            elif t in (TABLE, CHAIRS, SHELF, CHEST) and rnd.random() < 0.5: m.g[y][x] = 32   # smashed furniture
            elif m.kind[y][x] == 'f' and t in (FLOOR, BLUE, BROWN, DARK) and rnd.random() < 0.03: m.g[y][x] = RUBBLE
    for (x, y) in ((24, 1), (24, 4)): m.g[y][x] = CARPET if (x, y) == (24, 4) else THRONE
    m.room(DARK, 23, 9, 25, 14)                     # the chapel carpet was burned away: the Lich's chapel is dark
    m.put(RUG, (25, 11)); m.put(WELL, (20, 13))


def design(R, ruined=False):
    return 7, sketch(R, layout(ruined))
