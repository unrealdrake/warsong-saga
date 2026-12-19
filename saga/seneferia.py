"""S18 Seneferia - the map (2026-12-17, desert tileset 17 drawn over castle tileset 1).

Passport: the sand-swallowed capital of the old kingdom.  Naxos the conjurer squats in the Temple of the Golems and
wakes its stone guardians.  The army comes up the caravan road from the south.
  1 caravan road + south gate  - deploy outside the broken south wall; the gate is the way in, breaches the side ways
  2 palm avenue                - from the gate to the plaza: the main line of attack, palms as cover
  3 Golem Plaza                - obelisks (pillars) and braziers before the temple steps; the golems' parade ground
  4 Temple of the Golems       - Naxos (15,16) in the pillared hall, the altar-throne at the far end
  5 old barracks (NW)          - armoured skeletons (6,6) in a half-fallen hall
  6 granary (NE)               - the ant nest (24,5) in a long store hall, its east end collapsed
  7 east watchtower            - skeletons (26,15) in a ruined tower over the oasis road
  8 fallen houses (SW)         - ants (6,25) among broken houses by the wall
  9 the oasis (SE)             - the city's spring, palms; slimes (25,24) on its bank
 10 west gate / NE tower       - where the golems come in on turn 4 (2,15) and (30,2)
  edges: red sandstone crags in the north, dunes and palms outside the walls."""
from mapgen import Sketch
from structures import _box, _fill, prop, ring, rect

TS = 1


def design(R):
    m = Sketch(R, 32, 32); m.fill('grass')
    rub = lambda x, y, s=0: (m.fixed.pop((x, y), None), prop(m, TS, ('rub1', 'rub2')[(x * 7 + y * 3 + s) % 2], x, y))
    # --- background: crags along the north edge, dunes (crags) at the south corners outside the wall
    for i, (x, y, r) in enumerate(((13, 0, 2), (18, 0, 2), (0, 3, 2), (0, 30, 3), (31, 30, 2), (31, 11, 1))):
        m.blob('hills', x, y, r, seed=181 + i)
    # --- the city wall (curtain) x1..30, y1..27, with gates and breaches
    _box(m, TS, 1, 1, 30, 27, 'curtain')
    for x in range(1, 31):                       # the north wall is buried under the crags: only stretches stand
        if not (3 <= x <= 9 or 21 <= x <= 28): m.fixed.pop((x, 1), None); m.cls[1][x] = 'hills' if 11 <= x <= 20 else 'grass'
    for (x, y) in ((1, 14), (1, 15), (1, 16)):   # west gate, fallen
        m.fixed.pop((x, y), None); m.cls[y][x] = 'road'
    for (x, y) in ((29, 1), (30, 1), (30, 2), (30, 3), (29, 2)): rub(x, y)          # the NE tower collapsed
    for (x, y) in ((6, 27), (7, 27), (24, 27), (30, 20), (30, 21)): rub(x, y, 1)     # breaches
    # south gatehouse: two towers flanking a 2-wide gate
    _box(m, TS, 12, 25, 14, 28, 'keep'); _box(m, TS, 17, 25, 19, 28, 'keep')
    _fill(m, TS, 13, 26, 13, 27, 'hall'); _fill(m, TS, 18, 26, 18, 27, 'hall')
    for x in (15, 16):
        for y in (25, 26, 27, 28): m.fixed.pop((x, y), None); m.cls[y][x] = 'road'
    prop(m, TS, 'torch', 13, 26); prop(m, TS, 'torch', 18, 26)
    # --- caravan road from the south edge to the gate, the avenue to the plaza
    m.path('road', [(15, 31), (15, 25)], 2, wobble=0)
    m.path('road', [(15, 24), (15, 21)], 2, wobble=0)
    # --- Golem Plaza: yard paving, obelisks, braziers
    _fill(m, TS, 12, 20, 19, 23, 'yard')
    for x in (12, 19): prop(m, TS, 'pillar', x, 21); prop(m, TS, 'pillar', x, 23)
    prop(m, TS, 'torch', 13, 20); prop(m, TS, 'torch', 18, 20)
    # --- Temple of the Golems: pillared hall, altar-throne, carpet aisle, door to the plaza
    _box(m, TS, 9, 7, 22, 19, 'keep'); _fill(m, TS, 10, 8, 21, 18, 'hall')
    for y in range(10, 19): prop(m, TS, 'carpet', 15, y); prop(m, TS, 'carpet', 16, y)
    prop(m, TS, 'throne', 15, 8); prop(m, TS, 'throne', 16, 8) if False else None
    for x in (14, 17): prop(m, TS, 'banner', x, 8)
    for x in (13, 18): prop(m, TS, 'torch', x, 9)
    for y in (11, 14, 17):
        for x in (11, 20): prop(m, TS, 'pillar', x, y)
    for x in (15, 16): m.fixed.pop((x, 19), None); prop(m, TS, 'stair', x, 19)
    rub(9, 12); rub(9, 13); rub(22, 9)                                           # cracked temple walls
    # --- old barracks NW
    _box(m, TS, 3, 3, 9, 9 - 1, 'keep'); _fill(m, TS, 4, 4, 8, 7, 'hall')
    prop(m, TS, 'stair', 6, 8); prop(m, TS, 'torch', 4, 4)
    for (x, y) in ((3, 3), (4, 3), (3, 4), (5, 3)): rub(x, y)
    # --- granary NE (long hall, the east end fallen)
    _box(m, TS, 20, 3, 29, 8, 'keep'); _fill(m, TS, 21, 4, 28, 7, 'hall')
    prop(m, TS, 'stair', 23, 8)
    for (x, y) in ((27, 4), (28, 4), (28, 5), (29, 5), (29, 6), (27, 8), (28, 8), (29, 8)): rub(x, y, 1)
    # --- east watchtower over the oasis road
    _box(m, TS, 24, 12, 28, 17, 'keep'); _fill(m, TS, 25, 13, 27, 16, 'hall')
    prop(m, TS, 'pillar', 25, 13); prop(m, TS, 'stair', 24, 15); rub(28, 12); rub(28, 13)
    # --- fallen houses SW
    for (x0, y0, x1, y1, d) in ((2, 18, 6, 22, (4, 22)), (7, 21, 10, 24, (8, 21))):
        _box(m, TS, x0, y0, x1, y1, 'keep'); _fill(m, TS, x0 + 1, y0 + 1, x1 - 1, y1 - 1, 'hall'); prop(m, TS, 'stair', *d)
    for (x, y) in ((2, 18), (3, 18), (2, 19), (10, 24), (10, 23)): rub(x, y)
    # --- west garden of palms and the west gate road
    m.blob('trees', 5, 13, 2, seed=187)
    m.path('road', [(2, 15), (8, 15), (8, 21)], 1, wobble=0) if False else m.path('road', [(2, 15), (9, 15)], 1, wobble=0)
    # --- the oasis: spring pond, palms; a path from the plaza
    m.blob('water', 27, 21, 2, seed=188)
    for y in range(18, 26):                     # keep a bank between the pond and the east wall (no lone water by it)
        if m.cls[y][29] == 'water': m.cls[y][29] = 'grass'
    for i, (x, y, r) in enumerate(((24, 20, 1), (29, 24, 1), (25, 18, 1))): m.blob('trees', x, y, r, seed=190 + i)
    m.path('road', [(21, 22), (23, 22)], 1, wobble=0)
    # --- a fallen colonnade north of the temple (the old processional way), palms in its shade
    for x in (11, 13, 18, 20): prop(m, TS, 'pillar', x, 4)
    rub(15, 4); rub(16, 5, 1)
    m.blob('trees', 15, 2, 1, seed=195)
    # --- palms along the avenue and outside the wall
    for (x, y) in ((13, 24), (18, 24), (5, 29), (8, 30), (24, 29), (27, 31), (11, 5), (19, 5), (2, 24)):
        m.fill('trees', x, y, x, y)
    return TS, m
