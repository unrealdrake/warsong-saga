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
def bolt(seed, y1):
    """a jagged horizontal bolt from the palms to the field's right edge, ending at height y1; forks"""
    rnd = random.Random(seed)
    pts = [(PX, PY)]
    x, y = PX, PY
    while x < W:
        x += rnd.randint(5, 11)
        t = min(1, (x - PX) / (W - PX))
        y = int(round(PY + (y1 - PY) * t + rnd.randint(-4, 4)))
        pts.append((x, y))
    forks = []
    for _ in range(rnd.randint(2, 4)):
        k = rnd.randrange(1, len(pts) - 1)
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
    xmax = PX + (W - PX) * reach
    d = ImageDraw.Draw(im)
    def px(x, y, c):
        if 0 <= x < W and 0 <= y < H and x <= xmax: d.rectangle([x * Z, y * Z, x * Z + Z - 1, y * Z + Z - 1], fill=c)
    if glow:
        for x, y in core | fk:
            for dx, dy in ((0, -1), (0, 1), (-1, 0), (1, 0)): px(x + dx, y + dy, RGB0[5])
        for x, y in fk: px(x, y, RGB0[5])
    for x, y in core: px(x, y, RGB0[15])
def scene(hero, enemies, hit=()):
    im = Image.new('RGB', (W * Z, H * Z), SKY)
    ImageDraw.Draw(im).rectangle([0, 34 * Z, W * Z, H * Z], fill=GRASS)
    for i, (ex, ey) in enumerate(ENEMIES):
        f = enemies[i]
        if f is None: continue
        paste(im, [r[::-1] for r in f], ex * Z, ey * Z, Z)
        if i in hit:
            dd = ImageDraw.Draw(im)
            for k in range(5):
                x, y = ex + 3 + (k * 5) % 10, ey + 2 + (k * 7) % 12
                dd.rectangle([x * Z, y * Z, x * Z + Z - 1, y * Z + Z - 1], fill=RGB0[15])
    paste(im, hero, HX * Z, HY * Z, Z)
    return im
frames, dur, thunder = [], [], []
t = [0]
def add(im, ms): frames.append(im); dur.append(ms); t[0] += ms
alive = [E0] * 4
for _ in range(2): add(scene(S, alive), 300)
add(scene(B, alive), 250)
for i in range(10):
    tgt = i % 4
    ty = ENEMIES[tgt][1] + 7
    b = bolt(100 + 17 * i, ty)
    thunder.append(t[0])
    hero = A
    for reach in (0.35, 1.0):
        im = scene(hero, alive); draw_bolt(im, b, reach); add(im, 40)
    im = scene(hero, alive, hit=[tgt]); draw_bolt(im, b)
    im = Image.blend(im, Image.new('RGB', im.size, (255, 255, 255)), 0.35); add(im, 40)
    im = scene(hero, alive, hit=[tgt]); draw_bolt(im, b, glow=False); add(im, 40)
    add(scene(B if i % 2 else A, alive), 60)
fallen = [EF] * 4
add(scene(S, fallen), 400)
add(scene(S, [None] * 4), 600)
out = ROOT + '/out/review/hero/arch_battle'
frames[0].save(out + '.gif', save_all=True, append_images=frames[1:], duration=dur, loop=0)
# MP4 with the thunder restarted at every bolt (the sound driver cuts the previous one), like in the game
tmp = ROOT + '/out/review/hero/_arch_tmp'
os.makedirs(tmp, exist_ok=True)
with open(tmp + '/list.txt', 'w') as fl:
    for k, (im, ms) in enumerate(zip(frames, dur)):
        im.save('%s/f%03d.png' % (tmp, k)); fl.write("file 'f%03d.png'\nduration %.3f\n" % (k, ms / 1000))
    fl.write("file 'f%03d.png'\n" % (len(frames) - 1))
if len(sys.argv) > 1:
    w = wave.open(sys.argv[1]); th = np.frombuffer(w.readframes(w.getnframes()), np.int16).reshape(-1, 2).astype(float)
    rate = 44100
    au = np.zeros((int(t[0] / 1000 * rate) + rate, 2))
    for k, st in enumerate(thunder):
        a = int(st / 1000 * rate)
        end = int(thunder[k + 1] / 1000 * rate) if k + 1 < len(thunder) else len(au)
        n = min(end - a, len(th)); au[a:a + n] = th[:n]
    w = wave.open(tmp + '/a.wav', 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(rate)
    w.writeframes(np.clip(au, -32768, 32767).astype(np.int16).tobytes()); w.close()
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-i', tmp + '/list.txt', '-i', tmp + '/a.wav',
                    '-vf', 'fps=50,format=yuv420p', '-c:a', 'aac', '-shortest', out + '.mp4'], check=True)
import shutil; shutil.rmtree(tmp)
print(len(frames), 'frames', t[0], 'ms')
