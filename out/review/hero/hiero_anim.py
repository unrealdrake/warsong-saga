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
# edge of the field; each soldier it reaches falls. Sounds: a rising electric buzz (PSG periodic noise + hiss) for the charge, a loud held buzz for the shot.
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
    L_ += 60
    for i, (x, y) in enumerate(pos):
        if not down[i] and x <= OX + L_ and y <= OY + 1 <= y + 16:
            down[i] = True; cries.append(t[0])
    im = scene(A, L_, flick=1)
    if L_ == 60: im = Image.blend(im, Image.new('RGB', im.size, (255, 255, 255)), 0.45)   # hard flash as it fires
    add(im, 40)
for k in range(14):
    add(scene(A, W, flick=(1, 0, 2, 0)[k % 4]), 40)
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
def noise(rates, vols, periodic):
    """PSG noise channel per 60 Hz frame: periodic = 16-bit ring (a harsh buzz at rate/16), else white
    (the Sega LFSR, taps 0 and 3: a hiss); rate = shift frequency in Hz (clock/32/N when clocked by tone 3)"""
    out = np.zeros(len(rates) * rate // 60); ph = 0.0; lf = 0x8000
    for i in range(len(out)):
        k = i * 60 // rate
        ph += rates[k] / rate
        while ph >= 1:
            ph -= 1
            fb = (lf & 1) if periodic else ((lf ^ (lf >> 3)) & 1)
            lf = (lf >> 1) | (fb << 15)
        out[i] = (1 if lf & 1 else -1) * 7000 * vols[k]
    return out
# the charge "тзззз": a harsh periodic-noise buzz whose pitch climbs 60 -> 230 Hz, under a white hiss,
# both swelling; a slight 15 Hz flutter in the buzz volume makes it crackle like a live wire
nf = (shot - charge) * 60 // 1000
u = np.arange(nf) / nf
flut = 0.8 + 0.2 * np.sign(np.sin(np.arange(nf) * 1.6))
ch = noise(16 * 60 * (230 / 60) ** u, (0.35 + 0.65 * u) * flut, True) + noise(np.full(nf, 28000.0), 0.15 + 0.35 * u, False)
mix(charge, np.stack([ch, ch], 1))
# the shot: a hoarse squeal - a high tone near 3.1 kHz whose period jitters +-10% every frame (rasp), two tones a little
# apart beating against each other, over a loud high periodic-noise buzz (about 1.1 kHz) and a white crack at the start;
# held while the beam burns, sliding down a little and fading as it goes
nb = (t[0] - shot - 1300) * 60 // 1000
v = np.clip(1.15 - np.arange(nb) / nb, 0, 1)
rj = np.random.RandomState(7)
f = 3100 * (0.88 + 0.12 * v) * (1 + 0.14 * rj.uniform(-1, 1, nb))
sh = psg(f, 0.85 * v) + psg(f * 1.045, 0.6 * v) + noise(np.full(nb, 16 * 1100.0), 0.95 * v, True) \
     + noise(np.full(nb, 56000.0), np.clip(1.2 - np.arange(nb) / 10, 0.2, 1.2) * v, False)
mix(shot, np.stack([sh, sh], 1))
cr = ld(0x21)
for c in cries: mix(c, cr * 0.8)
w = wave.open(tmp + '/a.wav', 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(rate)
w.writeframes(np.clip(au, -32768, 32767).astype(np.int16).tobytes()); w.close()
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-i', tmp + '/list.txt', '-i', tmp + '/a.wav',
                '-vf', 'fps=50,format=yuv420p', '-c:a', 'aac', '-shortest', out + '.mp4'], check=True)
shutil.rmtree(tmp)
print(len(frames), 'frames', t[0], 'ms', len(cries), 'hits')
