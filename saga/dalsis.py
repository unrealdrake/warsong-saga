"""S11 The Walls of Dalsis (2026-12-19 draft, castle tileset 1, 64x64).

Story: Dalsis, Pythion's fortress-city, shuts its gates before Garett's army.  The army comes up the south road;
Garett has to break through the town to the citadel in the middle and reach its hall (28..36 x 24..32), where the
archmage (31,28) defends.  Lance rides in from the west on turn 5; on turn 7 wyverns come over the north hills and
from the east river.

Passport:
  1 the city wall              - a curtain with round towers and posts, four gates: south (the army's), west (Lance's
                                 road), east (the river bridge), north (the hill road)
  2 the quarters               - blocks of roofed houses along cobbled streets, gardens, wells and braziers; the
                                 guards (22,21), (20,34) in the streets
  3 the citadel                - in its own moat in the middle: a curtain, the yard with the knight (37,20), the
                                 great hall with the throne - Garett's goal
  4 the south fields           - orchards and walled fields along the south road, the army's camp (deploy
                                 (25..37, 57..60)), a burned farm
  5 the river (E)              - from the north edge down the east side, the east road's bridge; wyvern (61,50)
  6 the north hills            - rocky hills and woods over the north gate road; wyvern (30,2)"""
import random
from mapgen import Sketch
from castlekit import Kit, post_ts1, YARD, HALL, TORCH, WELL, RUB1, RUB2, STONE, BR_NS, BR_EW
from vanguard import massif

W = H = 64
UNITS = {(25, 57), (29, 57), (33, 57), (37, 57), (27, 60), (31, 60), (35, 60), (31, 28), (22, 21), (37, 20),
         (43, 36), (20, 34), (2, 49), (30, 2), (61, 50)}


def design(R):
    m = Sketch(R, W, H); m.fill('grass')
    k = Kit(m)
    rnd = random.Random(11)
    road = lambda x0, y0, x1, y1: m.fill('road', min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1))
    wet, bridges = set(), {}
    # 6 the north hills, 5 the river
    massif(m, [(8, 2, 3), (20, 1, 3), (45, 2, 3), (4, 60, 2), (60, 60, 2)], seed=11, ring=1)
    cx = 59.0
    for y in range(H):
        cx += rnd.choice((-.5, 0, .5)); cx = max(57, min(60, cx))
        for x in range(int(cx), int(cx) + 3): wet.add((x, y))
    # 1 the city wall x10..54, y6..46
    k.curtain(10, 6, 54, 46, gates=[('s', 31, 3), ('n', 31, 2), ('w', 38, 2), ('e', 20, 2)], fill=None)
    m.fill('grass', 11, 7, 53, 45)
    # 3 the citadel: moat x23..41 y17..37, curtain x25..39 y19..35, the hall x27..37 y22..33
    for x in range(23, 42):
        for y in range(17, 38):
            if x in (23, 24, 40, 41) or y in (17, 18, 36, 37): wet.add((x, y))
    k.curtain(25, 19, 39, 35, gates=[('s', 31, 3)], fill=YARD)
    k.hall(27, 22, 37, 33)
    for (x, y) in ((26, 20), (38, 20), (26, 34), (38, 34)): k.put(x, y, TORCH)
    k.put(28, 34, WELL)
    for y in (36, 37): bridges[(32, y)] = BR_NS
    # streets: the ring round the moat, the gate roads, the lanes
    road(11, 16, 53, 16); road(11, 38, 53, 38); road(22, 7, 22, 45); road(42, 7, 42, 45)
    road(31, 7, 32, 15); road(31, 39, 33, 45); road(11, 38, 11, 39); road(43, 20, 53, 21)
    road(32, 38, 32, 38)
    # 2 the quarters: houses 5x4 with lanes between
    for (bx, by, bw, bh) in [(11, 8, 4, 3), (17, 8, 4, 3), (11, 21, 10, 4), (11, 27, 4, 3), (17, 27, 4, 4),
                             (11, 40, 4, 3), (17, 40, 4, 3), (43, 8, 4, 3), (49, 8, 4, 3), (43, 25, 10, 4),
                             (43, 31, 4, 3), (49, 31, 4, 3), (24, 9, 4, 3), (35, 9, 4, 3), (24, 40, 4, 3), (35, 40, 6, 4)]:
        k.house(bx, by, bx + bw, by + bh)
        dx, dy = bx + bw // 2, by + bh + 1
        for yy in range(dy, dy + 1):
            if m.cls[yy][dx] != 'road' and (dx, yy) not in m.fixed: m.fill('road', dx, yy, dx, yy)
            else: break
    for (x0, y0, x1, y1) in ((12, 13, 20, 14), (44, 13, 52, 14), (12, 33, 20, 35), (44, 18, 52, 18)):   # gardens
        for y in range(y0, y1 + 1):
            for x in range(x0 + (y % 2), x1 + 1, 2): m.cls[y][x] = 'trees'
    for (x, y) in ((16, 30), (48, 36), (28, 43), (36, 44), (16, 13)): k.put(x, y, WELL if (x + y) % 2 else TORCH)
    k.yard(44, 40, 52, 44, inside=(RUB1, 13, RUB2), gaps={(44, 42)})          # a burned block by the east wall
    # 4 the south fields, the camp, a burned farm
    road(32, 47, 32, 63); road(0, 49, 31, 49); road(10, 39, 10, 49) if False else None
    road(5, 39, 9, 39); road(5, 39, 5, 49)
    road(55, 20, 63, 20)
    for y in (20, 21):
        for x in range(55, 63):
            if (x, y) in wet: bridges[(x, y)] = BR_EW
    road(31, 0, 31, 5)
    for (x0, y0, x1, y1, g) in ((14, 51, 22, 56, (22, 53)), (40, 51, 48, 56, (40, 53)), (5, 57, 11, 62, (11, 59))):
        k.yard(x0, y0, x1, y1, gaps={g})
        for y in range(y0 + 1, y1, 2):
            for x in range(x0 + 1 + (y % 2), x1, 2): m.cls[y][x] = 'trees'
    k.yard(42, 58, 47, 62, inside=(RUB2, 13, RUB1), gaps={(42, 60)})
    road(33, 60, 41, 60)
    for (x, y, r, s) in ((3, 20, 3, 1), (50, 54, 2, 2), (20, 60, 2, 3), (6, 30, 2, 4), (56, 34, 1, 5)):
        m.blob('trees', x, y, r, seed=s)
    for y in range(H):
        for x in range(W):
            if (x, y) not in m.fixed and m.cls[y][x] == 'grass' and not (10 <= x <= 54 and 6 <= y <= 46) \
                    and rnd.random() < 0.13: m.cls[y][x] = 'trees'
    for (x, y) in UNITS:
        if (x, y) not in m.fixed and m.cls[y][x] not in ('road',): m.cls[y][x] = 'grass'
    for p in bridges: wet.discard(p)
    for p in wet:
        if p not in m.fixed: m.cls[p[1]][p[0]] = 'water'
    for p in bridges: m.cls[p[1]][p[0]] = 'any'
    deep = {(x, y) for (x, y) in wet if all((x + dx, y + dy) in wet for dx in (-1, 0, 1) for dy in (-1, 0, 1))}
    m.post = lambda grid: post_ts1(R, m, grid, wet, bridges, UNITS - {(61, 50)}, deep)
    return 1, m
