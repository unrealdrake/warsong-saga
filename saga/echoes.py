"""S36 Labyrinth of Echoes - crystal caves under Seneferia (2026-12-17, crystal tileset 20 drawn over cave tileset 6).

Passport: the caves remember every word; the Lich sits in the Echo Hall beside the great abyss.
  1 the Hall of Arrival (NE)      - deploy (17..30, 2..12), a tall crystal hall; Seraphine (22,3)
  2 the abyss (centre)            - a bottomless pit, impassable to everyone; two stone spans cross it
  3 the Echo Hall (W of the pit)  - the Lich (13,16) in a ring of crystal columns
  4 the Whispering Gallery (NW)   - the second Lich (11,8)
  5 the west chamber              - the grave knight (4,14)
  6 the crypt (SW)                - the necromancer (4,28)
  7 the Mirror Garden (S)         - gorgons (15,27), (20,25) among crystal clusters: their victims stand as statues
  8 the geode cave (SE)           - the beast (28,25) among glowing geodes
  9 crystal clusters              - single crystal crags in the halls: cover and obstacles"""
from mapgen import Sketch
from terrain_art import h

ABYSS, GEODE, BR_V, BR_H, BOULDER1, BOULDER2, SHARDS = 24, 23, 33, 34, 21, 22, 38


def design(R):
    m = Sketch(R, 32, 32); m.fill('wall')
    fx = lambda x, y, t, cls='any': (m.fixed.__setitem__((x, y), t), m.cls[y].__setitem__(x, cls))
    # halls
    m.blob('floor', 24, 6, 6, seed=361)                          # the Hall of Arrival
    m.fill('floor', 16, 2, 29, 4); m.fill('floor', 26, 8, 30, 12)
    m.blob('floor', 12, 16, 5, seed=362)                         # the Echo Hall
    m.blob('floor', 10, 7, 3, seed=363)                          # the Whispering Gallery
    m.blob('floor', 4, 14, 3, seed=364)                          # west chamber
    m.blob('floor', 5, 27, 3, seed=365)                          # the crypt
    m.blob('floor', 18, 26, 6, seed=366)                         # the Mirror Garden
    m.blob('floor', 27, 25, 4, seed=367)                         # the geode cave
    # winding galleries, 3 wide, a ring through every hall
    for pts in ([(18, 7), (14, 6), (10, 7)], [(10, 9), (11, 12), (12, 14)], [(9, 16), (6, 15), (4, 14)],
                [(4, 17), (3, 22), (5, 27)], [(7, 27), (12, 28), (16, 27)], [(21, 26), (27, 25)],
                [(28, 12), (29, 18), (28, 23)], [(14, 20), (16, 23)], [(6, 10), (5, 12)]):
        m.path('floor', pts, 3, seed=368, wobble=1)
    # the abyss: a rock rim, the pit inside; one span north-south from the Hall of Arrival to the garden road,
    # one stone bridge spans the abyss
    m.blob('wall', 21, 17, 6, seed=370); m.blob('void', 21, 17, 4, seed=372, rough=0.5)
    m.blob('void', 23, 20, 2, seed=373)
    ys = [y for y in range(32) if m.cls[y][20] == 'void']
    for y in range(min(ys), max(ys) + 1): fx(20, y, BR_V, 'bridge')
    m.path('floor', [(20, 9), (20, min(ys) - 1)], 2, wobble=0); m.path('floor', [(20, max(ys) + 1), (19, 24)], 2, wobble=0)
    # crystal clusters and statues
    import crystal_art as CA
    ring = (((11, 14), (10, 14), (10, 13)), ((14, 14), (15, 14), (15, 13)), ((10, 17), (9, 17), (9, 18)),
            ((14, 18), (15, 18), (15, 19)), ((12, 19), (12, 20), (11, 20)))
    for i, pair in enumerate(ring):              # the ring of crystal columns round the Lich
        for j, (x, y) in enumerate(pair): fx(x, y, CA.CLUSTERS[(i + j) % 3], 'wall')
    for i, (x, y) in enumerate(((25, 3), (26, 3), (26, 2), (21, 8), (21, 9), (22, 9), (30, 4), (30, 5), (29, 5),
                                (17, 28), (17, 29), (16, 29), (21, 28), (22, 28), (22, 29))):
        fx(x, y, CA.CLUSTERS[i % 3], 'wall')     # crystal outcrops in the halls, three cells each
    for (x, y, t) in ((16, 25, BOULDER1), (19, 29, BOULDER2), (14, 26, BOULDER1)): fx(x, y, t)   # gorgons' statues
    for (x, y) in ((26, 23), (29, 26), (25, 27)): fx(x, y, GEODE)
    for (x, y) in ((3, 26), (3, 27), (4, 27), (7, 29), (8, 29), (2, 13), (2, 12)): fx(x, y, SHARDS, 'rubble')   # heaps of broken crystal

    def post(grid):
        """the pit only where drawn, with ragged brinks (crystal_art.SHORE); three rock tiles only; crystals grow on
        the walls of the halls; halls stay open"""
        import crystal_art as CA
        rock = lambda x, y: CA.ROCKS[(x * 7 + y * 13 + (x * y) % 5) % 3]
        floor = max((t for t in R.tiles if R.terr[t] == 12), key=lambda t: R.freq[t])
        for y in range(32):
            for x in range(32):
                if (x, y) in m.fixed: continue
                t = grid[y][x]
                if m.cls[y][x] == 'void': grid[y][x] = ABYSS
                elif m.cls[y][x] == 'floor' and R.terr[t] in (5, 9, 14): grid[y][x] = floor
                elif R.terr[t] in (5, 9, 14): grid[y][x] = rock(x, y)       # no stray pits, geodes or crags
                elif m.cls[y][x] == 'wall' and R.terr[t] == 12: grid[y][x] = rock(x, y)   # the labyrinth keeps its walls
        pit = lambda x, y: 0 <= x < 32 and 0 <= y < 32 and grid[y][x] == ABYSS
        def key(x, y):
            k = sum(b for b, (dx, dy) in ((1, (0, -1)), (2, (1, 0)), (4, (0, 1)), (8, (-1, 0))) if pit(x + dx, y + dy))
            for b, (dx, dy), o in ((16, (1, -1), 3), (32, (1, 1), 6), (64, (-1, 1), 12), (128, (-1, -1), 9)):
                if not k & o and pit(x + dx, y + dy): k |= b
            return k
        for _ in range(3):                       # rock too thin to hold a brink falls in
            for y in range(32):
                for x in range(32):
                    if (x, y) not in m.fixed and grid[y][x] in CA.ROCKS:
                        k = key(x, y) & 15
                        if k in (5, 10) or bin(k).count('1') >= 3: grid[y][x] = ABYSS
        for y in range(32):
            for x in range(32):
                if (x, y) in m.fixed or grid[y][x] not in CA.ROCKS: continue
                k = key(x, y)
                if k:
                    if k not in CA.SHORE:
                        k = next((c for c in (3, 6, 12, 9) if k & c == c), 0) or next((b for b in (1, 2, 4, 8) if k & b), 0) \
                            or next(b for b in (16, 32, 64, 128) if k & b)
                    grid[y][x] = CA.SHORE[k]
        # crystals grow on the hall walls in veins of three or four, not as single specks
        lip = lambda x, y: (x, y) not in m.fixed and grid[y][x] in CA.ROCKS and any(
            0 <= x + dx < 32 and 0 <= y + dy < 32 and R.terr[grid[y + dy][x + dx]] == 12 for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))
        for y in range(32):
            for x in range(32):
                if not lip(x, y) or h(x, y, 77) < 0.86: continue
                vein, cx, cy = [(x, y)], x, y
                while len(vein) < 4:
                    nxt = [(cx + dx, cy + dy) for dx, dy in ((1, 0), (0, 1), (-1, 0), (0, -1))
                           if 0 <= cx + dx < 32 and 0 <= cy + dy < 32 and (cx + dx, cy + dy) not in vein and lip(cx + dx, cy + dy)]
                    if not nxt: break
                    cx, cy = nxt[0]; vein.append((cx, cy))
                if len(vein) >= 3:
                    for i, (vx, vy) in enumerate(vein): grid[vy][vx] = CA.CLUSTERS[(vx + 2 * vy + i) % 3]
        for y in range(32):                      # no lone specks: a rock alone on the floor, a floor cell alone in the rock
            for x in range(32):
                if (x, y) in m.fixed or not (0 < x < 31 and 0 < y < 31): continue
                nb = [grid[y + dy][x + dx] for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))]
                kinds = {R.terr[t] for t in nb}
                if grid[y][x] in CA.ROCKS and kinds == {12}: grid[y][x] = floor
                elif R.terr[grid[y][x]] == 12 and kinds <= {9} and m.cls[y][x] != 'floor': grid[y][x] = rock(x, y)
        import tilefit                           # each rock cell takes the rock tile whose edges fit its neighbours
        rocks = CA.ROCKS + (13,)
        floors = tuple(t for t in R.tiles if R.terr[t] == 12)
        for _ in range(2):
            tilefit.settle(R, grid, rocks, [(x, y) for y in range(32) for x in range(32)
                                            if (x, y) not in m.fixed and grid[y][x] in rocks])
            tilefit.settle(R, grid, floors, [(x, y) for y in range(32) for x in range(32)
                                             if (x, y) not in m.fixed and grid[y][x] in floors])
    m.post = post
    return 6, m
