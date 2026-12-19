"""S23 The Princess of Dalsis - the market town of Mirel (2026-12-19 draft, town tileset 2, 64x32, tile by tile).

Story: Vesna found shelter in Mirel, a border market town between two woods.  At night the Herald's knives come
for her from both woods - Malvese and a wizard from the east, a knight and a fighter from the west, Vorn from the
south-east road; on turn 4 the town guard (23,22) turns his coat; moon priests come out of the woods later.
The heroes are scattered in the streets where they slept.

Passport:
  1 the market square        - paved, stalls and crates, the well; Vesna (31,15) by the fountain
  2 the inn of the Two Woods - a long house north of the square with tables and beds (the heroes' lodging)
  3 the canal                - cut north-south through the town, three bridges, the warehouses on the east quay
  4 the streets              - the main street west-east through both gates, the lanes, houses with yards; the
                               guard post by the south lane (23,22)
  5 the palisade             - the town fence with the west and east gates
  6 the woods                - the west grove (the knight (5,17), the fighter (6,10)), the east grove (Malvese
                               (55,10), the wizard (58,16)); the south-east road and Vorn's camp (58,25)"""
from townkit import Town, GRASS, PALE, ROAD, TREE, STONE, FLOOR, CARPET, DARK, TABLE, BED, BENCH, PEWS, SHELF, \
    CRATE, FENCE_H, FENCE_V, POST, BRIDGE_NS, BRIDGE_EW

W, H = 64, 32
UNITS = {(20, 13), (24, 15), (33, 10), (41, 13), (39, 21), (45, 19), (31, 15), (23, 22), (55, 10), (5, 17),
         (58, 16), (6, 10), (58, 25), (5, 23), (55, 21)}


def design(R):
    t = Town(W, H, seed=23)
    put, rect, house = t.put, t.rect, t.house
    rnd = t.rnd
    # 6 the woods
    for y in range(H):
        for x in range(W):
            if x < 12 or x > 51:
                if rnd.random() < 0.72: t.g[y][x] = TREE
    rect(0, 15, 63, 16, ROAD)                                                # the main street
    # 5 the palisade x12..51, y1..30
    x0, y0, x1, y1 = 12, 1, 51, 30
    gates = {(x0, 15), (x0, 16), (x1, 15), (x1, 16), (22, y1), (23, y1)}
    for x in range(x0, x1 + 1):
        for y in (y0, y1):
            if (x, y) not in gates and not 36 <= x <= 37: put(x, y, POST if x in (x0, x1) else FENCE_H)
    for y in range(y0 + 1, y1):
        for x in (x0, x1):
            if (x, y) not in gates: put(x, y, FENCE_V)
    for p in ((x0, 14), (x0, 17), (x1, 14), (x1, 17), (21, y1), (24, y1), (35, y0), (38, y0), (35, y1), (38, y1)):
        put(*p, POST)
    # 3 the canal x36..37, bridges on the main street and two lanes
    for y in range(H):
        t.water([(36, y), (37, y)])
    t.bridge([(36, 15), (37, 15), (36, 16), (37, 16)], BRIDGE_EW)
    t.bridge([(36, 6), (37, 6)], BRIDGE_EW); t.bridge([(36, 25), (37, 25)], BRIDGE_EW)
    rect(22, 6, 50, 6, ROAD); rect(13, 25, 50, 25, ROAD); rect(22, 2, 22, 29, ROAD); rect(22, 30, 23, 31, ROAD)
    rect(44, 2, 44, 29, ROAD); rect(23, 2, 23, 29, ROAD)
    # 1 the market square x25..34 y11..20
    rect(25, 11, 34, 20, FLOOR); rect(25, 15, 34, 16, ROAD)
    put(30, 13, CRATE)                                                       # the well
    for (x, y) in ((26, 12), (28, 12), (32, 12), (34, 12), (26, 19), (28, 19), (32, 19), (34, 19)): put(x, y, TABLE)
    for (x, y) in ((26, 14), (34, 14), (26, 17), (34, 17)): put(x, y, BENCH)
    for (x, y) in ((25, 11), (25, 20), (33, 17)): put(x, y, CRATE)
    # 2 the inn of the Two Woods
    house(24, 2, 34, 9, FLOOR, door=(28, 3))
    for (x, y) in ((26, 4), (28, 4), (30, 4), (32, 4)): put(x, y, TABLE)
    for x in (25, 27, 29, 31, 33): put(x, 3, BED)
    put(33, 7, SHELF); put(25, 7, CRATE)
    rect(28, 10, 30, 10, ROAD)
    # 4 houses: west quarter
    for (a, b, c, d, fl, dr) in ((13, 2, 20, 7, FLOOR, (16, 2)), (13, 9, 19, 13, CARPET, ('e', 11)),
                                 (13, 18, 20, 23, FLOOR, ('e', 20)), (13, 26, 20, 29, DARK, ('e', 27)),
                                 (25, 22, 30, 28, FLOOR, ('w', 24)), (31, 22, 34, 28, CARPET, ('w', 26)),
                                 # east of the canal: warehouses on the quay, houses
                                 (39, 2, 43, 5, FLOOR, ('w', 4)), (39, 8, 43, 12, FLOOR, ('w', 10)),
                                 (45, 2, 50, 6, CARPET, ('w', 4)), (45, 8, 50, 13, FLOOR, ('w', 11)),
                                 (46, 18, 50, 23, FLOOR, ('w', 21)), (45, 26, 50, 29, DARK, ('w', 27)),
                                 (39, 26, 43, 29, FLOOR, ('e', 27))):
        house(a, b, c, d, fl, door=dr)
        put(a + 1, b + 1, BED if (a + b) % 2 else SHELF); put(c - 1, b + 1, TABLE)
    for (x, y) in ((40, 18), (41, 18), (40, 19), (41, 19), (42, 18)): put(x, y, CRATE)   # barrels on the quay
    rect(38, 17, 43, 17, PALE) if False else None
    for (x, y) in ((24, 21), (23, 21)): put(x, y, 34)                       # the guard post's gate
    put(24, 22, FENCE_V); put(24, 23, FENCE_V); put(24, 24, 34)
    for x in range(14, 21): put(x, 17, FENCE_H)                              # yard fences
    for x in range(46, 50): put(x, 17, FENCE_H)
    # 6 Vorn's camp on the south-east road; the Herald's men in the groves
    rect(52, 25, 63, 25, ROAD); rect(51, 25, 51, 25, ROAD)
    put(51, 25, ROAD)
    rect(55, 23, 61, 28, PALE)
    for (x, y) in ((56, 24), (60, 24), (56, 27), (60, 27)): put(x, y, 28)
    rect(4, 9, 8, 11, PALE); rect(3, 16, 7, 18, PALE); rect(53, 9, 57, 11, PALE); rect(56, 15, 60, 17, PALE)
    rect(2, 22, 6, 24, PALE); rect(53, 20, 57, 22, PALE)
    for y in range(H):
        for x in range(W):
            if (x, y) not in t.fixed and (x, y) not in t.wet and 12 < x < 51 and t.g[y][x] == GRASS \
                    and rnd.random() < 0.12:
                t.g[y][x] = TREE
    for (x, y) in UNITS:
        if (x, y) not in t.fixed and t.g[y][x] == TREE: t.g[y][x] = GRASS
    return 2, t.finish(R, UNITS)
