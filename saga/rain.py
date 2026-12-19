"""S22 Riders in the Rain - the old road from Dalsis (2026-12-18, autumn tileset 27 over tileset 3).

Story: in a cold autumn rain refugees from Dalsis walk the old road north; Vesna and Lance (13,40), (15,44) guard their
column; Hadrian's riders come up the gorge behind them.  The heroes wait at the waystation on the north hill.

Passport:
  1 the waystation on the north hill - deploy (10..16, 8..14): a stone inn and its stable, a fenced paddock, the road
                                       out north; wraiths cut it from the north corners on turn 4
  2 the river and the mill          - a stone bridge on the road, a ford to the east, the mill and its race to the west
  3 the abandoned carts             - bundles and tents the refugees dropped along the road (y22..34)
  4 the standing stones (E)         - the sorcerer (21,24) on a knoll in a ring of old stones; the ghouls (24,33)
                                       in the east wood below it
  5 the west wood                   - the ghouls (5,24) wait in it
  6 the hamlet                      - Vesna and Lance among cottages, yards and wheat fields (y36..47)
  7 the burned watchpost            - the riders' work at the mouth of the gorge
  8 the gorge (S)                   - between rock walls: Hadrian (17,60) and Dread (7,56) ride up it"""
import copy
from mapgen import Sketch
import autumn_art as A
from vanguard import trail4
from pursuit import cottage

UNITS = {(12, 8), (14, 10), (10, 10), (16, 12), (12, 12), (14, 14), (13, 40), (15, 44), (17, 60), (7, 56), (21, 24),
         (24, 33), (5, 24), (6, 2), (25, 2)}


def design(R0):
    R = copy.copy(R0)
    R.tiles = [t for t in R0.tiles if t not in A.BAN]
    W, H = 32, 64
    m = Sketch(R, W, H); m.fill('grass')
    fx = lambda x, y, t, cls='any': (m.fixed.__setitem__((x, y), t), m.cls[y].__setitem__(x, cls))
    # 8 the gorge: rock walls with foothills, the road up its floor
    for i, (x, y, r) in enumerate(((3, 52, 5), (28, 54, 5), (2, 61, 4), (29, 62, 4), (6, 47, 2), (26, 47, 2))):
        m.blob('hills', x, y, r + 2, seed=2200 + i)
    for i, (x, y, r) in enumerate(((2, 53, 4), (29, 55, 4), (1, 62, 3), (30, 62, 3))):
        m.blob('peak', x, y, r, seed=2210 + i)
    # side woods and hills of the valley
    m.blob('trees', 4, 25, 4, seed=2220); m.blob('trees', 2, 31, 3, seed=2221)              # 5 the west wood
    m.blob('trees', 26, 34, 4, seed=2222); m.blob('trees', 29, 28, 3, seed=2223)            # the east wood
    m.blob('hills', 22, 24, 3, seed=2224)                                                   # 4 the knoll
    m.blob('trees', 25, 5, 3, seed=2225); m.blob('trees', 4, 4, 3, seed=2226); m.blob('hills', 28, 12, 3, seed=2227)
    m.blob('trees', 3, 14, 2, seed=2228); m.blob('trees', 28, 43, 3, seed=2229); m.blob('trees', 3, 40, 2, seed=2230)
    # 2 the river, the bridge, the ford, the mill
    m.path('water', [(0, 19), (8, 17), (15, 19), (22, 18), (31, 20)], 3, seed=2231)
    for x in range(0, 12):                      # no lone water bump at the house door north of the river
        if m.cls[16][x] == 'water': m.cls[16][x] = 'plain'
    m.fill('shallow', 24, 16, 25, 22)
    cottage(fx, 5, 13)                                               # the mill on the north bank
    fx(6, 16, 43, 'floor')
    # the road from the gorge to the north edge; side tracks
    trail4(m, [(16, 63), (17, 56), (15, 50), (14, 44), (14, 36), (15, 30), (14, 24), (14, 15), (13, 7), (15, 0)])
    trail4(m, [(14, 26), (20, 25)]); trail4(m, [(25, 23), (25, 14), (21, 11)]); trail4(m, [(13, 13), (7, 16)])
    m.fill('bridge', 14, 16, 14, 22)
    # 1 the waystation: the inn and its stable, a paddock, the yard
    m.fill('plain', 8, 5, 20, 15)
    cottage(fx, 16, 4); cottage(fx, 8, 4)
    for x in range(17, 22): fx(x, 9, A.PALISADE, 'wall')
    for y in range(9, 13): fx(21, y, A.PALISADE, 'wall')
    fx(19, 11, A.HAY, 'plain'); fx(20, 10, A.HAY, 'plain')
    # 3 bundles and tents the refugees left along the road
    for (x, y) in ((12, 28), (17, 31), (11, 33)): fx(x, y, A.TENT, 'plain')
    for (x, y) in ((16, 27), (12, 35)): fx(x, y, A.HAY, 'plain')
    # 4 the standing stones on the knoll
    for (x, y) in ((20, 22), (23, 22), (19, 25), (23, 26)): fx(x, y, 38, 'rubble')
    m.blob('trees', 9, 30, 2, seed=2232); m.blob('hills', 7, 34, 2, seed=2233); m.blob('trees', 20, 33, 1, seed=2234)
    fx(9, 25, A.BANNER, 'rubble')                                    # a Dalsis banner dropped in the flight
    # 6 the hamlet: cottages, yards, wheat
    m.fill('plain', 8, 37, 21, 47)
    cottage(fx, 8, 38); cottage(fx, 17, 37); cottage(fx, 18, 43, burned=True)
    for y in range(40, 47):
        for x in range(2, 8): fx(x, y, A.WHEAT if y < 44 else A.FURROW, 'plain')
    for y in range(48, 51):
        for x in range(19, 26): fx(x, y, A.WHEAT, 'plain')
    fx(5, 42, A.HAY, 'plain'); fx(22, 49, A.HAY, 'plain')
    for x in range(8, 12): fx(x, 46, A.PALISADE, 'wall')
    fx(8, 45, A.PALISADE, 'wall'); fx(8, 44, A.PALISADE, 'wall')
    trail4(m, [(10, 41), (14, 41)]); trail4(m, [(18, 40), (15, 40)])
    # 7 the burned watchpost at the mouth of the gorge
    m.fill('hills', 6, 48, 12, 53)
    for (x, y, t) in ((8, 49, 40), (9, 49, 46), (10, 49, 40), (8, 50, 45), (9, 50, 43), (10, 50, 45),
                      (8, 51, 41), (9, 51, 43), (10, 51, 41)):
        fx(x, y, t, 'floor' if t == 43 else 'fort')
    fx(9, 49, 38, 'rubble'); fx(11, 51, 38, 'rubble')
    if (14, 40) not in m.fixed: m.cls[40][14] = 'road'          # join the diagonal step of the lane
    for c in list(m.fixed):
        assert c not in UNITS, c
    for (x, y) in UNITS:
        if m.cls[y][x] in ('peak', 'water', 'wall', 'trees'): m.cls[y][x] = 'plain'

    def post(grid):
        T = lambda x, y: R0.terr[grid[y][x]]
        for y in range(H):
            for x in range(W):
                if (x, y) in m.fixed: continue
                if grid[y][x] in A.BAN: grid[y][x] = 14 if m.cls[y][x] == 'road' else 13
                if m.cls[y][x] == 'road' and T(x, y) not in (3, 11, 6): grid[y][x] = 14
                if m.cls[y][x] in ('grass', 'plain') and T(x, y) == 3: grid[y][x] = 13
    m.post = post
    return 3, m
