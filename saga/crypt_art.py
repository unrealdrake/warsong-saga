"""CRYPT: tileset 26, the catacombs under Seneferia where Mortimus raises the soldiers Alfador left behind (S19).
2026-12-18.  Made like marble_art.py: an own map palette (mappal.PALETTES[26] = PAL); every tile keeps the role of the
original castle tile (tileset 7, same terrain kinds) and moves it into a desert crypt:

  blue/grey stone walls        -> sandstone masonry, sand-grey shade, black mortar
  blue brick 7/17              -> ossuary walls: skulls stacked in niches
  floors 13/23/29/39           -> worn flagstones, dust with bone chips, grave slabs, a floor of bones
  carpets 36/41                -> sand that poured in through the broken vault (36 the edge of the drift)
  rug 18                       -> Mortimus's circle: green soul-fire runes on black stone
  wardrobes 8/9 (wall)         -> sarcophagi: 9 closed (a knight's effigy on the lid), 8 broken open, bones inside
  brazier 37                   -> a bronze bowl of green soul fire;  well 31 -> a bone pit glowing green
  statues 1/4/6                -> dead knights standing in niches;  table 24 -> an embalming slab;  throne 48 -> bones
  banners 16/26                -> torn blue banners of Baltia (the soldiers were left here twenty years ago)
"""
from terrain_art import h, vn

TID, SRC = 26, 7
import os
THEME = {19: TID} if os.environ.get('SAGA_DRAFT') else {}
PAL = [(0, 0, 0), (252, 252, 216), (216, 200, 144), (216, 180, 108), (180, 144, 72), (144, 108, 36), (108, 72, 36),
       (36, 36, 36), (180, 180, 144), (144, 144, 108), (72, 72, 54), (36, 72, 36), (108, 216, 72), (180, 252, 144),
       (36, 72, 180), (144, 36, 0)]
K, BONE_W, BONE, SANDL, SAND, SANDD, BROWN, SHADOW, STL, STM, STD, NECRO_D, NECRO, NECRO_L, BLUE, RUST = range(16)

# original castle palette index -> crypt colour (sandstone walls, dark mortar)
STONE = {15: SANDL, 5: SAND, 12: SANDD, 13: BROWN, 14: K, 0: K, 8: STM, 11: SHADOW, 10: STL, 9: SAND, 3: RUST, 4: BROWN,
         2: SANDD, 1: SAND, 6: NECRO_D, 7: NECRO_D}
WOOD = {9: BONE, 2: SANDD, 4: BROWN, 1: SAND, 3: RUST, 13: SHADOW, 12: STD, 5: SAND, 15: BONE_W, 8: STM, 14: K, 0: K,
        11: SHADOW}

FLOOR, DUST, SLAB, BONES = 13, 23, 29, 39
SAND_DRIFT, SAND_EDGE = 41, 36
CIRCLE, SARC, SARC_OPEN, OSS_V, OSS_H = 18, 9, 8, 7, 17
FIRE, PIT, EMBALM, THRONE, COFFINS = 37, 31, 24, 48, 19
NICHES, BANNERS = (1, 4, 6), (16, 26)
DAIS, THRESH, SHAFT = 30, 35, 14


def flag(x, y, N, s=0):
    """worn grey flagstones, two per cell side, staggered rows, dust in the joints"""
    q = N // 2
    row = y // q
    xo = (x + (q // 2 if row % 2 else 0)) % N
    v = vn(x + s, y, N, 6, 11 + s)
    o = STD if v < 0.3 else STM if v < 0.85 else STL
    if y % q == 0 or xo % q == 0: o = SHADOW
    elif y % q == q - 1 or xo % q == q - 1: o = STD if o != STL else STM
    if h(x, y, 5 + s) > 0.985: o = BONE                       # a chip of bone in the dust
    return o


def dust(x, y, N, s=0):
    v = 0.6 * vn(x, y, N, 4, 21 + s) + 0.4 * vn(x, y, N, 8, 23 + s)
    o = SHADOW if v < 0.3 else BROWN if v < 0.62 else SANDD
    r = h(x, y, 31 + s)
    if r > 0.975: o = BONE
    elif r > 0.965: o = STD
    return o


def grave_slab(x, y, N):
    """a long grave slab set into the floor: a grey lid, a dark rim, a carved cross"""
    a = max(1, N // 8)
    if x < a or x >= N - a or y < a // 2 or y >= N - a // 2: return flag(x, y, N, 3)
    if x == a or y == a // 2: return STL
    if x == N - a - 1 or y == N - a // 2 - 1: return SHADOW
    cx = N // 2
    if (abs(x - cx) <= max(0, N // 24) and N // 5 <= y <= N - N // 4) or (abs(y - N // 3) <= max(0, N // 24) and abs(x - cx) <= N // 6):
        return STD
    v = vn(x, y, N, 5, 41)
    return STM if v < 0.7 else STL


def bones_floor(x, y, N):
    """the ossuary floor: a few skulls and long bones in the dust"""
    o = dust(x, y, N, 7)
    k = max(6, N // 2)
    cx, cy = (x // k) * k + k // 2, (y // k) * k + k // 2
    r = h(x // k, y // k, 51)
    if (x // k, y // k) == (0, 0): r = 0.1
    dx, dy = x - cx, y - cy
    if r < 0.4:                                              # a skull lying in the dust
        e = (dx / (k * 0.3)) ** 2 + (dy / (k * 0.26)) ** 2
        if e < 1:
            o = BONE_W if dx + dy < 0 else BONE
            if dy == 0 and abs(abs(dx) - k * 0.13) < 0.7: o = K
        elif e < 1.5 and dx + dy > 0: o = BROWN
    elif r < 0.6:                                            # a long bone with knobbed ends
        sgn = 1 if r < 0.6 else -1
        L = k // 2 - 1
        on = abs(dy - sgn * dx // 2) == 0 and abs(dx) <= L
        knob = abs(abs(dx) - L) <= 1 and abs(dy - sgn * dx // 2) <= 1
        if on or knob: o = BONE_W if dx < 0 else BONE
        elif abs(dy - 1 - sgn * dx // 2) == 0 and abs(dx) <= L: o = BROWN
    return o


def sand_drift(x, y, N, m):
    """sand poured in through the broken vault: soft ripples; 36 its edge over the flagstones"""
    v = vn(x, y, N, 3, 61)
    o = SANDL if v > 0.42 else SAND
    if (x + 2 * y + int(4 * vn(x, y, N, 2, 63))) % 7 == 0: o = SAND if o == SANDL else SANDD
    if m == SAND_EDGE:
        edge = N * 0.55 + 3 * (vn(x, 0, N, 3, 65) - 0.5)
        if y > edge: return flag(x, y, N, 2)
        if y > edge - 1: return SANDD
    return o


def circle(x, y, N):
    """Mortimus's circle: a ring of green soul-fire runes on black stone, a green glow welling up in the middle"""
    cx = cy = (N - 1) / 2
    d = ((x - cx) ** 2 + (y - cy) ** 2) ** 0.5
    R = N / 2 - 1
    if d > R + 0.5: return STD
    if d > R - 1: return NECRO
    if d > R - 2.5: return NECRO_L if h(x, y, 77) > 0.72 else K
    if d > R - 3.5: return NECRO
    v = vn(x, y, N, 4, 78)
    return NECRO_L if d < R * 0.25 else NECRO if v < 0.35 and d < R * 0.6 else NECRO_D if v < 0.6 else K


def sarcophagus(x, y, N, broken):
    """seen from above: a stone coffin longer than wide; on the lid a knight's effigy (helm, crossed hands, sword);
    broken: the lid slid off to one side, bones inside"""
    a, b = N // 6, N - N // 6                  # x extent
    c, d = N // 12, N - N // 12                # y extent
    if not (a <= x < b and c <= y < d):
        o = dust(x, y, N, 9)
        if a - 1 <= x <= b and c <= y <= d and (x >= b or y >= d - 0): o = SHADOW if x >= b else o
        if x == b and c + 1 <= y <= d: o = SHADOW
        if y == d and a + 1 <= x <= b: o = SHADOW
        return o
    if x == a or y == c: return SANDL
    if x == b - 1 or y == d - 1: return BROWN
    if x == a + 1 or y == c + 1: return SAND
    w = b - a
    if broken:
        lid = x - a < w * 0.35
        if lid: return SANDL if (x + y) % 5 else SAND
        if x - a < w * 0.38: return SHADOW
        r = h(x, y, 88)                                       # the dark inside, bones
        return K if r < 0.45 else BONE if r < 0.75 else BONE_W if r < 0.85 else STD
    mx = (a + b - 1) / 2
    yy = (y - c) / (d - c)
    if yy < 0.24 and abs(x - mx) < w * 0.2: return STM if x < mx else STD   # the helm
    if 0.22 < yy < 0.9 and abs(x - mx) < 0.6 + (0.5 if yy < 0.4 else 0): return STL          # the sword
    if 0.36 < yy < 0.46 and abs(x - mx) < w * 0.25: return STM                              # the cross-guard / hands
    v = vn(x, y, N, 4, 91)
    return SANDL if v > 0.6 else SAND


def ossuary(x, y, N, m):
    """skulls stacked in niches between sandstone ribs: dim bone, deep eye sockets, dark between"""
    k = max(5, N // 3)
    lx, ly = x % k, y % k
    if lx == 0 or ly == 0: return SANDD
    if lx == k - 1 or ly == k - 1: return BROWN
    cx = (k - 1) / 2
    dx, dy = lx - cx, ly - (k - 1) * 0.45
    dome = (dx / (k * 0.4)) ** 2 + (dy / (k * 0.36)) ** 2 < 1
    jaw = abs(dx) < k * 0.22 and k * 0.25 < dy < k * 0.45
    if dome or jaw:
        o = BONE if dx + dy < 0 else SANDL if dy < k * 0.2 else SAND
        if abs(abs(dx) - k * 0.2) < 0.75 and -0.6 < dy < 0.8: o = K                  # the eye sockets
        if jaw and (lx % 2 == 0) and dy > k * 0.3: o = SHADOW                        # the teeth
        return o
    return K if h(x, y, 9) < 0.7 else SHADOW


def fire(x, y, N, c):
    """a bronze bowl on a tripod, burning green soul fire"""
    o = {3: NECRO, 9: NECRO_L, 2: NECRO_D, 13: SHADOW, 12: STD, 5: SANDD, 15: NECRO_L, 8: NECRO, 1: SAND, 4: BROWN}.get(c)
    if o is None: o = STONE.get(c, SAND)
    return o


def pit(x, y, N, c):
    """the well becomes a shaft full of bones, a green glow far down"""
    cx = cy = (N - 1) / 2
    d = ((x - cx) ** 2 + (y - cy) ** 2) ** 0.5
    R = N / 2 - N // 8
    if d < R - 1:
        if d < R * 0.35: return NECRO
        r = h(x, y, 95)
        return K if r < 0.55 else NECRO_D if r < 0.75 else BONE if r < 0.9 else BONE_W
    if d < R: return SANDL if x + y < N else BROWN
    if d < R + 1.2: return SAND
    return dust(x, y, N, 11)


def embalm(x, y, N):
    """an embalming slab: a stone table, a body wrapped in linen lying on it"""
    a, b, c, d = N // 6, N - N // 6, N // 10, N - N // 10
    if not (a <= x < b and c <= y < d): return flag(x, y, N, 5)
    if x == a or y == c: return SANDL
    if x == b - 1 or y == d - 1: return BROWN
    mx = (a + b - 1) / 2
    yy = (y - c) / (d - c)
    half = (b - a) * (0.18 if yy < 0.2 else 0.28 if yy < 0.75 else 0.2)
    if 0.06 < yy < 0.94 and abs(x - mx) < half:
        o = BONE_W if x < mx else BONE
        if (y - c) % 3 == 0: o = SANDL                       # the wrappings
        return o
    return SAND


def dais(x, y, N):
    """the raised black-stone dais of the circle: one slab per cell, a green-lit rim"""
    v = vn(x, y, N, 5, 71)
    o = STD if v < 0.6 else SHADOW
    if x == 0 or y == 0: o = STM
    elif x == N - 1 or y == N - 1: o = K
    elif (x == 1 or y == 1) and h(x, y, 72) > 0.5: o = NECRO_D
    return o


def threshold(x, y, N):
    """a worn sandstone door step"""
    o = SAND if vn(x, y, N, 4, 81) < 0.6 else SANDL
    if x == 0 or y == 0: o = SANDL
    elif x == N - 1 or y == N - 1: o = BROWN
    return o


def shaft(x, y, N):
    """the upper part of a sandstone column standing on its drum (49) below"""
    a, b = N // 4, N - N // 4
    if a <= x < b:
        if y < N // 6: return BROWN if y == N // 6 - 1 else SANDL
        if x == a or x == b - 1: return BROWN
        if x == a + 1: return SANDL
        return SAND if x < (a + b) // 2 else SANDD
    return flag(x, y, N)


def _shape(N, parts):
    """rasterise simple parts [(kind, colour, args)] -> {(x, y): colour}, later parts over earlier; auto outline K"""
    S = N / 24
    pix = {}
    for kind, col, a in parts:
        for y in range(N):
            for x in range(N):
                X, Y = (x + 0.5) / S, (y + 0.5) / S
                if kind == 'ell':
                    cx, cy, rx, ry = a; inside = ((X - cx) / rx) ** 2 + ((Y - cy) / ry) ** 2 <= 1
                elif kind == 'rect':
                    x0, y0, x1, y1 = a; inside = x0 <= X < x1 and y0 <= Y < y1
                elif kind == 'trap':
                    y0, y1, cx, w0, w1 = a; t = (Y - y0) / (y1 - y0) if y1 > y0 else 0
                    inside = y0 <= Y < y1 and abs(X - cx) <= w0 + (w1 - w0) * t
                if inside: pix[(x, y)] = col(x, y) if callable(col) else col
    out = dict(pix)
    for (x, y) in pix:
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            q = (x + dx, y + dy)
            if q not in pix and 0 <= q[0] < N and 0 <= q[1] < N: out[q] = K
    return out


def statue(N):
    """a stone guardian: an armoured knight on a plinth, both hands on a sword point-down"""
    lit = lambda x, y: STL if x < N * 0.5 else STM
    return _shape(N, [('rect', STD, (5, 19, 19, 23)), ('rect', STM, (5, 19, 19, 20)),
                      ('trap', lit, (13, 19.5, 12, 3.5, 5)),                       # the skirt of mail
                      ('trap', lit, (8, 13, 12, 5, 4)),                            # the breastplate, broad shoulders
                      ('rect', STD, (11.5, 7, 12.5, 8.5)),                         # the neck
                      ('ell', lit, (12, 5, 2.6, 2.6)), ('rect', K, (10.5, 5, 13.5, 5.8)),   # the helm and its slit
                      ('rect', SANDL, (7, 9, 8, 13)), ('rect', SANDL, (16, 9, 17, 13)),     # the arms' edges
                      ('rect', BONE_W, (11.5, 10, 12.5, 21)), ('rect', SANDD, (9, 11, 15, 12)),  # sword and guard
                      ('rect', STL, (10.5, 9.5, 13.5, 10.6))])                    # the hands on the pommel


def urns(N):
    """canopic jars: two clay urns with lids, the organs of the embalmed"""
    clay = lambda x, y: SANDL if x % 12 < 5 * N / 24 else SAND
    return _shape(N, [('ell', clay, (7, 14, 4, 5.5)), ('rect', BROWN, (5, 7, 9, 9)), ('ell', BONE, (7, 6.5, 2, 1.2)),
                      ('ell', clay, (16.5, 16, 4, 5)), ('rect', BROWN, (14.5, 10, 18.5, 12)), ('ell', BONE, (16.5, 9.5, 2, 1.2)),
                      ('rect', RUST, (3.5, 15, 10.5, 16)), ('rect', RUST, (13, 17, 20, 18))])


def skeleton(N):
    """a dead soldier lying in the dust: skull, spine and ribs, pelvis, legs; a rusted shield beside him"""
    parts = [('ell', RUST, (17.5, 7, 3.5, 3)), ('ell', SANDD, (17.5, 7, 1.2, 1)),
             ('ell', BONE_W, (5, 12, 2.2, 2)), ('rect', BONE, (7, 11.5, 17, 12.5))]
    for i in range(4): parts.append(('rect', BONE if i % 2 else BONE_W, (8.5 + 1.8 * i, 9.5, 9.5 + 1.8 * i, 14.5)))
    parts += [('ell', BONE, (17, 12, 1.6, 2)), ('rect', BONE, (18, 10.5, 22, 11.3)), ('rect', BONE, (18, 13, 22, 13.8)),
              ('rect', K, (4, 11.5, 5, 12.3))]
    return _shape(N, parts)


PROPS = {4: statue, 1: urns, 6: skeleton}
_cache = {}


def paint(m, t, px, N):
    out = [[0] * N for _ in range(N)]
    for y in range(N):
        for x in range(N):
            c = px[y][x]
            if m == DAIS: o = dais(x, y, N)
            elif m == THRESH: o = threshold(x, y, N)
            elif m == SHAFT: o = shaft(x, y, N)
            elif t == 14:                                   # beyond the walls: black earth, a rare glint of sand
                o = SHADOW if h(x, y, 90 + m) > 0.985 else K
            elif m == FLOOR: o = flag(x, y, N)
            elif m == DUST: o = dust(x, y, N)
            elif m == SLAB: o = grave_slab(x, y, N)
            elif m == BONES: o = bones_floor(x, y, N)
            elif m in (SAND_DRIFT, SAND_EDGE): o = sand_drift(x, y, N, m)
            elif m == CIRCLE: o = circle(x, y, N)
            elif m == SARC: o = sarcophagus(x, y, N, False)
            elif m == SARC_OPEN: o = sarcophagus(x, y, N, True)
            elif m in (OSS_V, OSS_H): o = ossuary(x, y, N, m)
            elif m == FIRE: o = fire(x, y, N, c)
            elif m == PIT: o = pit(x, y, N, c)
            elif m == EMBALM: o = embalm(x, y, N)
            elif m in PROPS:                                # props drawn over the flagstones
                key = (m, N)
                if key not in _cache: _cache[key] = PROPS[m](N)
                o = _cache[key].get((x, y), flag(x, y, N, m))
            elif m in BANNERS:                              # the torn blue banners of Baltia, gold edge
                o = {3: BLUE, 2: SANDD, 9: SANDL, 4: BROWN, 1: SAND}.get(c, STONE.get(c, SAND))
                if c == 3 and h(x // 2, y // 2, 66) > 0.86: o = SHADOW   # moth holes
            elif m == THRONE:                               # Mortimus's seat: bone and black stone
                o = {9: BONE, 2: BONE, 3: NECRO_D, 4: SHADOW, 1: BONE_W, 10: STM, 8: STD, 11: K, 5: BONE_W, 15: BONE_W,
                     12: STD, 13: SHADOW}.get(c, STONE.get(c, SAND))
            elif m == COFFINS:                              # plain wooden coffins stacked against each other
                o = WOOD.get(c, STONE.get(c, SAND))
            elif m in (27, 32):                             # rubble of the broken vault
                o = STONE.get(c, SAND)
                if c in (8, 10, 11): o = SANDD
            else:
                o = STONE.get(c, SAND)
            out[y][x] = o
    return out
