"""2026-12-11 Revenant (104) as a giant (48x80, like Chaos): the combat tiles, sprite tables, effect sets and PSG tables.

The art is the approved one (out/review/hero/giant11.py + the raised pose of giant_anim.py), exported to
saga/giant104.json by out/review/hero/giant_export.py. mechanics.py draws and animates it (GFR / GCAST / GDRAW).

Resource (class 104, $FD74): tiles 0-9 as for every class (map walk frames, weapon), then the giant, the raised
pose, the staff, the eyes, the sparks and five sizes of his orb - all within the 179 tiles a commander's class may
take in the combat VRAM. The body is drawn as five strips of 48x16 (a 32x16 and a 16x16 sprite each, 10 sprites):
two sprites per line at most. A sprite table is: dc.w n, then n entries dc.b y, size, x, 0 / dc.w tile (+ $800 /
$1000 flips), y and x relative to his feet (the drawing point), so the side flip of $50CA mirrors him whole; an entry
flipped on its own has its offsets pre-mirrored (so the flip of the side still mirrors it about his feet)."""
import json, math, os, random, struct
import fx

HERE = os.path.dirname(os.path.abspath(__file__))
ART = json.load(open(os.path.join(HERE, 'giant104.json')))
W_, GOLD, ORANGE, RED, MAG, PURP = 15, 7, 3, 8, 11, 12
from hero_motion import art as hero_art
POSES = hero_art()[104]['battle']
BODY, NOFL, RAIS = POSES[0], POSES[4], POSES[2]
EYES = [tuple(e) for e in ART['eyes']]
UP = ART['up']
EBX, EBY = ART.get('eyebox', (19, 16))          # the 16x8 box of the eye sprites (glowing / plain)
CX, CY = 6, 7                    # the flame in his raised hand (the orb grows out of it)


FOOT = 10                         # he stands this much lower than the riders (the sky above him is his stage)
def lx(x): return x - 24          # local (48x80 frame) -> offsets from his feet (the frame's bottom centre)
def ly(y): return y - 80 + FOOT


def ent(x, y, w, h, tile, hf=0, vf=0):
    rx, ry = lx(x), ly(y)
    if hf: rx = -rx - w
    if vf: ry = -ry - h
    assert -128 <= rx < 128 and -128 <= ry < 128, (x, y)
    return struct.pack('>bBbBH', ry, ((w // 8 - 1) << 2) | (h // 8 - 1), rx, 0, tile | (hf << 11) | (vf << 12))


def table(ents): return struct.pack('>H', len(ents)) + b''.join(ents)


def cut(g, x, y, w, h):
    return [[(g[y + j][x + i] if 0 <= y + j < len(g) and 0 <= x + i < len(g[0]) else 0) for i in range(w)]
            for j in range(h)]


def canvas(w, h): return [[0] * w for _ in range(h)]


def orb(n, r, seed):
    """the orb, n x n, centred between the middle pixels: purple rim, magenta body, white core, crackling rays"""
    c = canvas(n, n); m = n / 2 - 0.5
    for y in range(n):
        for x in range(n):
            q = math.hypot(x - m, y - m)
            if q <= r + 0.5: c[y][x] = W_ if q < r * 0.45 else (MAG if q < r * 0.8 else PURP)
    rnd = random.Random(seed)
    for _ in range(2 + r // 3):
        a = rnd.uniform(0, 2 * math.pi); x, y = m + math.cos(a) * r, m + math.sin(a) * r
        for k in range(rnd.randint(2, 4)):
            x += math.cos(a) * 1.6 + rnd.uniform(-1, 1); y += math.sin(a) * 1.6 + rnd.uniform(-1, 1)
            if 0 <= int(x) < n and 0 <= int(y) < n and c[int(y)][int(x)] == 0: c[int(y)][int(x)] = W_ if k == 0 else MAG
    return c


ORBS = [(16, 5, 0), (24, 9, 0), (32, 13, 1), (48, 19, 1), (64, 26, 1)]      # canvas, radius, quartered


def orb_size(r): return 0 if r <= 6 else 1 if r <= 10 else 2 if r <= 15 else 3 if r <= 21 else 4


def orb_centre(s):
    r = ORBS[s][1]
    return CX + r // 2, CY - r // 3                 # it swells forward and up, in front of him


def build(walk10):
    """walk10: the class's usual first 10 tiles (map frames, weapon) -> (resource bytes, info for mechanics.py)"""
    t = [walk10]; n = [10]
    def add(px):
        k = n[0]; b = fx.tiles(px); t.append(b); n[0] += len(b) // 32; return k
    strip = {}
    for p in range(5):
        strip[p, 0] = add(cut(BODY, 0, p * 16, 32, 16)); strip[p, 1] = add(cut(BODY, 32, p * 16, 16, 16))
    nofl = dict(strip)
    for p in range(5):
        for h, (x0, w) in enumerate(((0, 32), (32, 16))):
            if cut(NOFL, x0, p * 16, w, 16) != cut(BODY, x0, p * 16, w, 16): nofl[p, h] = add(cut(NOFL, x0, p * 16, w, 16))
    rais = dict(strip)
    for p in range(5):
        for h, (x0, w) in enumerate(((0, 32), (32, 16))):
            if cut(RAIS, x0, p * 16, w, 16) != cut(BODY, x0, p * 16, w, 16): rais[p, h] = add(cut(RAIS, x0, p * 16, w, 16))
    st = ART['staff']; sx = ART['staff_x']; sy = -UP
    skull = add(cut(st, 0, 0, 16, 16))
    shaft = [add(cut(st, 4, 16, 8, 32)), add(cut(st, 4, 48, 8, 32)), add(cut(st, 4, 80, 8, 8))]
    fist = add(cut(ART['fist'], 0, 0, 8, 8))
    glow = canvas(16, 8); plain = canvas(16, 8)
    for (x, y) in EYES:
        for ex, ey in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)): glow[ey - EBY][ex - EBX] = RED
    for (x, y) in EYES:
        glow[y - EBY][x - EBX] = BODY[y][x]; plain[y - EBY][x - EBX] = BODY[y][x]
    eyes_glow, eyes_plain = add(glow), add(plain)
    sp1 = canvas(8, 8); sp2 = canvas(8, 8)
    for (x, y), v in {(3, 3): W_, (4, 3): W_, (3, 4): W_, (4, 4): W_, (2, 3): MAG, (5, 4): MAG, (3, 2): MAG,
                      (4, 5): MAG, (1, 1): PURP, (6, 6): PURP}.items(): sp1[y][x] = v
    for (x, y), v in {(3, 3): MAG, (4, 4): MAG, (3, 4): PURP, (4, 3): PURP, (2, 5): PURP}.items(): sp2[y][x] = v
    spark = add(sp1); add(sp2)
    orbt = []
    for s, (cn, r, quart) in enumerate(ORBS):
        c = orb(cn, r, 40 + s)
        orbt.append(add(cut(c, 0, 0, cn // 2, cn // 2) if quart else c))
    res = b''.join(t)
    assert n[0] <= 179, n[0]                     # a commander's class tiles in the combat VRAM ($61E0-$7840)

    def body_ents(tiles):
        e = []
        for p in range(5):
            e.append(ent(0, p * 16, 32, 16, tiles[p, 0])); e.append(ent(32, p * 16, 16, 16, tiles[p, 1]))
        return e
    T = {}
    T['norm'] = table(body_ents(strip))
    T['nofl'] = table(body_ents(nofl))
    T['rais'] = table([ent(*ART['fist_xy'], 8, 8, fist), ent(sx, sy, 16, 16, skull), ent(sx + 4, sy + 16, 8, 32, shaft[0]),
                       ent(sx + 4, sy + 48, 8, 32, shaft[1]), ent(sx + 4, sy + 80, 8, 8, shaft[2])] + body_ents(rais))
    T['glow'] = table([ent(EBX, EBY, 16, 8, eyes_glow)])
    T['plain'] = table([ent(EBX, EBY, 16, 8, eyes_plain)])
    for s, (cn, r, quart) in enumerate(ORBS):
        ox, oy = orb_centre(s)
        if quart:
            q = cn // 2
            T['orb%d' % s] = table([ent(ox - q + (q if hf else 0), oy - q + (q if vf else 0), q, q, orbt[s], hf, vf)
                                    for hf in (0, 1) for vf in (0, 1)])
        else:
            T['orb%d' % s] = table([ent(ox - cn // 2, oy - cn // 2, cn, cn, orbt[s])])
    # the crumble: his 60 tiles one by one (8x8 sprites), bottom row first, in a random order in each row;
    # empty ones are marked (size $FF) and skipped
    rnd = random.Random(104)
    crumb = []
    for row in range(9, -1, -1):
        cols = list(range(6)); rnd.shuffle(cols)
        for c in cols:
            p, rr = row // 2, row % 2
            h, cc = (0, c) if c < 4 else (1, c - 4)
            tile = nofl[p, h] + cc * 2 + rr
            e = ent(c * 8, row * 8, 8, 8, tile)
            if not any(NOFL[row * 8 + j][c * 8 + i] for j in range(8) for i in range(8)): e = e[:1] + b'\xff' + e[2:]
            crumb.append(e)
    T['crumb'] = b''.join(crumb)
    info = dict(tables=T, spark=spark, ntiles=n[0],
                orbpos=[(lx(orb_centre(s)[0]), ly(orb_centre(s)[1]), ORBS[s][1]) for s in range(5)],
                skull=(lx(sx + 6), ly(sy)))
    return res, info


def charge_sizes(n):
    """the orb's size class on each of the n charge frames (the approved radii 4..26)"""
    R = [4, 5, 6, 7, 9, 11, 13, 15, 17, 19, 21, 22, 23, 24, 25, 25, 26, 26]
    return bytes(orb_size(R[i * len(R) // n]) for i in range(n))


# ---- effect sets (32 tiles each, uploaded to the FX VRAM by FXUP) ----
def zig(rnd, h, x0, jit, step):
    """a jagged path from (x0, 0) to (x0, h-1): one x per row"""
    pts = [(0, x0)]; y = 0
    while True:
        y += rnd.randint(*step)
        if y >= h - 3: break
        pts.append((y, x0 + rnd.randint(-jit, jit)))
    pts.append((h - 1, x0))
    xs = []
    for (y0, a), (y1, b) in zip(pts, pts[1:]):
        for y in range(y0, y1): xs.append(round(a + (b - a) * (y - y0) / (y1 - y0)))
    xs.append(x0)
    return xs


def piece(w, h, seed, wide, pal, forks):
    """a piece of a vertical bolt w x h, entering at the top and leaving at the bottom in the middle"""
    P, M, Wc = pal
    rnd = random.Random(seed); c = canvas(w, h); x0 = w // 2
    xs = zig(rnd, h, x0, 2 + wide, (5, 9))
    fk = []
    for _ in range(forks):
        y = rnd.randint(3, h - 10); x = xs[y]; d = rnd.choice((-1, 1))
        for k in range(rnd.randint(4, 7)):
            y += 1; x += d * rnd.choice((0, 1, 1))
            if 0 <= x < w and y < h: fk.append((x, y))
    def put(x, y, v, over=()):
        if 0 <= x < w and 0 <= y < h and c[y][x] in (0,) + over: c[y][x] = v
    for y, x in enumerate(xs):
        for dx in range(-3 * wide - 1, 3 * wide + 2): put(x + dx, y, M if abs(dx) <= 2 * wide else P, (P,))
    for x, y in fk:
        for dx, dy in ((-2, 0), (2, 0), (0, -1), (0, 1)): put(x + dx, y + dy, P)
        put(x - 1, y, M, (P,)); put(x + 1, y, M, (P,))
    for x, y in fk: c[y][x] = Wc
    for y, x in enumerate(xs):
        for dx in range(-wide, wide + 1):
            if 0 <= x + dx < w: c[y][x + dx] = Wc
    return c


def burst_q(q, r, pal, seed):
    """the top-left quarter (q x q) of a flat burst on the ground: a ring, a white core, sparks"""
    P, M, Wc = pal
    c = canvas(q, q); m = q - 0.5
    for y in range(q):
        for x in range(q):
            d = math.hypot(x - m, (y - m) * 1.6)
            if d <= r: c[y][x] = Wc if d < r * 0.4 else (M if d < r * 0.75 else P)
    rnd = random.Random(seed)
    for k in range(4):
        a = math.pi + (k + 0.5) * math.pi / 8 + rnd.uniform(-0.1, 0.1)
        x, y = m + math.cos(a) * (r + 2), m + math.sin(a) * (r + 2) / 1.6
        if 0 <= int(x) < q and 0 <= int(y) < q: c[int(y)][int(x)] = Wc
    return c


def spark16():
    c = canvas(16, 16)
    for (x, y), v in {(7, 7): W_, (8, 7): W_, (7, 8): W_, (8, 8): W_, (6, 7): MAG, (9, 8): MAG, (7, 6): MAG, (8, 9): MAG,
                      (7, 4): PURP, (8, 11): PURP, (4, 8): PURP, (11, 7): PURP, (5, 5): MAG, (10, 10): MAG,
                      (10, 5): PURP, (5, 10): PURP}.items():
        c[y][x] = v
    return c


PURPLE = (PURP, MAG, W_)
YELLOW = (ORANGE, GOLD, W_)


def rev_set():
    """purple: 0-23 three 16x32 pieces of a sky bolt (the third forkier), 24-27 the burst's quarter, 28-31 a spark"""
    out = b''.join(fx.tiles(piece(16, 32, 11 + k, 1, PURPLE, 1 + k)) for k in range(3))
    return out + fx.tiles(burst_q(16, 13, PURPLE, 5)) + fx.tiles(spark16())


def revy_set():
    """gold: 0-15 a 32x32 piece of the huge bolt (wide), 16-31 the quarter of its huge burst"""
    return fx.tiles(piece(32, 32, 77, 2, YELLOW, 2)) + fx.tiles(burst_q(32, 24, YELLOW, 9))


# ---- PSG tables: 8 bytes a frame for PSG8 ----
CLK = 3579545


def buzz(n):
    """the charge: periodic noise clocked by tone 3 whose period falls fast (a grating buzz rising ~90 -> 900 Hz),
    tone 2 a little off it; louder as it rises (as in the approved mock-up)"""
    out = b''
    for i in range(n):
        u = i / n
        N = max(1, int(78 / (10 ** u))); N2 = min(1023, round(N * 16 / 1.06)); att = round((1 - u) * 5)
        out += bytes([0xE3, 0xC0 | (N & 15), (N >> 4) & 0x3F, 0xDF, 0xA0 | (N2 & 15), (N2 >> 4) & 0x3F, 0xF0 | att,
                      0xB0 | min(15, att + 2)])
    return out


def roar(n):
    """his death roar: periodic noise clocked by tone 3 - a growl falling ~75 -> 35 Hz with an 11 Hz wobble -
    swelling in, then fading out"""
    out = b''
    for i in range(n):
        u = i / n; tt = i / 60
        f3 = 16 * (75 - 40 * u) * (1 + 0.06 * math.sin(tt * 2 * math.pi * 11))
        N = min(1023, round(CLK / 32 / f3))
        g = min(1.0, (i + 1) / 9) * (1 - u) ** 1.3
        att = 15 if g < 0.03 else min(15, round(-20 * math.log10(g) / 2))
        out += bytes([0xE3, 0xC0 | (N & 15), (N >> 4) & 0x3F, 0xDF, 0x9F, 0xBF, 0xF0 | att, 0xDF])
    return out
