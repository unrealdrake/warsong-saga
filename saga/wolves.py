"""S14 The Wolf Pack - the village in the forest (2026-12-19 draft, town tileset 2, 64x32, drawn tile by tile).

Story: on the road north the heroes stop in a woodland village behind a palisade.  At dusk the pack comes out of the
forest from every side - from the moon glade in the west where its leader waits (4,16), and from the four corners on
turn 2.  At moonrise (turn 8) the leaders shed their wolf skins - the Herald's moon priests - and the bitten turn
into chimeras.  Two villagers fight beside the heroes.

Passport:
  1 the village (centre)     - the palisade ring with four gates; nine houses round the green with the well; the
                               headman's hall; the heroes in the lanes (28..36, 12..20), the villagers (25,14), (38,18)
  2 the mill (NE)            - the brook from the north edge, the millpond and the mill house outside the east gate
  3 the moon glade (W)       - a round clearing in the old wood, the moon pool, the burned altar of the priests;
                               the pack leader (4,16)
  4 the forest               - dense wood all round, the wolves' trails from the corners (6,4), (6,28), (58,4),
                               (58,28), (60,16); the woodcutters' clearing (SW), the hunters' lodge (SE)"""
from townkit import Town, GRASS, PALE, ROAD, TREE, STONE, FLOOR, CARPET, DARK, TABLE, BED, BENCH, SHELF, CRATE, \
    FENCE_H, FENCE_V, POST, BRIDGE_NS, BRIDGE_EW

W, H = 64, 32
UNITS = {(28, 12), (32, 12), (36, 12), (28, 20), (32, 20), (36, 20), (25, 14), (38, 18), (4, 16), (6, 4), (6, 28),
         (58, 4), (58, 28), (60, 16)}


def design(R):
    t = Town(W, H, ground=TREE, seed=14)
    put, rect, house = t.put, t.rect, t.house
    rnd = t.rnd
    # 4 the forest: open glades scattered in it
    for _ in range(140):
        x, y = rnd.randrange(W), rnd.randrange(H)
        t.g[y][x] = GRASS if rnd.random() < 0.7 else PALE
    # 1 the village: a clearing, the palisade x19..45 y4..27
    for y in range(3, 29):
        for x in range(17, 48):
            if ((x - 32) / 16) ** 2 + ((y - 15.5) / 13.5) ** 2 < 1: t.g[y][x] = GRASS
    x0, y0, x1, y1 = 20, 5, 44, 26
    gates = {(x0, 15), (x0, 16), (x1, 15), (x1, 16), (31, y0), (32, y0), (31, y1), (32, y1)}
    for x in range(x0, x1 + 1):
        for y in (y0, y1):
            if (x, y) not in gates: put(x, y, POST if x in (x0, x1) else FENCE_H)
    for y in range(y0 + 1, y1):
        for x in (x0, x1):
            if (x, y) not in gates: put(x, y, FENCE_V)
    for (x, y) in ((x0, 14), (x0, 17), (x1, 14), (x1, 17)): put(x, y, POST)
    for (x, y) in ((30, y0), (33, y0), (30, y1), (33, y1)): put(x, y, POST)
    # lanes and the green
    rect(21, 15, 43, 16, ROAD); rect(31, 6, 32, 25, ROAD)
    rect(27, 12, 37, 20, PALE); rect(31, 12, 32, 20, ROAD); rect(27, 15, 37, 16, ROAD)
    put(30, 13, CRATE)                                                       # the well
    for (x, y) in ((27, 12), (37, 12), (27, 20), (37, 20)): put(x, y, TREE)
    # nine houses and the headman's hall
    for (a, b, c, d, fl, dr) in ((22, 7, 27, 11, FLOOR, (24, 2)), (34, 7, 39, 11, FLOOR, (36, 2)),
                                 (40, 7, 43, 11, CARPET, ('w', 9)), (21, 18, 25, 22, FLOOR, ('e', 19)),
                                 (39, 18, 43, 22, FLOOR, ('w', 20)), (22, 23, 26, 25, DARK, (24, 1)),
                                 (37, 23, 41, 25, FLOOR, (39, 1)), (21, 12, 24, 14, FLOOR, ('e', 13)),
                                 (39, 12, 43, 14, FLOOR, ('w', 13))):
        house(a, b, c, d, fl, door=dr)
        put(a + 1, b + 1, BED if (a + b) % 2 else SHELF)
        if c - a > 3: put(c - 1, b + 1, TABLE)
    house(26, 21, 30, 25, CARPET, door=(28, 1)) if False else None
    house(33, 21, 36, 25, FLOOR, door=('w', 23)) if False else None
    rect(27, 21, 30, 25, GRASS)
    for (x, y) in ((28, 23), (29, 24), (28, 25)): put(x, y, CRATE)          # firewood stacks
    rect(34, 21, 36, 22, GRASS)
    for x in range(33, 37): put(x, 24, FENCE_H)                              # the pig pen
    put(33, 23, FENCE_V); put(36, 23, FENCE_V)
    # 2 the mill: the brook from the north, the pond, the mill house
    for y in range(0, 9):
        for x in (50, 51): t.water([(x + (1 if y > 4 else 0), y)])
    for y in range(9, 13):
        for x in range(48, 55): t.water([(x, y)])
    for y in range(13, 32):
        for x in (52, 53): t.water([(x - (1 if 18 < y < 25 else 0), y)])
    for x in range(45, 64):
        t.g[15][x] = ROAD; t.g[16][x] = ROAD
    for y in (15, 16):
        for x in range(50, 55):
            if (x, y) in t.wet: t.bridge([(x, y)], BRIDGE_EW)
    for y in range(4, 15):
        for x in range(45, 58):
            if (x, y) not in t.wet and t.g[y][x] == TREE: t.g[y][x] = GRASS
    house(55, 9, 60, 13, FLOOR, door=('w', 11)); put(59, 10, CRATE); put(59, 12, CRATE); put(56, 10, TABLE)
    rect(46, 13, 48, 14, ROAD)
    # 3 the moon glade: a round clearing, the moon pool, the burned altar
    for y in range(8, 25):
        for x in range(0, 15):
            d = ((x - 6) / 7.5) ** 2 + ((y - 16) / 7.5) ** 2
            if d < 1: t.g[y][x] = PALE if d > 0.55 else GRASS
    for (x, y) in ((8, 13), (9, 13), (8, 14), (9, 14), (10, 13), (10, 14)): t.water([(x, y)])
    rect(5, 18, 7, 18, 28); put(6, 19, 28)                                   # the altar of the moon priests
    for x in range(0, 20): t.g[16][x] = ROAD if x > 13 or x in (0, 1) else t.g[16][x]
    rect(14, 16, 19, 16, ROAD)
    # 4 the wolves' trails from the corners, the woodcutters' clearing, the hunters' lodge
    def trail(pts):
        for (ax, ay), (bx, by) in zip(pts, pts[1:]):
            x, y = ax, ay
            t.g[y][x] = ROAD
            while (x, y) != (bx, by):
                if x != bx and (y == by or (x + y) % 3): x += 1 if bx > x else -1
                else: y += 1 if by > y else -1
                if (x, y) not in t.fixed and (x, y) not in t.wet: t.g[y][x] = ROAD
    trail([(6, 4), (14, 6), (24, 3), (31, 4)]); trail([(6, 28), (16, 26), (31, 27)])
    trail([(58, 4), (55, 6), (49, 13)]); trail([(58, 28), (48, 26), (32, 28)]); rect(31, 27, 32, 28, ROAD); trail([(60, 16), (63, 16)])
    for y in range(26, 32):
        for x in range(8, 17):
            if t.g[y][x] == TREE and (x + y) % 3: t.g[y][x] = GRASS
    for (x, y) in ((10, 27), (11, 27), (13, 29), (14, 29), (9, 30)): put(x, y, CRATE)   # log stacks
    house(56, 22, 61, 26, FLOOR, door=(58, 1)); put(57, 23, BED); put(60, 23, SHELF)
    rect(55, 27, 61, 28, GRASS)
    for (x, y) in UNITS:
        if (x, y) not in t.fixed and t.g[y][x] not in (ROAD, PALE): t.g[y][x] = GRASS
    return 2, t.finish(R, UNITS)
