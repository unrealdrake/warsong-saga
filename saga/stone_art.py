"""STONE: tileset 23, the petrified city (S32 Into the City of Stone).  2026-12-17.

Made like harbour_art.py: an own map palette (mappal.PALETTES[23] = PAL); every tile keeps the detail of the original
town tile (tileset 2) with its colours moved into the ramp of a city the basilisks' gaze turned to stone:

  streets (t3), floors -> warm sandstone setts: the only warm colour left in the city
  the squares          -> big pale flagstones (slot 49)
  grass (t2)           -> petrified turf: grey stone blades with grey-green lichen
  trees                -> the original firs, turned to grey stone (lit top-left)
  houses               -> grey ashlar walls, slate floors, stone beds under slate-blue covers
  water                -> the cursed fountain: violet-dark still water

Slots the town map never needs are drawn new (PXSRC: over a street tile):
  t9 26 27 30 32  -> statues of townsfolk frozen in flight, each on a plinth: a woman with a jug on her shoulder,
                     a man shielding his face, a guard with spear and shield, a child reaching up
  t9 33           -> a shattered statue: the legs on the plinth, the rest in pieces (round the basilisks' lairs)
  t9 37           -> a stone well / pillar with a lantern
  t6 0 1 5 6      -> the fountain, 2x2 cells: a round basin, a column with a basilisk head in the middle"""
import math
from terrain_art import h, vn

TID, SRC = 23, 2
import os
THEME = {32: TID} if os.environ.get('SAGA_DRAFT') else {}    # a draft until the user approves it
PAL = [(0, 0, 0), (252, 252, 252), (216, 216, 216), (180, 180, 180), (144, 144, 144), (108, 108, 108), (72, 72, 72),
       (36, 36, 36), (216, 180, 144), (108, 144, 108), (72, 108, 72), (180, 144, 108), (144, 108, 72),
       (108, 108, 144), (72, 72, 108), (108, 36, 144)]
K, WHITE, PALE, LIGHT, MID, DARK, DEEP, SHADOW = 0, 1, 2, 3, 4, 5, 6, 7
SANDL, LICHEN, LICHEND, SAND, SANDD, SLATE, SLATED, CURSE = 8, 9, 10, 11, 12, 13, 14, 15

STATUES = {26: 'woman', 27: 'man', 30: 'guard', 32: 'child', 33: 'broken'}
WELL, FLAGS, FLAGS2, CRACK = 37, 49, 45, 38
FOUNT = {0: (0, 0), 1: (1, 0), 2: (2, 0), 3: (0, 1), 4: (1, 1), 5: (2, 1), 6: (0, 2), 7: (1, 2), 8: (2, 2)}   # 4 (deep): the column
PXSRC = {18: 13, 28: 14, **{s: 14 for s in STATUES}, WELL: 14, FLAGS: 14, FLAGS2: 14, CRACK: 14, **{s: 14 for s in FOUNT}}

# original colours (tileset 2) -> new, per kind of tile
GEN = {0: 0, 14: 0, 13: 7, 12: 6, 5: 4, 15: 1, 1: 3, 9: 2, 2: 5, 4: 6, 3: 12, 6: 9, 7: 10, 8: 13, 10: 13, 11: 14}
HOUSE = {0: 0, 14: 0, 13: 7, 12: 6, 5: 3, 15: 1, 1: 3, 9: 2, 2: 4, 4: 6, 3: 12, 6: 9, 7: 10, 8: 13, 10: 13, 11: 14}
TREE = {0: 0, 14: 0, 13: 7, 12: 6, 5: 4, 15: 1, 1: 11, 9: 8, 2: 12, 4: 7, 3: 12, 6: 3, 7: 5, 8: 13, 10: 13, 11: 14}
TURF = {6: 4, 7: 5, 13: 6, 1: 4, 2: 5, 4: 6, 9: 3, 0: 6, 14: 6, 5: 3, 12: 5, 15: 2, 3: 5, 8: 4}


def setts(x, y, N):
    """the street: warm sandstone setts N/4 wide in shifted rows, dark joints, a lit top edge"""
    s = N // 4
    row = y // s
    xx = (x + (s // 2 if row % 2 else 0)) % N
    cx, cy = xx % s, y % s
    if cy == s - 1 or cx == s - 1: return SANDD
    k = h((xx // s) % 4, row % 4, 5)
    o = SAND if k > 0.3 else SANDL if k > 0.12 else SANDD
    if cy == 0 and o == SAND and h(x, y, 8) > 0.4: o = SANDL
    if h(x, y, 7) > 0.94: o = SANDD
    return o


def flags(x, y, N):
    """the squares: big pale flagstones, two per cell side"""
    q = N // 2
    cx, cy = x % q, y % q
    if cx == q - 1 or cy == q - 1: return SANDD if h(x, y, 61) > 0.25 else DARK
    if cx == 0 or cy == 0: return SANDL
    k = h(x // q, y // q, 63)
    o = SANDL if k > 0.55 else SAND
    if h(x, y, 64) > 0.95: o = SANDD
    return o


def flags2(x, y, N):
    """the squares, second laying: the same 2x2 slabs, one of them split in two small ones, one worn darker"""
    q = N // 2
    cx, cy, i = x % q, y % q, (x // q) + 2 * (y // q)
    if cx == q - 1 or cy == q - 1 or (i == 1 and cx == q // 2 - 1): return SANDD if h(x, y, 61) > .25 else DARK
    if cx == 0 or cy == 0 or (i == 1 and cx == q // 2): return SANDL
    o = SANDD if i == 2 and h(x, y, 66) > .45 else SAND if i in (2, 3) else SANDL if i == 0 else SAND
    if h(x, y, 64) > .95: o = SANDD
    return o


def rubble(N):
    """fallen masonry: dressed blocks and a broken drum of a column on grey grit"""
    out = [[DARK if h(x, y, 101) > .6 else DEEP if h(x, y, 102) > .3 else MID for x in range(N)] for y in range(N)]
    for i, (bx, by, bw, bh) in enumerate(((.08, .45, .42, .3), (.5, .58, .42, .32), (.3, .12, .38, .3), (.62, .2, .3, .26))):
        x0, y0, x1, y1 = int(bx * N), int(by * N), int((bx + bw) * N), int((by + bh) * N)
        for y in range(max(0, y0 + 1), min(N, y1 + 2)):                 # its shadow
            for x in range(max(0, x0 + 1), min(N, x1 + 2)): out[y][x] = SHADOW
        top = y0 + max(2, (y1 - y0) // 3)
        for y in range(y0, min(N, y1)):
            for x in range(x0, min(N, x1)):
                e = x in (x0, x1 - 1) or y in (y0, y1 - 1)
                out[y][x] = K if e else PALE if y < top and x < (x0 + x1) // 2 else LIGHT if y < top else MID if x < x1 - 3 else DARK
                if y == top and not e: out[y][x] = DARK
    return out


def tree(px, N, m):
    """a petrified lime: a round stone crown lit top-left, lichen in its shade, a short trunk, on turf"""
    out = turf(px, N, m)
    cx, cy, r = N / 2 - .5, .4 * N, .36 * N
    for y in range(N):                                       # its shadow on the turf, lower right
        for x in range(N):
            if ((x - cx - .12 * N) / r) ** 2 + ((y - cy - .3 * N) / (.6 * r)) ** 2 <= 1: out[y][x] = DEEP
    for y in range(int(cy), int(.92 * N)):                   # the trunk
        for x in range(int(cx - .07 * N), int(cx + .07 * N) + 1):
            out[y][x] = K if abs(x - cx) > .07 * N - 1 or y == int(.92 * N) - 1 else LIGHT if x < cx else DARK
    for y in range(N):
        for x in range(N):
            d = math.hypot(x - cx, (y - cy) * 1.1)
            if d > r: continue
            if d > r - 1: out[y][x] = K; continue
            lit = ((x - cx) + (y - cy)) / r                   # -: upper left, +: lower right
            bump = vn(x, y, N, 3, 95 + m)
            o = PALE if lit < -.6 else LIGHT if lit < .05 else MID if lit < .6 else DARK
            if bump > .7 and o in (LIGHT, MID): o = MID if o == LIGHT else LICHEND if lit > .3 else LICHEN
            if bump < .18 and o == MID: o = LIGHT
            out[y][x] = o
    return out


def crack(N):
    """flagstones split by the curse: a dark jagged crack across, a cold violet glint deep in it"""
    out = [[flags(x, y, N) for x in range(N)] for y in range(N)]
    x = int(.2 * N)
    for y in range(N):
        if h(y, N, 87) > .55: x += 1 if h(y, N, 88) > .4 else -1
        x = max(1, min(N - 3, x))
        out[y][x] = K; out[y][x + 1] = SHADOW if y % 3 else CURSE
        if 0 < x - 1 and out[y][x - 1] != K: out[y][x - 1] = SANDD
    return out


def turf(px, N, m):
    """petrified grass: the original blades in grey stone (a lit grain on the blades), lichen in small patches"""
    out = [[TURF.get(c, 4) for c in row] for row in px]
    for y in range(N):
        for x in range(N):
            c = px[y][x]
            if c == 6 and (y + 1 < N and px[y + 1][x] == 7 or h(x, y, 70 + m) > .72): out[y][x] = LIGHT
            if out[y][x] in (4, 5, 3) and vn(x, y, N, 3, 71 + m) > 0.6:
                out[y][x] = LICHEN if out[y][x] in (4, 3) else LICHEND
    return out


def ashlar(px, N, vertical):
    """house walls of grey dressed stone: blocks in bond along the wall, a lit top edge, dark joints;
    the original's black outline and openings are kept"""
    out = [[0] * N for _ in range(N)]
    s = max(3, N // 4)
    for y in range(N):
        for x in range(N):
            c = px[y][x]
            if c in (0, 14, 13): out[y][x] = 0 if c != 13 else SHADOW; continue
            u, v = (y, x) if vertical else (x, y)
            row = v // s
            uu = (u + (s if row % 2 else 0)) % (2 * s)
            if v % s == s - 1 or uu == 2 * s - 1: o = DEEP
            elif v % s == 0: o = PALE
            else: o = LIGHT if h((u + (s if row % 2 else 0)) // (2 * s), row, 83) > .4 else MID
            out[y][x] = o
    return out


# ------------------------------------------------------------------ statues: parts in cell units, shaded per part
def _parts(kind):
    P = []                                   # (shape, params); drawn in order, later parts over earlier ones
    if kind == 'woman':                      # a townswoman, a jug on her shoulder, half turned to run
        P += [('trap', .45, .42, .76, .08, .18), ('trap', .45, .25, .44, .11, .08), ('line', .36, .29, .32, .47, .045),
              ('circ', .44, .17, .075), ('line', .53, .28, .61, .22, .045), ('ell', .63, .16, .07, .08)]
    elif kind == 'man':                      # a man in stride, an arm thrown over his face
        P += [('line', .47, .5, .38, .76, .06), ('line', .51, .5, .61, .76, .06), ('trap', .49, .26, .53, .12, .13),
              ('line', .41, .3, .3, .43, .045), ('circ', .5, .18, .07), ('line', .57, .29, .6, .12, .05),
              ('line', .6, .12, .5, .1, .045)]
    elif kind == 'guard':                    # a town guard: spear upright, round shield on the left arm
        P += [('line', .66, .05, .66, .77, .028), ('tri', .66, .02, .05), ('line', .45, .52, .43, .77, .065),
              ('line', .53, .52, .55, .77, .065), ('trap', .49, .25, .54, .13, .11), ('circ', .49, .17, .075),
              ('line', .56, .3, .66, .4, .045), ('circ', .36, .42, .12)]
    elif kind == 'child':                    # a child reaching up, a little dress
        P += [('trap', .48, .5, .76, .07, .13), ('trap', .48, .38, .52, .08, .07), ('line', .43, .41, .39, .55, .04),
              ('circ', .48, .3, .075), ('line', .54, .41, .63, .2, .04)]
    elif kind == 'broken':                   # the legs left on the plinth, the trunk and head fallen beside
        P += [('line', .42, .5, .42, .77, .06), ('line', .52, .55, .53, .77, .06), ('ell', .3, .84, .1, .06),
              ('circ', .72, .86, .06)]
    return P


def _inside(shape, p, u, v):
    if shape == 'circ':
        cx, cy, r = p; return (u - cx) ** 2 + (v - cy) ** 2 <= r * r, (u - cx) / r
    if shape == 'ell':
        cx, cy, rx, ry = p; return ((u - cx) / rx) ** 2 + ((v - cy) / ry) ** 2 <= 1, (u - cx) / rx
    if shape == 'trap':
        cx, y0, y1, w0, w1 = p
        if not y0 <= v <= y1: return False, 0
        w = w0 + (w1 - w0) * (v - y0) / (y1 - y0)
        return abs(u - cx) <= w, (u - cx) / w
    if shape == 'tri':
        cx, y0, w = p
        if not y0 <= v <= y0 + 2 * w: return False, 0
        ww = w * (v - y0) / (2 * w)
        return abs(u - cx) <= ww, (u - cx) / max(ww, 1e-3)
    if shape == 'line':
        x0, y0, x1, y1, t = p
        dx, dy = x1 - x0, y1 - y0
        L2 = dx * dx + dy * dy
        s = max(0, min(1, ((u - x0) * dx + (v - y0) * dy) / L2))
        qx, qy = x0 + s * dx, y0 + s * dy
        d = math.hypot(u - qx, v - qy)
        return d <= t, (u - qx) / t
    return False, 0


def plinth(out, N, ground_shadow=True):
    """a square stone plinth seen from the front and above: a pale top face, a mid front face with joints"""
    x0, x1 = round(.18 * N), round(.82 * N) - 1
    t0, f0, f1 = round(.74 * N), round(.8 * N), round(.94 * N) - 1
    if ground_shadow:                                              # shadow to the lower right on the street
        for y in range(f0 + 1, min(N, f1 + 3)):
            for x in range(x0 + 2, min(N, x1 + 3)):
                if out[y][x] not in (K,): out[y][x] = SANDD if out[y][x] in (SAND, SANDL, SANDD) else DEEP
    for y in range(t0, f1 + 1):
        for x in range(x0, x1 + 1):
            edge = x in (x0, x1) or y in (t0, f1)
            if edge: o = K
            elif y < f0: o = PALE if x < (x0 + x1) // 2 else LIGHT
            elif y == f0: o = DARK
            else: o = MID if (x - x0) % max(3, N // 4) else DARK
            out[y][x] = o


def _scale(P, k=1.12, cx=.48, by=.76):
    """the figures drawn bigger round their feet on the plinth"""
    out = []
    for shape, *p in P:
        X = lambda u: cx + (u - cx) * k
        Y = lambda v: by + (v - by) * k
        if shape == 'circ': p = [X(p[0]), Y(p[1]), p[2] * k]
        elif shape == 'ell': p = [X(p[0]), Y(p[1]), p[2] * k, p[3] * k]
        elif shape == 'trap': p = [X(p[0]), Y(p[1]), Y(p[2]), p[3] * k, p[4] * k]
        elif shape == 'tri': p = [X(p[0]), Y(p[1]), p[2] * k]
        elif shape == 'line': p = [X(p[0]), Y(p[1]), X(p[2]), Y(p[3]), p[4] * k]
        out.append((shape, *p))
    return out


def statue(kind, N, base):
    out = [r[:] for r in base]
    plinth(out, N)
    own = [[-1] * N for _ in range(N)]
    for i, (shape, *p) in enumerate(_scale(_parts(kind)) if kind != 'broken' else _parts(kind)):
        for y in range(N):
            for x in range(N):
                ok, s = _inside(shape, p, (x + .5) / N, (y + .5) / N)
                if not ok: continue
                own[y][x] = i
                o = PALE if s < -.35 else LIGHT if s < .3 else MID
                if shape in ('circ', 'ell') and (y + .5) / N < p[1] - .45 * p[-1] and s < .3: o = PALE
                out[y][x] = o
    for y in range(N):                                             # part seams and the outline
        for x in range(N):
            if own[y][x] < 0: continue
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                a, b = x + dx, y + dy
                if 0 <= a < N and 0 <= b < N and own[b][a] >= 0 and own[b][a] < own[y][x] and out[y][x] != K:
                    out[y][x] = DARK if out[y][x] != MID else DEEP
    figure = [[own[y][x] >= 0 for x in range(N)] for y in range(N)]
    for y in range(N):
        for x in range(N):
            if figure[y][x]: continue
            if any(0 <= x + dx < N and 0 <= y + dy < N and figure[y + dy][x + dx] for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                if y < round(.74 * N) or out[y][x] not in (PALE, LIGHT): out[y][x] = K
    if kind == 'broken':                                           # stone chips on the street
        for i in range(4):
            x, y = int(h(i, N, 91) * (N - 2)) + 1, int(.55 * N + h(i, N, 92) * .4 * N)
            if 0 <= y < N and out[y][x] in (SAND, SANDL, SANDD): out[y][x] = LIGHT
    return out


def well(N, base):
    """a stone lantern pillar: square shaft, a lantern box with a cold violet glint, on a step"""
    out = [r[:] for r in base]
    plinth(out, N)
    x0, x1 = round(.4 * N), round(.6 * N) - 1
    for y in range(round(.3 * N), round(.74 * N)):
        for x in range(x0 - 1, x1 + 2):
            out[y][x] = K if x in (x0 - 1, x1 + 1) else PALE if x == x0 else LIGHT if x < x1 else MID
    a0, a1 = round(.3 * N), round(.7 * N) - 1
    for y in range(round(.1 * N), round(.32 * N)):
        for x in range(a0, a1 + 1):
            e = x in (a0, a1) or y in (round(.1 * N), round(.32 * N) - 1)
            out[y][x] = K if e else (CURSE if (x + y) % 3 else SLATE) if a0 + 1 < x < a1 - 1 and y > round(.14 * N) else LIGHT
    for x in range(a0 + 1, a1):
        out[round(.06 * N)][x] = K if x in (a0 + 1, a1 - 1) else PALE
    return out


def fountain(N):
    """the cursed fountain, 3x3 cells: flagstones round a round basin, a thick stone rim lit top-left, violet still
    water, a column in the middle cell with a coiled basilisk on top, its eye the curse"""
    S = 3 * N
    img = [[flags(x, y, N) for x in range(S)] for y in range(S)]
    c, R0, R1 = S / 2 - .5, .47 * S, .37 * S
    for y in range(S):
        for x in range(S):
            dx, dy = x - c, (y - c) * 1.1
            r = math.hypot(dx, dy)
            if R0 < r <= R0 + 1: img[y][x] = K
            elif R1 < r <= R0:
                lit = -math.cos(math.atan2(dy, dx) + math.pi / 4)
                img[y][x] = PALE if lit > .45 else LIGHT if lit > -.3 else MID
                if r > R0 - 1.5 and dy > 0: img[y][x] = DARK
                if abs(r - (R0 + R1) / 2) < .5 and lit > -.3: img[y][x] = WHITE if lit > .8 else img[y][x]
            elif R1 - 1 < r <= R1: img[y][x] = K
            elif r <= R1 - 1:
                v = vn(x, y, S, 6, 77)
                img[y][x] = SLATED if v < .45 else CURSE if v < .78 else SLATE
                if dy < 0 and r > R1 - 4: img[y][x] = SHADOW
                if h(x, y, 78) > .975: img[y][x] = PALE
                if abs(r - .23 * S) < .6 or abs(r - .3 * S) < .5: img[y][x] = SLATE if img[y][x] != SHADOW else SLATED  # rings
            if R0 + 1 < r < R0 + 4 and dx > -2 and dy > 0: img[y][x] = SANDD
    cw, top, bot = .085 * S, c - .2 * S, c + .14 * S                       # the column
    for y in range(int(top), int(bot)):
        for x in range(int(c - cw), int(c + cw) + 1):
            dx = x - c
            img[y][x] = K if abs(dx) > cw - 1 or y == int(bot) - 1 else PALE if dx < -cw / 3 else LIGHT if dx < cw / 3 else MID
    for x in range(int(c - cw) - 2, int(c + cw) + 3):                     # its foot and capital
        for y in (int(bot) - 2, int(bot) - 1, int(top), int(top) + 1):
            img[y][x] = K if y in (int(bot) - 1, int(top)) or x in (int(c - cw) - 2, int(c + cw) + 2) else LIGHT
    hx, hy, br = c, top - .07 * S, .1 * S                                  # the basilisk: a coil, a head raised left
    for y in range(S):
        for x in range(S):
            u, v = (x - hx) / br, (y - hy) / (.6 * br)
            if u * u + v * v <= 1: img[y][x] = PALE if v < -.3 and u < .3 else LIGHT if u < .4 else MID
    for y in range(S):
        for x in range(S):
            u, v = (x - (hx - .55 * br)) / (.35 * br), (y - (hy - 1.2 * br)) / (.7 * br)
            if u * u + v * v <= 1: img[y][x] = PALE if u < 0 else LIGHT                   # the neck
            u, v = (x - (hx - .8 * br)) / (.45 * br), (y - (hy - 1.75 * br)) / (.3 * br)
            if u * u + v * v <= 1: img[y][x] = PALE if v < 0 else MID                    # the head, snout left
    fig = lambda x, y: img[y][x] in (PALE, LIGHT, MID, WHITE) and abs(x - hx) < 1.6 * br and y < top + 1
    for y in range(S):
        for x in range(S):
            if abs(x - hx) < 1.8 * br and hy - 2.3 * br < y < hy + br and not fig(x, y) and \
                    any(0 <= x + a < S and 0 <= y + b < S and fig(x + a, y + b) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                img[y][x] = K
    img[int(hy - 1.8 * br)][int(hx - .95 * br)] = CURSE                    # the eye
    for i in range(3):                                                       # the crest
        x = int(hx - .6 * br + i * .35 * br)
        for y in range(int(hy - 2.25 * br + i), int(hy - 1.9 * br + i)): img[y][x] = K
    return img


_fount = {}


def paint(m, t, px, N):
    if m in STATUES: return statue(STATUES[m], N, [[flags(x, y, N) for x in range(N)] for y in range(N)])
    if m == WELL: return well(N, [[flags(x, y, N) for x in range(N)] for y in range(N)])
    if m in FOUNT:
        if N not in _fount: _fount[N] = fountain(N)
        cx, cy = FOUNT[m]
        return [[_fount[N][cy * N + y][cx * N + x] for x in range(N)] for y in range(N)]
    if m == FLAGS: return [[flags(x, y, N) for x in range(N)] for y in range(N)]
    if m == FLAGS2: return [[flags2(x, y, N) for x in range(N)] for y in range(N)]
    if m == CRACK: return crack(N)
    if t == 3: return [[setts(x, y, N) for x in range(N)] for y in range(N)]
    if t in (6, 7):
        return [[SLATED if c in (10, 11, 14) else CURSE if c == 8 else SLATE if c == 15 else GEN.get(c, 5) for c in row] for row in px]
    if t == 2 and m not in (34, 39, 44, 42): return turf(px, N, m)
    if m == 18: return tree(px, N, m)
    if m == 28: return rubble(N)
    if t == 1: return [[TREE.get(c, 5) for c in row] for row in px]
    if t == 0 and m == 47:                                         # house floors: dark grey flags, a faint slate tint
        q = N // 2
        return [[(SHADOW if (x % q == q - 1 or y % q == q - 1) else DARK if x % q == 0 or y % q == 0 else
                  SLATED if h(x // q, y // q, 81) > .6 else DEEP) for x in range(N)] for y in range(N)]
    if m in (31, 41): return ashlar(px, N, m == 31)
    if t in (8, 9, 0): return [[HOUSE.get(c, 5) for c in row] for row in px]
    return [[GEN.get(c, 5) for c in row] for row in px]
