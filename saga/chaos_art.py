"""CHAOS: tileset 22, the shrine of Chaos at the top of the Spire of Seneferia (S40).  2026-12-17.

Made like marble_art.py (the same castle tileset 7 and the same slots, so the cathedral of S37 and the shrine of S40
read as two faces of one faith): an own map palette (mappal.PALETTES[22] = PAL).

  stone walls (t9)        -> black obsidian masonry, violet-lit edges
  blue brick 7/17         -> shattered windows: shards of red and violet glass
  window frames 2/12      -> the Eye of Chaos: a red iris in a bone rim
  floors 13 / 23 / 39     -> obsidian flags with glowing red cracks, cracked basalt with violet veins, a blood mosaic
  sigil 29                -> the eye-sigil inlaid in the floor
  carpets 36/41           -> a blood runner running north-south (36 its west half, 41 its east half)
  rug 18                  -> the rift: the wound in the world Chaos comes through
  pipes 28/38             -> rib-pillars of bone
  void (t14)              -> the sky around the Spire: black, violet storm-clouds, a few cold stars
"""
from terrain_art import h, vn

TID, SRC = 22, 7
THEME = {40: TID}
PAL = [(0, 0, 0), (252, 252, 216), (216, 180, 144), (144, 108, 144), (108, 72, 108), (72, 36, 72), (36, 0, 36),
       (36, 0, 72), (144, 36, 216), (252, 72, 252), (180, 0, 36), (108, 0, 0), (252, 108, 0), (216, 180, 36),
       (144, 72, 0), (216, 144, 252)]

STONE = {15: 3, 5: 4, 12: 5, 13: 6, 14: 0, 0: 0, 8: 5, 11: 7, 10: 8, 9: 14, 3: 10, 4: 6, 2: 5, 1: 4, 6: 8, 7: 7}
WOOD = {9: 13, 2: 14, 4: 11, 1: 2, 3: 10, 13: 6, 12: 5, 5: 4, 15: 1, 8: 8, 14: 0, 0: 0, 11: 7}
SHARDS = (10, 8, 11, 15, 9, 10, 7, 8)


def sky(x, y, N, m):
    """the storm around the Spire"""
    v = 0.6 * vn(x + 2 * m, y, N, 8, 120) + 0.4 * vn(x, y + m, N, 3, 121)
    if h(x, y, 122 + m) > 0.995: return 15
    return 7 if 0.55 < v < 0.6 else 6 if 0.53 < v < 0.62 else 0


def crack_floor(x, y, N, m):
    """obsidian flags, two per cell side, a red glow in the cracks"""
    q = N // 2
    v = vn(x, y, N, 6, 130 + m)
    o = 6 if ((x // q) + (y // q)) % 2 else 5
    if v < 0.25: o = 7
    if x % q == 0 or y % q == 0: o = 0
    c = vn(x, y, N, 5, 131 + m)
    if abs(c - 0.5) < 0.02: o = 10 if h(x, y, m) > 0.3 else 12
    return o


def basalt(x, y, N, m):
    v = vn(x, y, N, 5, 140)
    o = 6 if v < 0.3 else 5 if v < 0.75 else 4
    if abs(vn(x, y, N, 4, 141) - 0.5) < 0.018: o = 8
    if x == 0 or y == 0: o = 6
    return o


def blood_mosaic(x, y, N):
    k = max(3, N // 6)
    if x % k == 0 or y % k == 0: return 0
    r = h(x // k, y // k, 151)
    return 10 if r < 0.4 else 11 if r < 0.7 else 6 if r < 0.9 else 14


def sigil(x, y, N):
    """the eye of Chaos inlaid in the floor"""
    cx = cy = (N - 1) / 2
    d = ((x - cx) ** 2 + (y - cy) ** 2) ** 0.5
    R = N / 2 - 1
    if d > R: return crack_floor(x, y, N, 29)
    if d > R - 1.3: return 13
    ex, ey = (x - cx) / R, (y - cy) / (R * 0.55)
    if ex * ex + ey * ey < 1:
        if d < R * 0.25: return 0
        if d < R * 0.45: return 10
        return 1
    return 6


def rift(x, y, N):
    """the wound in the world: a magenta ring torn open on black, violet light pouring out"""
    cx = cy = (N - 1) / 2
    d = ((x - cx) ** 2 + (y - cy) ** 2) ** 0.5
    R = N / 2 - 0.5
    wob = 1.2 * (vn(x, y, N, 3, 160) - 0.5)
    if d > R + wob: return crack_floor(x, y, N, 18)
    if d > R - 1.5 + wob: return 9
    if d > R - 3 + wob: return 8
    v = vn(x, y, N, 4, 161)
    return 15 if v > 0.75 else 7 if v > 0.45 else 0


def ribs(x, y, N, m):
    """rib-pillars of bone: a curved rib every few pixels on black"""
    w = max(3, N // 6)
    i = x % w
    if y < N // 6: return 0
    if i == 0: return 0
    if i == 1: return 1
    if i == w - 1: return 3
    return 2 if (y + x // w) % 7 else 3


SHARDS_SLOTS = (20, 21, 22, 9)          # free door/table slots (t9): broken pieces of the Spire hanging in the storm
FLAGS2, PORCH, BASALT2, SHAFT = 24, 19, 11, 14


def shard(x, y, N, m):
    """a chunk of the Spire floating in the storm: obsidian, lit top-left, a violet rim, a glowing seam"""
    k = SHARDS_SLOTS.index(m)
    cx, cy = N * (0.5 + 0.12 * (k % 2 - 0.5)), N * (0.45 + 0.1 * (k // 2))
    rx, ry = N * (0.42 - 0.06 * k), N * (0.30 + 0.05 * (k % 3))
    jag = 0.18 * (vn(x, y, N, 3, 170 + k) - 0.5)
    dx, dy = (x - cx) / rx, (y - cy) / ry
    top = dy < 0
    d = dx * dx + dy * dy * (0.7 if not top else 1.3) + jag
    if d > 1: return sky(x, y, N, m)
    if d > 0.8: return 8 if (dx + dy) < 0 else 7                  # violet rim, lit side
    if dy < -0.35: return 4 if dx < 0.2 else 5                   # the flat top: a piece of floor
    if abs(vn(x, y, N, 4, 175 + k) - 0.5) < 0.03: return 10      # a seam still glowing
    return 6 if dx > -0.2 else 5


def shaft(x, y, N, px):
    """the upper part of a tall obsidian column standing on its drum (49) below"""
    a, b = N // 4, N - N // 4
    if a <= x < b:
        if y < N // 6: return 3 if y == 0 or x in (a, b - 1) else 4      # capital
        if x == a: return 0
        if x == b - 1: return 0
        if x == a + 1: return 4
        if x < (a + b) // 2: return 5
        return 6 if x < b - 2 else 7
    return crack_floor(x, y, N, 14)


def paint(m, t, px, N):
    out = [[0] * N for _ in range(N)]
    for y in range(N):
        for x in range(N):
            c = px[y][x]
            if t == 14: o = sky(x, y, N, m)
            elif m in SHARDS_SLOTS: o = shard(x, y, N, m)
            elif m == SHAFT: o = shaft(x, y, N, px)
            elif m == FLAGS2:                              # hall flags with an ember fissure running across
                o = crack_floor(x, y, N, m)
                if abs(y - N / 2 - 3 * (vn(x, 0, N, 3, 180) - 0.5) * N / 4) < 0.6: o = 12 if h(x, y, 181) > 0.75 else 11
            elif m == 34:                                  # a porch slab split by a crack, a violet glow inside
                o = 5 if vn(x, y, N, 5, 192) < 0.6 else 4
                if x == 0 or y == 0: o = 0
                elif x == 1 or y == 1: o = 3
                cx = N * 0.3 + (N * 0.4) * y / N + 2 * (vn(0, y, N, 3, 193) - 0.5) * 3
                if abs(x - cx) < 0.6 and y > 1: o = 0
                elif abs(x - cx - 1) < 0.6 and y > 2: o = 8 if h(x, y, 194) > 0.5 else 6
            elif m == PORCH:                               # the porch: big worn slabs, one per cell
                o = 5 if vn(x, y, N, 5, 190) < 0.6 else 4
                if x == 0 or y == 0: o = 0
                elif x == 1 or y == 1: o = 3
                if h(x, y, 191) > 0.985: o = 6
            elif m == BASALT2:                             # basalt with a violet crack
                o = basalt(x, y, N, m)
                if abs(x - y + 2 * (vn(x, y, N, 3, 200) - 0.5) * 4) < 0.7: o = 8

            elif m == 13: o = crack_floor(x, y, N, m)
            elif m == 23: o = basalt(x, y, N, m)
            elif m == 39: o = blood_mosaic(x, y, N)
            elif m == 29: o = sigil(x, y, N)
            elif m == 18: o = rift(x, y, N)
            elif m in (36, 41):                            # a north-south blood runner: 36 west half, 41 east half
                e = x if m == 36 else N - 1 - x
                o = 2 if e == 0 else 13 if e == 1 else 11 if e == 2 else 10
                if e > 2 and h(x // 2, y // 2, 33 + m) > 0.8: o = 11
            elif m in (28, 38): o = ribs(x, y, N, m)
            elif m in (7, 17):                             # shattered windows: shards of red and violet glass
                if c in (8, 11):
                    k = max(3, N // 6)
                    o = 0 if (x + y) % k == 0 or (x - y) % (k + 1) == 0 else SHARDS[int(h(x // k, y // k, m) * len(SHARDS))]
                else: o = STONE.get(c, 4)
            elif m in (2, 12):                             # the Eye of Chaos in the window frame
                cx = cy = (N - 1) / 2
                d = ((x - cx) ** 2 + (y - cy) ** 2) ** 0.5
                R = N / 2 - N // 6
                if d < R:
                    o = 0 if d < R * 0.2 else 13 if d < R * 0.35 else 10 if d < R * 0.75 else 11
                elif d < R + 1.2: o = 2 if x + y < N else 14
                else: o = STONE.get(c, 4)
            elif m in (1, 4, 6):                           # obsidian idols in niches lit violet
                o = (7 if h(x, y, 5) > 0.1 else 8) if c in (11, 8, 4) else {15: 15, 5: 3, 12: 4, 13: 5}.get(c, STONE.get(c, 4))
            elif m == 37:                                  # braziers burning violet
                o = {3: 9, 9: 8, 2: 14, 13: 6, 12: 5, 5: 13, 15: 15, 8: 14}.get(c, STONE.get(c, 4))
            elif m == 31:                                  # a pool of blood in a stone bowl
                o = {7: 10, 10: 10, 11: 11, 2: 4, 15: 2}.get(c, STONE.get(c, 4))
            elif m == 49:                                  # obsidian column drums with a violet rune band
                o = {15: 15, 5: 4, 12: 5, 13: 6, 8: 8}.get(c, STONE.get(c, 4))
            elif m == 48:                                  # the bone throne
                o = {9: 1, 4: 2, 3: 10, 8: 11, 12: 3, 5: 2, 15: 1, 1: 13}.get(c, STONE.get(c, 4))
            elif m in (8, 9, 16, 19, 20, 21, 22, 24, 26):
                o = WOOD.get(c, STONE.get(c, 4))
            elif t == 13:                                  # obsidian rubble with embers
                o = STONE.get(c, 4)
                if c == 13 and h(x, y, m) > 0.9: o = 12
            else:
                o = STONE.get(c, 4)
            out[y][x] = o
    return out
