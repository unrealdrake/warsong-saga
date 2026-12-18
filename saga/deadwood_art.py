"""DEADWOOD: tileset 25, the Dead Wood (S39 The Dead Wood).  2026-12-17.

Made like stone_art.py: an own map palette (mappal.PALETTES[25] = PAL) over the outdoor tileset 3.  A forest of white,
leafless trees where the old war was fought (Lance's father fell here beside Alfador):

  ground (t2)        -> dark moss, olive patches, rust-red fallen leaves
  trees 18 42        -> pale dead trees, bark like bone (42: one big crooked tree)
  thicket (t4)       -> the original forest tiles' shapes (so their edges still join) in pale dead branches and black
  water (t6 t7)      -> black still pools, a teal glint, mud banks
  road 14            -> a trail of dust and leaves
  ruins (fort, wall) -> mossy grey stone;  rubble 38 39 -> bones and rusted armour in the moss

Slots the map never needs (the mountains, t5: impassable) are drawn new, over the moss (PXSRC):
  25 the cairn of Lance's father: stones heaped round a sword     26 a fallen war banner of the old army
  27 37 mossy headstones     28 a great dead stump     30 31 a fallen trunk, 2 cells E-W     32 an old waystone
  35 a menhir     36 a hollow giant tree"""
import math, os
from terrain_art import h, vn, dead_tree, LUM

TID, SRC = 25, 3
THEME = {39: TID} if os.environ.get('SAGA_DRAFT') else {}    # a draft until the user approves it
PAL = [(0, 0, 0), (252, 252, 252), (216, 216, 216), (180, 180, 180), (144, 144, 144), (108, 108, 108), (72, 72, 72),
       (36, 36, 36), (108, 108, 72), (72, 72, 36), (36, 72, 36), (108, 72, 72), (72, 36, 36), (144, 108, 72),
       (36, 72, 72), (144, 216, 180)]
K, WHITE, BONE, BARK, BARKS, STONE, STONED, CHAR, MOSS, MOSSD, MOSSK, LEAF, LEAFD, TAN, POOL, WISP = range(16)
CAIRN, BANNER, STONE1, STUMP, LOGW, LOGE, WAY, MENHIR, GIANT, STONE2 = 25, 26, 27, 28, 30, 31, 32, 35, 36, 37
PROPS = (CAIRN, BANNER, STONE1, STUMP, LOGW, LOGE, WAY, MENHIR, GIANT, STONE2)
PXSRC = {**{p: 13 for p in PROPS}, 38: 13, 39: 13}            # 38 39: bones and armour, drawn new on the moss

FOREST = {6: BARK, 7: STONED, 1: MOSS, 2: MOSSD, 4: MOSSK, 9: MOSS, 13: CHAR, 0: K, 14: K, 12: STONED, 5: BARKS, 15: BONE,
          3: LEAF, 8: BARKS, 10: POOL, 11: POOL}
WATER = {10: POOL, 11: CHAR, 8: STONED, 15: WISP, 14: CHAR, 0: CHAR, 6: MOSSD, 7: MOSSK, 1: LEAFD, 2: LEAFD, 9: LEAF, 4: MOSSK,
         12: STONED, 13: CHAR, 5: STONE, 3: LEAF}


def moss(x, y, N, m=13):
    v = vn(x, y, N, 6, 51) * .6 + vn(x, y, N, 3, 52) * .4
    o = MOSSK if v < .3 else MOSSD if v < .68 else MOSS
    r = h(x, y, 53 + m)
    if r > .95: o = LEAF if h(x, y, 54) > .4 else LEAFD
    elif r < .03: o = MOSS if o != MOSS else BARKS
    return o


def ground(N, m=13):
    return [[moss(x, y, N, m) for x in range(N)] for y in range(N)]


def put(out, N, x, y, c):
    if 0 <= x < N and 0 <= y < N: out[y][x] = c


def shade_blob(out, N, cx, cy, rx, ry, cols, dark_line=True, light=(-1, -1)):
    """a rounded solid lit from the upper left: cols = (light, mid, shade); a black outline"""
    for y in range(N):
        for x in range(N):
            d = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
            if d <= 1:
                lit = ((x - cx) / rx * light[0] + (y - cy) / ry * light[1]) / 1.4
                o = cols[0] if lit > .35 else cols[1] if lit > -.3 else cols[2]
                if d > (1 - 2.2 / min(rx, ry)) and dark_line: o = K
                out[y][x] = o


def shadow(out, N, cx, cy, rx, ry):
    for y in range(N):
        for x in range(N):
            if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1 and out[y][x] not in (K,): out[y][x] = MOSSK


def white_tree(out, N, cx, foot, hgt, s, spread=1.0):
    """a pale dead tree: a thick bone-white trunk lit on the left, a crown of crooked bare limbs"""
    shadow(out, N, cx + .12 * N, foot + 1, .34 * N * spread, .1 * N)
    tw = max(3, N // 5)
    top = foot - hgt
    fork = foot - int(.42 * hgt)
    x = float(cx)
    for y in range(foot, fork - 1, -1):                       # the trunk, flaring at the foot
        w = tw + (2 if y > foot - 2 else 0)
        x0 = int(round(x)) - w // 2
        for d in range(-1, w + 1):
            put(out, N, x0 + d, y, K if d in (-1, w) else BONE if d == 0 else BARK if d < w - 1 else BARKS)
        x += (h(y, s, 61) - .5) * .4
    def limb(x0, y0, ang, L, wd, depth):
        xx, yy = x0, y0
        for i in range(int(L)):
            xx += math.cos(ang); yy -= math.sin(ang)
            ang += (h(i, depth, s + int(L)) - .5) * .5
            px, py = int(round(xx)), int(round(yy))
            if py < 0 or py >= N or px < 0 or px >= N: return
            for d in range(wd):
                put(out, N, px + d, py, BONE if d == 0 else BARK)
            put(out, N, px + wd, py, K); put(out, N, px, py + 1, K if out[py + 1][px] not in (BONE, BARK) else out[py + 1][px]) if py + 1 < N else None
        if depth < 3 and L > 3:
            limb(xx, yy, ang + .5, L * .6, max(1, wd - 1), depth + 1)
            limb(xx, yy, ang - .5, L * .55, max(1, wd - 1), depth + 1)
    fx = int(round(x))
    L = .46 * N * spread
    limb(fx - 1, fork, math.pi * .8, L, 2, 0)
    limb(fx + 1, fork, math.pi * .2, L, 2, 0)
    limb(fx, fork, math.pi * .5 + (h(s, 1, 62) - .5) * .4, L * .8, 2, 1)


def dark_ground(N, m):
    """the floor of the wood: the same moss in the trees' shade"""
    D = {MOSS: MOSSD, MOSSD: MOSSK, MOSSK: CHAR, LEAF: LEAFD, LEAFD: LEAFD, BARKS: STONED}
    return [[D.get(moss(x, y, N, m), MOSSK) for x in range(N)] for y in range(N)]


def trees(m, N):
    out = ground(N, m)
    for y in range(N):                                        # fallen leaves gather under the trees
        for x in range(N):
            if h(x, y, 64 + m) > .9: out[y][x] = LEAFD
    if m == 18:
        white_tree(out, N, int(.5 * N), int(.94 * N), int(.8 * N), m, 1.1)
    else:
        white_tree(out, N, int(.28 * N), int(.82 * N), int(.7 * N), m, .8)
        white_tree(out, N, int(.72 * N), int(.96 * N), int(.78 * N), m + 7, .8)
    return out


def thicket(px, N, m):
    """the original forest tile's shapes (its edges still join) in dead colours, pale twigs over the dark masses"""
    out = [[FOREST.get(c, MOSSD) for c in row] for row in px]
    for y in range(N):
        for x in range(N):
            c = px[y][x]
            if c in (1, 2, 9, 4) and out[y][x] in (MOSS, MOSSD, MOSSK):
                out[y][x] = moss(x, y, N, m)
            if c == 7 and h(x, y, 62 + m) > .82: out[y][x] = BARKS          # twigs in the shade
            if c == 6 and h(x, y, 63 + m) > .8: out[y][x] = BONE
    return out


def pool(px, N):
    wet = [[c in (10, 11, 8, 15, 14, 0) for c in row] for row in px]
    out = [[POOL if wet[y][x] else WATER.get(c, MOSSD) for x, c in enumerate(row)] for y, row in enumerate(px)]
    for y in range(N):
        for x in range(N):
            if wet[y][x] and any(0 <= x + a < N and 0 <= y + b < N and not wet[y + b][x + a] for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                out[y][x] = K
            elif wet[y][x]:
                q = N // 4                                    # black still water, faint teal ripples
                ph = int(round(1.5 * math.sin(2 * math.pi * x / N * 2)))
                out[y][x] = POOL if (y + ph) % q == 0 and h(x, y, 73) > .3 else CHAR
                if h(x, y, 72) > .985: out[y][x] = WISP
            elif out[y][x] in (MOSSD, MOSSK, MOSS):
                out[y][x] = moss(x, y, N)
    return out


def trail(x, y, N):
    """a trodden trail: dark earth, rotten leaves, moss creeping in"""
    o = STONED
    r = h(x, y, 83)
    if r > .96: o = LEAFD
    elif r < .04: o = CHAR
    elif r < .06: o = STONE
    r = h(x, y, 82)
    if r > .93: o = BARKS
    elif r < .05: o = MOSSD
    return o


def flags(m, N):
    """the ruins' floor: big grey slabs, moss in the joints and over some of them"""
    q = N // 2
    out = [[0] * N for _ in range(N)]
    for y in range(N):
        for x in range(N):
            if x % q == q - 1 or y % q == q - 1: o = MOSSD
            elif x % q == 0 or y % q == 0: o = BARKS
            else: o = STONE if h(x // q, y // q, 104 + m) > .35 else STONED
            if vn(x, y, N, 4, 105) > .66 and o != BARKS: o = MOSS if o == STONE else MOSSD
            out[y][x] = o
    return out


def wall(N):
    """an old wall of the war: grey blocks in bond, a lit top course, moss and ivy-dead creepers"""
    s = max(3, N // 4)
    out = [[0] * N for _ in range(N)]
    for y in range(N):
        for x in range(N):
            row = y // s
            u = (x + (s if row % 2 else 0)) % (2 * s)
            if y % s == s - 1 or u == 2 * s - 1: o = CHAR
            elif y % s == 0: o = BARK
            else: o = STONE if h((x + (s if row % 2 else 0)) // (2 * s), row, 106) > .35 else STONED
            if vn(x, y, N, 4, 107) > .66 and o in (STONE, STONED, BARK): o = MOSS if o != STONED else MOSSD
            out[y][x] = o
    return out


def stones(m, px, N):
    L = [K, CHAR, STONED, STONED, STONE, BARKS, BARK]
    out = [[L[LUM.get(c, 3)] for c in row] for row in px]
    for y in range(N):
        for x in range(N):
            if out[y][x] in (STONE, BARKS) and vn(x, y, N, 3, 91 + m) > .64: out[y][x] = MOSS if out[y][x] == BARKS else MOSSD
    return out


def bones(m, px, N):
    out = ground(N, m)
    rnd = [(h(i, m, 93), h(m, i, 94)) for i in range(5)]
    for i, (a, b) in enumerate(rnd):
        x, y = 2 + int(a * (N - 6)), 2 + int(b * (N - 6))
        if i == 0 and m == 38:                                   # a rusted helmet
            shade_blob(out, N, x + 1.5, y + 1.5, 2.2 + N / 16, 1.8 + N / 20, (TAN, LEAF, LEAFD))
        elif i == 1:                                             # a skull
            shade_blob(out, N, x + 1.5, y + 1.5, 1.8 + N / 24, 1.6 + N / 24, (WHITE, BONE, BARK))
            put(out, N, x + 1, y + 1, K); put(out, N, x + 2, y + 1, K)
        else:                                                    # bones
            for k in range(N // 5):
                put(out, N, x + k, y + (k // 3 if i % 2 else -k // 3), BONE)
            put(out, N, x - 1, y, WHITE); put(out, N, x + N // 5, y + (N // 15), WHITE)
    if m == 39:                                                  # a broken sword
        x0, y0 = int(.3 * N), int(.7 * N)
        for k in range(int(.45 * N)):
            put(out, N, x0 + k, y0 - k // 2, BARK if k % 3 else LEAF); put(out, N, x0 + k, y0 - k // 2 + 1, K)
        for d in (-1, 0, 1): put(out, N, x0 + 2 + d, y0 + d - 1, TAN)
    return out


# ------------------------------------------------------------------ props (impassable mountain slots)
def cairn(N):
    out = ground(N)
    shadow(out, N, .58 * N, .82 * N, .4 * N, .14 * N)
    for i, (fx, fy, r) in enumerate(((.3, .74, .17), (.7, .74, .17), (.5, .78, .19), (.4, .6, .15), (.62, .6, .15),
                                     (.5, .46, .14))):
        shade_blob(out, N, fx * N, fy * N, r * N, r * .8 * N, (BARK, STONE, STONED))
        if vn(i, 0, 6, 2, 95) > .5: put(out, N, int(fx * N), int(fy * N), MOSS)
    x = int(.5 * N)                                              # the sword, hilt up, driven into the heap
    for y in range(int(.06 * N), int(.5 * N)):
        put(out, N, x - 1, y, K); put(out, N, x, y, WHITE if y > .2 * N else TAN); put(out, N, x + 1, y, BARK if y > .2 * N else LEAF); put(out, N, x + 2, y, K)
    for d in range(-3, 5): put(out, N, x + d - 1, int(.2 * N), TAN if 0 <= d < 3 else K)
    put(out, N, x, int(.04 * N), TAN)
    return out


def banner(N):
    out = ground(N)
    shadow(out, N, .55 * N, .9 * N, .25 * N, .08 * N)
    x = int(.35 * N)                                             # a broken pole, leaning
    for y in range(int(.1 * N), int(.9 * N)):
        xx = x + (int(.9 * N) - y) // 6
        put(out, N, xx - 1, y, K); put(out, N, xx, y, TAN); put(out, N, xx + 1, y, LEAFD); put(out, N, xx + 2, y, K)
    top = int(.12 * N)
    for y in range(top, int(.55 * N)):                           # the torn flag: faded blue with a gold edge
        xx0 = x + (int(.9 * N) - y) // 6 + 2
        L = int(.42 * N * (1 - .5 * (y - top) / (.43 * N))) + (2 if h(y, 0, 96) > .6 else 0)
        for k in range(L):
            c = K if k == L - 1 else TAN if y in (top, top + 1) else (STONED if k % 4 == 3 else STONE)
            if y > .45 * N and h(k, y, 97) > .5: c = K
            put(out, N, xx0 + k, y, c)
    return out


def headstone(N, m):
    out = ground(N, m)
    w, t, b = (.26, .28, .82) if m == STONE1 else (.22, .36, .84)
    shadow(out, N, .6 * N, b * N, .3 * N, .08 * N)
    x0, x1 = int((.5 - w) * N), int((.5 + w) * N)
    for y in range(int(t * N), int(b * N)):
        for x in range(x0, x1 + 1):
            r = (x1 - x0) / 2
            cy = t * N + r
            if y < cy and (x - (x0 + x1) / 2) ** 2 + (y - cy) ** 2 > r * r: continue
            edge = x in (x0, x1) or y == int(b * N) - 1 or (y < cy and (x - (x0 + x1) / 2) ** 2 + (y - cy) ** 2 > (r - 1.2) ** 2)
            o = K if edge else BARK if x < x0 + 2 else STONE if x < x1 - 1 else STONED
            if not edge and vn(x, y, N, 3, 98 + m) > .66: o = MOSS if o != STONED else MOSSD
            out[y][x] = o
    if m == STONE1:                                              # a cross cut in it
        cx = (x0 + x1) // 2
        for y in range(int(.4 * N), int(.68 * N)): put(out, N, cx, y, STONED)
        for x in range(cx - 2, cx + 3): put(out, N, x, int(.48 * N), STONED)
    else:                                                        # tilted, a crack
        for k in range(int(.3 * N)): put(out, N, x0 + 2 + k // 2, int(.45 * N) + k, CHAR)
    return out


def stump(N):
    out = ground(N)
    shadow(out, N, .58 * N, .78 * N, .42 * N, .16 * N)
    cx = .5 * N
    for y in range(int(.42 * N), int(.82 * N)):                  # the stump's side, roots spreading
        sp = (y - .42 * N) / (.4 * N)
        w = .26 * N + sp * sp * .14 * N
        for x in range(int(cx - w), int(cx + w) + 1):
            edge = abs(x - cx) > w - 1 or y == int(.82 * N) - 1
            o = K if edge else BONE if x < cx - w / 2 else BARK if x < cx + w / 3 else BARKS
            if not edge and (x - int(cx)) % 3 == 0: o = BARKS if o != BARKS else STONED
            out[y][x] = o
    shade_blob(out, N, cx, .42 * N, .27 * N, .12 * N, (TAN, LEAF, LEAFD))     # the cut top, rotten
    for k in range(3):
        put(out, N, int(cx - .1 * N + k * .1 * N), int(.42 * N), LEAFD)
    return out


def log(N, west):
    """one half of a fallen white trunk lying E-W across two cells; the west half ends in the root plate"""
    out = ground(N)
    y0, y1 = int(.42 * N), int(.74 * N)
    for x in range(N):
        for y in range(y1 + 1, min(N, y1 + 3)):
            if out[y][x] != K: out[y][x] = MOSSK
    x0 = int(.25 * N) if west else 0
    x1 = N - 1 if west else int(.72 * N)
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            edge = y in (y0, y1) or (west and x == x0) or (not west and x == x1)
            o = K if edge else BONE if y < y0 + 3 else BARK if y < y1 - 2 else BARKS
            if not edge and (x + 2 * y) % 7 == 0: o = BARKS
            out[y][x] = o
    if west:                                                     # the torn root plate
        shade_blob(out, N, .22 * N, .55 * N, .2 * N, .36 * N, (TAN, LEAF, LEAFD))
        for k in range(5): put(out, N, int(.12 * N + k * .05 * N), int(.25 * N + h(k, 1, 99) * .6 * N), K)
    else:
        shade_blob(out, N, x1 - 1, (y0 + y1) / 2, 2.5 + N / 16, (y1 - y0) / 2, (TAN, LEAF, LEAFD))
        put(out, N, x1 - 1, (y0 + y1) // 2, LEAFD)
    return out


def waystone(N):
    out = ground(N)
    shadow(out, N, .58 * N, .86 * N, .3 * N, .08 * N)
    x0, x1, t, b = int(.32 * N), int(.68 * N), int(.16 * N), int(.86 * N)
    for y in range(t, b):
        for x in range(x0, x1 + 1):
            inset = 1 if y < t + 2 else 0
            if x < x0 + inset or x > x1 - inset: continue
            edge = x in (x0 + inset, x1 - inset) or y in (t, b - 1)
            o = K if edge else BARK if x < x0 + 3 else STONE if x < x1 - 2 else STONED
            if not edge and vn(x, y, N, 3, 101) > .7: o = MOSSD
            out[y][x] = o
    for i, y in enumerate(range(int(.3 * N), int(.7 * N), max(2, N // 8))):   # runes, faintly glowing
        put(out, N, (x0 + x1) // 2 + (i % 2) - 1, y, WISP); put(out, N, (x0 + x1) // 2 + (i % 2), y, POOL)
    return out


def menhir(N):
    out = ground(N)
    shadow(out, N, .6 * N, .88 * N, .32 * N, .08 * N)
    for y in range(int(.04 * N), int(.88 * N)):
        k = (y - .04 * N) / (.84 * N)
        w = .12 * N + .12 * N * min(1, k * 1.6)
        cx = .5 * N + (1 - k) * .04 * N
        for x in range(int(cx - w), int(cx + w) + 1):
            edge = abs(x - cx) > w - 1 or y in (int(.04 * N), int(.88 * N) - 1)
            o = K if edge else BARK if x < cx - w / 3 else STONE if x < cx + w / 3 else STONED
            if not edge and vn(x, y, N, 3, 103) > .68: o = MOSS if o == STONE else MOSSD
            out[y][x] = o
    return out


def giant(N):
    """a hollow giant: a huge pale trunk with a black hollow, roots, two limbs broken off"""
    out = ground(N)
    shadow(out, N, .58 * N, .9 * N, .45 * N, .1 * N)
    cx = .5 * N
    for y in range(int(.1 * N), int(.9 * N)):
        k = (y - .1 * N) / (.8 * N)
        w = .2 * N + (.12 * N if k > .8 else 0) * (k - .8) / .2 * 2
        for x in range(int(cx - w), int(cx + w) + 1):
            edge = abs(x - cx) > w - 1 or y == int(.9 * N) - 1
            o = K if edge else BONE if x < cx - w / 2 else BARK if x < cx + w / 3 else BARKS
            if not edge and (x * 3 + y) % 9 == 0: o = BARKS
            out[y][x] = o
    shade_blob(out, N, cx + .02 * N, .58 * N, .09 * N, .16 * N, (K, K, K), False)       # the hollow
    for d in (0, 1):
        for i in range(int(.18 * N)):                                                       # broken limbs
            put(out, N, int(cx - .2 * N) - i, int(.3 * N) - i // 2 + d, BONE if d == 0 else K)
            put(out, N, int(cx + .2 * N) + i, int(.22 * N) - i // 3 + d, BARK if d == 0 else K)
    for x in range(int(cx - .2 * N), int(cx + .21 * N)): put(out, N, x, int(.1 * N), K)
    for i in range(2):                                           # wisps in the hollow
        put(out, N, int(cx + (i - .5) * .06 * N), int(.55 * N + i * .06 * N), WISP)
    return out


def paint(m, t, px, N):
    if m == CAIRN: return cairn(N)
    if m == BANNER: return banner(N)
    if m in (STONE1, STONE2): return headstone(N, m)
    if m == STUMP: return stump(N)
    if m in (LOGW, LOGE): return log(N, m == LOGW)
    if m == WAY: return waystone(N)
    if m == MENHIR: return menhir(N)
    if m == GIANT: return giant(N)
    if m in (18, 42): return trees(m, N)
    if t == 4: return thicket(px, N, m)
    if t in (6, 7): return pool(px, N)
    if m == 14: return [[trail(x, y, N) for x in range(N)] for y in range(N)]
    if m in (38, 39): return bones(m, px, N)
    if m == 43: return flags(m, N)
    if m == 19: return wall(N)
    if t in (8, 9, 10, 11): return stones(m, px, N)
    if t == 2 and m != 44: return ground(N, m)
    return stones(m, px, N)
