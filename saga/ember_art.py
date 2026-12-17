"""EMBER: tileset 18, the dragon's lair of Allenst (S16 Valley of Allenst).  2026-12-17.

Made like snow_art.py / desert_art.py: an own map palette (mappal.PALETTES[18] = PAL), every tile keeps the
detail of the original cave tile (tileset 6) with its colours moved into a volcanic ramp:

  cave rock (t9)     -> black basalt, cool grey facets, a few cracks glowing red
  floor (t12)        -> ash and cinder ground
  crags (t5)         -> basalt spires lit orange from below
  void (t14)         -> LAVA: the cave's black chasm (impassable to everyone, flyers too) becomes a flowing molten
                        stream: a seamless texture (the one void tile repeats over the whole map), crust plates,
                        yellow-white crests
  rubble (t13), bone tile -> heaps of bones
  bridges (t11)      -> charred planks;  trees -> burnt stumps;  fort/brick -> basalt masonry, red-hot brick
"""
import math
from terrain_art import h, vn, GREEN, EARTH, STONE, WATER

TID, SRC = 18, 6
THEME = {16: TID}
PAL = [(0, 0, 0), (252, 252, 180), (252, 216, 72), (252, 144, 0), (216, 72, 0), (144, 36, 0), (72, 0, 0),
       (36, 36, 36), (72, 72, 72), (108, 108, 108), (144, 144, 144), (72, 36, 36), (108, 72, 72),
       (216, 216, 180), (36, 18, 18), (180, 144, 108)]

ROCK = {1: 10, 2: 8, 4: 8, 8: 10, 15: 13, 13: 7, 14: 0, 0: 0, 9: 12, 12: 9, 5: 10, 3: 5, 6: 8, 7: 7, 10: 9, 11: 7}
FLOOR = {14: 14, 12: 11, 13: 7, 2: 11, 4: 14, 1: 12, 8: 8, 9: 12, 0: 0, 5: 8, 15: 15, 7: 11, 6: 12, 3: 5, 10: 8, 11: 7}
SPIRE = {15: 1, 8: 10, 5: 9, 12: 8, 13: 7, 14: 0, 0: 0, 1: 3, 9: 3, 2: 8, 4: 7, 3: 4, 10: 9, 11: 7, 6: 9, 7: 8}
BONE = {15: 1, 5: 13, 8: 13, 12: 10, 13: 7, 14: 0, 0: 0, 1: 13, 9: 13, 2: 15, 4: 12, 3: 5, 10: 13, 11: 7, 6: 15, 7: 12}
WOOD = {1: 15, 9: 15, 2: 12, 4: 11, 3: 5, 13: 7, 14: 0, 0: 0, 12: 8, 5: 9, 15: 13, 8: 9}
MASON = {15: 10, 5: 9, 1: 9, 12: 8, 13: 7, 14: 0, 0: 0, 8: 9, 11: 6, 10: 5, 2: 8, 4: 7, 9: 12, 3: 5}


def lava(x, y, N, s=0):
    """seamless molten flow: warped diagonal ripples; crust plates float on it"""
    w = vn(x, y, N, 8, 41 + s) - 0.5
    ph = 2 * math.pi * (x / N + 2 * y / N) + 5 * w
    v = 0.5 + 0.5 * math.sin(ph) * 0.8 + 0.25 * (vn(x, y, N, 4, 43 + s) - 0.5)
    crust = vn(x, y, N, 6, 47 + s)
    if crust > 0.62: return 6 if crust > 0.7 else 5
    return 1 if v > 0.96 else 2 if v > 0.86 else 3 if v > 0.62 else 4 if v > 0.25 else 5


def pools(px, N):
    """black regions of a rock tile that reach the tile edge and are big: deep crevices (a faint red glow)"""
    seen, lav = set(), set()
    for sy in range(N):
        for sx in range(N):
            if (sx, sy) in seen or px[sy][sx] not in (0, 14) or sx == N - 1 or sy == N - 1: continue
            comp, st, edge = [], [(sx, sy)], False
            seen.add((sx, sy))
            while st:
                x, y = st.pop(); comp.append((x, y))
                if x in (0, N - 2) or y in (0, N - 2): edge = True
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    q = (x + dx, y + dy)
                    if 0 <= q[0] < N - 1 and 0 <= q[1] < N - 1 and q not in seen and px[q[1]][q[0]] in (0, 14):
                        seen.add(q); st.append(q)
            if edge and len(comp) >= N * N // 8: lav.update(comp)
    return lav


def paint(m, t, px, N):
    out = [[0] * N for _ in range(N)]
    lav = pools(px, N) if t in (9, 5) else set()
    for y in range(N):
        for x in range(N):
            c = px[y][x]
            if t == 14 or ((x, y) in lav and m == 23): o = lava(x, y, N)    # 23: the fire vents stand in lava
            elif (x, y) in lav: o = 5 if h(x, y, m + 9) > 0.93 else 14 if h(x, y, m + 3) > 0.5 else 0   # deep crevice
            elif t == 9:
                o = ROCK.get(c, 8)
                if c == 14 and h(x, y, m + 5) > 0.8: o = 5                    # glowing cracks in the black seams
            elif t == 12:
                o = FLOOR.get(c, 11)
                if h(x, y, m + 7) > 0.985: o = 5                                  # a cinder still glowing
            elif t == 5: o = SPIRE.get(c, 8)
            elif t == 13: o = BONE.get(c, 13)
            elif t == 11: o = WOOD.get(c, 12)
            elif t == 1: o = {6: 8, 7: 11, 13: 7, 14: 0, 4: 12, 2: 11, 1: 12}.get(c, 7)
            elif t == 2:
                o = BONE.get(c, 11) if c in (5, 15, 8) else FLOOR.get(c, 11)
                if c in GREEN: o = 11 if c == 7 else 12
            elif t == 4: o = FLOOR.get(c, 12) if c not in (1, 9) else 15
            elif t == 10: o = {11: 6, 10: 5, 8: 4, 12: 7, 13: 7, 14: 0}.get(c, 6)
            else: o = MASON.get(c, 8)
            out[y][x] = o
    return out
