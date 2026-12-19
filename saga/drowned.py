"""S25 The Drowned Fortress (2026-12-19 draft, castle tileset 1).

Story: an old fortress of the lake people sank when the Leviathan broke the dam; its yards are under water, only the
walls, the towers and the keep still stand out.  The heroes come from the south-west shore over what is left of the
causeway; the Leviathan (23,9) lies in the flooded great yard, krakens and serpent knights in the water, a wight in
the keep (15,13).  On turn 5 the tide brings two more krakens from the open lake (1,14), (30,14).

Passport:
  1 the shore (SW)           - the heroes' landing: the fishers' ruins, the drowned road, dead trees, a hill
  2 the causeway             - stone bridge from the shore to the west gate, broken half-way (a gap of water
                               the heroes wade round on the shallows)
  3 the curtain              - walls standing in the water, round towers, breaches where the waves come in
  4 the keep (W)             - the dry hall in the west of the fortress, the wight (15,13)
  5 the flooded yards        - deep water inside the walls: the Leviathan (23,9), the serpents (22,12), (18,5)
  6 the drowned towers       - the outer towers of the old dam sticking out of the lake, north and east"""
import random
from mapgen import Sketch
from castlekit import Kit, post_ts1, YARD, HALL, TORCH, PILLAR, RUB1, RUB2, STONE, BR_EW, BR_NS, TOWER, WELL

W = H = 32
UNITS = {(5, 19), (8, 20), (12, 19), (11, 22), (9, 25), (14, 23), (16, 26), (23, 9), (8, 5), (23, 17), (22, 12),
         (18, 5), (15, 13), (1, 10), (30, 14)}
SWIM = {(23, 9), (8, 5), (23, 17), (22, 12), (18, 5), (1, 10), (30, 14)}


def design(R):
    m = Sketch(R, W, H); m.fill('grass')
    k = Kit(m)
    rnd = random.Random(25)
    # the lake: all but the south-west shore
    wet = set()
    for y in range(H):
        for x in range(W):
            import math
            shore = y > 19 + round(1.4 * math.sin(x / 3.5)) - (1 if x > 22 else 0) or (x < 4 and y > 15)
            if not shore: wet.add((x, y))
    # 3 the curtain x12..29 y2..16 standing in the water; 4 the keep; 5 the flooded yards
    x0, y0, x1, y1 = 12, 2, 29, 16
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            if x in (x0, x1) or y in (y0, y1):
                if x in (x0, x1) and y in (y0, y1): k.put(x, y, TOWER)
                elif y in (y0, y1): k.put(x, y, 42 if (x - x0) % 4 == 0 else 40)
                else: k.put(x, y, 42 if (y - y0) % 4 == 0 else 30)
    for (x, y) in ((20, y0), (20, y1), (x1, 9)): k.put(x, y, TOWER)
    hx0, hy0, hx1, hy1 = 13, 8, 19, 15
    k.house(hx0, hy0, hx1, hy1)
    k.put(15, 10, TORCH); k.put(17, 10, TORCH); k.put(16, 12, WELL) if False else None
    k.rect(13, 3, 17, 7, YARD)                                              # the dry north-west yard
    for (x, y) in ((14, 4), (16, 6), (16, 3)): k.put(x, y, RUB1 if (x + y) % 2 else RUB2)
    for y in range(3, 16):
        for x in range(20, 29): pass                                         # the great yard stays water
    # breaches where the waves come in
    for (x, y) in ((24, y0), (25, y0), (x1, 12), (x1, 13), (26, y1), (27, y1)):
        m.fixed.pop((x, y), None); m.cls[y][x] = 'water'
    k.put(23, y0, 42); k.put(26, y0, 42); k.put(x1, 11, 42); k.put(x1, 14, 42); k.put(25, y1, 42); k.put(28, y1, 42)
    # the west gate and 2 the broken causeway
    k.put(x0, 12, YARD); k.put(x0, 11, 42); k.put(x0, 13, 42)
    bridges = {}
    for x in range(4, 12):
        if x not in (7, 8): bridges[(x, 12)] = BR_EW
    for x in (7, 8): wet.add((x, 12))
    m.fill('road', 3, 12, 3, 18); m.fill('road', 3, 18, 10, 18)
    for y in range(12, 19): wet.discard((3, y)); wet.discard((2, y))
    for y in range(13, 18):
        for x in range(0, 3): wet.discard((x, y))
    # 6 the drowned towers of the old dam
    for (x, y) in ((4, 3), (7, 7)):
        k.put(x, y, TOWER); k.put(x + 1, y, RUB1)
    # 1 the shore: the fishers' ruins, the drowned road, trees, a hill
    k.yard(15, 21, 20, 25, inside=(RUB2, 13, RUB1), gaps={(15, 23)}); k.yard(1, 26, 5, 30, inside=(RUB1, 13), gaps={(5, 28)})
    m.fill('road', 10, 18, 10, 31); m.fill('road', 6, 28, 10, 28); m.fill('road', 11, 23, 14, 23)
    for (x, y, r, s) in ((3, 22, 2, 1), (14, 29, 2, 2), (26, 28, 3, 3), (20, 30, 1, 4)): m.blob('trees', x, y, r, seed=s)
    from vanguard import mound
    mound(lambda x, y, t, c: k.put(x, y, t), 22, 25, 3, 2)
    for y in range(H):
        for x in range(W):
            if (x, y) not in wet and m.cls[y][x] == 'grass' and (x, y) not in m.fixed and rnd.random() < 0.12:
                m.cls[y][x] = 'trees'
    for p in list(wet):
        if p in m.fixed: wet.discard(p)
    for (x, y) in UNITS - SWIM:
        wet.discard((x, y))
        if (x, y) not in m.fixed and m.cls[y][x] != 'road': m.cls[y][x] = 'grass'
    for (x, y) in SWIM:
        if (x, y) not in m.fixed: wet.add((x, y))
    for p in bridges: wet.discard(p)
    for p in wet: m.cls[p[1]][p[0]] = 'water'
    for p in bridges: m.cls[p[1]][p[0]] = 'any'
    deep = {(x, y) for (x, y) in wet if all((x + dx, y + dy) in wet for dx in (-1, 0, 1) for dy in (-1, 0, 1))
            and not (6 <= x <= 9 and 11 <= y <= 13)}
    m.post = lambda grid: post_ts1(R, m, grid, wet, bridges, UNITS - SWIM, deep)
    return 1, m
