"""S31 The Masked Herald - the harbour quarter of Sulras (2026-12-17, harbour tileset 19 drawn over town tileset 2).

Passport: Calais took Sulras in one night; the heroes come in from the west road, Carleon's men are already inside
by the fish market. The Herald waits on the square by the sea gate (SE).
  1 the sea (N)                 - open water along the whole north edge; nobody walks it
  2 the quay (N)                - a cobbled waterfront, 3 wide, the long east-west line of the battle
  3 ships and piers             - three merchant ships moored at the quay; their decks are walkable (rough ground).
                                  The Hollow One (52,2) holds the deck of the black ship in the east
  4 the lighthouse (NE)         - on the end of the mole
  5 warehouses (N)              - a row of big storehouses behind the quay, crates and barrels outside
  6 the fish market (N centre)  - an open square at the quay where Carleon's group starts (35,8)
  7 the canal (centre)          - from the dock basin south into the town, two bridges; the shaman (42,13) behind it
  8 the old graveyard (S)       - fenced, bones in the grass: the Gravelord (32,29) raises the dead here
  9 the Herald's square (SE)    - the open square where Calais waits (55,23), his knight (47,24) at its west gate
 10 west road and gardens (SW)  - where the heroes come in (15..24, 22..27)"""
from mapgen import Sketch
import structures
import harbour_art as HA
from terrain_art import h

SHIP3 = ((10, 11, 12), (15, 16, 17))
SHIP4 = ((10, 11, 21, 12), (15, 16, 22, 17))
SKULL, FENCE_H, FENCE_V = 38, 44, 39
UNITS = {(17, 25), (35, 8), (20, 27), (33, 11), (15, 22), (35, 14), (24, 26), (19, 27), (55, 23), (42, 13), (32, 29),
         (56, 12), (22, 5), (52, 2), (47, 24)}   # deploy, Seraphine and the enemy commanders (story2 S31): keep them clear


def house(m, x0, y0, x1, y1, door='s', seed=0):
    """a log house as the town tileset draws them (structures.house, ts 2): beams, corner posts, beds, a door"""
    structures.house(m, x0, y0, x1, y1, door, ts=2, seed=seed)


def warehouse(m, x0, y0, x1, y1, door='n', seed=0):
    """a storehouse: the log ring of a house, a cobbled floor, crates and barrels stacked inside, a wide door"""
    P = structures.PROPS[2]
    for x in range(x0 + 1, x1): m.fixed[(x, y0)] = m.fixed[(x, y1)] = P['house_h']
    for y in range(y0 + 1, y1): m.fixed[(x0, y)] = m.fixed[(x1, y)] = P['house_v']
    for c in ((x0, y0), (x1, y0), (x0, y1), (x1, y1)): m.fixed[c] = P['house_c']
    for y in range(y0 + 1, y1):
        for x in range(x0 + 1, x1):
            m.fixed[(x, y)] = HA.CRATES if (x * 5 + y * 3 + seed) % 7 == 0 else HA.BARRELS if (x * 3 + y + seed) % 9 == 0 \
                else HA.QUAY
    dy = y0 if door == 'n' else y1
    cx = (x0 + x1) // 2
    for x in (cx, cx + 1): m.fixed[(x, dy)] = HA.QUAY
    for (x, y) in m.fixed:
        if x0 <= x <= x1 and y0 <= y <= y1: m.cls[y][x] = 'any'


BAN = {10, 11, 12, 15, 16, 17, 20, 21, 22, HA.LAMP, HA.TOWER, HA.CRATES, HA.BARRELS}


def design(R0):
    import copy
    R = copy.copy(R0)                            # the quilt must not use the ship / lighthouse / crate slots
    R.ban = BAN; R.tiles = [t for t in R0.tiles if t not in BAN]
    m = Sketch(R, 64, 32); m.fill('grass')
    fx = lambda x, y, t, cls='any': (m.fixed.__setitem__((x, y), t), m.cls[y].__setitem__(x, cls))
    # the sea, the west shore, the quay
    m.fill('water', 0, 0, 63, 3)
    m.blob('water', 0, 8, 4, seed=311); m.fill('water', 0, 4, 1, 12)
    m.fill('road', 3, 4, 63, 6)                                   # the quay
    m.fill('water', 37, 4, 43, 6)                                 # the dock basin
    m.fill('road', 59, 1, 63, 3)                                  # the mole, the lighthouse on its end
    fx(62, 1, HA.LAMP, 'wall'); fx(62, 2, HA.TOWER, 'wall')
    for x in (9, 20, 26, 53, 60): fx(x, 4, HA.LAMP, 'wall')            # lamp posts along the quay
    # ships and piers
    for (x0, y0), ship in (((7, 1), SHIP3), ((24, 1), SHIP4), ((50, 1), SHIP4)):
        for r, row in enumerate(ship):
            for c, t in enumerate(row): fx(x0 + c, y0 + r, t, 'hills')
    for px in (14, 31, 47):
        for y in (1, 2, 3): fx(px, y, HA.PIER_V, 'bridge')
    fx(19, 2, HA.BOAT, 'water'); fx(39, 5, HA.BOAT, 'water'); fx(57, 2, HA.BOAT, 'water')
    # streets
    m.path('road', [(0, 14), (63, 14)], 2, wobble=0)
    m.path('road', [(0, 25), (48, 25)], 2, wobble=0)
    m.path('road', [(27, 4), (27, 31)], 2, wobble=0)
    m.path('road', [(45, 4), (45, 31)], 2, wobble=0)
    m.fill('road', 49, 19, 60, 29)                                # the Herald's square
    m.fill('road', 31, 7, 38, 12)                                 # the fish market
    m.fill('water', 40, 7, 41, 21)                                # the canal
    for (x, y) in ((40, 9), (41, 9), (40, 14), (41, 14), (40, 15), (41, 15)): fx(x, y, HA.PIER_H, 'bridge')
    # warehouses behind the quay, crates and barrels before them
    for i, (x0, y0, x1, y1) in enumerate(((3, 7, 10, 11), (12, 7, 19, 11), (21, 7, 25, 11), (47, 7, 53, 11),
                                          (55, 7, 62, 11))):
        warehouse(m, x0, y0, x1, y1, 'n', seed=i)
    for (x, y) in ((4, 6), (11, 5), (21, 6), (30, 4), (36, 6), (48, 6), (54, 5), (60, 6)):
        fx(x, y, HA.CRATES if (x + y) % 2 else HA.BARRELS, 'road')
    # town houses
    for i, (x0, y0, x1, y1, d) in enumerate(((3, 17, 7, 21, 'n'), (9, 17, 13, 21, 'n'), (19, 17, 24, 21, 'n'),
                                             (30, 17, 35, 22, 'n'), (47, 16, 51, 18, 's'), (53, 16, 57, 18, 's'),
                                             (3, 28, 8, 31, 'n'), (10, 28, 14, 31, 'n'), (37, 27, 43, 31, 'n'),
                                             (61, 19, 63, 23, 'n'), (61, 26, 63, 30, 'n'))):
        house(m, x0, y0, x1, y1, d, seed=i)
    # the old graveyard: a fence ring, bones in the grass
    structures.fence(m, 2, 29, 27, 35, 31, gap=(32, 27))
    m.fill('grass', 30, 28, 34, 30)
    for (x, y) in ((31, 28), (33, 30), (30, 30), (34, 28)): fx(x, y, SKULL, 'grass')
    # the fish market: stalls under awnings, the Herald's square: a fountain basin
    for x0 in (31, 35):                                            # market stalls: a roof with a gable at each end
        fx(x0, 7, 25, 'wall'); fx(x0 + 1, 7, 40, 'wall'); fx(x0 + 2, 7, 40, 'wall'); fx(x0 + 3, 7, 35, 'wall')
    fx(31, 11, HA.CRATES, 'road'); fx(38, 11, HA.BARRELS, 'road')
    for (x, y) in ((52, 24), (57, 24), (52, 27), (57, 27)): fx(x, y, 18, 'trees')   # lime trees on the square
    for (x, y) in ((50, 20), (59, 28), (59, 20)): fx(x, y, HA.BARRELS if x < 55 else HA.CRATES, 'road')
    # gardens
    m.blob('trees', 2, 23, 2, seed=312); m.blob('trees', 22, 29, 2, seed=313); m.blob('trees', 62, 15, 1, seed=314)
    m.blob('trees', 37, 19, 1, seed=315); m.blob('trees', 15, 20, 1, seed=316)
    for i, (x, y, r) in enumerate(((17, 30, 2), (1, 18, 2), (61, 14, 1), (38, 24, 2), (16, 17, 2), (8, 23, 2), (24, 30, 2), (51, 13, 1))):
        m.blob('trees', x, y, r, seed=320 + i)
    for y in range(17, 22): fx(43, y, 18, 'trees')                # limes along the canal
    for x0 in (49, 57):                                            # stalls on the square's south side
        fx(x0, 29, 25, 'wall'); fx(x0 + 1, 29, 40, 'wall'); fx(x0 + 2, 29, 40, 'wall'); fx(x0 + 3, 29, 35, 'wall')
    fx(34, 10, HA.BARRELS, 'road'); fx(32, 10, HA.CRATES, 'road')
    def post(grid):
        """last safety: a reserved slot the repair pass put somewhere -> plain grass / quay"""
        for y in range(32):
            for x in range(64):
                if (x, y) in m.fixed: continue
                if grid[y][x] in BAN: grid[y][x] = 14 if R0.terr[grid[y][x]] in (0, 3) else 13
                if grid[y][x] in (34, 39, 44): grid[y][x] = 43             # stray fence bits the quilt brought
                if 30 <= x <= 34 and 28 <= y <= 30: grid[y][x] = 13             # the graveyard's grass
                if grid[y][x] == SKULL: grid[y][x] = 14                    # bones only in the graveyard
                if grid[y][x] == 18 and m.cls[y][x] != 'trees': grid[y][x] = 13  # trees only in the gardens drawn
                if m.cls[y][x] == 'road' and R0.terr[grid[y][x]] not in (0, 3, 6, 7, 11): grid[y][x] = 14
        wet = lambda x, y: R0.terr[grid[y][x]] in (6, 7) and grid[y][x] not in BAN
        dry = lambda x, y: 0 <= x < 64 and 0 <= y < 32 and not wet(x, y) and R0.terr[grid[y][x]] != 11 \
            and grid[y][x] not in BAN | {HA.BOAT}
        for y in range(32):                      # dry land at the water is the quay
            for x in range(64):
                if (x, y) not in m.fixed and dry(x, y) and R0.terr[grid[y][x]] in (1, 2) and \
                        any(0 <= x + dx < 64 and 0 <= y + dy < 32 and wet(x + dx, y + dy)
                            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                    grid[y][x] = 14
        for y in range(32):                      # water: open, or a quay piece on its land sides
            for x in range(64):
                if (x, y) in m.fixed or not wet(x, y): continue
                k = sum(b for b, (dx, dy) in ((1, (0, -1)), (2, (1, 0)), (4, (0, 1)), (8, (-1, 0))) if dry(x + dx, y + dy))
                if k in (5, 10) or bin(k).count('1') >= 3:          # a one-cell inlet: keep the side with more land
                    k = next(c for c in (4, 1, 2, 8, 6, 12, 3, 9) if k & c == c)
                grid[y][x] = HA.QUAYK[k] if k else (4 if grid[y][x] == 4 else 6)
        T = lambda x, y: R.terr[grid[y][x]]
        for y in range(1, 31):                   # no lone specks of deep water in the shallows, of grass in the meadow
            for x in range(1, 63):
                if (x, y) in m.fixed: continue
                nb = [(x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)]
                ks = {T(*q) for q in nb}
                if len(ks) == 1 and T(x, y) not in ks and T(x, y) in (7, 2, 1) and ks <= {6, 1, 2}:
                    grid[y][x] = next(grid[q[1]][q[0]] for q in nb)
        for y in range(1, 31):                   # crates and barrels come in stacks of two
            for x in range(1, 63):
                if grid[y][x] not in (HA.CRATES, HA.BARRELS): continue
                nb = [(x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)]
                if any(grid[q][p] in (HA.CRATES, HA.BARRELS) for p, q in nb): continue
                for p, q in nb:
                    if (p, q) not in m.fixed and (p, q) not in UNITS and T(p, q) in (3, 0) and grid[q][p] != 38:
                        grid[q][p] = HA.BARRELS if grid[y][x] == HA.CRATES else HA.CRATES; break
        for y in range(1, 31):                   # a path of setts to every door (no door straight onto the grass)
            for x in range(64):
                if grid[y][x] != 46: continue
                for q in (y - 1, y + 1):
                    if (x, q) not in m.fixed and grid[q][x] == 13: grid[q][x] = 14
        for y in range(32):                      # the two squares are paved in flagstones, not street setts
            for x in range(64):
                if (49 <= x <= 60 and 19 <= y <= 29 or 31 <= x <= 38 and 8 <= y <= 12) and grid[y][x] == 14 and (x, y) not in m.fixed:
                    grid[y][x] = HA.FLAGS
        # life in the town: cargo on the quays, small groves on the lawns, lamps by the squares
        free = lambda x, y, kinds: (0 <= x < 64 and 0 <= y < 32 and (x, y) not in m.fixed and (x, y) not in UNITS
                                    and R.terr[grid[y][x]] in kinds and grid[y][x] not in (46, 38))
        for i, (x, y) in enumerate(((5, 6), (12, 5), (17, 6), (28, 4), (45, 6), (49, 4), (56, 6), (62, 5))):
            for j, (cx, cy) in enumerate(((x, y), (x + 1, y))):
                if free(cx, cy, (3,)): grid[cy][cx] = (HA.CRATES, HA.BARRELS)[(i + j) % 2]
        for y in range(8, 32):
            for x in range(1, 63):
                if h(x, y, 501) > 0.86 and free(x, y, (2,)) and all(free(x + dx, y + dy, (2, 1)) for dx in (-1, 0, 1) for dy in (-1, 0, 1)):
                    for dx, dy in ((0, 0), (1, 0), (0, 1))[:2 + (h(x, y, 502) > 0.5)]:
                        grid[y + dy][x + dx] = 18
        for x in range(3, 62, 7):                # lamps along the quay's land edge, clear of warehouse doors
            if free(x, 6, (3,)) and grid[7][x] not in (45, 46) and free(x, 5, (3,)): grid[6][x] = HA.LAMP
        for (x, y) in ((50, 20), (59, 20), (50, 27), (59, 27), (32, 9), (37, 9)):   # the squares' lamps and benches
            if free(x, y, (0, 3)): grid[y][x] = HA.LAMP if (x + y) % 2 else HA.BARRELS
        for (x, y) in ((48, 18), (61, 18), (30, 7), (39, 12)):
            if free(x, y, (3, 0)): grid[y][x] = HA.LAMP
        for y in range(32):                      # the two grasses of the tileset mixed, as the originals lay them
            for x in range(64):
                if (x, y) not in m.fixed and grid[y][x] in (13, 43) and not (30 <= x <= 34 and 28 <= y <= 30):
                    grid[y][x] = 43 if h(x, y, 503) > 0.55 else 13
        import tilefit                           # ... then each takes the grass whose edges the originals show beside its neighbours
        tilefit.settle(R, grid, (13, 43), [(x, y) for y in range(32) for x in range(64)
                                           if (x, y) not in m.fixed and grid[y][x] in (13, 43) and not (30 <= x <= 34 and 28 <= y <= 30)])
        # streets lead somewhere: a road stub ending in the grass (not at a door, wall, quay or the edge) goes back to grass
        for _ in range(6):
            cut = []
            for y in range(1, 31):
                for x in range(1, 63):
                    if (x, y) in m.fixed or R.terr[grid[y][x]] != 3: continue
                    nb = [R.terr[grid[q][p]] for p, q in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1))]
                    if sum(v in (3, 11, 0, 12, 10) for v in nb) <= 1 and not any(v in (8, 9, 6, 7, 10) for v in nb): cut.append((x, y))
            for (x, y) in cut: grid[y][x] = 13
            if not cut: break
    m.post = post
    return 2, m
