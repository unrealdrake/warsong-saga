"""S38 Father and Son - the ruined throne court of Baltia (2026-12-19 draft, castle tileset 1).

Story: Garett rides home from Seneferia, but the Pale King came first on wings of bone: the bone dragon broke the
east wall (27,17), the roof of the throne hall fell in.  The heroes come down the north road through the burned
lower town (deploy (12..16, 3..7)) with Vesna (19,5); hollow armour (6,5) and a grave knight (23,5) in the ruins;
dread riders guard the hall (10,14), (20,14); the Pale King (16,15) waits by his son's throne.  Drive him off.

Passport:
  1 the burned lower town (N) - the north road, gutted houses and a well; the heroes, Vesna, the dead in the ruins
  2 the north gate            - the curtain of Baltia with its towers, the gate broken open
  3 the throne hall (centre)  - its north wall and roof fallen in: rubble, the columns still standing, the carpet
                                to the throne at the south end; the riders (10,14), (20,14), the Pale King (16,15)
  4 the side courts           - the guard house (W), the chapel (NE), the stables (SE), the well court
  5 the dragon's breach (E)   - the east wall torn open, a trail of rubble through the court; the dragon outside
                                (27,17) in the scorched field
  6 the south court           - the royal garden with the old lindens and the tomb of the kings"""
import random
from mapgen import Sketch
from castlekit import Kit, post_ts1, YARD, HALL, CARPET, THRONE, BANNER, TORCH, WELL, PILLAR, RUB1, RUB2, STONE, \
    STAIR, RSTAIR, KTOP

W = H = 32
UNITS = {(13, 3), (15, 3), (12, 5), (16, 5), (14, 7), (14, 5), (19, 5), (16, 15), (27, 17), (6, 5), (23, 5),
         (10, 14), (20, 14)}


def design(R):
    m = Sketch(R, W, H); m.fill('grass')
    k = Kit(m)
    rnd = random.Random(38)
    road = lambda x0, y0, x1, y1: m.fill('road', min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1))
    wet, bridges = set(), {}
    # 2 the curtain of Baltia, the north gate broken open
    k.curtain(3, 9, 26, 30, gates=[('n', 13, 4)], fill=YARD)
    # 5 the dragon's breach
    for y in (15, 16, 17, 18): k.put(26, y, RUB1 if y % 2 else RUB2)
    k.put(26, 16, YARD); k.put(26, 17, YARD)
    # 3 the throne hall x8..21 y12..25, the north wall fallen in
    k.house(8, 12, 21, 25)
    for x in range(11, 19): k.put(x, 12, RUB1 if x % 3 == 0 else RUB2 if x % 3 == 1 else YARD)
    k.put(10, 12, KTOP); k.put(19, 12, KTOP)
    for y in range(13, 23):
        for x in (13, 14, 15): k.put(x, y, CARPET)
    for x in range(11, 19): k.put(x, 22, RSTAIR)                            # the dais
    k.put(13, 23, BANNER); k.put(14, 23, THRONE); k.put(15, 23, BANNER)
    k.put(13, 24, CARPET); k.put(14, 24, CARPET); k.put(15, 24, CARPET)
    for y in (15, 18): k.put(11, y, PILLAR); k.put(18, y, PILLAR)
    k.put(11, 21, TORCH); k.put(18, 21, TORCH)
    for (x, y) in ((9, 17), (19, 13), (20, 19), (12, 20), (17, 13)): k.put(x, y, RUB1 if (x + y) % 2 else RUB2)
    # the dragon's furrow from the breach into the hall
    for (x, y) in ((25, 16), (24, 17), (23, 16), (22, 17)): k.put(x, y, RUB2 if (x + y) % 2 else RUB1)
    k.put(21, 16, YARD); k.put(21, 17, YARD)                                 # the east wall of the hall burst
    # 4 the side courts
    k.house(4, 11, 7, 15); k.put(5, 18, WELL)                               # the guard house, the well court
    k.house(4, 20, 7, 24)
    k.house(22, 10, 25, 14)                                                  # the chapel
    k.house(22, 20, 25, 25)                                                  # the stables
    for (x, y) in ((4, 10), (25, 19), (22, 26)): k.put(x, y, TORCH)
    # 6 the south court: the royal garden and the tomb of the kings
    k.yard(5, 26, 24, 29, gaps={(14, 26), (15, 26)})
    for y in range(27, 29):
        for x in range(6, 24):
            m.fixed.pop((x, y), None); m.cls[y][x] = 'trees' if (x * 3 + y) % 4 == 0 else 'grass'
    k.rect(13, 27, 16, 28, STAIR); k.put(14, 28, PILLAR) if False else None
    k.put(14, 27, PILLAR); k.put(15, 27, PILLAR)
    # 1 the burned lower town and the north road
    road(14, 0, 15, 8); road(4, 7, 25, 7) if False else road(6, 6, 23, 7)
    for (x0, y0, x1, y1) in ((1, 1, 5, 4), (22, 0, 27, 3), (8, 0, 11, 3), (18, 1, 21, 4), (27, 5, 31, 8)):
        k.house(x0, y0, x1, y1)
        for x in range(x0 + 1, x1):
            if rnd.random() < 0.5: k.put(x, y0, RUB1 if x % 2 else RUB2)
    k.put(3, 7, WELL); k.put(10, 5, RUB2); k.put(25, 5, RUB1); k.put(1, 7, RUB2)
    # 5 the scorched field east, the hills
    for (x, y) in ((28, 15), (29, 18), (28, 20), (30, 16), (29, 13), (31, 19)): k.put(x, y, RUB1 if (x + y) % 2 else RUB2)
    for (x, y, r, s) in ((1, 13, 1, 1), (30, 2, 1, 2), (1, 28, 2, 3), (29, 25, 2, 4), (0, 20, 1, 5)):
        m.blob('trees', x, y, r, seed=s)
    m.blob('hills', 29, 29, 2, seed=383)
    for (x, y) in UNITS:
        if (x, y) not in m.fixed and m.cls[y][x] != 'road': m.cls[y][x] = 'grass'
        elif (x, y) in m.fixed and m.fixed[(x, y)] not in (YARD, HALL, CARPET, STAIR, RSTAIR, 34, 43):
            raise AssertionError((x, y, m.fixed[(x, y)]))
    m.post = lambda grid: post_ts1(R, m, grid, wet, bridges, UNITS)
    return 1, m
