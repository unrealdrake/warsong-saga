"""S3 Night of Knives - Sulras at night (2026-12-19, town tileset 2, drawn tile by tile).

Story: Garett and Baldarov came to Sulras for help; at night Malvese's knives come for Mina, hiding in the church of
the town.  Hold the church: an enemy inside it (28..37 x 14..20) loses the battle.  Torch-bearers come down the west
road on turn 4, more cut-throats climb out of the east canal on turn 6.  Kill Malvese in his guildhall.

Passport:
  1 the church (centre)          - nave, aisles with pews, the altar; Mina (32,17); the door opens on the square
  2 the church square (S)        - paved, the well, the heroes (31,25), (35,25) and Thorne (41,25)
  3 the Duke's palace (W)        - a walled court with the palace, its garden, pond and the guard gate
  4 the north canal and bridges  - the town is cut by the canal: three bridges; the North quarter beyond it, with the
                                   cut-throats in its streets (12,3), (22,1), (46,2)
  5 Malvese's guildhall (NE)     - the traitor's house of the merchants' guild, Malvese (58,4) at his table
  6 the east canal and the docks - the canal turns south; the warehouses and the sewer outlet (62,15) where the
                                   second wave climbs out; the shaman (60,26) on the quay
  7 the west road and the lanes  - the road from the west gate (torch-bearers, (2,30)), houses with yards and gardens,
                                   the shaman (4,26) in the lane behind the palace"""
import random

GRASS, PALE, ROAD, TREE, STONE = 13, 43, 14, 18, 19
FENCE_H, FENCE_V, POST = 44, 39, 34
FLOOR, CARPET, DARK = 45, 47, 46
TABLE, BED, BENCH, PEWS, SHELF, CRATE, PART = 48, 29, 33, 49, 37, 42, 32
BRIDGE_NS, BRIDGE_EW = 23, 24
W, H = 64, 32

UNITS = {(31, 25), (35, 25), (41, 25), (32, 17), (58, 4), (4, 26), (60, 26), (12, 3), (22, 1), (46, 2), (2, 30),
         (62, 15)}


def layout():
    rnd = random.Random(3)
    g = [[GRASS] * W for _ in range(H)]
    fixed = set()

    def put(x, y, t):
        g[y][x] = t; fixed.add((x, y))

    def rect(x0, y0, x1, y1, t):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1): put(x, y, t)

    def house(x0, y0, x1, y1, floor=FLOOR, door=None, church=False):
        """a building: roof corners, walls, its floor; door = (x, width) in the bottom wall, or ('e'|'w', y)"""
        c_top, c_bot = (26, 26) if church else (25, 35)
        side = 31 if church else 30
        rect(x0 + 1, y0 + 1, x1 - 1, y1 - 1, floor)
        for x in range(x0 + 1, x1): put(x, y0, 41 if church else 40); put(x, y1, 41 if church else 40)
        for y in range(y0 + 1, y1): put(x0, y, side); put(x1, y, side)
        put(x0, y0, c_top); put(x1, y0, c_top); put(x0, y1, c_bot); put(x1, y1, c_bot)
        if door and door[0] in ('e', 'w'):
            x = x1 if door[0] == 'e' else x0
            put(x, door[1], floor)
        elif door:
            dx, wd = door
            for x in range(dx, dx + wd): put(x, y1, floor)
            put(dx - 1, y1, 36); put(dx + wd, y1, 36)

    # ---------------------------------------------------------- streets, the canals, the bridges
    rect(0, 7, 49, 8, ROAD)                                    # the canal street (north bank)
    rect(0, 11, 63, 11, ROAD)                                  # the south bank lane
    rect(0, 29, 63, 30, ROAD)                                  # the west road -> the docks
    rect(10, 0, 12, 6, ROAD); rect(21, 0, 23, 6, ROAD); rect(44, 0, 48, 6, ROAD)   # the north quarter's streets
    rect(32, 0, 33, 6, ROAD)
    rect(20, 12, 21, 28, ROAD); rect(42, 12, 43, 28, ROAD)     # the streets either side of the church
    rect(24, 21, 41, 28, PALE)                                 # 2 the church square, paved
    rect(30, 21, 35, 28, ROAD)
    rect(52, 12, 52, 28, ROAD); rect(53, 25, 63, 26, ROAD)     # the docks
    wet = set()
    for x in range(0, 50):
        wet |= {(x, 9), (x, 10)}                               # 4 the north canal
    for y in range(9, 32):
        wet |= {(50, y), (51, y)}                              # 6 the east canal, south to the edge
    for x in range(52, 64):
        wet |= {(x, 17), (x, 18)}                              # the sewer canal to the outlet
    bridges = {}
    for x in (11, 32, 33, 46):
        for y in (9, 10): bridges[(x, y)] = BRIDGE_NS
    for y in (11, 29, 30):
        for x in (50, 51): bridges[(x, y)] = BRIDGE_EW
    for y in (17, 18): bridges[(52, y)] = BRIDGE_NS
    # ---------------------------------------------------------- 1 the church
    house(27, 12, 38, 20, DARK, door=(32, 2), church=True)
    rect(28, 13, 30, 19, FLOOR); rect(35, 13, 37, 19, FLOOR)  # the aisles
    for y in (14, 16, 18):
        put(29, y, PEWS); put(36, y, PEWS)
    rect(32, 13, 33, 13, CARPET); put(31, 13, SHELF); put(34, 13, SHELF)   # the altar steps
    for y in range(14, 20): put(32, y, CARPET); put(33, y, CARPET)
    put(28, 13, CRATE)
    put(33, 23, CRATE)                                         # the well on the square
    # ---------------------------------------------------------- 3 the Duke's palace in its walled court
    for x in range(1, 19): put(x, 12, STONE); put(x, 25, STONE)
    for y in range(12, 26): put(1, y, STONE); put(18, y, STONE)
    for y in (18, 19): put(18, y, ROAD)                        # the guard gate on the east
    put(1, 21, ROAD)                                           # the postern to the west lane
    rect(2, 13, 17, 24, PALE)
    house(3, 14, 14, 20, CARPET, door=(8, 2))
    put(8, 15, TABLE); put(9, 15, TABLE); put(5, 15, BED); put(12, 15, BED)
    put(4, 18, SHELF); put(13, 18, SHELF)
    rect(8, 21, 17, 21, ROAD); rect(17, 18, 17, 20, ROAD); rect(1, 21, 7, 21, ROAD)    # the court path: door, guard gate, postern
    for (x, y) in ((3, 23), (8, 23), (14, 23), (16, 23), (12, 23), (16, 15), (16, 13), (10, 24), (15, 22)): put(x, y, TREE)
    for x in range(4, 7):
        for y in (22, 23): wet.add((x, y))                     # the palace pond
    # ---------------------------------------------------------- 4 the north quarter
    house(1, 1, 8, 5, FLOOR, door=(4, 2))
    put(2, 2, BED); put(7, 2, TABLE); put(2, 4, SHELF)
    house(14, 0, 19, 5, CARPET, door=('w', 3))
    put(18, 1, BED); put(15, 1, TABLE)
    house(25, 1, 30, 5, FLOOR, door=(27, 2))
    put(26, 2, CRATE); put(29, 2, CRATE); put(29, 3, CRATE)  # a store
    house(35, 0, 42, 5, FLOOR, door=(38, 2))
    put(36, 1, TABLE); put(41, 1, BED); put(36, 3, BENCH); put(41, 3, SHELF)
    for x in range(24, 31): put(x, 6, FENCE_H)
    put(31, 6, POST)
    # ---------------------------------------------------------- 5 Malvese's guildhall
    house(53, 0, 62, 7, CARPET, door=(57, 2))
    rect(54, 1, 61, 1, FLOOR)
    put(58, 3, TABLE); put(59, 3, TABLE); put(54, 1, SHELF); put(61, 1, SHELF); put(54, 4, BED); put(61, 5, CRATE)
    rect(49, 0, 52, 6, PALE); rect(56, 8, 59, 8, ROAD)
    for x in range(53, 64):
        if x not in (56, 57, 58, 59): put(x, 9, FENCE_H)
    put(52, 9, POST)
    # ---------------------------------------------------------- the houses round the church
    house(44, 12, 49, 17, FLOOR, door=('w', 15))
    put(48, 13, BED); put(45, 13, TABLE)
    house(44, 20, 49, 26, FLOOR, door=('w', 23))
    put(48, 21, CRATE); put(48, 22, CRATE); put(45, 21, BENCH); put(48, 25, SHELF)
    house(22, 13, 26, 18, CARPET, door=('w', 16))
    put(25, 14, BED); put(23, 14, TABLE)
    # ---------------------------------------------------------- 6 the docks: warehouses, the sewer outlet
    house(54, 12, 60, 15, FLOOR, door=(57, 2))
    for x in (55, 56, 59): put(x, 13, CRATE)
    put(55, 14, CRATE)
    rect(61, 12, 63, 16, PALE); rect(53, 16, 60, 16, PALE)        # the quay by the sewer outlet
    house(54, 19, 62, 24, FLOOR, door=(57, 2))
    for (x, y) in ((55, 20), (56, 20), (60, 20), (61, 20), (55, 22), (61, 22), (61, 23)): put(x, y, CRATE)
    rect(53, 27, 63, 28, PALE)
    # ---------------------------------------------------------- 7 the south-west lanes: houses with yards
    house(10, 26, 16, 28, CARPET, door=(13, 1))
    put(15, 27, BED); put(11, 27, TABLE)
    house(3, 31, 8, 31, FLOOR) if False else None
    for x in range(2, 9): put(x, 31, FENCE_H)
    for (x, y) in ((3, 27), (4, 27), (5, 27), (6, 27), (3, 28), (5, 28), (6, 28)): put(x, y, 28)   # a shed the torch-bearers burned
    for (x, y) in ((25, 22), (40, 22), (25, 27), (40, 27)): put(x, y, TREE)                        # lindens round the square
    house(22, 22, 27, 27, FLOOR, door=('e', 25))
    put(23, 23, CRATE); put(23, 26, SHELF)
    for x in range(17, 20): put(x, 27, FENCE_H)
    for y in (21, 22, 23): put(19, y, FENCE_V)
    for (x, y) in ((17, 23), (16, 28), (8, 30), (38, 31), (40, 31), (44, 31), (62, 31), (60, 30)):
        if (x, y) not in fixed and g[y][x] == GRASS: put(x, y, TREE)
    # gardens and the green between
    for _ in range(120):
        x, y = rnd.randrange(W), rnd.randrange(H)
        if (x, y) not in fixed and (x, y) not in wet and (x, y) not in UNITS and g[y][x] == GRASS:
            g[y][x] = TREE if rnd.random() < 0.55 else PALE
    for (x, y) in bridges: wet.add((x, y))
    return g, wet, bridges, fixed


def design(R):
    from hallkit import sketch
    from vanguard import river9
    g, wet, bridges, fixed = layout()
    river9(g, wet - set(bridges), W, H, keep=set(bridges), block=fixed - set(bridges))
    for p, t in bridges.items(): g[p[1]][p[0]] = t
    for (x, y) in UNITS:
        assert R.terr[g[y][x]] not in (6, 7, 8, 9), ((x, y), g[y][x])
    return 2, sketch(R, g)
