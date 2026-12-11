import sys, os; sys.path.insert(0, '.')
import io, contextlib, subprocess, wave, shutil
with contextlib.redirect_stdout(io.StringIO()):
    import hiero_all
from draw import *
from pixelart import RGB0
from PIL import Image, ImageDraw
import numpy as np
os.chdir(ROOT)
import orig
# Hierophant 101 battle mock-up: the orb charges (white-hot, sparks drawn in) under a rising PSG whine, then a narrow,
# super-powerful horizontal beam of white light grows out of the orb to the right, through every enemy, to the
# edge of the field; each soldier it reaches falls. Shot sound: the game's $2C burst + a high PSG tone falling.
# argv[1] = folder of the game's sounds recorded from the emulator (sXX.wav), argv[2] = squad | hero
Z = 4
W, H = 240, 72
SKY, GRASS = (72, 144, 216), (36, 108, 36)
S, A, B = hiero_all.BIG
HX, HY = 12, 26
OX, OY = HX + 13, HY + 10                         # where the beam leaves the orb (rows 10-11 of the frame)
W0 = orig.frames(orig.tiles(2))[:2]
FALL = orig.frames(orig.tiles(2))[5]
KING = orig.frames(orig.tiles(8))
MODE = sys.argv[2] if len(sys.argv) > 2 else 'squad'
if MODE == 'squad':
    pos = [[150 + 14 * (i % 5) + 7 * (i // 5), OY - 12 + 6 * (i // 5) + 2 * (i % 2)] for i in range(10)]
else:
    pos = [[180, OY - 10]]
down = [False] * len(pos); step = [0]
def units():
    if MODE == 'squad':
        return [(FALL if down[i] else W0[step[0] // 2 % 2], x, y) for i, (x, y) in enumerate(pos)]
    return [(KING[5] if down[0] else KING[3], pos[0][0], pos[0][1])]
def run():
    step[0] += 1
    if MODE == 'squad':
        for i in range(len(pos)):
            if not down[i]: pos[i][0] -= 1
def scene(hero, beam=0, flick=0):
    im = Image.new('RGB', (W * Z, H * Z), SKY)
    d = ImageDraw.Draw(im)
    d.rectangle([0, 34 * Z, W * Z, H * Z], fill=GRASS)
    for f, ex, ey in sorted(units(), key=lambda u: u[2]):
        paste(im, [r[::-1] for r in f], ex * Z, ey * Z, Z)
    paste(im, hero, HX * Z, HY * Z, Z)
    if beam:
        x1 = min(W, OX + beam)
        def band(y0, y1, c): d.rectangle([OX * Z, y0 * Z, x1 * Z - 1, y1 * Z + Z - 1], fill=c)
        band(OY - 1 - flick, OY + 2 + flick, RGB0[5])           # light-blue edge
        band(OY, OY + 1, RGB0[15])                              # white core
        # a blazing head at the growing front
        if x1 < W: d.rectangle([(x1 - 2) * Z, (OY - 2) * Z, x1 * Z + Z - 1, (OY + 3) * Z + Z - 1], fill=RGB0[15])
    return im
frames, dur, t = [], [], [0]
cries = []
def add(im, ms): frames.append(im); dur.append(ms); t[0] += ms
for _ in range(4): run(); add(scene(S), 120)
charge = t[0]
for k in range(16): add(scene(B if k % 2 else S), 60); run()
shot = t[0]
L_ = 0
while OX + L_ < W:
    L_ += 18
    for i, (x, y) in enumerate(pos):
        if not down[i] and x <= OX + L_ and y <= OY + 1 <= y + 16:
            down[i] = True; cries.append(t[0])
    add(scene(A, L_), 40)
for k in range(14):
    add(scene(A, W, flick=k % 2), 40)
for k in range(3):
    im = scene(A, W); im = Image.blend(im, Image.new('RGB', im.size, (255, 255, 255)), 0.25 - 0.08 * k); add(im, 40)
add(scene(S), 700); add(scene(S), 600)
out = ROOT + '/out/review/hero/hiero_battle' + ('' if MODE == 'squad' else '_hero')
frames[0].save(out + '.gif', save_all=True, append_images=frames[1:], duration=dur, loop=0)
tmp = ROOT + '/out/review/hero/_hiero_tmp'; os.makedirs(tmp, exist_ok=True)
with open(tmp + '/list.txt', 'w') as fl:
    for k, (im, ms) in enumerate(zip(frames, dur)):
        im.save('%s/f%03d.png' % (tmp, k)); fl.write("file 'f%03d.png'\nduration %.3f\n" % (k, ms / 1000))
    fl.write("file 'f%03d.png'\n" % (len(frames) - 1))
rate = 44100
au = np.zeros((int(t[0] / 1000 * rate) + rate, 2))
def ld(n):
    w = wave.open('%s/s%02x.wav' % (sys.argv[1], n))
    a = np.frombuffer(w.readframes(w.getnframes()), np.int16).reshape(-1, 2).astype(float)
    nz = np.nonzero(np.abs(a).sum(1) > 0)[0]
    return a[:nz[-1] + 1] if len(nz) else a
def mix(st, snd):
    a = int(st / 1000 * rate); n = min(len(snd), len(au) - a); au[a:a + n] += snd[:n]
CLK = 3579545
def psg(freqs, vols):
    """PSG square tones, one value per 60 Hz frame (freq Hz, volume 0..1); the period is quantised like the chip"""
    out = np.zeros(len(freqs) * rate // 60); ph = 0.0
    for i in range(len(out)):
        k = i * 60 // rate
        N = max(1, int(CLK / 32 / freqs[k])); f = CLK / 32 / N
        ph += f / rate
        out[i] = (1 if ph % 1 < 0.5 else -1) * 7000 * vols[k]
    return out
# the charge: a rising whine - tone 1 sweeping up 180 Hz -> 2.2 kHz, with a fast warble, tone 2 an octave
# below it slightly off (shimmer), both louder as it rises
nf = (shot - charge) * 60 // 1000
u = np.arange(nf) / nf
f1 = 180 * (2200 / 180) ** u * (1 + 0.04 * np.sin(np.arange(nf) * 2.2))
ch = psg(f1, 0.35 + 0.6 * u) + psg(f1 / 2 * 1.01, 0.25 + 0.4 * u)
mix(charge, np.stack([ch, ch], 1))
# the shot: the game's $2C noise burst, plus a high tone held while the beam burns and falling as it fades
mix(shot, ld(0x2c))
nb = (t[0] - shot - 1300) * 60 // 1000
v = np.clip(1 - np.arange(nb) / nb, 0, 1)
fb = 2600 * (0.35 + 0.65 * v)
sh = psg(fb, 0.8 * v) + psg(fb * 1.5, 0.3 * v)
mix(shot, np.stack([sh, sh], 1))
cr = ld(0x21)
for c in cries: mix(c, cr * 0.8)
w = wave.open(tmp + '/a.wav', 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(rate)
w.writeframes(np.clip(au, -32768, 32767).astype(np.int16).tobytes()); w.close()
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-i', tmp + '/list.txt', '-i', tmp + '/a.wav',
                '-vf', 'fps=50,format=yuv420p', '-c:a', 'aac', '-shortest', out + '.mp4'], check=True)
shutil.rmtree(tmp)
print(len(frames), 'frames', t[0], 'ms', len(cries), 'hits')
