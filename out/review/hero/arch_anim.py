import sys, os; sys.path.insert(0, '.')
import io, contextlib, random, subprocess, wave
with contextlib.redirect_stdout(io.StringIO()):
    import arch_all
from draw import *
from pixelart import RGB0
from PIL import Image, ImageDraw
import numpy as np
os.chdir(ROOT)
import orig
# Archsage 100 battle mock-up: a wind-up, then TEN horizontal lightning bolts torn from his palms across the field,
# every one a different jagged line, every one with the game's thunder ($2A, recorded from the emulator: argv[1]).
Z = 4
W, H = 240, 72
SKY, GRASS = (72, 144, 216), (36, 108, 36)
E0 = orig.frames(orig.tiles(2))[3]
EF = orig.frames(orig.tiles(2))[5]
S, A, B = arch_all.BIG
HX, HY = 12, 26                                   # hero top-left (logical)
PX, PY = HX + 23, HY + 9                          # the palms
ENEMIES = [(170, 22), (200, 30), (176, 40), (214, 44)]
def bolt(seed, tx, ty):
    """a jagged bolt from the palms to its target (tx, ty) - every seed a different line, with forks"""
    rnd = random.Random(seed)
    pts = [(PX, PY)]
    x = PX
    while True:
        x += rnd.randint(5, 11)
        if x >= tx: pts.append((tx, ty)); break
        t = (x - PX) / (tx - PX)
        pts.append((x, int(round(PY + (ty - PY) * t + rnd.randint(-4, 4)))))
    forks = []
    for _ in range(rnd.randint(2, 4)):
        k = rnd.randrange(1, max(2, len(pts) - 1))
        fx, fy = pts[k]; d = rnd.choice((-1, 1))
        f = [(fx, fy)]
        for _ in range(rnd.randint(1, 3)):
            fx += rnd.randint(3, 7); fy += d * rnd.randint(2, 5); f.append((fx, fy))
        forks.append(f)
    return pts, forks
def line(cells, p, q):
    (x0, y0), (x1, y1) = p, q
    n = max(abs(x1 - x0), abs(y1 - y0), 1)
    for i in range(n + 1):
        cells.add((round(x0 + (x1 - x0) * i / n), round(y0 + (y1 - y0) * i / n)))
def draw_bolt(im, b, reach=1.0, glow=True):
    pts, forks = b
    core = set()
    for p, q in zip(pts, pts[1:]): line(core, p, q)
    fk = set()
    for f in forks:
        for p, q in zip(f, f[1:]): line(fk, p, q)
    xmax = PX + (max(x for x, y in pts) - PX) * reach
    d = ImageDraw.Draw(im)
    def px(x, y, c):
        if 0 <= x < W and 0 <= y < H and x <= xmax: d.rectangle([x * Z, y * Z, x * Z + Z - 1, y * Z + Z - 1], fill=c)
    if glow:
        for x, y in core | fk:
            for dx, dy in ((0, -1), (0, 1), (-1, 0), (1, 0)): px(x + dx, y + dy, RGB0[5])
        for x, y in fk: px(x, y, RGB0[5])
    for x, y in core: px(x, y, RGB0[15])
W0 = orig.frames(orig.tiles(2))[:2]
KING = orig.frames(orig.tiles(8))
def scene(hero, units, hit=None):
    """units: list of (frame, x, y) or None"""
    im = Image.new('RGB', (W * Z, H * Z), SKY)
    ImageDraw.Draw(im).rectangle([0, 34 * Z, W * Z, H * Z], fill=GRASS)
    for u in sorted([u for u in units if u], key=lambda u: u[2]):
        f, ex, ey = u
        paste(im, [r[::-1] for r in f], ex * Z, ey * Z, Z)
    if hit:
        ex, ey = hit; dd = ImageDraw.Draw(im)
        for k in range(5):
            x, y = ex - 4 + (k * 5) % 9, ey - 5 + (k * 7) % 10
            dd.rectangle([x * Z, y * Z, x * Z + Z - 1, y * Z + Z - 1], fill=RGB0[15])
    paste(im, hero, HX * Z, HY * Z, Z)
    return im
frames, dur, thunder, cries = [], [], [], []
t = [0]
def add(im, ms): frames.append(im); dur.append(ms); t[0] += ms
MODE = sys.argv[2] if len(sys.argv) > 2 else 'squad'
if MODE == 'squad':
    # ten soldiers running in, two ranks; each bolt picks its own soldier, he drops where he was struck
    pos = [[150 + 14 * (i % 5) + 7 * (i // 5), 24 + 11 * (i // 5) + 2 * (i % 2)] for i in range(10)]
    down = [False] * 10
    step = [0]
    def units():
        out = []
        for i, (x, y) in enumerate(pos):
            out.append((orig.frames(orig.tiles(2))[5] if down[i] else W0[step[0] // 2 % 2], x, y))
        return out
    def run(n=1):
        for _ in range(n):
            step[0] += 1
            for i in range(10):
                if not down[i]: pos[i][0] -= 1
    order = [0, 5, 2, 7, 4, 9, 1, 6, 3, 8]
else:
    # the lone enemy commander: all ten bolts into him
    pos = [[180, 28]]; down = [False]; step = [0]
    def units(): return [(KING[5] if down[0] else KING[3], pos[0][0], pos[0][1])]
    def run(n=1): pass
    order = [0] * 10
for _ in range(4): run(); add(scene(S, units()), 120)
charge = t[0]
B2 = [r[:] for r in B]
for x, y in ((19, 2), (23, 4), (17, 8), (23, 12), (18, 13), (21, 1)):
    B2[y][x] = 15 if (x + y) % 2 else 5
for k in range(15): add(scene(B if k % 2 else B2, units()), 60); run()
for i, k in enumerate(order):
    tx, ty = pos[k][0] + 8, pos[k][1] + 8
    b = bolt(100 + 17 * i, tx, ty)
    thunder.append(t[0])
    for reach in (0.4, 1.0):
        im = scene(A, units()); draw_bolt(im, b, reach); add(im, 40); run()
    im = scene(A, units(), hit=(tx, ty)); draw_bolt(im, b)
    im = Image.blend(im, Image.new('RGB', im.size, (255, 255, 255)), 0.35); add(im, 40); run()
    if MODE == 'squad': down[k] = True; cries.append(t[0] - 40)
    im = scene(A, units(), hit=(tx, ty)); draw_bolt(im, b, glow=False); add(im, 40); run()
    add(scene(B if i % 2 else A, units()), 60); run()
if MODE != 'squad': down[0] = True; cries.append(t[0])
add(scene(S, units()), 600)
add(scene(S, units()), 600)
out = ROOT + '/out/review/hero/arch_battle' + ('' if MODE == 'squad' else '_hero')
frames[0].save(out + '.gif', save_all=True, append_images=frames[1:], duration=dur, loop=0)
# MP4 with the thunder restarted at every bolt (the sound driver cuts the previous one), like in the game
tmp = ROOT + '/out/review/hero/_arch_tmp'
os.makedirs(tmp, exist_ok=True)
with open(tmp + '/list.txt', 'w') as fl:
    for k, (im, ms) in enumerate(zip(frames, dur)):
        im.save('%s/f%03d.png' % (tmp, k)); fl.write("file 'f%03d.png'\nduration %.3f\n" % (k, ms / 1000))
    fl.write("file 'f%03d.png'\n" % (len(frames) - 1))
if len(sys.argv) > 1:
    # the game's sounds, recorded one by one from the emulator (music stopped): argv[1] = their folder
    def ld(n):
        w = wave.open('%s/s%02x.wav' % (sys.argv[1], n))
        a = np.frombuffer(w.readframes(w.getnframes()), np.int16).reshape(-1, 2).astype(float)
        nz = np.nonzero(np.abs(a).sum(1) > 0)[0]
        return a[:nz[-1] + 1] if len(nz) else a
    rate = 44100
    au = np.zeros((int(t[0] / 1000 * rate) + rate, 2))
    def play(events):
        # one driver channel: a new sound cuts the one still playing
        events = sorted(events)
        for k, (st, snd) in enumerate(events):
            a = int(st / 1000 * rate)
            end = int(events[k + 1][0] / 1000 * rate) if k + 1 < len(events) else len(au)
            n = min(end - a, len(snd), len(au) - a); au[a:a + n] += snd[:n]
    th, cr = ld(0x2a), ld(0x21)
    # the charge: the rumble $24 and a rough siren on the PSG, written by the 68000 every frame (60 Hz): its noise
    # channel in the 'periodic' mode, clocked by tone channel 3 - a harsh buzz whose pitch is the clock / 16 -
    # with tone 3's period falling so the buzz rises from about 110 Hz to 700 Hz; plus tone 2 a little off it
    # (a grating beat), louder as it rises; cut at the first bolt
    play([(charge, ld(0x24))] + [(x, th) for x in thunder])
    a0, a1 = int(charge / 1000 * rate), int(thunder[0] / 1000 * rate)
    CLK = 3579545
    sir = np.zeros(a1 - a0); lfsr, prev, ph3, ph2 = 0x8000, 0, 0.0, 0.0
    T = max(1, (a1 - a0) * 60 // rate)
    for i in range(len(sir)):
        u = (i * 60 // rate) / T
        N = max(1, int(63 / (6.3 ** u)))                # tone 3 period: 63 -> 10
        f3 = CLK / 32 / N                               # noise shift rate
        ph3 += f3 / rate
        while ph3 >= 1:                                 # periodic noise: a 16-bit ring, one bit out per shift
            ph3 -= 1; lfsr = (lfsr >> 1) | ((lfsr & 1) << 15)
        f2 = f3 / 16 * 1.06
        ph2 += f2 / rate
        att = int(round((1 - u) * 5)) * 2
        g = 10 ** (-att / 20)
        sir[i] = ((1 if lfsr & 1 else -1) * 6000 + (1 if ph2 % 1 < 0.5 else -1) * 3500) * g
    au[a0:a1, 0] += sir; au[a0:a1, 1] += sir          # channel A: the charge, then the thunder
    play([(x, cr) for x in cries])                                    # channel B: the class cries
    w = wave.open(tmp + '/a.wav', 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(rate)
    w.writeframes(np.clip(au, -32768, 32767).astype(np.int16).tobytes()); w.close()
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-i', tmp + '/list.txt', '-i', tmp + '/a.wav',
                    '-vf', 'fps=50,format=yuv420p', '-c:a', 'aac', '-shortest', out + '.mp4'], check=True)
import shutil; shutil.rmtree(tmp)
print(len(frames), 'frames', t[0], 'ms')
