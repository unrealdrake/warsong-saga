"""New maps for scenarios 21-40 (Part II, 2026-12-08). Every map is drawn from scratch as a sketch (terrain
classes) and quilted into tiles by mapgen, like Part I - but with no stamped pieces of original maps at all:
castles, the abbey, towns, halls and caves are built from walls, floors, moats and roads.
Map size and tileset stay those of the scenario's former map, so the story coordinates (deploy slots, units,
win zones) keep their meaning; the terrain is laid out around them."""
import os
from mapgen import Sketch, quilt, seams, tidy, repair, bridges
from mapsP1 import rules

# scenario -> (tileset, W, H)
SIZE = {21: (1, 32, 32), 22: (3, 32, 64), 23: (2, 64, 32), 24: (3, 32, 32), 25: (1, 32, 32), 26: (3, 64, 32),
        27: (3, 32, 32), 28: (3, 32, 32), 29: (3, 64, 32), 30: (1, 32, 32), 31: (2, 64, 32), 32: (2, 32, 64),
        33: (7, 32, 32), 34: (1, 64, 64), 35: (3, 32, 64), 36: (6, 32, 32), 37: (7, 32, 32), 38: (1, 32, 32),
        39: (3, 32, 32), 40: (7, 64, 64)}

# scenario -> new tileset painted by terrain_art (the layout and terrain rules stay those of SIZE's tileset)
THEME = {24: 11, 27: 10, 32: 12, 35: 10, 39: 11, 40: 13}


def rooms(m, rects):
    for r in rects: m.fill('floor', *r)


def house(m, x0, y0, x1, y1, door='s'):
    """a town house as the originals draw them: a ring of wall around a paved room, one door"""
    m.fill('wall', x0, y0, x1, y1); m.fill('pave', x0 + 1, y0 + 1, x1 - 1, y1 - 1)
    cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
    m.fill('pave', *{'s': (cx, y1, cx, y1), 'n': (cx, y0, cx, y0), 'w': (x0, cy, x0, cy), 'e': (x1, cy, x1, cy)}[door])


def ruin(m, x0, y0, x1, y1, gaps):
    """a burned or broken building: fort walls, a floor, holes knocked in the walls"""
    m.fill('fort', x0, y0, x1, y1); m.fill('floor', x0 + 1, y0 + 1, x1 - 1, y1 - 1)
    for g in gaps: m.fill('floor', *g)


def design(n, R):
    ts, W, H = SIZE[n]
    m = Sketch(R, W, H)
    if n == 21:     # The Coronation: a moated palace; the heroes come over the north bridge, the Herald on the dais
        m.fill('grass')
        m.blob('trees', 3, 3, 3, seed=211); m.blob('trees', 28, 4, 3, seed=212); m.blob('hills', 29, 20, 3, seed=213)
        m.path('road', [(14, 0), (14, 8)], 2, wobble=0)
        m.fill('water', 1, 9, 30, 31)
        m.fill('fort', 3, 10, 28, 29)
        m.fill('floor', 5, 12, 26, 27)
        m.fill('floor', 13, 10, 16, 11)                          # north gate
        m.fill('bridge', 14, 9, 15, 9)
        m.fill('fort', 11, 16, 11, 23); m.fill('fort', 18, 16, 18, 23)     # the nave before the dais
        m.fill('floor', 5, 28, 8, 29); m.fill('floor', 23, 28, 26, 29)     # the two south gates (reinforcements)
        m.fill('bridge', 6, 30, 7, 31); m.fill('bridge', 24, 30, 25, 31)
    elif n == 22:   # Riders in the Rain: a long valley north, a river with one bridge and a ford
        m.fill('grass')
        m.blob('peak', 2, 30, 6, seed=221); m.blob('peak', 29, 26, 6, seed=222); m.blob('peak', 3, 52, 5, seed=223)
        m.blob('peak', 29, 54, 6, seed=224); m.blob('hills', 24, 40, 4, seed=225); m.blob('hills', 6, 42, 3, seed=226)
        m.blob('trees', 22, 6, 4, seed=227); m.blob('trees', 5, 12, 3, seed=228); m.blob('trees', 24, 18, 3, seed=229)
        m.path('water', [(0, 19), (10, 17), (20, 20), (31, 18)], 3, seed=230)
        m.path('road', [(16, 63), (14, 46), (17, 32), (13, 20), (15, 0)], 2, seed=231)
        m.fill('bridge', 12, 16, 14, 21)
        m.fill('shallow', 25, 16, 27, 21)
    elif n == 23:   # The Princess of Dalsis: a walled market town between two woods
        m.fill('grass')
        m.blob('trees', 3, 3, 5, seed=231); m.blob('trees', 60, 4, 5, seed=232); m.blob('trees', 2, 29, 4, seed=233)
        m.blob('trees', 61, 29, 4, seed=234); m.blob('hills', 50, 28, 3, seed=235)
        m.path('water', [(0, 22), (5, 27), (8, 31)], 3, seed=236)              # a brook in the south-west corner
        m.path('road', [(0, 12), (63, 12)], 2, wobble=0); m.path('road', [(32, 0), (32, 31)], 2, wobble=0)
        m.fill('road', 26, 9, 38, 16)                             # market square
        for (x0, y0, d) in ((16, 3, 's'), (22, 3, 's'), (40, 3, 's'), (46, 3, 's'), (16, 16, 'n'), (22, 16, 'n'),
                            (40, 16, 'n'), (46, 16, 'n'), (26, 20, 'n'), (35, 20, 'n'), (52, 6, 'w'), (52, 15, 'w')):
            house(m, x0, y0, x0 + 4, y0 + 4 if y0 < 10 else y0 + 4, d)
    elif n == 24:   # Fog of Allenst: a misty moor between two ridges, Vorn on a knoll by the tarn
        m.fill('grass')
        m.blob('peak', 6, 4, 5, seed=241); m.blob('peak', 16, 12, 4, seed=242); m.blob('peak', 22, 22, 3, seed=243)
        m.blob('hills', 29, 20, 2, seed=244); m.blob('hills', 12, 22, 2, seed=245)
        m.blob('water', 28, 28, 3, seed=246)
        m.blob('trees', 24, 8, 3, seed=247); m.blob('trees', 3, 16, 3, seed=248); m.blob('trees', 14, 29, 3, seed=249)
        m.path('road', [(1, 31), (8, 22), (18, 17), (24, 14), (31, 2)], 2, seed=250)
        m.fill('grass', 0, 20, 9, 31)                                # the deploy meadow stays open
    elif n == 25:   # The Drowned Fortress: a flooded keep in a lake, one causeway from the south-west shore
        m.fill('water')
        m.fill('grass', 0, 18, 31, 31); m.fill('grass', 0, 15, 12, 31)
        m.blob('trees', 3, 28, 3, seed=251); m.blob('trees', 27, 29, 3, seed=252); m.blob('hills', 22, 26, 2, seed=253)
        m.fill('fort', 16, 2, 29, 15)
        m.fill('floor', 18, 4, 27, 13)
        m.fill('shallow', 20, 6, 25, 11); m.fill('deep', 22, 8, 23, 9)   # the drowned courtyard
        m.fill('floor', 16, 13, 17, 14)                                  # breach in the south-west corner
        m.path('bridge', [(12, 17), (15, 14)], 2, wobble=0)
        m.blob('shallow', 8, 7, 2, seed=254); m.blob('shallow', 23, 17, 1, seed=255)
        m.fill('grass', 13, 12, 16, 13)                                  # a rocky islet before the breach
    elif n == 26:   # The Oathbreaker: farmland cut by a river, the Death Knight's camp on the northern rise
        m.fill('grass')
        m.blob('hills', 51, 9, 6, seed=261); m.blob('hills', 30, 6, 4, seed=262)
        m.blob('trees', 8, 6, 5, seed=263); m.blob('trees', 60, 26, 4, seed=264); m.blob('trees', 40, 27, 3, seed=265)
        m.blob('peak', 3, 28, 3, seed=266)
        m.path('water', [(0, 19), (20, 20), (40, 18), (63, 21)], 3, seed=267)
        m.path('road', [(20, 31), (20, 10), (40, 6), (63, 6)], 2, seed=268)
        m.fill('bridge', 19, 17, 21, 22)
        m.fill('shallow', 44, 16, 46, 22)
    elif n == 27:   # Ashes of Anzel: the burned town square, the survivors hold the east ridge
        m.fill('grass')
        m.blob('hills', 29, 6, 3, seed=274); m.blob('trees', 3, 3, 3, seed=275); m.blob('trees', 4, 28, 3, seed=276)
        m.path('road', [(0, 17), (31, 17)], 2, wobble=1, seed=277); m.path('road', [(16, 0), (16, 31)], 2, wobble=1, seed=278)
        ruin(m, 3, 3, 13, 12, [(13, 7, 13, 8), (7, 12, 8, 12), (3, 6, 3, 6)])
        ruin(m, 18, 19, 28, 27, [(18, 22, 18, 24), (22, 19, 24, 19), (28, 25, 28, 25)])   # the burned town hall
        m.fill('fort', 21, 22, 21, 24); m.fill('fort', 25, 22, 25, 24)
    elif n == 28:   # The Mercenary's Price: a ruined hill fort in the north-east above a wooded vale
        m.fill('grass')
        m.blob('hills', 23, 5, 7, seed=281); m.blob('peak', 3, 3, 4, seed=282); m.blob('peak', 31, 25, 3, seed=283)
        m.blob('trees', 12, 18, 4, seed=284); m.blob('trees', 26, 21, 3, seed=285)
        m.fill('fort', 18, 0, 30, 1); m.fill('fort', 30, 0, 31, 8)        # the hill fort's broken walls
        m.path('water', [(0, 9), (10, 12), (16, 22), (14, 31)], 2, seed=286)
        m.path('road', [(2, 31), (9, 20), (13, 12), (24, 6), (31, 4)], 2, seed=287)
        m.fill('bridge', 11, 10, 13, 13)
        m.fill('grass', 0, 17, 8, 31)                                    # the allied camp
    elif n == 29:   # River of Souls: a broad dark river, fords at both ends and an old bridge under the Lich
        m.fill('grass')
        m.fill('deep', 0, 13, 63, 17); m.path('water', [(0, 12), (63, 12)], 1, wobble=0); m.path('water', [(0, 18), (63, 18)], 1, wobble=0)
        m.fill('shallow', 9, 12, 12, 18); m.fill('shallow', 50, 12, 53, 18)
        m.fill('bridge', 33, 12, 34, 18)
        m.blob('trees', 6, 4, 4, seed=291); m.blob('trees', 20, 26, 3, seed=292); m.blob('hills', 52, 26, 4, seed=293)
        m.blob('peak', 60, 28, 3, seed=294); m.blob('hills', 26, 4, 3, seed=295)
        m.path('road', [(33, 31), (33, 19)], 2, wobble=0); m.path('road', [(33, 11), (45, 5), (63, 4)], 2, seed=296)
    elif n == 30:   # The Abbey of Ashes: cloister, chapel and garden; the heroes come up the eastern lane
        m.fill('grass')
        m.blob('trees', 27, 4, 4, seed=301); m.blob('trees', 26, 30, 3, seed=302)
        m.fill('fort', 2, 4, 21, 28)
        m.fill('floor', 4, 6, 19, 26)
        m.fill('fort', 4, 12, 19, 12); m.fill('floor', 11, 12, 13, 12)   # the chapel (north) and its door
        m.fill('grass', 8, 16, 15, 22)                                    # the cloister garden
        m.fill('floor', 20, 15, 21, 18)                                   # east gate
        m.path('road', [(31, 17), (22, 17)], 2, wobble=0)
    elif n == 31:   # The Masked Herald: Sulras' harbour quarter at dusk
        m.fill('grass')
        m.path('road', [(0, 25), (63, 25)], 2, wobble=0); m.path('road', [(0, 9), (63, 9)], 2, wobble=0)
        m.path('road', [(27, 0), (27, 31)], 2, wobble=0); m.path('road', [(45, 0), (45, 31)], 2, wobble=0)
        m.path('water', [(0, 13), (6, 18), (9, 23)], 3, seed=313)               # the old harbour inlet
        m.path('water', [(63, 12), (59, 16), (63, 19)], 3, seed=314)
        m.fill('road', 49, 20, 60, 29)                                     # the square where the Herald waits
        for (x0, y0, d) in ((3, 2, 's'), (10, 2, 's'), (16, 2, 's'), (31, 2, 's'), (37, 2, 's'), (50, 2, 's'),
                            (56, 2, 's'), (12, 11, 'n'), (18, 11, 'n'), (33, 11, 'n'), (50, 11, 'n'), (18, 19, 's'),
                            (12, 19, 's'), (31, 19, 's'), (37, 19, 's'), (33, 27, 'n'), (40, 27, 'n')):
            house(m, x0, y0, x0 + 4, y0 + 4, d)
        m.blob('trees', 3, 28, 2, seed=311); m.blob('trees', 61, 28, 2, seed=312)
    elif n == 32:   # Into the City of Stone: petrified streets from the north gate to the south square
        m.fill('grass')
        m.path('road', [(16, 0), (16, 63)], 3, wobble=0); m.path('road', [(0, 20), (31, 20)], 2, wobble=0)
        m.path('road', [(0, 36), (31, 36)], 2, wobble=0)
        m.fill('road', 11, 3, 21, 9); m.fill('road', 10, 45, 22, 55)        # north gate square, south square
        for (x0, y0, d) in ((2, 2, 'e'), (25, 2, 'w'), (2, 12, 's'), (8, 12, 's'), (20, 12, 's'), (26, 12, 's'),
                            (2, 24, 'n'), (8, 24, 'n'), (26, 24, 'n'), (2, 40, 'e'), (26, 40, 'w'),
                            (2, 57, 'n'), (25, 57, 'n')):
            house(m, x0, y0, x0 + 4, y0 + 4, d)
        for i, (x, y) in enumerate(((12, 30), (24, 31), (6, 49), (27, 50), (14, 16))):
            m.blob('rubble', x, y, 1, seed=320 + i)
    elif n == 33:   # Baldarov: four halls of a fortress, the throne room in the north-east
        m.fill('void')
        rooms(m, [(1, 1, 10, 9), (18, 1, 30, 11), (1, 17, 11, 30), (19, 19, 30, 30),
                  (10, 4, 18, 6), (5, 9, 7, 17), (23, 11, 25, 19), (11, 23, 19, 25)])
        m.fill('wall', 22, 4, 22, 8); m.fill('wall', 27, 4, 27, 8)          # throne-room pillars
    elif n == 34:   # The Dalsis Gambit: the citadel in its moat, four bridges, armies in every quarter
        m.fill('grass')
        m.blob('trees', 6, 6, 6, seed=341); m.blob('trees', 58, 58, 6, seed=342); m.blob('hills', 57, 6, 5, seed=343)
        m.blob('hills', 6, 57, 5, seed=344); m.blob('trees', 52, 30, 3, seed=345); m.blob('trees', 10, 32, 3, seed=346)
        m.fill('water', 21, 21, 43, 43)
        m.fill('fort', 23, 23, 41, 41)
        m.fill('floor', 25, 25, 39, 39)
        m.fill('fort', 29, 30, 35, 30)                                       # the inner keep's wall before Hadrian
        for (x0, y0, x1, y1) in ((31, 21, 33, 24), (31, 40, 33, 43), (21, 31, 24, 33), (40, 31, 43, 33)):
            m.fill('floor', x0, y0, x1, y1)
        m.fill('bridge', 31, 21, 33, 22); m.fill('bridge', 31, 42, 33, 43); m.fill('bridge', 21, 31, 22, 33)
        m.fill('bridge', 42, 31, 43, 33)
        m.path('road', [(32, 0), (32, 20)], 2, wobble=0); m.path('road', [(32, 44), (32, 63)], 2, wobble=0)
        m.path('road', [(0, 32), (20, 32)], 2, wobble=0); m.path('road', [(44, 32), (63, 32)], 2, wobble=0)
    elif n == 35:   # Wings of Ash: an ash valley climbing to the wyrms' crater
        m.fill('grass')
        m.blob('peak', 3, 40, 6, seed=351); m.blob('peak', 28, 42, 6, seed=352); m.blob('peak', 8, 4, 5, seed=353)
        m.blob('peak', 25, 4, 5, seed=354); m.blob('hills', 16, 20, 5, seed=355)
        m.blob('hills', 16, 9, 3, seed=356); m.blob('hills', 6, 24, 3, seed=357); m.blob('hills', 26, 26, 2, seed=358)
        m.blob('trees', 5, 52, 3, seed=359); m.blob('trees', 27, 54, 3, seed=360)
        m.path('road', [(16, 63), (15, 48), (17, 36), (12, 28), (16, 14)], 2, seed=361)
        m.fill('grass', 4, 54, 27, 62)
    elif n == 36:   # Labyrinth of Echoes: winding cave galleries round a central pit
        m.fill('wall')
        for i, (x, y, r) in enumerate(((24, 6, 6), (12, 12, 5), (5, 22, 4), (16, 26, 5), (27, 24, 4))):
            m.blob('floor', x, y, r, seed=360 + i)
        m.path('floor', [(24, 6), (12, 12), (5, 22), (16, 26), (27, 24), (24, 6)], 3, seed=366)
        m.path('floor', [(12, 12), (16, 26)], 2, seed=367)
    elif n == 37:   # The Last Melody: the cathedral nave, choir in the west where Calais sings
        m.fill('void')
        rooms(m, [(3, 13, 29, 28), (2, 2, 11, 8), (19, 2, 29, 8), (6, 8, 8, 13), (23, 8, 25, 13)])
        for x in range(8, 26, 5):
            m.fill('wall', x, 16, x, 16); m.fill('wall', x, 25, x, 25)        # the nave's pillars
        m.fill('wall', 12, 14, 12, 18); m.fill('wall', 12, 23, 12, 27)          # the choir screen
        m.fill('floor', 29, 16, 31, 28)                                         # the west door the heroes came by
    elif n == 38:   # Father and Son: the ruined throne court of Baltia, the dragon behind the east wall
        m.fill('grass')
        m.blob('trees', 3, 3, 3, seed=381); m.blob('trees', 28, 3, 3, seed=382); m.blob('hills', 29, 28, 3, seed=383)
        m.path('road', [(14, 0), (14, 9)], 2, wobble=0)
        m.fill('fort', 3, 9, 25, 27)
        m.fill('floor', 5, 11, 23, 25)
        m.fill('floor', 13, 9, 16, 10)                                          # north gate
        m.fill('fort', 9, 18, 9, 23); m.fill('fort', 20, 18, 20, 23)
        m.blob('rubble', 6, 24, 1, seed=384); m.blob('rubble', 22, 12, 1, seed=385)
        m.fill('floor', 24, 16, 25, 18)                                          # the breach the dragon came through
        m.blob('rubble', 28, 17, 2, seed=386)
    elif n == 39:   # The Dead Wood: a clearing in a dead forest, black pools, paths out in every direction
        m.fill('trees')
        m.blob('grass', 21, 16, 6, seed=391)
        m.blob('water', 8, 12, 2, seed=392); m.blob('shallow', 26, 26, 2, seed=393); m.blob('water', 14, 28, 2, seed=394)
        m.path('grass', [(21, 16), (12, 5)], 2, seed=395); m.path('grass', [(21, 16), (23, 4)], 2, seed=396)
        m.path('grass', [(21, 16), (29, 13)], 2, seed=397); m.path('grass', [(21, 16), (6, 18)], 2, seed=398)
        m.path('grass', [(21, 16), (9, 25), (2, 30)], 2, seed=399); m.path('grass', [(21, 16), (30, 30)], 2, seed=400)
        m.path('grass', [(6, 18), (4, 8)], 2, seed=401)
        m.blob('grass', 12, 5, 2, seed=402); m.blob('grass', 4, 8, 2, seed=403); m.blob('grass', 9, 25, 2, seed=404)
    elif n == 40:   # Song of Ashes: the shrine of Chaos - altar, great hall, side chapels, crypts, south porch
        m.fill('void')
        rooms(m, [(14, 18, 49, 40), (24, 4, 39, 16), (1, 20, 11, 40), (52, 20, 62, 40), (1, 48, 13, 62),
                  (50, 48, 62, 62), (20, 44, 43, 62),
                  (29, 16, 34, 18), (11, 28, 14, 31), (49, 28, 52, 31), (29, 40, 34, 44), (6, 40, 8, 48), (55, 40, 57, 48)])
        for x in range(18, 48, 6):
            m.fill('wall', x, 22, x, 22); m.fill('wall', x, 36, x, 36)
        m.fill('wall', 26, 26, 37, 26); m.fill('wall', 26, 32, 37, 32)            # the dais around the Pale King
        m.fill('floor', 31, 26, 32, 26)
    else:
        raise ValueError(n)
    return ts, m


def build(rom, n, seed=0):
    ts, W, H = SIZE[n]
    R = rules(rom, ts)
    ts2, sk = design(n, R)
    grid = quilt(sk, seed=seed + n * 17)
    tidy(R, sk, grid)
    bridges(R, sk, grid)
    if not os.environ.get('SAGA_NOREPAIR'): repair(rom, ts, grid, fixed=frozenset(sk.fixed)); bridges(R, sk, grid)
    return ts, grid, seams(R, grid)
