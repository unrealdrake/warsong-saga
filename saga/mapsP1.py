"""New maps for scenarios 1-20. Each design returns (tileset, sketch); quilt() turns it into tiles.
Original scenario indices used for stamps (0-based): 0 Baltia castle, 1 road to Sulras, 2 Sulras,
6 Anzel, 9 Valk (castle on the lake), 10 Dalsis, 12 stone city, 13 town, 15 cave, 17 Seneferia ruins."""
import os
from mapgen import TileRules, Sketch, quilt, seams, tidy, repair, bridges

SAMPLES = {1: [0, 5, 9, 10, 17], 2: [2, 12, 13], 3: [1, 3, 4, 6, 7, 8, 14, 16], 6: [15], 7: [11, 18, 19]}
_rules = {}


def rules(rom, ts):
    if ts not in _rules:
        _rules[ts] = TileRules(rom, ts, SAMPLES[ts])
    return _rules[ts]


def design(n, R):
    """returns a Sketch for scenario n (1..20)"""
    if n == 1:      # Baltia burns: the castle in the north-east, the escape across the southern river
        m = Sketch(R, 32, 32); m.fill('grass')
        m.stamp(0, 5, 0, 25, 13, at=(10, 0))
        m.path('water', [(0, 22), (10, 20), (20, 24), (31, 21)], 3, seed=11)
        m.path('road', [(19, 14), (19, 31)], 2, wobble=0)
        m.blob('trees', 4, 8, 5, seed=12); m.blob('trees', 4, 28, 4, seed=13); m.blob('trees', 28, 29, 3, seed=14)
        m.fill('shallow', 4, 21, 6, 23)                        # a ford in the west
        m.fill('bridge', 18, 21, 19, 26)                       # the road crosses on a bridge (was a road drawn into the water)
        return 1, m
    if n == 2:      # mountain road to Sulras: two passes, a burned bridge, the city gate in the north
        m = Sketch(R, 32, 64); m.fill('grass')
        m.stamp(1, 4, 0, 28, 3, at=(4, 0))
        m.blob('peak', 6, 20, 6, seed=21); m.blob('peak', 26, 24, 6, seed=22); m.blob('peak', 10, 46, 7, seed=23)
        m.blob('peak', 27, 52, 5, seed=24)
        m.path('water', [(0, 32), (12, 34), (20, 31), (31, 34)], 3, seed=25)
        m.fill('shallow', 15, 31, 17, 35)
        m.path('road', [(16, 63), (18, 50), (16, 36), (16, 28), (14, 12), (16, 4)], 2, seed=26)
        m.blob('trees', 24, 40, 4, seed=27); m.blob('trees', 4, 58, 4, seed=28); m.blob('trees', 26, 10, 4, seed=29)
        return 3, m
    if n == 3:      # night in Sulras: canals split the town, the church square in the middle
        m = Sketch(R, 64, 32); m.fill('grass')
        m.stamp(2, 8, 18, 36, 31, at=(18, 10))                 # the palace/church block
        m.stamp(2, 40, 2, 62, 12, at=(2, 0))
        m.stamp(2, 40, 22, 62, 30, at=(42, 22))
        m.path('water', [(0, 8), (63, 8)], 2, seed=31, wobble=0)
        m.path('road', [(0, 26), (63, 26)], 2, wobble=0); m.path('road', [(48, 0), (48, 31)], 2, wobble=0)
        return 2, m
    if n == 4:      # the drowned wood: forest, swamps and three clearings
        m = Sketch(R, 32, 32); m.fill('trees')
        for i, (x, y, r) in enumerate(((8, 8, 3), (22, 6, 4), (12, 22, 4), (26, 24, 3), (17, 14, 2))):
            m.blob('shallow' if i % 2 else 'water', x, y, r, seed=40 + i)
        for i, (x, y, r) in enumerate(((20, 15, 4), (5, 27, 3), (27, 13, 3))):
            m.blob('grass', x, y, r, seed=50 + i)
        m.path('road', [(0, 16), (31, 18)], 2, seed=44)
        return 3, m
    if n == 5:      # the ridge pass: Lance holds the high ground at the end of a valley
        if os.environ.get('SAGA_DRAFT'):         # see saga/vanguard.py; draft until the user approves it
            import vanguard
            return vanguard.design(R)
        m = Sketch(R, 32, 32); m.fill('grass')
        m.blob('peak', 6, 10, 7, seed=55); m.blob('peak', 26, 10, 7, seed=56)
        m.blob('peak', 3, 27, 4, seed=57); m.blob('peak', 29, 27, 4, seed=58)
        m.path('road', [(16, 31), (16, 0)], 2, seed=59)
        m.blob('trees', 12, 22, 4, seed=60); m.blob('trees', 22, 20, 3, seed=61)
        return 3, m
    if n == 6:      # the siege of Baltia from the river side
        m = Sketch(R, 32, 32); m.fill('grass')
        m.stamp(0, 5, 0, 25, 13, at=(5, 3))
        m.path('water', [(0, 20), (31, 19)], 3, seed=62)
        m.fill('bridge', 18, 18, 19, 22)                        # bridge across the river
        m.blob('trees', 28, 6, 4, seed=63); m.blob('trees', 4, 28, 4, seed=64); m.blob('trees', 27, 28, 4, seed=65)
        return 1, m
    if n == 7:      # Anzel in the plain, a river behind it, hills in the south
        m = Sketch(R, 64, 32); m.fill('grass')
        m.stamp(6, 46, 2, 57, 11, at=(26, 6))
        m.path('water', [(0, 2), (30, 3), (63, 1)], 2, seed=71)
        m.blob('peak', 8, 24, 6, seed=72); m.blob('peak', 54, 25, 6, seed=73)
        m.blob('trees', 14, 10, 5, seed=74); m.blob('trees', 48, 14, 5, seed=75)
        m.path('road', [(0, 18), (31, 13), (63, 20)], 2, seed=76)
        return 3, m
    if n == 8:      # the pursuit: the enemy runs for the dark wood in the north-west
        if os.environ.get('SAGA_DRAFT'):         # see saga/pursuit.py; draft until the user approves it
            import pursuit
            return pursuit.design(R)
        m = Sketch(R, 32, 32); m.fill('grass')
        m.blob('trees', 4, 4, 7, seed=81)
        m.path('water', [(31, 6), (18, 12), (14, 31)], 2, seed=82)
        m.fill('shallow', 15, 19, 18, 20)
        m.blob('peak', 26, 26, 4, seed=83); m.blob('trees', 22, 18, 3, seed=84)
        return 3, m
    if n == 9:      # the delta of the Worth: three channels, islands and two fords
        m = Sketch(R, 64, 32); m.fill('grass')
        m.path('water', [(0, 8), (63, 10)], 4, seed=91)
        m.path('water', [(0, 16), (63, 17)], 3, seed=92)
        m.path('water', [(0, 23), (63, 24)], 3, seed=93)
        m.fill('shallow', 12, 6, 13, 26); m.fill('shallow', 50, 7, 51, 26)
        m.blob('trees', 30, 3, 4, seed=94); m.blob('trees', 32, 29, 4, seed=95)
        return 3, m
    if n == 10:     # Valk on its lake, two causeways
        m = Sketch(R, 32, 32); m.fill('water')
        m.stamp(9, 19, 4, 29, 19, at=(11, 6))
        m.fill('grass', 0, 26, 31, 31); m.fill('grass', 0, 0, 5, 31)
        m.path('road', [(5, 14), (11, 14)], 2, wobble=0); m.path('road', [(16, 22), (16, 26)], 2, wobble=0)
        m.blob('trees', 2, 4, 3, seed=101); m.blob('trees', 26, 29, 3, seed=102)
        return 1, m
    if n == 11:     # Dalsis: the fortress-city behind a moat, siege camps all around
        m = Sketch(R, 64, 64); m.fill('grass')
        m.stamp(10, 8, 14, 55, 51, at=(8, 10))
        m.blob('trees', 4, 58, 5, seed=111); m.blob('trees', 58, 58, 5, seed=112)
        m.blob('peak', 60, 4, 4, seed=113); m.blob('peak', 3, 4, 4, seed=114)
        m.path('road', [(32, 63), (32, 50)], 2, wobble=0)
        return 1, m
    if n == 12:     # the Twin Towers: two halls joined by a bridge-corridor
        if os.environ.get('SAGA_DRAFT'):         # see saga/towers.py; draft until the user approves it
            import towers
            return towers.design(R)
        m = Sketch(R, 32, 32); m.fill('void')
        m.fill('floor', 2, 2, 13, 29); m.fill('floor', 18, 2, 29, 29); m.fill('floor', 13, 14, 18, 17)
        m.fill('wall', 7, 8, 8, 22); m.fill('wall', 23, 8, 24, 22)
        return 7, m
    if n == 13:     # the city of stone: ruins and rubble, the mirror square in the north
        m = Sketch(R, 32, 64); m.fill('grass')
        m.stamp(12, 0, 0, 31, 12, at=(0, 12))
        m.stamp(12, 0, 30, 31, 40, at=(0, 26))
        for i, (x, y) in enumerate(((6, 44), (24, 48), (14, 56), (26, 6), (5, 4))):
            m.blob('rubble', x, y, 3, seed=130 + i)
        m.path('road', [(16, 63), (16, 0)], 2, seed=136)
        return 2, m
    if n == 14:     # a village in a forest clearing, wolves all around
        m = Sketch(R, 64, 32); m.fill('trees')
        m.blob('grass', 32, 16, 13, seed=141)
        m.stamp(13, 26, 4, 48, 18, at=(21, 9))
        m.path('road', [(0, 16), (63, 16)], 2, seed=142)
        m.blob('water', 52, 26, 3, seed=143)
        return 2, m
    if n == 15:     # a harbour town; the dragon comes from the sea
        m = Sketch(R, 32, 32); m.fill('grass')
        m.fill('water', 22, 0, 31, 31); m.blob('water', 24, 16, 6, seed=151)
        m.stamp(2, 8, 18, 22, 30, at=(1, 18))
        m.blob('peak', 6, 4, 4, seed=152); m.blob('trees', 14, 8, 4, seed=153)
        m.path('road', [(8, 17), (16, 2)], 2, seed=154)
        return 2, m
    if n == 16:     # the dragon's lair under Allenst: see saga/allenst.py (passport there)
        import allenst
        return allenst.design(R)
    if n == 17:     # wings over Seneferia: ash valleys between peaks
        m = Sketch(R, 32, 64); m.fill('grass')
        for i, (x, y, r) in enumerate(((5, 10, 5), (26, 18, 6), (6, 34, 6), (25, 44, 5), (10, 54, 4))):
            m.blob('peak', x, y, r, seed=170 + i)
        m.path('road', [(16, 63), (14, 40), (18, 20), (15, 0)], 2, seed=176)
        m.blob('trees', 20, 30, 4, seed=177)
        return 3, m
    if n == 18:     # Seneferia, the sand-swallowed capital: see saga/seneferia.py (passport there)
        import seneferia
        return seneferia.design(R)
    if n == 19:     # the catacombs under Seneferia: see saga/crypt.py (passport there)
        if os.environ.get('SAGA_DRAFT'):         # draft until the user approves it
            import crypt
            return crypt.design(R)
        m = Sketch(R, 32, 32); m.fill('void')
        for x0, y0, x1, y1 in ((1, 1, 10, 9), (14, 1, 30, 7), (1, 13, 8, 30), (12, 11, 22, 21), (24, 11, 30, 30), (10, 24, 22, 30)):
            m.fill('floor', x0, y0, x1, y1)
        for x0, y0, x1, y1 in ((10, 4, 14, 5), (4, 9, 5, 13), (8, 16, 12, 17), (22, 15, 24, 16), (17, 21, 18, 24), (27, 7, 28, 11)):
            m.fill('floor', x0, y0, x1, y1)
        return 7, m
    if n == 20:     # the heart of the shrine: the altar above, a great hall and two side chapels
        if os.environ.get('SAGA_DRAFT'):         # see saga/confine.py; draft until the user approves it
            import confine
            return confine.design(R)
        m = Sketch(R, 64, 64); m.fill('void')
        m.stamp(19, 20, 0, 43, 20, at=(20, 0))
        m.fill('floor', 14, 21, 49, 44); m.fill('floor', 2, 30, 13, 50); m.fill('floor', 50, 30, 61, 50)
        m.fill('floor', 26, 45, 37, 62); m.fill('wall', 20, 30, 22, 36); m.fill('wall', 41, 30, 43, 36)
        return 7, m
    raise ValueError(n)


def build(rom, n, seed=0):
    ts = {1: 1, 2: 3, 3: 2, 4: 3, 5: 3, 6: 1, 7: 3, 8: 3, 9: 3, 10: 1, 11: 1, 12: 7, 13: 2, 14: 2, 15: 2,
          16: 6, 17: 3, 18: 1, 19: 7, 20: 7}[n]
    R = rules(rom, ts)
    m = design(n, R)
    ts2, sk = m
    assert ts2 == ts
    grid = quilt(sk, seed=seed + n * 13)
    tidy(R, sk, grid)
    bridges(R, sk, grid)
    if not os.environ.get('SAGA_NOREPAIR'):      # S7: changing terrain kinds there stalls an enemy phase - pictures only
        repair(rom, ts, grid, fixed=frozenset(sk.fixed), **({'groups': ()} if n == 7 else {}))
        bridges(R, sk, grid)                     # repair may swap a bridge piece for the other direction
    if getattr(sk, 'post', None): sk.post(grid)  # a design's own last word on the tiles (S16: lava only where drawn)
    return ts, grid, seams(R, grid)
