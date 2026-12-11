import sys, os; sys.path.insert(0, '.')
import io, contextlib, random, subprocess, wave, math, shutil
from draw import *
from pixelart import RGB0
from PIL import Image, ImageDraw
import numpy as np
import giant11
os.chdir(ROOT)
import orig
# Revenant 104 giant battle mock-up (argv[1] = folder of the game's recorded sounds sXX.wav):
#  1) the dark flame in his raised hand charges: an orb that swells fast (crackling, a rising grating buzz);
#  2) a mega discharge: thick purple bolts from the orb straight up into the sky, the sky goes dark violet, thunder;
#  3) ten purple bolts fall from the sky, one onto each enemy soldier, each with its own thunder; he drops;
#     all the while the burst orb pulses in his hand and spits bolts up into the sky;
#  4) finale: he throws the staff up, a huge gold bolt goes from the skull into the sky and a huge one falls on
#     the enemy commander.
Z = 2
W, H = 320, 128
SKY, GRASS = (72, 144, 216), (36, 108, 36)
DSKY = (44, 0, 72)
P, M, WH = RGB0[12], RGB0[11], RGB0[15]
HX, HY = 40, 128 - 80 - 6
GS = giant11.S
NOFLAME = [''.join('.' if (y <= 13 and x <= 13 and c in 'pmw') else c for x, c in enumerate(r)) for y, r in enumerate(GS)]
FG, FN = grid(GS, 48), grid(NOFLAME, 48)
EYES = [(x, 19) for x in range(20, 34) if GS[19][x] in 'rw']
import giant7base
UP = 15                                          # how far the staff is thrown up (rows)
SKULL = {(x, y) for y in range(0, 14) for x in range(36, 48)
         if giant7base.OWN[y][x] in ('skull', 'sh1', 'sh2') or (x in (42, 43) and y >= 11)}
def raised_grid():
    g = [list(r) for r in GS]
    for (x, y) in SKULL: g[y][x] = '.'
    for y in range(11, 80):
        for x in (42, 43): g[y][x] = '.'
    for y in range(36, 44):                       # the old forearm and fist
        for x in range(28, 45): g[y][x] = '.' if x >= 37 else ('k' if y in (36, 43) or x == 28 else 'd')
    for j, r in enumerate([' kunndk', ' kunndk', ' kunndk', ' kunndk', ' kunndk', ' kunndk', ' kunndk', ' kunnddk',
                           ' kunnddk', ' kunnddk', ' kunnddk']):      # vambrace going up from the near pauldron
        for i, c in enumerate(r):
            if c != ' ' and g[11 + j][37 + i] in '.kdn': g[11 + j][37 + i] = c
    return [''.join(r) for r in g]
RAISED = grid(raised_grid(), 48)
def staff_grid():
    h = 80 - 11 + 14                              # skull rows 0..13 + shaft rows down to 79 - UP - 14
    g = [['.'] * 12 for _ in range(h)]
    for (x, y) in SKULL:
        if y < 14: g[y][x - 36] = GS[y][x]
    for y in range(14, h):
        g[y][6] = 'l' if y < 30 else 'd'; g[y][7] = 'd'
        if y in (16, 40, 60): g[y][5:9] = list('kyyk')
    return [''.join(r) for r in g]
STAFF = grid(staff_grid(), 12)
FIST = grid(['.kkkkkk.', 'kuunnnnk', 'kunknknk', 'kunknknk', 'kddddddk', '.kyyyybk'], 8)
cmd = [292, 82]; cdown = [False]
CMD = orig.frames(orig.tiles(1))
CX, CY = HX + 6, HY + 7                         # the flame centre (the orb grows from it)
OX, OY = CX + 13, CY - 8                        # the orb centre at full size
SOL = orig.frames(orig.tiles(2)); W0 = SOL[:2]; DEAD = SOL[5]
pos = [[196 + 22 * (i % 5) + 9 * (i // 5), 78 + 18 * (i // 5) + 3 * (i % 2)] for i in range(10)]
down = [False] * 10; step = [0]
def bg(dark=0.0):
    sky = tuple(int(a + (b - a) * dark) for a, b in zip(SKY, DSKY))
    grass = tuple(int(c * (1 - 0.45 * dark)) for c in GRASS)
    im = Image.new('RGB', (W * Z, H * Z), sky); ImageDraw.Draw(im).rectangle([0, 72 * Z, W * Z, H * Z], fill=grass)
    return im
def px(d, x, y, c):
    if 0 <= x < W and 0 <= y < H: d.rectangle([x * Z, y * Z, x * Z + Z - 1, y * Z + Z - 1], fill=c)
def orb(d, r, t):
    """the swelling orb: purple rim, magenta body, white core, crackling sparks"""
    rnd = random.Random(t)
    OX, OY = CX + r // 2, CY - r // 3                  # it swells forward and up, in front of him
    for y in range(-r - 1, r + 2):
        for x in range(-r - 1, r + 2):
            q = math.hypot(x, y)
            if q <= r + 0.5:
                c = WH if q < r * 0.45 else (M if q < r * 0.8 else P)
                px(d, OX + x, OY + y, c)
    for _ in range(3 + r // 2):
        a = rnd.uniform(0, 2 * math.pi); x, y = OX + math.cos(a) * r, OY + math.sin(a) * r
        for k in range(rnd.randint(2, 4)):
            x += math.cos(a) * 2 + rnd.uniform(-1.5, 1.5); y += math.sin(a) * 2 + rnd.uniform(-1.5, 1.5)
            px(d, int(x), int(y), WH if k == 0 else M)
def line(cells, p, q):
    (x0, y0), (x1, y1) = p, q
    n = max(abs(x1 - x0), abs(y1 - y0), 1)
    for i in range(n + 1): cells.add((round(x0 + (x1 - x0) * i / n), round(y0 + (y1 - y0) * i / n)))
def zigzag(seed, a, b, step=(5, 9), jit=4):
    """a jagged bolt from a to b with forks"""
    rnd = random.Random(seed); (x0, y0), (x1, y1) = a, b
    L = math.hypot(x1 - x0, y1 - y0); pts = [a]; s = 0
    while True:
        s += rnd.randint(*step)
        if s >= L: pts.append(b); break
        t = s / L; pts.append((round(x0 + (x1 - x0) * t + rnd.randint(-jit, jit)), round(y0 + (y1 - y0) * t)))
    forks = []
    for _ in range(rnd.randint(2, 4)):
        k = rnd.randrange(1, max(2, len(pts) - 1)); fx, fy = pts[k]; dd = rnd.choice((-1, 1)); f = [(fx, fy)]
        for _ in range(rnd.randint(1, 3)):
            fx += dd * rnd.randint(2, 5); fy += rnd.randint(3, 6) * (1 if y1 > y0 else -1); f.append((fx, fy))
        forks.append(f)
    return pts, forks
def draw_bolt(d, b, reach=1.0, thick=False, glow=True, mega=False):
    if mega: return draw_mega(d, b, reach)
    pts, forks = b; core, fk = set(), set()
    for p, q in zip(pts, pts[1:]): line(core, p, q)
    for f in forks:
        for p, q in zip(f, f[1:]): line(fk, p, q)
    y0 = pts[0][1]; y1 = pts[-1][1]; lim = y0 + (y1 - y0) * reach
    ok = lambda y: (y <= lim) if y1 >= y0 else (y >= lim)
    if thick: core |= {(x + 1, y) for x, y in core}
    if glow:
        for x, y in core | fk:
            if ok(y):
                for dx, dy in ((0, -1), (0, 1), (-1, 0), (1, 0), (-2, 0), (2, 0)):
                    px(d, x + dx, y + dy, P if abs(dx) == 2 else M)
        for x, y in fk:
            if ok(y): px(d, x, y, M)
    for x, y in core:
        if ok(y): px(d, x, y, WH)
def mega_bolt(seed, a, b):
    """a massive bolt: a jagged trunk plus long branching forks"""
    rnd = random.Random(seed)
    pts, _ = zigzag(seed, a, b, step=(4, 8), jit=6)
    forks = []
    for _ in range(rnd.randint(4, 6)):
        k = rnd.randrange(1, max(2, len(pts) - 2)); fx, fy = pts[k]; dd = rnd.choice((-1, 1)); f = [(fx, fy)]
        for _ in range(rnd.randint(3, 6)):
            fx += dd * rnd.randint(3, 7); fy += rnd.randint(4, 8) * (1 if b[1] > a[1] else -1); f.append((fx, fy))
        forks.append(f)
    return pts, forks
YPAL = (RGB0[3], RGB0[7], RGB0[15])               # the staff's lightning: orange rim, gold glow, white core
def draw_mega(d, b, reach=1.0, pal=None, wide=1):
    P, M, WH = pal or (RGB0[12], RGB0[11], RGB0[15])
    pts, forks = b; core, fk = set(), set()
    for p, q in zip(pts, pts[1:]): line(core, p, q)
    for f in forks:
        for p, q in zip(f, f[1:]): line(fk, p, q)
    y0, y1 = pts[0][1], pts[-1][1]; lim = y0 + (y1 - y0) * reach
    ok = lambda y: (y <= lim) if y1 >= y0 else (y >= lim)
    for x, y in core:
        if ok(y):
            for dx in range(-3 * wide - 1, 3 * wide + 2): px(d, x + dx, y, M if abs(dx) <= 2 * wide else P)
    for x, y in fk:
        if ok(y):
            for dx, dy in ((-2, 0), (2, 0), (0, -1), (0, 1)): px(d, x + dx, y + dy, P)
            px(d, x - 1, y, M); px(d, x + 1, y, M)
    for x, y in fk:
        if ok(y): px(d, x, y, WH)
    for x, y in core:
        if ok(y):
            for dx in range(-wide, wide + 1): px(d, x + dx, y, WH)
def burst(d, x0, y0, r, pal=None):
    P, M, WH = pal or (RGB0[12], RGB0[11], RGB0[15])
    """the strike on the ground: a purple ring, a white core, sparks"""
    for y in range(-r, r + 1):
        for x in range(-r, r + 1):
            q = math.hypot(x, y * 1.6)
            if q <= r: px(d, x0 + x, y0 + y, WH if q < r * 0.4 else (M if q < r * 0.75 else P))
    for k in range(10):
        a = k * math.pi / 5; px(d, int(x0 + math.cos(a) * (r + 3)), int(y0 + math.sin(a) * (r + 3) / 1.6), WH)
def scene(dark=0.0, flame=True, r=0, t=0, bolts=(), hit=None, flash=0.0, boom=0, storm=False, dim=None, raised=False,
          ybolts=(), yboom=0, yflash=0.0):
    im = bg(dark); d = ImageDraw.Draw(im)
    for i in sorted(range(10), key=lambda i: pos[i][1]):
        f = DEAD if down[i] else W0[step[0] // 2 % 2]
        paste(im, [rw[::-1] for rw in f], pos[i][0] * Z, pos[i][1] * Z, Z)
    paste(im, [rw[::-1] for rw in (CMD[5] if cdown[0] else CMD[3])], cmd[0] * Z, cmd[1] * Z, Z)
    if dim is None: dim = 0.5 * dark                     # he darkens with the sky, the red eyes burn brighter
    gim = Image.new('RGBA', (48 * Z, (80 + 40) * Z), (0, 0, 0, 0)); TOP = 40
    if raised:
        paste(gim, RAISED, 0, TOP * Z, Z)
        paste(gim, STAFF, 36 * Z, (TOP - UP - 0) * Z, Z)
        paste(gim, FIST, 37 * Z, (TOP + 6) * Z, Z)
    else:
        paste(gim, FG if flame and not storm else FN, 0, TOP * Z, Z)
    if dim:
        a = np.array(gim).astype(float); a[..., :3] *= (1 - dim)
        RED = np.array(RGB0[8], float)
        glow = set(EYES)                                   # the darker he gets, the redder the eyes burn
        if dim > 0.3: glow |= {(x + dx, y) for x, y in EYES for dx in (-1, 1)}
        if dim > 0.4: glow |= {(x, y + dy) for x, y in EYES for dy in (-1, 1)}
        for (ex, ey) in glow:
            ey += TOP
            a[ey * Z:(ey + 1) * Z, ex * Z:(ex + 1) * Z, :3] = RED
            a[ey * Z:(ey + 1) * Z, ex * Z:(ex + 1) * Z, 3] = 255
        gim = Image.fromarray(a.astype(np.uint8))
    im.paste(gim, (HX * Z, (HY - TOP) * Z), gim)
    for b, kw in ybolts: draw_mega(d, b, pal=YPAL, **kw)
    if yboom: burst(d, yboom[0], yboom[1], yboom[2], pal=YPAL)
    if yflash: im = Image.blend(im, Image.new('RGB', im.size, (255, 230, 120)), yflash); d = ImageDraw.Draw(im)
    if storm:                                   # the burst orb keeps pulsing and spitting bolts into the sky
        r = 13 + (t % 3) * 2; flame = False
        rnd = random.Random(900 + t)
        ox, oy = CX + r // 2, CY - r // 3
        for k in range(rnd.randint(2, 4)):
            b = mega_bolt(1000 + t * 7 + k, (ox + rnd.randint(-r, r), oy - r + 2), (ox + rnd.randint(-30, 45), 0))
            draw_mega(d, b) if k == 0 else draw_bolt(d, b)
    if r: orb(d, r, t)
    for b, kw in bolts: draw_bolt(d, b, **kw)
    if hit:
        ex, ey = hit
        for k in range(7): px(d, ex - 5 + (k * 5) % 11, ey - 6 + (k * 7) % 12, WH)
    if boom: burst(d, boom[0], boom[1], boom[2])
    if flash: im = Image.blend(im, Image.new('RGB', im.size, (200, 120, 255)), flash)
    return im
frames, dur, thunder, cries = [], [], [], []
t = [0]
def add(im, ms): frames.append(im); dur.append(ms); t[0] += ms
def run():
    step[0] += 1
    for i in range(10):
        if not down[i]: pos[i][0] -= 1
for _ in range(5): add(scene(), 120); run()
# 1) charge: the orb swells fast
charge = t[0]
for k, r in enumerate([4, 5, 6, 7, 9, 11, 13, 15, 17, 19, 21, 22, 23, 24, 25, 25, 26, 26]):
    add(scene(flame=False, r=r, t=k, dark=0.04 * k / 2), 50); run()
# 2) mega discharge into the sky
mega = t[0]; thunder.append(mega)
ups = [mega_bolt(500 + k, (OX + dx, OY - 22), (OX + dx * 5 + 10 * k - 10, 0)) for k, dx in enumerate((-8, 0, 8))]
for k in range(6):
    dark = min(1.0, 0.4 + 0.15 * k)
    reach = min(1.0, 0.35 + 0.33 * k)
    add(scene(flame=False, r=26 - 3 * k, t=50 + k, dark=dark,
              bolts=[(b, dict(reach=reach, mega=True)) for b in ups], flash=0.35 if k in (1, 2) else 0), 40)
    run()
# 3) ten bolts from the sky, one per soldier
order = [0, 5, 2, 7, 4, 9, 1, 6, 3, 8]
for i, k in enumerate(order):
    tx, ty = pos[k][0] + 8, pos[k][1] + 8
    b = mega_bolt(100 + 17 * i, (tx + random.Random(i).randint(-24, 24), 0), (tx, ty))
    thunder.append(t[0])
    for reach in (0.5, 1.0):
        add(scene(dark=1.0, bolts=[(b, dict(reach=reach, mega=True))], storm=True, t=len(frames)), 30); run()
    add(scene(dark=1.0, bolts=[(b, dict(mega=True))], boom=(tx, ty + 4, 9), flash=0.35, storm=True, t=len(frames)), 40); run()
    down[k] = True; cries.append(t[0] - 40)
    add(scene(dark=1.0, bolts=[(b, dict(mega=True))], boom=(tx, ty + 4, 6), storm=True, t=len(frames)), 40); run()
    add(scene(dark=1.0, bolts=[(b, dict(glow=False))], storm=True, t=len(frames)), 40); run()
# the orb shrinks back into the flame, the sky clears
for r in (11, 8, 5, 3): add(scene(dark=1.0, flame=False, r=r, t=r), 50)
# finale: he throws the staff up; a huge gold bolt goes from the skull into the sky, then a huge one falls on the commander
sx, sy = HX + 42, HY - UP
upb = mega_bolt(77, (sx, sy), (sx + 6, 0))
add(scene(dark=1.0, raised=True, yflash=0.15), 60)
final = t[0]; thunder.append(final)
for reach in (0.5, 1.0):
    add(scene(dark=1.0, raised=True, ybolts=[(upb, dict(reach=reach, wide=2))]), 35)
add(scene(dark=1.0, raised=True, ybolts=[(upb, dict(wide=2))], yflash=0.4), 40)
ctx, cty = cmd[0] + 8, cmd[1] + 8
dnb = mega_bolt(78, (ctx - 30, 0), (ctx, cty))
strike = t[0]; thunder.append(strike)
for reach in (0.4, 0.8, 1.0):
    add(scene(dark=1.0, raised=True, ybolts=[(upb, dict(wide=2)), (dnb, dict(reach=reach, wide=2))]), 30)
add(scene(dark=1.0, raised=True, ybolts=[(dnb, dict(wide=2))], yboom=(ctx, cty + 4, 22), yflash=0.55), 50)
cdown[0] = True; cries.append(t[0])
add(scene(dark=1.0, raised=True, ybolts=[(dnb, dict(wide=2))], yboom=(ctx, cty + 4, 17)), 50)
add(scene(dark=1.0, raised=True, ybolts=[(dnb, dict(wide=1))], yboom=(ctx, cty + 4, 10)), 50)
add(scene(dark=1.0, raised=True), 250)
for k in range(8): add(scene(dark=1.0 - k / 8), 70)
add(scene(), 900)
out = ROOT + '/out/review/hero/rev_battle'
frames[0].save(out + '.gif', save_all=True, append_images=frames[1:], duration=dur, loop=0)
tmp = ROOT + '/out/review/hero/_rev_tmp'; os.makedirs(tmp, exist_ok=True)
with open(tmp + '/list.txt', 'w') as fl:
    for k, (im, ms) in enumerate(zip(frames, dur)):
        im.save('%s/f%03d.png' % (tmp, k)); fl.write("file 'f%03d.png'\nduration %.3f\n" % (k, ms / 1000))
    fl.write("file 'f%03d.png'\n" % (len(frames) - 1))
if len(sys.argv) > 1:
    def ld(n):
        w = wave.open('%s/s%02x.wav' % (sys.argv[1], n))
        a = np.frombuffer(w.readframes(w.getnframes()), np.int16).reshape(-1, 2).astype(float)
        nz = np.nonzero(np.abs(a).sum(1) > 0)[0]
        return a[:nz[-1] + 1] if len(nz) else a
    rate = 44100; au = np.zeros((int(t[0] / 1000 * rate) + rate, 2))
    def play(events):
        events = sorted(events)
        for k, (st, snd) in enumerate(events):
            a = int(st / 1000 * rate); end = int(events[k + 1][0] / 1000 * rate) if k + 1 < len(events) else len(au)
            n = min(end - a, len(snd), len(au) - a); au[a:a + n] += snd[:n]
    th, cr = ld(0x2a), ld(0x21)
    play([(x, th) for x in thunder])
    # the charge on the PSG: periodic noise clocked by tone 3 whose period falls fast (a buzz rising ~90 -> 900 Hz)
    # plus tone 2 a little off it; louder as it rises; cut by the discharge thunder
    a0, a1 = int(charge / 1000 * rate), int(mega / 1000 * rate); CLK = 3579545
    sir = np.zeros(a1 - a0); lfsr, ph3, ph2 = 0x8000, 0.0, 0.0
    for i in range(len(sir)):
        u = i / len(sir); N = max(1, int(78 / (10 ** u))); f3 = CLK / 32 / N; ph3 += f3 / rate
        while ph3 >= 1: ph3 -= 1; lfsr = (lfsr >> 1) | ((lfsr & 1) << 15)
        ph2 += f3 / 16 * 1.06 / rate
        g = 10 ** (-(int(round((1 - u) * 5)) * 2) / 20)
        sir[i] = ((1 if lfsr & 1 else -1) * 6500 + (1 if ph2 % 1 < 0.5 else -1) * 3500) * g
    au[a0:a1, 0] += sir; au[a0:a1, 1] += sir
    play([(x, cr) for x in cries])
    w = wave.open(tmp + '/a.wav', 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(rate)
    w.writeframes(np.clip(au, -32768, 32767).astype(np.int16).tobytes()); w.close()
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-i', tmp + '/list.txt', '-i', tmp + '/a.wav',
                    '-vf', 'fps=50,format=yuv420p', '-c:a', 'aac', '-shortest', out + '.mp4'], check=True)
shutil.rmtree(tmp)
print(len(frames), 'frames', t[0], 'ms')
