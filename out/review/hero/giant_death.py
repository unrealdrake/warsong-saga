import sys, os; sys.path.insert(0, '.')
import io, contextlib, random, subprocess, wave, math, shutil
from draw import *
from pixelart import RGB0
from PIL import Image, ImageDraw
import numpy as np
import giant11
os.chdir(ROOT)
import orig
# Revenant 104 giant: getting hit and dying (mock-up, argv[1] = folder of the game's recorded sounds sXX.wav).
#  hit: one white frame, he rocks back 2 px, his eyes flare, then back;
#  death: he flickers, purple cracks run over the armour, the flame goes out, the eyes flare;
#         then he crumbles 8x8 tile by tile, bottom to top, into rising purple sparks; the red eyes hang
#         in the air last and go out.
Z = 2
W, H = 320, 128
SKY, GRASS = (72, 144, 216), (36, 108, 36)
HX, HY = 40, 128 - 80 - 6
GS = giant11.S
NOFLAME = [''.join('.' if (y <= 13 and x <= 13 and c in 'pmw') else c for x, c in enumerate(r)) for y, r in enumerate(GS)]
FG, FN = grid(GS, 48), grid(NOFLAME, 48)
EYES = [(x, 19) for x in range(20, 34) if GS[19][x] in 'rw']
HERO = orig.frames(orig.tiles(1))
def bg():
    im = Image.new('RGB', (W * Z, H * Z), SKY); ImageDraw.Draw(im).rectangle([0, 72 * Z, W * Z, H * Z], fill=GRASS); return im
def px(d, x, y, c):
    if 0 <= x < W and 0 <= y < H: d.rectangle([x * Z, y * Z, x * Z + Z - 1, y * Z + Z - 1], fill=c)
def giant(im, f, dx=0, white=False, gone=(), cracks=(), eyes=1):
    d = ImageDraw.Draw(im)
    for y, r in enumerate(f):
        for x, v in enumerate(r):
            if v and (x, y) not in gone:
                px(d, HX + dx + x, HY + y, (255, 255, 255) if white else RGB0[v])
    for (x, y), c in cracks:
        if (x, y) not in gone and f[y][x]: px(d, HX + dx + x, HY + y, c)
    if eyes:
        for (x, y) in EYES:
            for ex, ey in ((x, y),) + (((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)) if eyes > 1 else ()):
                px(d, HX + dx + ex, HY + ey, RGB0[8])
            if eyes > 2: px(d, HX + dx + x, HY + y, RGB0[15])
frames, dur, ev = [], [], []
t = [0]
def add(im, ms): frames.append(im); dur.append(ms); t[0] += ms
def base():
    im = bg(); paste(im, [r[::-1] for r in HERO[3]], 250 * Z, 96 * Z, Z); return im
for _ in range(5): im = base(); giant(im, FG); add(im, 120)
# two hits
for k in range(2):
    ev.append(('hit', t[0]))
    im = base(); giant(im, FG, white=True); add(im, 50)
    im = base(); giant(im, FG, dx=-2, eyes=2); add(im, 70)
    im = base(); giant(im, FG, dx=-1, eyes=2); add(im, 70)
    for _ in range(5): im = base(); giant(im, FG); add(im, 120)
# death: flicker, cracks, the flame goes out
ev.append(('hit', t[0])); ev.append(('die', t[0] + 100))
rnd = random.Random(104)
pix = [(x, y) for y, r in enumerate(FN) for x, v in enumerate(r) if v]
def crack_path(seed):
    r = random.Random(seed); x, y = r.randint(12, 36), r.randint(22, 60); out = []
    for _ in range(r.randint(8, 16)):
        out.append((x, y)); x += r.choice((-1, 0, 1)); y += r.choice((-1, 1, 1))
        x = max(0, min(47, x)); y = max(0, min(79, y))
    return out
cracks = []
for k in range(14):
    if k % 2 == 0: cracks += [((x, y), RGB0[11] if i % 3 else RGB0[15]) for i, (x, y) in enumerate(crack_path(k))]
    im = base()
    giant(im, FG if k < 6 else FN, white=(k in (0, 3, 7)), cracks=cracks, eyes=3 if k > 8 else 2, dx=-1 if k % 4 == 1 else 0)
    add(im, 60)
# crumble by 8x8 tiles (what the console can do): bottom rows first, each tile bursts into rising sparks;
# the red eyes hang in the air last, then go out
tiles = [(tx, ty) for ty in range(10) for tx in range(6)
         if any(FN[y][x] for y in range(ty * 8, ty * 8 + 8) for x in range(tx * 8, tx * 8 + 8))]
tiles.sort(key=lambda q: -(q[1] + rnd.uniform(-1.2, 1.2)))
gone = set(); sparks = []
def draw_sparks(d):
    for s in sparks:
        if s[4] > 0:
            px(d, int(s[0]), int(s[1]), RGB0[15] if s[4] > 14 else (RGB0[11] if s[4] > 7 else RGB0[12]))
            s[0] += s[2]; s[1] += s[3]; s[4] -= 1
k = 0
while tiles or k < 4:
    for _ in range(2):
        if not tiles: break
        tx, ty = tiles.pop(0)
        for y in range(ty * 8, ty * 8 + 8):
            for x in range(tx * 8, tx * 8 + 8):
                if FN[y][x]: gone.add((x, y))
        for _ in range(10):
            sparks.append([HX + tx * 8 + rnd.uniform(0, 8), HY + ty * 8 + rnd.uniform(0, 8), rnd.uniform(-0.5, 0.5),
                           rnd.uniform(-1.8, -0.6), rnd.randint(10, 18)])
    im = base(); giant(im, FN, gone=gone | set(EYES), cracks=cracks, eyes=0)
    d = ImageDraw.Draw(im); draw_sparks(d)
    for (x, y) in EYES:                                     # the eyes, on top of everything
        for ex, ey in ((x, y), (x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)): px(d, HX + ex, HY + ey, RGB0[8])
        px(d, HX + x, HY + y, RGB0[15])
    add(im, 60); k += 1
for n, e in enumerate((2, 2, 2, 1, 1, 0)):
    im = base(); d = ImageDraw.Draw(im); draw_sparks(d)
    for (x, y) in EYES:
        if e: px(d, HX + x, HY + y, RGB0[8])
        if e > 1:
            for ex, ey in ((x - 1, y), (x + 1, y)): px(d, HX + ex, HY + ey, RGB0[8])
    add(im, 80)
for k in range(10):
    im = base(); d = ImageDraw.Draw(im)
    for s in sparks:
        if s[4] > 0:
            px(d, int(s[0]), int(s[1]), RGB0[11] if s[4] > 7 else RGB0[12]); s[0] += s[2]; s[1] += s[3]; s[4] -= 1
    add(im, 50)
add(base(), 900)
out = ROOT + '/out/review/hero/rev_death'
frames[0].save(out + '.gif', save_all=True, append_images=frames[1:], duration=dur, loop=0)
tmp = ROOT + '/out/review/hero/_revd_tmp'; os.makedirs(tmp, exist_ok=True)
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
    def put(st, snd):
        a = int(st / 1000 * rate); n = min(len(snd), len(au) - a); au[a:a + n] += snd[:n]
    # hit: the short heavy thud $3B (not $22 - that one is a class cry, a woman's voice);
    # death: the low rumble $24 + thunder $2A + a deep roar on the PSG (periodic noise clocked by tone 3 whose period
    # rises, so the growl falls ~75 -> 35 Hz, plus tone 2 an octave below with a fast wobble), fading out
    CLK = 3579545
    for kind, st in ev:
        if kind == 'hit': put(st, ld(0x3b) * 1.2)
        else:
            put(st, ld(0x24)); put(st + 150, ld(0x2a))
            n = int(2.2 * rate); roar = np.zeros(n); lfsr, ph3, ph2 = 0x8000, 0.0, 0.0
            for i in range(n):
                u = i / n; f3 = 16 * (75 - 40 * u) * (1 + 0.06 * math.sin(i / rate * 2 * math.pi * 11))
                ph3 += f3 / rate
                while ph3 >= 1: ph3 -= 1; lfsr = (lfsr >> 1) | ((lfsr & 1) << 15)
                ph2 += (75 - 40 * u) / 2 / rate
                g = min(1, i / (0.15 * rate)) * (1 - u) ** 1.3
                roar[i] = ((1 if lfsr & 1 else -1) * 6000 + (1 if ph2 % 1 < 0.5 else -1) * 4500) * g
            a = int((st + 100) / 1000 * rate); m = min(n, len(au) - a)
            au[a:a + m, 0] += roar[:m]; au[a:a + m, 1] += roar[:m]
    w = wave.open(tmp + '/a.wav', 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(rate)
    w.writeframes(np.clip(au, -32768, 32767).astype(np.int16).tobytes()); w.close()
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-i', tmp + '/list.txt', '-i', tmp + '/a.wav',
                    '-vf', 'fps=50,format=yuv420p', '-c:a', 'aac', '-shortest', out + '.mp4'], check=True)
shutil.rmtree(tmp)
print(len(frames), 'frames', t[0], 'ms')
