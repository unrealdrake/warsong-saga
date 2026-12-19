"""S13 The City of Stone (2026-12-19 draft, town tileset 2, 32x64, drawn tile by tile).

Story: a Dalsis border town where basilisks turned everyone to stone - the people stand in the streets where the
gaze caught them.  Lance, sent ahead, stands petrified on the temple steps (16,8).  The old mirror in the north square
(14..18 x 16..20) turns the gaze back: whoever reaches it frees Lance.  The basilisks came from their lair beyond the
south gate; a third crawls in on turn 8.  Slay them all.

Passport:
  1 the temple (N)            - the town's church with its altar and pews; Lance (16,8) on the steps
  2 the mirror square         - paved, the mirror on its plinth in the middle (16,18), petrified knights round it
  3 the narrow streets        - the west and east quarters: houses with their furniture, yards with fences, people
                                turned to stone in the lanes; the slimes (7,30), (24,29)
  4 the market (y30..36)      - stalls and crates in a paved market, a merchant frozen by his table
  5 the south plaza           - the well, where the heroes come in (deploy (12..20, 40..44)); the ants in the side
                                lanes (3,48), (29,44)
  6 the south wall and gate   - the town wall with the gate (14..18, 52), houses burned by the panic
  7 the lair (S)              - outside the gate: the stream and its bridge, the ruined suburb, the basilisks
                                (9,55), (22,55), (15,59) and the fourth's den (2,62)"""
from townkit import Town, GRASS, PALE, ROAD, TREE, STONE, FLOOR, CARPET, DARK, TABLE, BED, BENCH, PEWS, SHELF, \
    CRATE, STATUE, BRIDGE_NS

W, H = 32, 64
UNITS = {(12, 40), (16, 40), (20, 40), (14, 42), (18, 42), (12, 44), (20, 44), (16, 8), (15, 59), (9, 55), (22, 55),
         (2, 62), (7, 30), (24, 29), (3, 48), (29, 44)}


def design(R):
    t = Town(W, H, seed=13)
    put, rect, house = t.put, t.rect, t.house
    # streets first: the main street N-S, the cross streets, the lanes
    rect(15, 0, 17, 63, ROAD)
    rect(0, 9, 31, 10, ROAD); rect(0, 23, 31, 23, ROAD); rect(0, 38, 31, 38, ROAD); rect(0, 47, 31, 47, ROAD)
    rect(6, 10, 6, 52, ROAD); rect(25, 10, 25, 52, ROAD)
    # 6 the town wall: west, east, south; the gate
    for y in range(0, 53): put(0, y, STONE); put(31, y, STONE)
    for x in range(0, 32):
        if not 14 <= x <= 18: put(x, 52, STONE)
    for (x, y) in ((0, 9), (0, 10), (31, 23), (0, 38), (31, 47)): put(x, y, ROAD)      # posterns
    house(11, 49, 13, 52, DARK) if False else None
    # 1 the temple
    house(9, 1, 23, 7, DARK, door=(15, 3), church=True)
    rect(10, 2, 13, 6, FLOOR); rect(19, 2, 22, 6, FLOOR)
    for y in (3, 5): put(11, y, PEWS); put(21, y, PEWS)
    rect(15, 2, 17, 6, CARPET); put(14, 2, SHELF); put(18, 2, SHELF)
    for (x0, x1) in ((1, 7), (25, 30)):                                     # the temple's houses
        house(x0, 1, x1, 6, FLOOR, door=((x0 + x1) // 2, 1))
        put(x0 + 1, 2, BED); put(x1 - 1, 2, TABLE); put(x0 + 1, 4, SHELF)
    # 2 the mirror square
    rect(8, 11, 24, 22, FLOOR)
    rect(15, 11, 17, 22, ROAD)
    put(16, 18, CRATE)                                                      # the mirror on its plinth
    for (x, y) in ((14, 17), (18, 17), (14, 19), (18, 19)): put(x, y, DARK)
    for (x, y) in ((10, 13), (22, 13), (10, 20), (22, 20), (12, 16), (20, 21), (13, 12)): put(x, y, STATUE)
    for (x, y) in ((8, 11), (24, 11), (8, 22), (24, 22)): put(x, y, TREE)
    # 3 the quarters: west x1..5 / 7..13, east x19..24 / 26..30
    for (x0, y0, x1, y1, fl, dr) in ((1, 12, 5, 16, FLOOR, ('e', 14)), (1, 17, 5, 21, CARPET, ('e', 19)),
                                     (26, 12, 30, 16, FLOOR, ('w', 14)), (26, 17, 30, 21, FLOOR, ('w', 19)),
                                     (1, 25, 5, 30, FLOOR, ('e', 27)), (7, 25, 13, 29, CARPET, (10, 1)),
                                     (19, 25, 24, 28, FLOOR, (21, 2)), (26, 25, 30, 31, FLOOR, ('w', 28)),
                                     (1, 32, 5, 36, FLOOR, ('e', 34)), (26, 33, 30, 36, CARPET, ('w', 35)),
                                     (1, 40, 5, 45, FLOOR, ('e', 42)), (26, 40, 30, 45, FLOOR, ('w', 43)),
                                     (7, 48, 13, 51, FLOOR, (10, 1)), (19, 48, 24, 51, DARK, (21, 1))):
        house(x0, y0, x1, y1, fl, door=dr)
        put(x0 + 1, y0 + 1, BED if (x0 + y0) % 2 else SHELF); put(x1 - 1, y0 + 1, TABLE)
    t.burned(26, 48, 30, 51); t.burned(1, 48, 4, 51)                        # burned in the panic
    for (x, y) in ((7, 32), (13, 31), (19, 31), (24, 33), (11, 24), (21, 24), (4, 23), (28, 38)): put(x, y, STATUE)
    for x in range(8, 14): put(x, 34, 44)                                   # a yard fence in the west lane
    put(14, 34, 34)
    for x in range(19, 24): put(x, 35, 44)
    put(18, 35, 34)
    # 4 the market
    rect(8, 30, 24, 36, FLOOR); rect(15, 30, 17, 36, ROAD)
    for (x, y) in ((9, 31), (11, 31), (21, 31), (23, 31), (9, 33), (23, 33)): put(x, y, TABLE)
    for (x, y) in ((12, 33), (20, 33), (12, 35), (20, 35)): put(x, y, BENCH)
    for (x, y) in ((8, 36), (24, 36), (24, 30)): put(x, y, CRATE)
    put(10, 32, STATUE); put(22, 34, STATUE)                                # the merchant and his customer
    # 5 the south plaza with the well
    rect(8, 39, 24, 46, FLOOR); rect(11, 39, 21, 45, ROAD)
    put(16, 43, CRATE)
    for (x, y) in ((9, 40), (23, 40), (9, 45), (23, 45)): put(x, y, TREE)
    put(11, 46, STATUE); put(21, 46, STATUE)
    # 7 outside the gate: the stream, the bridge, the ruined suburb, the lair
    for x in range(W):
        for y in (56, 57): t.water([(x, y + (1 if 4 <= x <= 12 or 21 <= x <= 27 else 0))])
    t.bridge([(16, 56), (16, 57)], BRIDGE_NS)
    t.burned(4, 53, 7, 54); t.burned(24, 53, 27, 54); t.burned(20, 60, 23, 62)
    for (x, y) in ((11, 54), (19, 54), (5, 60), (27, 60), (12, 61)): put(x, y, STATUE)
    rect(1, 59, 6, 63, 28)                                                  # the den: rubble and bones
    put(2, 62, ROAD); put(3, 61, ROAD); put(3, 62, ROAD)
    for (x, y) in ((9, 60), (10, 62), (29, 56), (30, 62), (26, 63), (0, 55), (12, 63)): put(x, y, TREE)
    t.sprinkle(60, UNITS, tree=0.5)
    return 2, t.finish(R, UNITS)
