"""S26 The Oathbreaker - the gate of Anzel opens from the inside (2026-12-18, summer tileset 28 over tileset 3).

Story: after four days of forced march from Valk the heroes reach Anzel, where Bayard's lions still hold the walls,
just as Baldarov - Alfador's old knight, raised by the King as a Death Knight - opens the south gate from the inside.
His host comes down from its camp on the northern rise; the heroes and Bayard arrive over the river from the
south-west.  Defeat the Death Knight at the gate.

Passport:
  1 Anzel (NE)                  - the town wall with corner towers, the west gate and the south gate standing open;
                                  inside: Bayard's hall (keep), the market square with the lion standard (the last
                                  soldier (51,7)), houses; Hadrian (43,7) is already in the streets
  2 the south gate (51,11)      - Baldarov (51,13) waits in the open gate; the gate road goes down to the mill
  3 the mill and its pond (SE)  - the millpond on the river, the mill house, the Bone Captain (53,15) by the sluice
  4 the camp on the rise (NW)   - the Death Knight's host: tents, the black standard, a palisade on the hills; the
                                  ghoul captain (24,8), the knights (34,12) on the road below it
  5 the river                   - from west to east, the king's road bridge (20), a farm bridge (42), a ford (33)
  6 the farmland (S)            - the heroes' road from the south-west: hamlets, wheat and ploughland, haystacks,
                                  orchards; the dread knight (24,16) on the north bank by the bridge
  7 the woods                   - the old wood in the north-west, the east wood beyond the fields"""
import copy
from mapgen import Sketch
import summer_art as A
from vanguard import trail4, river9, stream, scrub
from pursuit import cottage

UNITS = {(15, 23), (18, 25), (21, 27), (24, 28), (28, 29), (32, 30), (51, 7), (22, 24), (18, 28), (51, 13), (43, 7),
         (24, 8), (34, 12), (53, 15), (24, 16)}


def design(R0):
    R = copy.copy(R0)
    R.tiles = [t for t in R0.tiles if t not in A.BAN]
    W, H = 64, 32
    m = Sketch(R, W, H); m.fill('grass')
    fx = lambda x, y, t, cls='any': (m.fixed.__setitem__((x, y), t), m.cls[y].__setitem__(x, cls))
    # 7 the woods
    m.blob('trees', 6, 4, 5, seed=2600); m.blob('trees', 13, 1, 2, seed=2601); m.blob('trees', 2, 13, 2, seed=2602)
    m.blob('trees', 60, 27, 4, seed=2603); m.blob('trees', 55, 30, 2, seed=2604)
    # 4 the rise in the north-west
    m.blob('trees', 34, 3, 2, seed=2605); m.blob('trees', 18, 7, 1, seed=2606)
    # 5 the river and 3 the millpond
    stream(m, [(0, 19), (12, 20), (22, 19), (36, 18), (46, 19), (63, 21)], 2, seed=2607)
    m.fill('water', 47, 19, 55, 23); m.fill('water', 49, 24, 53, 24)
    # roads: the king's road from the south-west to the west gate, the gate road, the farm lanes
    trail4(m, [(16, 31), (19, 26), (20, 22)]); trail4(m, [(20, 16), (20, 12), (28, 9), (37, 6)])
    trail4(m, [(51, 12), (51, 15), (44, 15), (42, 16)]); trail4(m, [(42, 22), (40, 26), (34, 28), (24, 29)])
    trail4(m, [(19, 26), (8, 24), (0, 24)]); trail4(m, [(20, 12), (12, 10), (0, 10)])
    trail4(m, [(33, 15), (31, 12)]); trail4(m, [(33, 22), (30, 26)])
    for y in range(15, 24):
        if m.cls[y][20] == 'water': m.cls[y][20] = 'bridge'
        if m.cls[y][42] == 'water': m.cls[y][42] = 'bridge'
        if m.cls[y][33] == 'water': m.cls[y][33] = 'shallow'
    trail4(m, [(42, 16), (42, 17)]); trail4(m, [(42, 21), (42, 22)])
    # 1 Anzel: the wall ring, the towers, the gates
    for y in range(0, 11): fx(38, y, 45, 'fort')
    for x in range(39, 64): fx(x, 11, 46, 'fort')
    fx(38, 11, 41, 'fort')
    for (x, y, t) in ((38, 4, 41), (38, 5, 'gate'), (38, 6, 'gate'), (38, 7, 40),
                      (49, 11, 41), (50, 11, 'gate'), (51, 11, 'gate'), (52, 11, 'gate'), (53, 11, 41)):
        if t == 'gate': m.fixed.pop((x, y), None); m.cls[y][x] = 'road'
        else: fx(x, y, t, 'fort')
    m.fill('plain', 39, 0, 63, 10)
    # the streets and the market square
    m.fill('road', 39, 5, 49, 6); m.fill('road', 50, 3, 52, 10); m.fill('road', 49, 4, 55, 8)
    fx(54, 5, A.BANNER, 'rubble')                                             # the lion standard
    # Bayard's hall
    for (dx, dy, t) in ((0, 0, 40), (1, 0, 46), (2, 0, 46), (3, 0, 46), (4, 0, 46), (5, 0, 40),
                        (0, 1, 45), (1, 1, 43), (2, 1, 43), (3, 1, 43), (4, 1, 43), (5, 1, 45),
                        (0, 2, 45), (1, 2, 43), (2, 2, 43), (3, 2, 43), (4, 2, 43), (5, 2, 45),
                        (0, 3, 41), (1, 3, 46), (2, 3, 43), (3, 3, 46), (4, 3, 46), (5, 3, 41)):
        fx(57 + dx, 1 + dy, t, 'floor' if t == 43 else 'fort')
    for (x, y) in ((40, 0), (45, 0), (44, 7), (57, 7)): cottage(fx, x, y)
    fx(40, 8, A.HAY, 'plain'); fx(41, 9, A.HAY, 'plain')
    fx(44, 9, A.HAY, 'plain'); fx(62, 9, A.HAY, 'plain')
    # 4 the camp on the rise: palisade, tents, the black standard
    for x in range(21, 32):
        if x not in (25, 26): fx(x, 0, A.PALISADE, 'wall')
    for y in range(0, 6): fx(21, y, A.PALISADE, 'wall')
    for (x, y) in ((23, 2), (27, 1), (30, 3), (24, 5)): fx(x, y, A.TENT, 'plain')
    fx(27, 4, A.BANNER, 'rubble'); fx(31, 6, A.HAY, 'plain')
    # 3 the mill on the pond
    cottage(fx, 56, 17); fx(55, 19, 38, 'rubble')                             # the sluice stones
    # 6 the farmland: hamlets, fields, orchards
    cottage(fx, 3, 21); cottage(fx, 9, 26); cottage(fx, 36, 23, burned=True); cottage(fx, 45, 26)
    for y in range(29, 32):
        for x in range(2, 12): fx(x, y, A.FURROW, 'plain')
        for x in range(36, 47): fx(x, y, A.WHEAT, 'plain')
    for y in range(13, 16):
        for x in range(4, 14): fx(x, y, A.WHEAT, 'plain')
    for (x, y) in ((14, 30), (48, 29), (15, 14), (40, 27), (5, 25)): fx(x, y, A.HAY, 'plain')
    for (x0, y0, x1, y1) in ((24, 21, 30, 24), (12, 16, 17, 17)):
        for y in range(y0, y1 + 1, 2):
            for x in range(x0 + (y // 2) % 2, x1 + 1, 2):
                if (x, y) not in UNITS and (x, y) not in m.fixed and m.cls[y][x] == 'grass': fx(x, y, 18, 'trees')
    m.blob('trees', 46, 15, 1, seed=2609); m.blob('trees', 60, 14, 2, seed=2610)
    for c in list(m.fixed):
        assert c not in UNITS or m.fixed[c] in (A.FURROW, A.WHEAT, 43), c
    for (x, y) in UNITS:
        if m.cls[y][x] in ('peak', 'water', 'deep', 'shallow', 'wall', 'trees'): m.cls[y][x] = 'grass'
    WET = ('water', 'deep', 'shallow')

    def post(grid):
        T = lambda x, y: R0.terr[grid[y][x]]
        wet = {(x, y) for y in range(H) for x in range(W) if m.cls[y][x] in WET}
        wet |= {(x, y) for y in range(H) for x in range(1, W - 1) if (x - 1, y) in wet and (x + 1, y) in wet}
        keep = {(x, y) for y in range(H) for x in range(W) if m.cls[y][x] == 'bridge'}
        wet = river9(grid, wet, W, H, keep, (), block=set(m.fixed) | UNITS)
        for y in range(H):
            for x in range(W):
                if (x, y) not in wet and (x, y) not in m.fixed and T(x, y) in (6, 7): grid[y][x] = 13
        for y in range(H):
            for x in range(W):
                if (x, y) in m.fixed or (x, y) in wet: continue
                if grid[y][x] in (38, 39) and m.cls[y][x] != 'rubble': grid[y][x] = 13
                if grid[y][x] in A.BAN: grid[y][x] = 14 if m.cls[y][x] == 'road' else 13
                if m.cls[y][x] == 'road' and T(x, y) not in (3, 11, 6): grid[y][x] = 14
                if m.cls[y][x] in ('grass', 'plain') and T(x, y) == 3: grid[y][x] = 13
        scrub(grid, m, R0.terr, wet)
    m.post = post
    return 3, m
