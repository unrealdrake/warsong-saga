"""S34 The Dalsis Gambit - inside the walls of Dalsis (2026-12-19 draft, castle tileset 1, 64x64).

Story: while the Pale King's army marches west, Vesna leads the heroes into her father's city by night: they come
in through the old gardens and the canal quarter (deploy in the four quarters).  The dead walk the streets in the
armour of the city guard: grave knights at the cross-streets (22,25), (37,24), (39,40), (20,38), the Lich (31,29)
before the throne, Hadrian (31,32) in the palace hall.  On turn 6 the palace guard comes in by the north gate (31,2)
and the west gate (2,30).  Defeat Hadrian; Vesna must live.

Unlike S11 (the city from outside, the citadel in its moat) the map is the city itself, wall to wall: the palace
stands on a terrace with stairs on all four sides, and a canal runs through the eastern quarters.

Passport:
  1 the city wall             - the curtain round the map with the north, west, south and east gates
  2 the palace terrace        - an inner curtain x24..39 y25..39 with four gates and stairs; the throne hall
                                (Hadrian (31,32), the Lich (31,29)), braziers, the palace gardens in its corners
  3 the north-west quarter    - the market square with its well and stalls; the heroes (17,19), (14,23)
  4 the south-west quarter    - Vesna's old gardens (15,44), lindens, a fountain; the heroes (18,46)
  5 the east quarters         - the canal with three bridges, the guild halls and the cathedral (NE); the heroes
                                (42,18), (47,22), (47,45), (51,43)
  6 the barracks (S)          - the city guard's yard and stables by the south gate, a burned block"""
import os
import random
from mapgen import Sketch
from castlekit import Kit, post_ts1, YARD, HALL, CARPET, TORCH, WELL, PILLAR, RUB1, RUB2, STONE, BR_NS, BR_EW, \
    STAIR, RSTAIR, BANNER

W = H = 64
UNITS = {(17, 19), (18, 46), (14, 23), (47, 45), (42, 18), (51, 43), (47, 22), (15, 44), (31, 32), (22, 25),
         (37, 24), (39, 40), (20, 38), (31, 29), (31, 2), (2, 30)}

DRAFT = '34' in os.environ.get('SAGA_DRAFT', '').split(',')      # waits for the user's word (2026-12-30)


def quarters(m, k, wet):
    """the draft: every quarter has its own buildings instead of rows of the same small house"""
    def green(x0, y0, x1, y1, tree=lambda x, y: (x + y) % 2 == 0):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                m.fixed.pop((x, y), None); m.cls[y][x] = 'trees' if tree(x, y) else 'grass'
    path = lambda x0, y0, x1, y1: m.fill('road', x0, y0, x1, y1)
    # NW: the merchant's house round its garden; the great inn round its yard; the pond of the north gate
    k.block([(2, 2, 10, 5), (2, 5, 5, 10)], doors=[(8, 5), (5, 8)])
    green(7, 7, 10, 10, lambda x, y: (x, y) in ((7, 10), (10, 7), (10, 10))); k.put(8, 8, WELL)
    path(11, 8, 11, 8); path(9, 8, 10, 8)
    k.block([(14, 2, 28, 5), (14, 5, 17, 10), (25, 5, 28, 10)], doors=[(20, 5), (21, 5), (22, 5), (17, 8), (25, 8)])
    k.rect(18, 6, 24, 10, YARD); k.put(19, 9, WELL); k.put(18, 6, TORCH); k.put(24, 6, TORCH)
    path(20, 11, 22, 11)
    for x in (16, 26): k.put(x, 3, PILLAR)
    k.block([(35, 2, 41, 5)], doors=[(38, 5)]); path(33, 6, 38, 6)
    for y in range(8, 11):
        for x in range(35, 42):
            if not (y == 10 and x in (35, 41)): wet.add((x, y))
    # W: a tall house, a long terrace, a burned plot; the tanners' pond and their yard
    k.block([(2, 14, 6, 18)], doors=[(6, 16)]); path(7, 16, 11, 16)
    k.block([(2, 20, 10, 23)], doors=[(4, 23), (8, 23)]); path(4, 24, 11, 24)
    k.yard(2, 26, 9, 29, gaps={(9, 27)})
    for (x, y, t) in ((3, 27, RUB1), (4, 28, RUB2), (6, 27, RUB2), (7, 28, RUB1)): k.put(x, y, t)
    path(10, 27, 11, 27)
    for y in range(34, 39):
        for x in range(3, 9):
            if not (y in (34, 38) and x in (3, 8)): wet.add((x, y))
    k.block([(7, 42, 10, 50), (3, 46, 10, 50)], doors=[(10, 44), (5, 46)])
    path(11, 44, 11, 44); green(2, 41, 5, 44, lambda x, y: (x * 2 + y) % 3 == 0)
    # the lane houses west of the terrace, the guild hall and the lime square north of it
    k.block([(14, 26, 19, 29)], doors=[(16, 29), (17, 29)])
    k.block([(14, 33, 18, 37)], doors=[(14, 35)]); path(13, 35, 13, 35)
    k.block([(23, 14, 29, 17), (25, 17, 27, 19)], doors=[(26, 19)]); path(26, 20, 26, 20)
    k.put(25, 19, PILLAR); k.put(27, 19, PILLAR)
    k.put(24, 15, BANNER); k.put(28, 15, BANNER)
    k.yard(34, 14, 40, 20, gaps={(34, 17), (37, 20)})
    green(35, 15, 39, 19, lambda x, y: x in (35, 39) and y != 17); k.put(37, 17, WELL); path(33, 17, 33, 17)
    # S: the bath house, the weavers' hall with its bend, the granary and its keeper's cottage
    k.block([(23, 45, 29, 50)], doors=[(29, 47), (29, 48)]); path(30, 47, 30, 48)
    k.rect(25, 47, 27, 48, YARD); k.put(26, 47, WELL)
    k.block([(34, 45, 40, 48), (37, 48, 44, 50)], doors=[(36, 48), (40, 50), (41, 50)]); path(36, 49, 36, 51); path(40, 51, 41, 51)
    k.block([(20, 54, 29, 60)], doors=[(29, 56), (29, 57)]); path(30, 56, 30, 57)
    for x in (22, 25, 28):
        for y in (56, 58): k.put(x, y, PILLAR)
    k.block([(14, 56, 17, 60)], doors=[(14, 58)]); path(13, 58, 13, 58)
    # E: the canal quarter - a house with a wing, the ferryman, the quays, the boat basin
    k.block([(44, 14, 53, 17), (50, 17, 53, 21)], doors=[(47, 17), (50, 19)])
    k.block([(44, 25, 48, 29)], doors=[(46, 29)]); path(46, 30, 46, 30)
    k.rect(54, 13, 55, 29, YARD); k.rect(53, 34, 54, 50, YARD); k.put(54, 14, TORCH); k.put(54, 28, TORCH)
    k.block([(44, 34, 50, 37), (47, 37, 50, 41)], doors=[(46, 37), (47, 39)])
    for y in range(37, 46):
        wet.add((55, y))
    for y in range(17, 25): wet.add((58, y))
    k.yard(59, 34, 62, 48, gaps={(59, 41)})
    green(60, 35, 61, 47, lambda x, y: y % 3 == 0)


def design(R):
    m = Sketch(R, W, H); m.fill('grass')
    k = Kit(m)
    rnd = random.Random(34)
    road = lambda x0, y0, x1, y1: m.fill('road', min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1))
    wet, bridges = set(), {}
    # 1 the city wall round the map
    k.curtain(0, 0, 63, 63, gates=[('n', 31, 2), ('s', 31, 2), ('w', 30, 2), ('e', 31, 2)], fill=None)
    # streets: the four gate roads, the ring round the terrace, the lanes
    road(31, 1, 32, 22); road(31, 42, 32, 62); road(1, 30, 21, 31); road(42, 31, 62, 32)
    road(21, 21, 42, 22); road(21, 42, 42, 43); road(21, 21, 22, 43); road(41, 21, 42, 43)
    road(1, 12, 21, 12); road(12, 1, 12, 62); road(1, 52, 30, 52); road(42, 12, 62, 12); road(52, 33, 52, 62)
    road(33, 52, 51, 52)
    # 5 the canal through the east quarters, N to S, with three bridges
    for y in range(1, 63):
        for x in (56, 57): wet.add((x, y))
    for y in (12, 31, 32, 52):
        for x in (56, 57): bridges[(x, y)] = BR_EW
    # 2 the palace terrace
    k.curtain(24, 25, 39, 39, gates=[('n', 31, 2), ('s', 31, 2), ('w', 31, 2), ('e', 31, 2)], fill=YARD)
    k.hall(27, 27, 35, 36)
    for (x, y) in ((25, 26), (38, 26), (25, 38), (38, 38)): k.put(x, y, TORCH)
    for (x, y) in ((37, 28), (26, 35), (26, 28), (37, 35)): k.put(x, y, PILLAR if (x + y) % 2 else WELL)
    for (x, y0, y1) in ((31, 23, 24), (32, 23, 24), (31, 40, 41), (32, 40, 41)):
        for y in range(y0, y1 + 1): k.put(x, y, STAIR)
    for (y, x0, x1) in ((31, 23, 23), (32, 23, 23), (31, 40, 40), (32, 40, 40)):
        for x in range(x0, x1 + 1): k.put(x, y, STAIR)
    # 3 the market square (NW) with stalls and the well
    k.rect(14, 14, 20, 24, YARD)
    k.put(17, 21, WELL)
    for (x, y) in ((15, 16), (19, 16), (15, 19), (19, 19)): k.put(x, y, RUB2)        # the stalls
    for (x, y) in ((14, 14), (20, 14)): k.put(x, y, TORCH)
    # 4 Vesna's old gardens (SW)
    k.yard(13, 40, 20, 50, gaps={(16, 40), (20, 45)})
    for y in range(41, 50):
        for x in range(14, 20):
            m.fixed.pop((x, y), None); m.cls[y][x] = 'trees' if (x * 3 + y) % 4 == 0 else 'grass'
    k.put(17, 47, WELL)
    # 5 the cathedral (NE) and the guild halls
    k.hall(44, 2, 54, 10)
    if DRAFT: quarters(m, k, wet)
    else: k.house(44, 15, 51, 19); k.house(44, 24, 50, 28)
    # 6 the barracks by the south gate, a burned block
    k.yard(34, 54, 50, 61, gaps={(34, 57), (42, 54)})
    k.house(36, 56, 42, 60); k.house(44, 56, 49, 60)
    k.yard(2, 54, 10, 61, gaps={(6, 54)})
    for y in range(55, 61):
        for x in range(3, 10):
            m.fixed.pop((x, y), None); m.cls[y][x] = 'grass'
            r = rnd.random()
            if r < 0.25: k.put(x, y, RUB1)
            elif r < 0.4: k.put(x, y, RUB2)
    # the houses of the quarters: rows of small houses along the streets, skipping units and squares
    taken = set(m.fixed)
    for (x0, y0, x1, y1) in ((1, 1, 11, 11), (13, 1, 30, 11), (33, 1, 43, 11), (1, 13, 11, 29), (22, 13, 30, 20),
                             (33, 13, 40, 20), (1, 32, 11, 51), (22, 44, 30, 51), (33, 44, 51, 51), (13, 53, 30, 62),
                             (43, 33, 51, 43), (58, 1, 62, 62), (13, 25, 20, 29), (13, 32, 20, 39),
                             (52, 13, 55, 30), (53, 33, 55, 51), (1, 62, 11, 62), (43, 13, 55, 23)) if not DRAFT else ():
        y = y0 + 1
        while y + 3 <= y1:
            x = x0 + 1
            while x + 4 <= x1:
                w = min(rnd.choice((4, 5, 6)), x1 - x)
                cells = {(a, b) for a in range(x - 1, x + w + 2) for b in range(y - 1, y + 5)}
                if not (cells & UNITS) and not any((a, b) in taken or m.cls[b][a] == 'road'
                                                   for a in range(x, x + w + 1) for b in range(y, y + 4)) \
                        and rnd.random() < 0.85:
                    k.house(x, y, x + w, y + 3)
                    taken |= {(a, b) for a in range(x, x + w + 1) for b in range(y, y + 4)}
                    dx = x + w // 2
                    if (dx, y + 4) not in taken and m.cls[y + 4][dx] != 'water': m.fill('road', dx, y + 4, dx, y + 4)
                x += w + 2
            y += 6
    for (x, y) in ((6, 37), (26, 15), (36, 47), (47, 38), (8, 20), (27, 47), (6, 8)) if not DRAFT else ():
        if (x, y) not in taken and m.cls[y][x] != 'road': k.put(x, y, WELL if (x + y) % 2 else TORCH)
    for y in range(2, 62):                                                   # the lindens beyond the canal
        for x in range(59, 63):
            if (x, y) not in m.fixed and m.cls[y][x] == 'grass' and (x * 3 + y) % 4 == 0: m.cls[y][x] = 'trees'
    for y in range(1, 63):
        for x in range(1, 63):
            if (x, y) not in m.fixed and m.cls[y][x] == 'grass' and rnd.random() < (0.12 if DRAFT else 0.06): m.cls[y][x] = 'trees'
    for (x, y) in UNITS:
        if (x, y) not in m.fixed and m.cls[y][x] not in ('road',): m.cls[y][x] = 'grass'
        elif (x, y) in m.fixed and m.fixed[(x, y)] not in (YARD, HALL, CARPET, STAIR, RSTAIR, 34, 43, 14):
            raise AssertionError((x, y, m.fixed[(x, y)]))
    for p in bridges: wet.discard(p)
    for p in wet:
        if p not in m.fixed: m.cls[p[1]][p[0]] = 'water'
    for p in bridges: m.cls[p[1]][p[0]] = 'any'
    m.post = lambda grid: post_ts1(R, m, grid, wet, bridges, UNITS)
    return 1, m
