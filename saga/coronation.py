"""S21 The Coronation - the palace of Baltia, rebuilt (2026-12-19 draft, castle tileset 1).

Story: a year of peace; Garett is to be crowned in the new palace of Baltia.  The guests come over the north bridge
through the forecourt gardens (deploy (12..16, 4..8)).  In the throne hall the man in the white mask waits on the
dais (14,20) with hollow armours in the side gardens; when the ceremony starts, dread riders come in through the south
gate (6,26), (24,26).

Passport:
  1 the forecourt (N)        - the road from the town, a paved court between flower gardens and lindens, the north
                               bridge over the moat; the guests arrive here
  2 the palace (moat)        - a curtain with round towers in a broad moat, the north gate and the south gate
  3 the grand stair          - rows of steps from the gate court up to the hall door, braziers either side
  4 the throne hall          - columns, banners, the carpet to the throne; the dais with the Herald (14,20);
                               the guards (9,13), (19,13) at the stair head
  5 the inner gardens (W, E) - two walled gardens with lindens and a well, the hollow armours (7,15), (22,15)
  6 the lower court (S)      - the stables and the guard house, the south gate where the riders break in"""
import random
from mapgen import Sketch
from castlekit import Kit, post_ts1, YARD, HALL, CARPET, THRONE, BANNER, TORCH, WELL, PILLAR, RUB1, STONE, BR_NS, \
    STAIR, RSTAIR

W = H = 32
UNITS = {(13, 4), (15, 4), (14, 6), (12, 6), (16, 6), (14, 8), (14, 20), (7, 15), (22, 15), (9, 13), (19, 13),
         (6, 26), (24, 26)}


def design(R):
    m = Sketch(R, W, H); m.fill('grass')
    k = Kit(m)
    rnd = random.Random(21)
    wet, bridges = set(), {}
    # 2 the moat round the palace
    for y in range(9, 32):
        for x in range(0, 32):
            if x <= 1 or x >= 30 or y <= 10: wet.add((x, y))
    k.curtain(2, 11, 29, 31, gates=[('n', 14, 2), ('s', 14, 2)], fill=YARD)
    for y in (9, 10): bridges[(14, y)] = BR_NS; bridges[(15, y)] = BR_NS
    # 1 the forecourt with its gardens
    m.fill('road', 14, 0, 15, 8)
    k.rect(11, 3, 18, 8, YARD)
    k.yard(3, 2, 10, 8, gaps={(10, 5)}); k.yard(19, 2, 26, 8, gaps={(19, 5)})
    for (x0, x1) in ((4, 9), (20, 25)):
        for y in range(3, 8):
            for x in range(x0, x1 + 1): m.cls[y][x] = 'trees' if (x + y) % 2 == 0 else 'grass'
    k.put(7, 5, WELL); k.put(22, 5, WELL)
    for (x, y) in ((11, 3), (18, 3), (11, 8), (18, 8)): k.put(x, y, TORCH)
    # 3 the grand stair and 4 the throne hall x8..21 y16..24 (door in its bottom... the hall faces north: the stair
    # leads up from the gate court to its north door)
    k.rect(12, 12, 17, 14, STAIR)
    for (x, y) in ((11, 12), (18, 12), (11, 14), (18, 14)): k.put(x, y, TORCH)
    hx0, hy0, hx1, hy1 = 8, 15, 21, 24
    k.house(hx0, hy0, hx1, hy1)
    for x in range(hx0 + 1, hx1): k.put(x, hy1, 43)
    k.put(hx0 + 1, hy1, PILLAR); k.put(hx1 - 1, hy1, PILLAR)
    for x in range(13, 17): k.put(x, hy0, 34)                               # the north door with its steps
    k.put(12, hy0, PILLAR); k.put(17, hy0, PILLAR)
    for y in range(hy0 + 1, 21): k.put(14, y, CARPET); k.put(15, y, CARPET)
    for x in range(12, 18): k.put(x, 21, RSTAIR)                            # the dais
    k.put(13, 22, BANNER); k.put(14, 22, THRONE); k.put(15, 22, THRONE) if False else None
    k.put(15, 22, BANNER) if False else None
    k.rect(12, 22, 17, 23, CARPET); k.put(14, 23, THRONE); k.put(13, 23, BANNER); k.put(15, 23, BANNER)
    for y in (17, 19): k.put(10, y, PILLAR); k.put(19, y, PILLAR)
    k.put(10, 22, TORCH); k.put(19, 22, TORCH)
    # 5 the inner gardens
    for (x0, x1) in ((3, 6), (23, 28)):
        k.yard(x0, 12, x1, 22, gaps={(x1 if x0 < 10 else x0, 14)})
        for y in range(13, 22):
            for x in range(x0 + 1, x1):
                m.fixed.pop((x, y), None); m.cls[y][x] = 'trees' if (x * 3 + y) % 4 == 0 else 'grass'
        k.put((x0 + x1) // 2, 18, WELL)
    # 6 the lower court: stables and the guard house
    k.house(3, 25, 9, 28); k.house(21, 25, 28, 28)
    for (x, y) in ((11, 27), (18, 27), (12, 29), (17, 29)): k.put(x, y, TORCH)
    k.put(25, 30, RUB1)
    # the town beyond the moat: lindens, a hill
    for (x, y, r, s) in ((2, 1, 2, 1), (29, 1, 2, 2), (28, 6, 1, 3), (1, 6, 1, 4)): m.blob('trees', x, y, r, seed=s)
    for (x, y) in UNITS:
        if (x, y) not in m.fixed and m.cls[y][x] != 'road': m.cls[y][x] = 'grass'
        elif (x, y) in m.fixed and m.fixed[(x, y)] not in (YARD, HALL, CARPET, STAIR, RSTAIR, 34, 43):
            raise AssertionError((x, y, m.fixed[(x, y)]))
    for p in bridges: wet.discard(p)
    for p in wet:
        if p not in m.fixed: m.cls[p[1]][p[0]] = 'water'
    for p in bridges: m.cls[p[1]][p[0]] = 'any'
    m.post = lambda grid: post_ts1(R, m, grid, wet, bridges, UNITS)
    return 1, m
