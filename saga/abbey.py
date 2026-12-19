"""S30 The Abbey of Ashes - the White Abbey of Saint Ilse (2026-12-19 draft, castle tileset 1).

Story: brother Oswin (24,22) leads the heroes up the east lane to the open gate of the abbey on the edge of the ruins
of old Seneferia (deploy (28..30, 19..28)).  Abbot Crane (13,9) waits before the altar of the chapel; Seraphine,
Mina's mother, is kept in the anchoress' tower outside the east wall (24,12); hollow armours guard the cloister
(19,22), the brothers of the dead (6,13), (7,23) come out of the dormitories, a grave knight (4,19) and the bell
golem (6,9) hold the west court.  On turn 3 Oswin betrays the heroes.  Defeat the Abbot.

Passport:
  1 the east lane (E)         - the old road from the ruins of Seneferia to the gate, broken walls and rubble of the
                                dead city, the heroes' way
  2 the anchoress' tower      - a small walled cell against the east wall: Seraphine (24,12)
  3 the brothers' graveyard   - a walled yard of graves north-east of the abbey
  4 the chapel (N)            - columns, braziers, the carpet to the altar; Crane before it (13,9)
  5 the cloister (centre)     - a walled garden with lindens and the well, hollow armours (19,22)
  6 the west range            - the bell tower and sacristy, the two dormitories (6,13), (7,23), the west court
                                with the golem (6,9) and the grave knight (4,19)
  7 the refectory (S)         - the long hall of the brothers with its kitchen"""
import random
from mapgen import Sketch
from castlekit import Kit, post_ts1, YARD, HALL, CARPET, THRONE, BANNER, TORCH, WELL, PILLAR, RUB1, RUB2, STONE, \
    STAIR, RSTAIR

W = H = 32
UNITS = {(28, 19), (28, 22), (28, 25), (28, 28), (30, 19), (30, 22), (30, 25), (24, 12), (24, 22), (13, 9),
         (19, 22), (6, 13), (7, 23), (4, 19), (6, 9)}


def design(R):
    m = Sketch(R, W, H); m.fill('grass')
    k = Kit(m)
    rnd = random.Random(30)
    wet, bridges = set(), {}
    # the abbey wall with its east gate
    k.curtain(1, 1, 22, 30, gates=[('e', 17, 2)], fill=YARD)
    # 4 the chapel
    k.hall(8, 2, 18, 11)
    for y in (4, 7, 10): k.put(9, y, PILLAR); k.put(17, y, PILLAR)
    k.put(10, 3, TORCH); k.put(16, 3, TORCH)
    # 6 the west range: the bell tower and sacristy, the dormitories
    k.house(2, 2, 6, 6); k.put(4, 4, WELL) if False else k.put(4, 4, TORCH)
    k.house(2, 11, 7, 15); k.house(2, 21, 8, 25)
    k.put(3, 9, RUB1); k.put(2, 18, TORCH); k.put(7, 18, TORCH)
    # 5 the cloister garden
    k.yard(9, 14, 17, 21, gaps={(13, 14), (17, 17), (13, 21)})
    for y in range(15, 21):
        for x in range(10, 17):
            m.fixed.pop((x, y), None); m.cls[y][x] = 'trees' if (x * 3 + y) % 5 == 0 else 'grass'
    k.put(13, 17, WELL)
    for (x, y) in ((8, 13), (18, 13), (8, 22), (18, 20)): k.put(x, y, TORCH)
    # 7 the refectory and its kitchen
    k.house(10, 23, 18, 28)
    for x in (12, 16): k.put(x, 25, PILLAR)
    k.house(19, 26, 21, 29) if False else k.put(20, 27, RUB2)
    # 2 the anchoress' tower outside the east wall
    k.house(23, 9, 27, 13)
    k.put(25, 10, TORCH)
    # 3 the brothers' graveyard
    k.yard(24, 1, 30, 6, gaps={(27, 6)})
    for y in (2, 4):
        for x in range(25, 30, 2): k.put(x, y, RUB2 if (x + y) % 4 else RUB1)
    # 1 the east lane and the ruins of Seneferia
    m.fill('road', 23, 17, 31, 18)
    m.fill('road', 27, 7, 27, 16)
    m.fill('road', 25, 14, 26, 16)
    for (x, y) in ((25, 21), (31, 13), (24, 27), (26, 30), (31, 30), (29, 15)): k.put(x, y, RUB1 if (x + y) % 2 else RUB2)
    for (x0, y0, x1, y1, gaps) in ((23, 24, 27, 29, {(25, 24), (27, 26)}), (29, 9, 31, 12, {(29, 11)})):
        k.yard(x0, y0, x1, y1, gaps=gaps)                                   # broken walls of the dead city
        for y in range(y0 + 1, y1):
            for x in range(x0 + 1, x1):
                m.fixed.pop((x, y), None); m.cls[y][x] = 'grass'
    for (x, y) in ((24, 24), (23, 26), (31, 11)): m.fixed.pop((x, y), None); m.cls[y][x] = 'grass'
    for (x, y, r, s) in ((30, 1, 1, 1), (31, 7, 1, 2), (25, 31, 1, 3), (31, 31, 1, 4), (23, 7, 0, 5)):
        m.blob('trees', x, y, r, seed=s)
    for (x, y) in UNITS:
        if (x, y) not in m.fixed and m.cls[y][x] != 'road': m.cls[y][x] = 'grass'
        elif (x, y) in m.fixed and m.fixed[(x, y)] not in (YARD, HALL, CARPET, STAIR, RSTAIR, 34, 43):
            raise AssertionError((x, y, m.fixed[(x, y)]))
    m.post = lambda grid: post_ts1(R, m, grid, wet, bridges, UNITS)
    return 1, m
