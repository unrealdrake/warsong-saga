"""CRYSTAL: tileset 20, the Labyrinth of Echoes under Seneferia (S36).  2026-12-17.

Made like snow_art.py / ember_art.py: an own map palette (mappal.PALETTES[20] = PAL); every tile keeps the detail of
the original cave tile (tileset 6) with its colours moved into a cold crystal ramp:

  cave rock (t9)     -> dark indigo stone, its lit facets lavender, thin cyan veins of crystal in the seams
  crags (t5)         -> crystal clusters: white-lit tops, cyan and blue faces, violet shade
  floor (t12)        -> smooth slate-blue cave floor with a few glints
  void (t14)         -> the abyss: near-black blue depth with faint far glints (impassable to everyone)
  rubble (t13)       -> heaps of broken crystal;  bridges -> pale stone spans;  fire vents -> glowing geodes
"""
from terrain_art import h, vn

TID, SRC = 20, 6
THEME = {36: TID}
PAL = [(0, 0, 0), (252, 252, 252), (180, 252, 252), (108, 216, 252), (72, 144, 216), (36, 72, 180), (36, 36, 108),
       (0, 0, 72), (108, 72, 180), (180, 144, 252), (216, 180, 252), (72, 72, 108), (108, 108, 144),
       (144, 144, 180), (36, 36, 72), (72, 108, 144)]

ROCK = {1: 12, 2: 11, 4: 14, 8: 9, 5: 13, 12: 11, 13: 14, 15: 2, 9: 3, 3: 8, 14: 0, 0: 0, 6: 11, 7: 14, 10: 12, 11: 14}
SPIRE = {15: 1, 8: 2, 5: 3, 1: 4, 12: 5, 2: 6, 13: 7, 9: 9, 3: 8, 4: 6, 14: 0, 0: 0, 10: 4, 11: 7, 6: 5, 7: 6}
FLOOR = {14: 6, 12: 12, 13: 15, 2: 15, 4: 6, 1: 12, 8: 12, 9: 15, 0: 0, 5: 12, 15: 13, 7: 6, 6: 15, 3: 15, 10: 12, 11: 14}
SHARD = {15: 1, 5: 2, 8: 3, 12: 4, 13: 6, 14: 0, 0: 0, 1: 9, 9: 3, 2: 8, 4: 6, 3: 10, 10: 2, 11: 7, 6: 9, 7: 5}
SPAN = {1: 13, 9: 13, 2: 12, 4: 11, 3: 9, 13: 14, 14: 0, 0: 0, 12: 11, 5: 12, 15: 1, 8: 9}
GEODE = {9: 3, 3: 4, 15: 1, 1: 2, 4: 5, 2: 8, 13: 14, 14: 0, 0: 0, 12: 11, 5: 13, 8: 9}


def abyss(x, y, N, m):
    """the deep: black, a faint blue mist in slow swirls, a very rare far glint"""
    r = h(x, y, 90 + m)
    if r > 0.996: return 3
    v = vn(x + y // 2, y, N, 4, 91)
    return 7 if 0.48 < v < 0.56 else 0


# the abyss eats into the rock like the lava does (ember_art): the cave tileset has no pit edges. The labyrinth keeps
# only three rock tiles (echoes.post), so twelve rock slots are free for the brinks; crystals glint on the lip.
SHORE = {1: 0, 2: 1, 4: 4, 8: 5, 3: 7, 6: 8, 12: 9, 9: 10, 16: 11, 32: 12, 64: 17, 128: 20}
ROCKS = (6, 2, 3)                       # the rock tiles the labyrinth keeps
CLUSTERS = (26, 31, 36)                 # bright crystal crags put on the walls of the halls
PXSRC = {slot: ROCKS[i % 3] for i, slot in enumerate(sorted(SHORE.values()))}


def brink(key, base, N):
    import ember_art
    pit = ember_art.lava_mask(key, N)
    out = [r[:] for r in base]
    for y in range(N):
        for x in range(N):
            if (x, y) in pit:
                out[y][x] = abyss(x, y, N, 0)
                continue
            d = min([abs(x - a) + abs(y - b) for (a, b) in pit if abs(x - a) + abs(y - b) <= 3] or [9])
            if d == 1: out[y][x] = 3 if h(x, y, 81) > 0.55 else 2           # crystal glints on the lip
            elif d == 2: out[y][x] = 4 if base[y][x] in (12, 13, 9) else 14
    return out


def paint(m, t, px, N):
    if m in PXSRC:
        key = next(k for k, v in SHORE.items() if v == m)
        return brink(key, [[ROCK.get(c, 11) for c in row] for row in px], N)
    out = [[0] * N for _ in range(N)]
    for y in range(N):
        for x in range(N):
            c = px[y][x]
            if t == 14: o = abyss(x, y, N, m)
            elif m == 23: o = GEODE.get(c, 11)                                  # the fire vent -> a glowing geode
            elif t == 9:
                o = ROCK.get(c, 11)
                if c == 14 and h(x, y, m + 5) > 0.82: o = 4                     # crystal veins in the black seams
            elif t == 5: o = SPIRE.get(c, 5)
            elif t == 12:
                if x == N - 1 or y == N - 1:                                   # no dark tile grid on the floor
                    c = px[min(y, N - 2)][min(x, N - 2)]
                o = FLOOR.get(c, 15)
                if h(x, y, m + 7) > 0.992: o = 3                                  # a glint
            elif t == 13: o = SHARD.get(c, 3)
            elif t == 11: o = SPAN.get(c, 12)
            elif t == 2:
                o = SHARD.get(c, 15) if c in (5, 15, 8) else FLOOR.get(c, 15)
            else: o = ROCK.get(c, 11)
            out[y][x] = o
    return out
