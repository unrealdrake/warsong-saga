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
THEME = {24: 11, 27: 10, 35: 10}
HANDMADE = {3, 12, 19, 20, 33, 37, 40}      # maps drawn tile by tile (night.py, towers.py, crypt.py, confine.py, melody.py, spire.py), not quilted: mapcheck skips the seam test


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
        import coronation
        return coronation.design(R)
    elif n == 22:   # Riders in the Rain: a long valley north, a river with one bridge and a ford
        import rain
        return rain.design(R)
    elif n == 23:   # The Princess of Dalsis: a walled market town between two woods
        import mirel
        return mirel.design(R)
    elif n == 24:   # Fog of Allenst: a misty moor between two ridges, Vorn on a knoll by the tarn
        import moor
        return moor.design(R)
    elif n == 25:   # The Drowned Fortress: a flooded keep in a lake, one causeway from the south-west shore
        import drowned
        return drowned.design(R)
    elif n == 26:   # The Oathbreaker: the gate of Anzel opens from inside (saga/anzel.py)
        import anzel
        return anzel.design(R)
    elif n == 27:   # Ashes of Anzel: the burned town square, the survivors hold the east ridge
        import ashes
        return ashes.design(R)
    elif n == 28:   # The Mercenary's Price: a ruined hill fort in the north-east above a wooded vale
        import hillfort
        return hillfort.design(R)
    elif n == 29:   # River of Souls: a broad dark river, fords at both ends and an old bridge under the Lich
        import souls
        return souls.design(R)
    elif n == 30:   # The Abbey of Ashes: cloister, chapel and garden; the heroes come up the eastern lane
        import abbey
        return abbey.design(R)
    elif n == 31:   # The Masked Herald: the harbour of Sulras - see saga/sulras.py (passport there)
        import sulras
        return sulras.design(R)
    elif n == 32:   # Into the City of Stone: the petrified city - see saga/petra.py (passport there)
        import petra
        return petra.design(R)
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
        import towers
        return towers.design(R, ruined=True)
    elif n == 34:   # The Dalsis Gambit: the citadel in its moat, four bridges, armies in every quarter
        import gambit
        return gambit.design(R)
    elif n == 35:   # Wings of Ash: an ash valley climbing to the wyrms' crater
        m.fill('grass')
        m.blob('peak', 3, 40, 6, seed=351); m.blob('peak', 28, 42, 6, seed=352); m.blob('peak', 8, 4, 5, seed=353)
        m.blob('peak', 25, 4, 5, seed=354); m.blob('hills', 16, 20, 5, seed=355)
        m.blob('hills', 16, 9, 3, seed=356); m.blob('hills', 6, 24, 3, seed=357); m.blob('hills', 26, 26, 2, seed=358)
        m.blob('trees', 5, 52, 3, seed=359); m.blob('trees', 27, 54, 3, seed=360)
        m.path('road', [(16, 63), (15, 48), (17, 36), (12, 28), (16, 14)], 2, seed=361)
        m.fill('grass', 4, 54, 27, 62)
    elif n == 36:   # Labyrinth of Echoes: crystal caves round the abyss - see saga/echoes.py (passport there)
        import echoes
        return echoes.design(R)
    elif n == 37:   # The Last Melody: a marble cathedral, Calais in the sanctuary - see saga/melody.py (passport there)
        import melody
        return melody.design(R)
    elif n == 38:   # Father and Son: the ruined throne court of Baltia, the dragon behind the east wall
        import fatherson
        return fatherson.design(R)
    elif n == 39:   # The Dead Wood: a clearing in a dead forest, black pools, paths out in every direction
        import deadwood
        return deadwood.design(R)
        m.fill('trees')
        m.blob('grass', 21, 16, 6, seed=391)
        m.blob('water', 8, 12, 2, seed=392); m.blob('shallow', 26, 26, 2, seed=393); m.blob('water', 14, 28, 2, seed=394)
        m.path('grass', [(21, 16), (12, 5)], 2, seed=395); m.path('grass', [(21, 16), (23, 4)], 2, seed=396)
        m.path('grass', [(21, 16), (29, 13)], 2, seed=397); m.path('grass', [(21, 16), (6, 18)], 2, seed=398)
        m.path('grass', [(21, 16), (9, 25), (2, 30)], 2, seed=399); m.path('grass', [(21, 16), (30, 30)], 2, seed=400)
        m.path('grass', [(6, 18), (4, 8)], 2, seed=401)
        m.blob('grass', 12, 5, 2, seed=402); m.blob('grass', 4, 8, 2, seed=403); m.blob('grass', 9, 25, 2, seed=404)
    elif n == 40:   # Song of Ashes: the shrine of Chaos atop the Spire - see saga/spire.py (passport there)
        import spire
        return spire.design(R)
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
    if getattr(sk, 'post', None): sk.post(grid)  # a design's own last word on the tiles
    if not os.environ.get('SAGA_NOMEND'):       # broken pieces: no half rock, wall stub or lone shore (2026-12-18)
        from mapgen import mend
        from mapcheck import new_slots
        import mapsP2
        mend(R, grid, fixed=frozenset(sk.fixed), new=new_slots(n), soft=() if n in mapsP2.HANDMADE else frozenset(sk.fixed))
        if n in (5, 22, 35):                     # relief pieces mend left cut off: redrawn by a local search (2026-12-19)
            from vanguard import settle, unit_cells
            settle(R, grid, keep=set(sk.fixed) | unit_cells(n))
    import roadmend
    if roadmend.on(n): print('roads S%d:' % n, roadmend.mend(R, grid, n, fixed=frozenset(sk.fixed)))
    return ts, grid, seams(R, grid)
