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
    m.blob('floor', 16, 16, 5, seed=162)                         # the bone field
    m.blob('floor', 25, 6, 5, seed=163)                          # dragon's hall
    m.blob('floor', 28, 12, 2, seed=164)                         # ant nest
    m.blob('floor', 6, 7, 3, seed=165); m.blob('floor', 10, 4, 1, seed=166)      # petrified grotto, slime niche
    m.blob('floor', 4, 23, 3, seed=167)                          # west ants' chamber
    m.blob('floor', 25, 24, 4, seed=168)                         # slime pit
    for pts, w in (([(16, 20), (16, 22)], 3), ([(9, 9), (11, 12), (13, 14)], 2), ([(6, 10), (4, 14), (6, 18), (4, 21)], 2),
                   ([(5, 23), (11, 23)], 2), ([(19, 14), (21, 12)], 2), ([(19, 12), (19, 11)], 2),
                   ([(21, 24), (22, 24)], 2), ([(27, 9), (28, 12)], 2), ([(25, 21), (27, 18)], 2), ([(10, 4), (12, 2)], 1)):
        m.path('floor', pts, w, seed=169, wobble=0)
    # the lava river: from the north edge down to the east edge, 2 wide
    m.path('void', [(11, 0), (13, 4), (18, 8), (23, 11), (27, 14), (31, 18)], 2, seed=170, wobble=1)
    m.blob('void', 28, 3, 1, seed=171); m.blob('void', 27, 26, 1, seed=172); m.blob('void', 21, 27, 1, seed=173)
    # bridges: every lava cell in the bridge columns becomes charred planks (north-south)
    for bx, (y0, y1) in ((19, (5, 12)), (20, (5, 12)), (27, (12, 19)), (28, (12, 19))):
        for y in range(y0, y1 + 1):
            if m.cls[y][bx] == 'void': fx(bx, y, BR_V, 'bridge')
        ys = [y for y in range(y0, y1 + 1) if m.cls[y][bx] == 'bridge']
        for y in (min(ys) - 2, min(ys) - 1, max(ys) + 1, max(ys) + 2):       # solid landings at both ends
            if 0 <= y < 32 and m.cls[y][bx] == 'wall': m.cls[y][bx] = 'floor'
    # lava is fixed: the quilt (sampled from the one original cave map) never puts the chasm tile beside a floor and
    # would turn the river into floor; under the ember tileset lava may touch anything
    for y in range(32):
        for x in range(32):
            if m.cls[y][x] == 'void': fx(x, y, LAVA, 'void')
    # the hoard, bones, the petrified, vents
    fx(26, 4, CHEST); fx(25, 4, SKULL); fx(22, 5, SKULL)
    for (x, y) in ((14, 15), (18, 17), (13, 18), (17, 14), (10, 24)): fx(x, y, SKULL)
    for (x, y) in ((15, 13), (19, 16)): m.fill('rubble', x, y, x, y)
    fx(27, 5, CHEST); fx(24, 3, SKULL); fx(28, 6, SKULL); fx(23, 8, SKULL); fx(29, 10, SKULL)    # the hoard
    for (x, y) in ((12, 14), (20, 15), (15, 19), (11, 17), (21, 18), (8, 22), (24, 21), (3, 9)): fx(x, y, SKULL)
    for (x, y) in ((13, 16), (14, 16), (14, 17)): fx(x, y, LAVA, 'void')                 # a fissure in the bone field
    for (x, y) in ((22, 2), (23, 2), (30, 7), (30, 8)): fx(x, y, LAVA, 'void')            # pools in the dragon's hall
    for (x, y, t) in ((4, 6, BOULDER1), (9, 7, BOULDER1), (7, 12, BOULDER2)): fx(x, y, t)  # more of the petrified
    for (x, y, t) in ((6, 6, BOULDER1), (8, 9, BOULDER2), (5, 8, BOULDER2)): fx(x, y, t)
    for (x, y) in ((12, 21), (20, 21), (11, 15), (21, 4), (2, 20), (26, 22)): fx(x, y, VENT)
    def post(grid):
        """the original cave fills thick rock with the chasm tile (black), which the ember tileset paints as lava:
        lava belongs only where it was drawn, so other chasm cells become solid rock"""
        rocks = sorted((t for t in R.tiles if R.terr[t] == 9 and t not in (VENT, BOULDER1, BOULDER2)),
                       key=lambda t: -R.freq[t])[:3]
        for y in range(32):
            for x in range(32):
                if (R.terr[grid[y][x]] == 14 or grid[y][x] == VENT) and (x, y) not in m.fixed:
                    grid[y][x] = rocks[(x * 7 + y * 13 + (x * y) % 5) % len(rocks)]
        floor = max((t for t in R.tiles if R.terr[t] == 12), key=lambda t: R.freq[t])
        for y in range(32):                      # every cave drawn as floor stays open (the quilt may wall a passage)
            for x in range(32):
                if m.cls[y][x] == 'floor' and (x, y) not in m.fixed and R.terr[grid[y][x]] in (5, 9, 14):
                    grid[y][x] = floor
    m.post = post
    return 6, m
