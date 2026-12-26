"""Pixel art for the magic strikes in the combat scene (line-0 palette indices, 0BGR colours):
15 white, 7 gold, 3 orange, 8 red, 4 dark red, 5 light blue, 6 blue, 11 magenta, 12 purple, 14 black.

Every set is 32 tiles: tiles 0-15 the 'projectile' (two 16x32 column pieces, or one 32x32 ball) and tiles 16-31
a 32x32 burst. Sprite tiles are column-major (MD hardware)."""
import math, random

W_, GOLD, ORANGE, RED, DRED, LBLUE, BLUE, MAG, PURP, BLK = 15, 7, 3, 8, 4, 5, 6, 11, 12, 14


def canvas(w, h): return [[0] * w for _ in range(h)]


def put(c, x, y, v):
    if 0 <= y < len(c) and 0 <= x < len(c[0]): c[y][x] = v


def tiles(c):
    """canvas (w,h multiples of 8) -> 4bpp tiles, column-major"""
    h, w = len(c), len(c[0])
    out = b''
    for tx in range(w // 8):
        for ty in range(h // 8):
            for y in range(8):
                row = c[ty * 8 + y][tx * 8:tx * 8 + 8]
                out += bytes((row[2 * i] << 4) | row[2 * i + 1] for i in range(4))
    return out


def bolt(seed, core=W_, glow=LBLUE, edge=BLUE):
    """16x32 jagged lightning piece whose ends meet at x=8 (pieces stack)"""
    rnd = random.Random(seed)
    c = canvas(16, 32)
    x = 8.0
    pts = []
    for y in range(32):
        if y in (0, 31): x = 8
        elif y % 4 == 0: x = max(3, min(12, x + rnd.choice((-3, -2, 2, 3))))
        pts.append(int(x))
    for y in range(32):
        x0 = pts[y]; x1 = pts[min(31, y + 1)]
        for x in range(min(x0, x1), max(x0, x1) + 1):
            for dx, col in ((-2, edge), (2, edge), (-1, glow), (1, glow)):
                if c[y][x + dx] == 0 or col == glow: put(c, x + dx, y, col)
        for x in range(min(x0, x1), max(x0, x1) + 1): put(c, x, y, core)
    if seed % 2:                                         # a side branch
        y0 = 10; x = pts[y0]
        for k in range(8):
            put(c, x + k // 2 + 1, y0 + k, glow)
    return c


def burst(cols, spikes=8, seed=1, r0=5, r1=15):
    """32x32 star burst: cols = (core, inner, outer, rim)"""
    rnd = random.Random(seed)
    c = canvas(32, 32)
    ang = [2 * math.pi * k / spikes + rnd.uniform(-0.2, 0.2) for k in range(spikes)]
    ln = [rnd.uniform(r1 - 4, r1) for _ in range(spikes)]
    for y in range(32):
        for x in range(32):
            dx, dy = x - 15.5, y - 15.5
            d = math.hypot(dx, dy)
            a = math.atan2(dy, dx)
            reach = r0 + 1
            for k in range(spikes):
                da = abs((a - ang[k] + math.pi) % (2 * math.pi) - math.pi)
                reach = max(reach, ln[k] * max(0.0, 1 - da * 3.2))
            if d < reach:
                f = d / max(reach, 1)
                c[y][x] = cols[0] if d < r0 * 0.6 else cols[1] if f < 0.55 else cols[2] if f < 0.85 else cols[3]
    return c


def fireball():
    c = canvas(32, 32)
    cx, cy, r = 19.0, 19.0, 10.5
    for y in range(32):
        for x in range(32):
            d = math.hypot(x - cx, y - cy)
            if d < r:
                f = d / r
                c[y][x] = W_ if f < 0.3 else GOLD if f < 0.6 else ORANGE if f < 0.85 else RED
    rnd = random.Random(7)                                # the tail streams up-left (it falls down-right)
    for k in range(400):
        t = rnd.uniform(0, 1) ** 1.5
        sp = 4.5 * (1 - t) + 1
        x = cx - 5 - t * 14 + rnd.uniform(-sp, sp)
        y = cy - 5 - t * 14 + rnd.uniform(-sp, sp)
        col = GOLD if t < 0.3 else ORANGE if t < 0.65 else RED
        for dx in (0, 1):
            if c[int(y)][int(x) + dx] == 0 if 0 <= int(y) < 32 and 0 <= int(x) + dx < 32 else False:
                put(c, int(x) + dx, int(y), col)
    for y in range(32):                                   # dark outline for contrast against the sky
        for x in range(32):
            if c[y][x] == 0 and any(0 <= y + j < 32 and 0 <= x + i < 32 and c[y + j][x + i] in (ORANGE, RED)
                                    for j in (-1, 0, 1) for i in (-1, 0, 1)):
                c[y][x] = DRED
    return c


def icicles(seed):
    """16x32: two ice spears pointing down"""
    c = canvas(16, 32)
    rnd = random.Random(seed)
    for cx, top, ln in ((4, rnd.randint(0, 6), 26), (11, rnd.randint(0, 10), 20)):
        for y in range(ln):
            w = max(0, 3 - y * 3 // ln)
            for x in range(cx - w - 1, cx + w + 2):
                edge = x in (cx - w - 1, cx + w + 1)
                put(c, x, top + y, BLUE if edge else (W_ if x == cx else LBLUE))
    return c


def pillar(seed, core=W_, mid=GOLD, edge=ORANGE):
    c = canvas(16, 32)
    rnd = random.Random(seed)
    for y in range(32):
        for x in range(16):
            d = abs(x - 7.5)
            if d < 2: c[y][x] = core
            elif d < 4: c[y][x] = mid
            elif d < 5.5 and (y + seed) % 3: c[y][x] = edge
    for k in range(6):                                    # sparkles
        put(c, rnd.choice((0, 1, 14, 15)), rnd.randint(0, 31), core)
    return c


def bolt32(seed, core=W_, glow=LBLUE, edge=BLUE):
    """32x32 lightning piece, ends at x=16 so pieces stack; 2026-12-10 narrower: core 1-2 px, glow 2, edge 1"""
    rnd = random.Random(seed)
    c = canvas(32, 32)
    pts, x = [], 16.0
    for y in range(32):
        if y in (0, 31): x = 16
        elif y % 5 == 0: x = max(10, min(22, x + rnd.choice((-5, -3, 3, 5))))   # 2026-12-10: narrower (user)
        pts.append(int(x))
    for y in range(32):
        x0, x1 = sorted((pts[y], pts[min(31, y + 1)]))
        for x in range(x0 - 3, x1 + 4):
            d = min(abs(x - x0), abs(x - x1)) if not (x0 <= x <= x1) else 0
            col = core if d <= 0 else glow if d <= 2 else edge
            if c[y][x] == 0 or col == core or (col == glow and c[y][x] == edge): put(c, x, y, col)
    for k in range(2):                                    # side branches
        y0 = rnd.randint(4, 20); x = pts[y0]; dx = rnd.choice((-1, 1))
        for t in range(10):
            put(c, x + dx * (t + 1), y0 + t, glow); put(c, x + dx * (t + 1), y0 + t + 1, edge)
    return c


def quarter(fn):
    """32x32 top-left quarter of a 64x64 round picture fn(dx, dy, d) -> colour, centre at the corner"""
    c = canvas(32, 32)
    for y in range(32):
        for x in range(32):
            dx, dy = x - 31.5, y - 31.5
            c[y][x] = fn(dx, dy, math.hypot(dx, dy))
    return c


def star_q(cols, spikes=12, seed=1, r0=9, r1=31):
    rnd = random.Random(seed)
    ang = [2 * math.pi * k / spikes + rnd.uniform(-0.15, 0.15) for k in range(spikes)]
    ln = [rnd.uniform(r1 - 9, r1) for _ in range(spikes)]
    def f(dx, dy, d):
        a = math.atan2(dy, dx)
        reach = r0
        for k in range(spikes):
            da = abs((a - ang[k] + math.pi) % (2 * math.pi) - math.pi)
            reach = max(reach, ln[k] * max(0.0, 1 - da * 2.6))
        if d >= reach: return 0
        t = d / reach
        return cols[0] if d < r0 * 0.7 else cols[1] if t < 0.5 else cols[2] if t < 0.8 else cols[3]
    return quarter(f)


def ball_q():
    rnd = random.Random(3)
    noise = {}
    def f(dx, dy, d):
        a = round(math.atan2(dy, dx) * 6)
        r = 24 + noise.setdefault(a, rnd.uniform(-2, 5))
        if d >= r + 2: return 0
        if d >= r: return DRED
        t = d / r
        return W_ if t < 0.3 else GOLD if t < 0.55 else ORANGE if t < 0.8 else RED
    return quarter(f)


def ice32(seed):
    c = canvas(32, 32)
    rnd = random.Random(seed)
    for cx, top, ln, w0 in ((7, rnd.randint(0, 4), 28, 5), (17, rnd.randint(0, 8), 24, 6), (26, rnd.randint(0, 6), 26, 4)):
        for y in range(ln):
            w = max(0, w0 - y * w0 // ln)
            for x in range(cx - w - 1, cx + w + 2):
                edge = x in (cx - w - 1, cx + w + 1)
                put(c, x, top + y, BLUE if edge else (W_ if abs(x - cx) <= 1 else LBLUE))
    return c


def pillar32(seed, core=W_, mid=GOLD, edge=ORANGE):
    c = canvas(32, 32)
    rnd = random.Random(seed)
    for y in range(32):
        for x in range(32):
            d = abs(x - 15.5)
            if d < 4: c[y][x] = core
            elif d < 8: c[y][x] = mid
            elif d < 11 and (y + seed + x) % 3: c[y][x] = edge
    for k in range(10):
        put(c, rnd.choice((1, 2, 3, 28, 29, 30)), rnd.randint(0, 31), core)
    return c


GREY, DGREY, DBLUE = 1, 2, 13


def flame32(seed):
    """2026-12-10 Star Ranger: a pillar of fire from the sky - white-hot core, gold, orange, red tongues licking out,
    the edges wavering row by row; about as wide as the lightning"""
    c = canvas(32, 32)
    rnd = random.Random(seed + 11)
    for y in range(32):
        wob = math.sin((y + seed) * math.pi / 8) * 1.5         # period 16: stacks into a seamless column
        flick = rnd.choice((0, 0, 1, 2))
        for x in range(32):
            d = abs(x - 15.5 - wob)
            if d < 1.5: c[y][x] = W_
            elif d < 3: c[y][x] = GOLD
            elif d < 5: c[y][x] = ORANGE if (x + y) % 4 else GOLD
            elif d < 6.5 + flick: c[y][x] = RED
            elif d < 8 + flick and (x + y + seed) % 3 == 0: c[y][x] = DRED
    for k in range(8):                                    # sparks flying off
        put(c, rnd.choice((4, 5, 6, 25, 26, 27)), rnd.randint(0, 31), rnd.choice((GOLD, ORANGE)))
    return c


def flamecap32(seed):
    """top of the fire column: the pillar breaks into three tongues (white-hot middle one, two lower ones
    leaning out), heat fading to red at the tips; its bottom row joins the pillar's top row"""
    c = canvas(32, 32)
    rnd = random.Random(seed + 23)
    # (base x, base height, tip height, half-width at the base, lean to the tip)
    T = [(15.5, -1, 31, 9.0, 0.0), (11.0, 6, 24, 4.2, -2.0), (20.5, 4, 21, 4.0, 2.0)]   # side tongues inside x 8-23 up top
    for y in range(32):
        up = 31 - y
        wob = math.sin((y + seed) * math.pi / 8) * 1.5
        flick = rnd.choice((0, 0, 0.06, 0.1))
        for x in range(32):
            heat = 0
            for k, (bx, b0, b1, hw, lean) in enumerate(T):
                if not b0 <= up <= b1: continue
                t = (up - max(b0, 0)) / (b1 - max(b0, 0))
                cx = bx + lean * t * t + (wob * (1 - t) if k == 0 else math.sin(up / 2.5 + k) * 0.6)
                w = hw * (1 - t) ** (0.55 if k == 0 else 0.8) + 0.6
                heat = max(heat, (1 - abs(x - cx) / w) * (1 - 0.35 * t) * (1 if k == 0 else 0.78))
            if heat <= 0: continue
            heat -= flick
            if heat > 0.81: c[y][x] = W_
            elif heat > 0.62: c[y][x] = GOLD
            elif heat > 0.38: c[y][x] = ORANGE if (x + y) % 4 else GOLD
            elif heat > 0.17: c[y][x] = RED
            elif (x + y + seed) % 3 == 0: c[y][x] = DRED
    for k in range(6):
        put(c, rnd.randint(9, 22), rnd.randint(0, 10), rnd.choice((GOLD, ORANGE)))
    for y in range(16):                                   # the top corners stay empty: their tiles hold the small flames
        for x in list(range(8)) + list(range(24, 32)): c[y][x] = 0
    return c


def smallflame(h, seed):
    """8x16: one tongue of fire h px tall standing on the bottom row - white-hot base, gold, orange, red tip"""
    c = canvas(8, 16)
    rnd = random.Random(seed)
    for y in range(h):
        t = y / h
        half = 3.4 * (1 - t) ** 0.8 + 0.4
        cx = 3.5 + math.sin(y / 2.0 + seed) * 0.8 * t
        for x in range(8):
            dd = abs(x + 0.5 - cx - 0.5) / half
            if dd > 1: continue
            heat = (1 - dd) * (1 - 0.6 * t) + rnd.uniform(-0.08, 0.08)
            c[15 - y][x] = W_ if heat > 0.75 else GOLD if heat > 0.5 else ORANGE if heat > 0.28 else RED
    return c


STAR8 = ["...r....", "...y....", "..ryr...", "ryywyyr.", ".rywyr..", "..yyy...", ".ry.yr..", ".r...r.."]


def orb_set():
    """2026-12-26 Archsage (100): the white ball that grows between his palms while he charges, four sizes -
    tile 0 = 8x8, 1-4 = 16x16, 5-13 = 24x24, 14-29 = 32x32 (30-31 empty)"""
    out = b''
    for size in (8, 16, 24, 32):
        c = canvas(size, size)
        mid, rad = (size - 1) / 2, size / 2
        for y in range(size):
            for x in range(size):
                f = math.hypot(x - mid, y - mid) / rad
                if f < 0.55: c[y][x] = W_
                elif f < 0.75: c[y][x] = W_ if (x + y) & 1 else LBLUE
                elif f < 0.92: c[y][x] = LBLUE
                elif f <= 1.02 and (x + y) & 1: c[y][x] = BLUE
        out += tiles(c)
    return out + bytes(64)


def flame_set():
    """the Star Ranger's 32 tiles: 0-15 the 32x32 pillar; 16-27 the 32x32 top without its empty upper corners
    (col 0 rows 2-3, cols 1-2, col 3 rows 2-3 - three sprites, mechanics.py); 28-29 a tongue of fire (8x16, the
    flames left burning on the ground); 30 the same burnt low (8x8); 31 his star of fire in flight (8x8, the
    hero's colours: 7 gold, 8 red, 15 white), before it tears open into the column"""
    cap = tiles(flamecap32(3))
    T = [cap[32 * i:32 * i + 32] for i in range(16)]
    star = [[{'.': 0, 'r': 8, 'y': 7, 'w': 15}[ch] for ch in row] for row in STAR8]
    return (tiles(flame32(3)) + b''.join(T[i] for i in [2, 3] + list(range(4, 12)) + [14, 15]) +
            tiles(smallflame(15, 2)) + tiles(smallflame(8, 5))[32:] + tiles(star))


def dark32(seed):
    """UI-14: a pillar of darkness, not a neon bar: a thin magenta core in purple, eaten by black dithering,
    dark blue smoke at the edges"""
    c = canvas(32, 32)
    rnd = random.Random(seed + 7)
    for y in range(32):
        wob = math.sin((y + seed) / 4.0)
        for x in range(32):
            d = abs(x - 15.5 - wob)
            if d < 1.5: c[y][x] = MAG
            elif d < 4: c[y][x] = PURP if (x + y) % 3 else MAG
            elif d < 8: c[y][x] = BLK if (x + y) % 2 == 0 or rnd.random() < 0.2 else PURP
            elif d < 11 and (y + seed + x) % 3: c[y][x] = DBLUE if rnd.random() < 0.7 else BLK
    for k in range(10):
        put(c, rnd.choice((1, 2, 3, 28, 29, 30)), rnd.randint(0, 31), PURP)
    return c


def earth32(seed):
    """falling rocks: boulders (brown, tan highlight, black rim) with grit, for Earthquake"""
    c = canvas(32, 32)
    rnd = random.Random(seed)
    for cx, cy, r in ((10, 5, 5), (21, 13, 6), (12, 22, 4), (22, 28, 3), (6, 15, 3), (17, 2, 2), (25, 22, 2)):
        for y in range(cy - r - 1, cy + r + 2):
            for x in range(cx - r - 1, cx + r + 2):
                d = math.hypot(x - cx, y - cy)
                if d <= r + 0.6:
                    col = BLK if d > r - 0.6 else ORANGE if (x - cx) + (y - cy) < -r * 0.4 else DRED
                    put(c, x, y, col)
    for k in range(26):                                   # grit
        put(c, rnd.randint(2, 29), rnd.randint(0, 31), rnd.choice((ORANGE, DGREY, GOLD)))
    return c


def wind32(seed):
    """a tornado funnel piece: swirling white / light blue / grey streaks, for Tornado"""
    c = canvas(32, 32)
    for y in range(32):
        cx = 15.5 + 4 * math.sin((y + seed * 5) / 5.0)
        w = 9 + 2 * math.sin((y + seed * 3) / 3.0)
        for x in range(32):
            d = (x - cx) / w
            if abs(d) > 1: continue
            ph = (x * 2 + y * 3 + seed) % 11
            if abs(d) > 0.82: col = W_ if ph < 6 else LBLUE
            elif ph < 2: col = W_
            elif ph < 4: col = LBLUE
            elif ph < 5: col = GREY
            else: continue
            put(c, x, y, col)
    return c


ARCH_E = (-6, -4, -2, 0, 2, 4, 6)


def archbolt_set():
    """2026-12-10 Archsage (100): 32 tiles - seven 16x16 pieces of a horizontal lightning bolt (tiles 4v..4v+3,
    column-major), each entering at the left edge on row 8 and leaving the right edge on row 8+ARCH_E[v], jagged inside;
    a bolt is a chain of them (mechanics.py picks every piece by a random walk to its target, so no two bolts are alike);
    28-31 a white spark (16x16) where the bolt strikes"""
    out = b''
    for v, e in enumerate(ARCH_E):
        rnd = random.Random(70 + v)
        c = canvas(16, 16)
        pts = [(0, 8), (4, 8 + rnd.randint(-3, 3)), (8, 8 + e // 2 + rnd.randint(-3, 3)),
               (12, 8 + e + rnd.randint(-2, 2)), (15, 8 + e)]
        pts = [(x, max(2, min(13, y))) for x, y in pts]
        pts[0], pts[-1] = (0, 8), (15, 8 + e)
        core = set()
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            n = max(abs(x1 - x0), abs(y1 - y0), 1)
            prev = None
            for k in range(n + 1):
                p = (round(x0 + (x1 - x0) * k / n), round(y0 + (y1 - y0) * k / n))
                if prev and abs(p[0] - prev[0]) + abs(p[1] - prev[1]) > 1: core.add((p[0], prev[1]))   # no diagonal gaps
                core.add(p); prev = p
        for x, y in core:
            for dx, dy in ((0, -1), (0, 1), (-1, 0), (1, 0)):
                if 0 <= x + dx < 16 and 0 <= y + dy < 16 and (x + dx, y + dy) not in core: c[y + dy][x + dx] = LBLUE
        for x, y in core: c[y][x] = W_
        for _ in range(3):                                 # a few blue sparks off the bolt
            x, y = rnd.choice(sorted(core))
            yy = y + rnd.choice((-3, 3))
            if 0 <= yy < 16 and c[yy][x] == 0: c[yy][x] = BLUE
        out += tiles(c)
    c = canvas(16, 16)
    for (x, y), col in {(7, 7): W_, (8, 7): W_, (7, 8): W_, (8, 8): W_, (6, 7): LBLUE, (9, 8): LBLUE, (7, 6): LBLUE,
                        (8, 9): LBLUE, (4, 4): W_, (11, 11): W_, (11, 4): W_, (4, 11): W_, (5, 5): LBLUE,
                        (10, 10): LBLUE, (10, 5): LBLUE, (5, 10): LBLUE, (7, 2): BLUE, (13, 8): BLUE, (2, 8): BLUE,
                        (8, 13): BLUE}.items():
        c[y][x] = col
    return out + tiles(c)


def beam_set():
    """2026-12-11 Hierophant (101): pieces of his horizontal beam of white light, 32x8 each (4 tiles, one per column):
    0-3 thin (light-blue edge, 2 white rows), 4-7 thick, 8-11 thickest, 12-15 thick with the blazing front at its
    right end (mirrored by the sprite flip for the other side); the rest empty"""
    def piece(rows, head=False):
        c = canvas(32, 8)
        for y, v in rows.items():
            for x in range(32): c[y][x] = v
        if head:
            for y in range(8):
                for x in range(28, 32): c[y][x] = W_ if 1 <= y <= 6 else LBLUE
        return tiles(c)
    thin = {2: LBLUE, 3: W_, 4: W_, 5: LBLUE}
    thick = {1: LBLUE, 2: LBLUE, 3: W_, 4: W_, 5: LBLUE, 6: LBLUE}
    big = {0: LBLUE, 1: LBLUE, 2: W_, 3: W_, 4: W_, 5: W_, 6: LBLUE, 7: LBLUE}
    out = piece(thin) + piece(thick) + piece(big) + piece(thick, True)
    return out + bytes(1024 - len(out))


SETS = {   # 32 tiles: 0-15 the piece (column piece or a quarter of the ball), 16-31 a quarter of the burst
    'bolt': lambda: tiles(bolt32(5)) + tiles(star_q((W_, W_, LBLUE, BLUE), 12, 3)),
    'fire': lambda: tiles(ball_q()) + tiles(star_q((W_, GOLD, ORANGE, RED), 11, 5, 10)),
    'ice': lambda: tiles(ice32(1)) + tiles(star_q((W_, W_, LBLUE, BLUE), 8, 9, 7)),
    'holy': lambda: tiles(pillar32(0)) + tiles(star_q((W_, W_, GOLD, ORANGE), 10, 11)),
    'dark': lambda: tiles(dark32(0)) + tiles(star_q((MAG, PURP, DBLUE, BLK), 10, 13)),        # UI-14
    # UI-13: new kinds
    'earth': lambda: tiles(earth32(2)) + tiles(star_q((GOLD, ORANGE, DRED, DGREY), 9, 17, 8)),
    'wind': lambda: tiles(wind32(1)) + tiles(star_q((W_, W_, LBLUE, GREY), 14, 19, 6)),
    'arcane': lambda: tiles(bolt32(9, W_, MAG, PURP)) + tiles(star_q((W_, MAG, MAG, PURP), 12, 23)),
    'flame': flame_set,                      # Star Ranger's column (its magic strike's burst shows these bits)     # 2026-12-10
    'arch': archbolt_set,                    # Archsage's bolts                                                       # 2026-12-10
    'orb': orb_set,                          # Archsage's charge
    'beam': beam_set,                        # Hierophant's beam                                                      # 2026-12-11
    'rev': lambda: __import__('giant104').rev_set(),     # Revenant giant's purple storm (saga/giant104.py)       # 2026-12-11
    'revy': lambda: __import__('giant104').revy_set(),   # Revenant giant's gold bolt                              # 2026-12-11
}
KINDS = ['bolt', 'fire', 'ice', 'holy', 'dark', 'earth', 'wind', 'arcane', 'flame', 'arch', 'beam', 'rev', 'revy', 'orb']
# the strike looks like the caster's first spell (UI-13: Earthquake -> rocks, Tornado -> wind, Magic Arrows -> purple
# bolts, Doom -> darkness), unless the class has its own look in CLASS_KIND
SPELL_KIND = {4: 'bolt', 5: 'bolt', 21: 'bolt', 22: 'dark', 2: 'fire', 8: 'fire', 17: 'fire', 3: 'ice', 18: 'ice',
              9: 'holy', 10: 'holy', 11: 'holy', 19: 'holy', 1: 'arcane', 6: 'earth', 7: 'wind', 12: 'dark', 13: 'dark',
              20: 'dark', 16: 'dark', 23: 'fire', 24: 'fire', 25: 'holy', 26: 'holy', 27: 'wind'}
CLASS_KIND = {104: 'dark', 111: 'dark', 112: 'dark', 106: 'ice', 105: 'dark', 108: 'fire',   # Revenant, Dark Bishop, Grave Lord, Lich, Death Knight, Ash Wyrm
              92: 'bolt', 94: 'flame'}   # 94 Star Ranger: a pillar of fire from the sky   # 2026-12-10 High King: the huge lightning from the sky (user's wish), not the holy pillar of his first spell


def mirror4(q):
    top = [row + row[::-1] for row in q]
    return top + top[::-1]


def preview(path='out/fx.png'):
    from PIL import Image
    pal = {0: (40, 60, 120), 15: (238, 238, 238), 7: (238, 170, 0), 3: (170, 102, 34), 8: (204, 0, 0), 4: (102, 34, 0),
           5: (68, 204, 238), 6: (0, 68, 204), 11: (238, 0, 238), 12: (102, 0, 102), 14: (0, 0, 0),
           1: (136, 136, 136), 2: (68, 68, 68), 13: (0, 0, 102)}
    arts = [bolt32(5), mirror4(star_q((W_, W_, LBLUE, BLUE), 12, 3)), mirror4(ball_q()),
            mirror4(star_q((W_, GOLD, ORANGE, RED), 11, 5, 10)), ice32(1), mirror4(star_q((W_, W_, LBLUE, BLUE), 8, 9, 7)),
            pillar32(0), mirror4(star_q((W_, W_, GOLD, ORANGE), 10, 11)), dark32(0),
            mirror4(star_q((MAG, PURP, DBLUE, BLK), 10, 13)), earth32(2), mirror4(star_q((GOLD, ORANGE, DRED, DGREY), 9, 17, 8)),
            wind32(1), mirror4(star_q((W_, W_, LBLUE, GREY), 14, 19, 6)), bolt32(9, W_, MAG, PURP),
            mirror4(star_q((W_, MAG, MAG, PURP), 12, 23))]
    S = 2
    img = Image.new('RGB', (sum(len(a[0]) + 4 for a in arts) * S, 64 * S), (40, 60, 120))
    x0 = 0
    for a in arts:
        for y in range(len(a)):
            for x in range(len(a[0])):
                for i in range(S):
                    for j in range(S):
                        img.putpixel(((x0 + x) * S + i, y * S + j), pal[a[y][x]])
        x0 += len(a[0]) + 4
    img.save(path)


if __name__ == '__main__':
    preview()
    for k in KINDS: assert len(SETS[k]()) == 32 * 32, k
