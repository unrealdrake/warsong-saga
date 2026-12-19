"""S15 Roar of the Dragon - the town by the sea (2026-12-19 draft, town tileset 2, drawn tile by tile).

Story: a walled town where the river meets the sea.  On turn 1 a great dragon rises from the sea and flies for the
east gate (16,21); if it gets into the town (0..14 x 19..31) the town burns.  The heroes stand on the shore road
between the river and the wall (14..17 x 13..16).  Vorn, the grave-lord, waits in the old graveyard in the north-west:
the dragon was promised to his master.  Whoever reaches the shrine of the urn on the hill (9..15 x 1..7) wakes the
fire spirit sealed in it.

Passport:
  1 the town (SW)            - the wall with the east gate and the north gate, the church, the square with the well,
                               houses; the townsfolk (5,22), (10,26), (4,29) defend it
  2 the shore road           - between the river mouth and the wall, the heroes; the dragon's way to the gate
  3 the river                - from the west edge to the sea, the stone bridge of the north road, the river mouth
  4 the shrine of the urn    - a small chapel on the rocky hill over the town, the urn on its altar
  5 the old graveyard (NW)   - tombs behind a fence, Vorn (2,2)
  6 the sea (E)              - the coast with sand and rocks, the gorgons (24,6), (24,26) on the beaches, the
                               fishers' pier and boathouse, the dragon (28,16) and the wyvern (29,2) over the water"""
from townkit import Town, GRASS, PALE, ROAD, TREE, STONE, FLOOR, CARPET, DARK, TABLE, BED, BENCH, PEWS, SHELF, \
    CRATE, FENCE_H, FENCE_V, POST, BRIDGE_NS, BRIDGE_EW

W = H = 32
UNITS = {(14, 13), (17, 13), (14, 16), (17, 16), (5, 22), (10, 26), (4, 29), (28, 16), (24, 26), (24, 6), (2, 2),
         (12, 4), (29, 2)}


def design(R):
    t = Town(W, H, seed=15)
    put, rect, house = t.put, t.rect, t.house
    rnd = t.rnd
    # 6 the sea: the coast wanders between x23 and x26
    cx = 24.5
    for y in range(H):
        cx += rnd.choice((-.6, 0, .6)); cx = max(23.5, min(26, cx))
        for x in range(int(cx), W): t.water([(x, y)])
    for p in ((24, 6), (24, 26), (23, 6), (23, 26)): t.wet.discard(p); put(*p, PALE)
    # 3 the river: from the west edge to the sea at y10..11
    for x in range(0, 26):
        for y in (10, 11): t.water([(x, y)])
    t.bridge([(6, 10), (6, 11)], BRIDGE_NS)
    t.bridge([(20, 10), (20, 11)], BRIDGE_NS)
    # roads
    rect(6, 0, 6, 9, ROAD); rect(6, 12, 6, 18, ROAD); rect(7, 13, 20, 13, ROAD); rect(20, 0, 20, 9, ROAD)
    rect(20, 12, 20, 21, ROAD); rect(16, 21, 19, 22, ROAD); rect(6, 3, 10, 3, ROAD); rect(15, 3, 20, 3, ROAD)
    # 1 the town: wall y19 (north), x15 (east); gates (6..7,19) and (15,21..22)
    for x in range(0, 16): put(x, 19, STONE)
    for y in range(19, 32): put(15, y, STONE)
    for p in ((6, 19), (7, 19), (15, 21), (15, 22)): put(*p, ROAD)
    rect(6, 20, 7, 31, ROAD); rect(8, 21, 14, 22, ROAD)
    rect(8, 23, 14, 27, FLOOR); put(11, 25, CRATE)                         # the square and its well
    for (x, y) in ((8, 23), (14, 23), (8, 27), (14, 27)): put(x, y, TREE)
    house(0, 20, 5, 24, DARK, door=('e', 22), church=True)                  # the church
    rect(1, 21, 4, 21, CARPET); put(2, 23, PEWS); put(4, 23, PEWS)
    for (a, b, c, d, fl, dr) in ((0, 26, 5, 31, FLOOR, ('e', 29)), (8, 28, 14, 31, CARPET, (11, 1)),
                                 (9, 20, 14, 20, FLOOR, None)):
        if dr is None: continue
        house(a, b, c, d, fl, door=dr)
        put(a + 1, b + 1, BED); put(c - 1, b + 1, TABLE)
    rect(0, 25, 5, 25, ROAD); rect(1, 30, 1, 30, ROAD) if False else None
    # 2 the shore road, the coast: sand-coloured paving, rocks
    for y in range(12, 32):
        for x in range(16, 26):
            if (x, y) not in t.wet and (x, y) not in t.fixed and rnd.random() < 0.25: t.g[y][x] = PALE
    rect(16, 23, 16, 31, ROAD)
    for y in (28, 29):                                                      # the fishers' pier
        for x in range(20, 30):
            if (x, y) in t.wet: t.bridge([(x, y)], BRIDGE_EW) if y == 28 else None
    house(17, 26, 21, 30, FLOOR, door=('w', 28)); put(20, 27, CRATE); put(20, 29, CRATE)   # the boathouse
    rect(17, 28, 21, 28, FLOOR)
    # 4 the shrine of the urn on its hill
    house(10, 2, 14, 6, FLOOR, door=(12, 1), church=True)
    put(12, 3, CRATE); put(11, 3, CARPET); put(13, 3, CARPET)               # the urn on its altar
    rect(12, 4, 12, 5, CARPET); rect(12, 7, 12, 9, ROAD)
    for p in [(x, y) for x in range(9, 16) for y in range(1, 8)]: t.relief.pop(p, None)
    for p in [(x, 9) for x in range(7, 21)] + [(12, y) for y in range(7, 10)]: t.relief.pop(p, None)
    rect(7, 9, 19, 9, ROAD)
    t.hills(17, 4, 2, ring=2, seed=15); t.hills(8, 5, 1, ring=1, seed=16); t.hills(1, 15, 1, ring=2, seed=17)
    # 5 the old graveyard
    for x in range(0, 6): put(x, 6, FENCE_H)
    for y in range(0, 6): put(5, y, FENCE_V)
    put(5, 6, POST); put(5, 3, ROAD)
    for (x, y) in ((1, 1), (3, 1), (1, 4), (3, 4), (0, 2)): put(x, y, CRATE)
    for (x, y) in ((4, 0), (0, 5)): put(x, y, TREE)
    t.sprinkle(90, UNITS, tree=0.7)
    for (x, y) in UNITS:
        if (x, y) not in t.fixed and (x, y) not in t.wet: t.g[y][x] = GRASS if t.g[y][x] == TREE else t.g[y][x]
    return 2, t.finish(R, UNITS - {(28, 16), (29, 2)})
