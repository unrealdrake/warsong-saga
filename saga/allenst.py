"""S16 Valley of Allenst - the dragon's lair (2026-12-17, ember tileset 18 drawn over cave tileset 6).

Passport: under the burnt valley a lava river splits the old caves; the gold dragon sleeps on its hoard beyond it.
  1 cave mouth + antechamber (S)  - deploy; ash and burnt stumps at the mouth, the way in
  2 the bone field (centre)       - bones of knights who came before (the turn script fires here, rect 13..19 x 14..18)
  3 lava river (NW -> E)          - impassable to everyone (void), the real front line; two charred bridges cross it
  4 the gorgon's bridge           - the gorgon (22,13) holds the near end of the middle bridge
  5 dragon's hall (NE)            - the dragon (24,9) on its hoard (a chest), lava pools, bones
  6 ant nest (E)                  - ants (27,12) in a side cave over the east bridge
  7 petrified grotto (NW)         - gorgon (8,8): boulders are her stone victims; slimes (10,5) in a niche
  8 west tunnels                  - narrow winding passages down to the ants' chamber (4,22)
  9 slime pit (SE)                - slimes (24,24) between bubbling lava pools, the way to the east bridge
 10 fire vents                    - burning cones (impassable) along the walls"""
from mapgen import Sketch

LAVA = 24
VENT, CHEST, SKULL, BOULDER1, BOULDER2, BR_V, BR_H = 23, 15, 44, 21, 22, 33, 34


def design(R):
    m = Sketch(R, 32, 32); m.fill('wall')
    fx = lambda x, y, t, cls='any': (m.fixed.__setitem__((x, y), t), m.cls[y].__setitem__(x, cls))
    # caves
    m.blob('floor', 16, 25, 6, seed=161)                        # antechamber (deploy 12..20 x 22..27)
    m.fill('floor', 13, 28, 19, 31)                              # the cave mouth
    m.blob('floor', 16, 16, 6, seed=162)                         # the bone field
    m.blob('floor', 25, 6, 5, seed=163)                          # dragon's hall
    m.blob('floor', 28, 12, 2, seed=164)                         # ant nest
    m.blob('floor', 6, 7, 4, seed=165); m.blob('floor', 10, 4, 1, seed=166)      # petrified grotto, slime niche
    m.blob('floor', 4, 23, 4, seed=167)                          # west ants' chamber
    m.blob('floor', 25, 24, 4, seed=168)                         # slime pit
    for pts, w in (([(16, 20), (16, 22)], 3), ([(9, 9), (11, 12), (13, 14)], 2), ([(6, 10), (4, 14), (6, 18), (4, 21)], 2),
                   ([(5, 23), (11, 23)], 2), ([(19, 14), (21, 12)], 2), ([(19, 12), (19, 11)], 2),
                   ([(21, 24), (22, 24)], 2), ([(27, 9), (28, 12)], 2), ([(25, 21), (27, 18)], 2), ([(10, 4), (8, 6)], 2)):
        m.path('floor', pts, w, seed=169, wobble=0)
    # the lava river: from the north edge down to the east edge, 2 wide
    # (rock banks first: the original cave never lets the chasm touch a floor, its rock rims shape the edge, and the
    # ember tileset paints the black of those rims as lava too - so the lava meets the rock with the rock's own outline)
    river = [(11, 0), (13, 4), (18, 8), (23, 11), (27, 14), (31, 18)]
    m.path('wall', river, 4, seed=170, wobble=1)
    m.path('void', river, 2, seed=170, wobble=1)
    for i, (x, y, r) in enumerate(((29, 3, 2), (27, 27, 2), (21, 28, 2), (13, 16, 2), (22, 3, 2))):   # lava pools in rock
        m.blob('wall', x, y, r + 1, seed=171 + i); m.blob('void', x, y, r - 1 or 1, seed=171 + i)
    # bridges: every lava cell in the bridge columns becomes charred planks (north-south)
    for bx, (y0, y1) in ((19, (5, 12)), (20, (5, 12)), (27, (12, 19)), (28, (12, 19))):
        for y in range(y0, y1 + 1):
            if m.cls[y][bx] == 'void': fx(bx, y, BR_V, 'bridge')
        ys = [y for y in range(y0, y1 + 1) if m.cls[y][bx] == 'bridge']
        for y in (min(ys) - 2, min(ys) - 1, max(ys) + 1, max(ys) + 2):       # solid landings at both ends
            if 0 <= y < 32 and m.cls[y][bx] == 'wall': m.cls[y][bx] = 'floor'
    # the hoard, bones, the petrified, vents
    fx(26, 4, CHEST); fx(25, 4, SKULL); fx(22, 5, SKULL)
    for (x, y) in ((17, 17), (18, 15), (14, 20), (17, 14), (10, 24)): fx(x, y, SKULL)
    for (x, y) in ((15, 13), (19, 16)): m.fill('rubble', x, y, x, y)
    fx(27, 5, CHEST); fx(24, 3, SKULL); fx(28, 6, SKULL); fx(24, 7, SKULL); fx(29, 10, SKULL)    # the hoard
    for (x, y) in ((12, 14), (20, 15), (15, 19), (11, 17), (21, 18), (8, 22), (24, 21), (3, 9)): fx(x, y, SKULL)
    for (x, y, t) in ((4, 6, BOULDER1), (9, 7, BOULDER1), (7, 12, BOULDER2)): fx(x, y, t)  # more of the petrified
    for (x, y, t) in ((6, 6, BOULDER1), (8, 9, BOULDER2), (5, 8, BOULDER2)): fx(x, y, t)
    for (x, y) in ((12, 21), (20, 21), (11, 15), (21, 4), (2, 20), (26, 22)): fx(x, y, VENT)
    def post(grid):
        """the drawn lava stays lava (the river must not break) and is the only lava; fire vents only where placed;
        floors stay open; every rock cell beside lava gets a shore tile (ember_art.SHORE) so lava eats into the rock"""
        import ember_art
        rocks = sorted((t for t in R.tiles if R.terr[t] == 9 and t not in (VENT, BOULDER1, BOULDER2)),
                       key=lambda t: -R.freq[t])[:3]
        rock = lambda x, y: rocks[(x * 7 + y * 13 + (x * y) % 5) % len(rocks)]
        floor = max((t for t in R.tiles if R.terr[t] == 12), key=lambda t: R.freq[t])
        for y in range(32):
            for x in range(32):
                if (x, y) in m.fixed: continue
                if grid[y][x] == VENT: grid[y][x] = rock(x, y)
                if m.cls[y][x] == 'void': grid[y][x] = LAVA
                elif grid[y][x] == LAVA: grid[y][x] = rock(x, y)              # no stray lava spots in the rock
                if m.cls[y][x] == 'floor' and R.terr[grid[y][x]] in (5, 9, 14): grid[y][x] = floor
        for y in range(32):                      # bridge landings: the lava beside a landing gives way to its bank
            for x in range(32):
                if m.cls[y][x] == 'floor' and (x, y) not in m.fixed:
                    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                        q = (x + dx, y + dy)
                        if 0 <= q[0] < 32 and 0 <= q[1] < 32 and q not in m.fixed and grid[q[1]][q[0]] == LAVA:
                            grid[q[1]][q[0]] = rock(*q)
        seen, st = {(16, 28)}, [(16, 28)]      # cut-off floor pockets (the quilt's) become rock
        while st:
            x, y = st.pop()
            for q in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                if 0 <= q[0] < 32 and 0 <= q[1] < 32 and q not in seen and R.terr[grid[q[1]][q[0]]] not in (5, 9, 14) \
                        and grid[q[1]][q[0]] != LAVA:
                    seen.add(q); st.append(q)
        for y in range(32):
            for x in range(32):
                if (x, y) not in seen and (x, y) not in m.fixed and R.terr[grid[y][x]] not in (5, 9, 14) and grid[y][x] != LAVA:
                    grid[y][x] = rock(x, y)
        isl = lambda x, y: 0 <= x < 32 and 0 <= y < 32 and grid[y][x] == LAVA
        free_rock = lambda x, y: (x, y) not in m.fixed and grid[y][x] in R.tiles and R.terr[grid[y][x]] in (5, 9) \
            and grid[y][x] not in (VENT, BOULDER1, BOULDER2)
        def key(x, y):
            k = sum(b for b, (dx, dy) in ((1, (0, -1)), (2, (1, 0)), (4, (0, 1)), (8, (-1, 0))) if isl(x + dx, y + dy))
            for b, (dx, dy), o in ((16, (1, -1), 3), (32, (1, 1), 6), (64, (-1, 1), 12), (128, (-1, -1), 9)):
                if not k & o and isl(x + dx, y + dy): k |= b
            return k
        for _ in range(4):                       # rock too thin to hold a bank (lava on both or 3 sides) melts
            for y in range(32):
                for x in range(32):
                    if free_rock(x, y) and m.cls[y][x] != 'floor':
                        k = key(x, y) & 15
                        if k in (5, 10) or bin(k).count('1') >= 3: grid[y][x] = LAVA
        for y in range(32):                      # a stray floor cell at the lava's edge becomes its rock bank
            for x in range(32):
                if (x, y) not in m.fixed and m.cls[y][x] != 'floor' and R.terr[grid[y][x]] == 12 and key(x, y) & 15:
                    grid[y][x] = rock(x, y)
        for y in range(32):
            for x in range(32):
                if not free_rock(x, y): continue
                k = key(x, y)
                if not k: continue
                if k not in ember_art.SHORE:     # two lava corners: keep one; an orthogonal side wins
                    k = next((b for b in (1, 2, 4, 8) if k & b), 0) or next(b for b in (16, 32, 64, 128) if k & b)
                    if k & 15:
                        o = k
                        k = next((c for c in (3, 6, 12, 9) if key(x, y) & c == c), o)
                grid[y][x] = ember_art.SHORE[k]
        for y in range(1, 31):                   # no lone specks: a rock alone on the floor becomes floor
            for x in range(1, 31):
                if (x, y) in m.fixed or grid[y][x] not in rocks: continue
                if {R.terr[grid[y + dy][x + dx]] for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))} == {12}: grid[y][x] = floor
        import tilefit                           # each rock cell takes the rock tile whose edges fit its neighbours
        tilefit.settle(R, grid, rocks, [(x, y) for y in range(32) for x in range(32) if (x, y) not in m.fixed and grid[y][x] in rocks])
    m.post = post
    return 6, m
