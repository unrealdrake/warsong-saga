import sys, os; sys.path.insert(0, '.')
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()):
    import star_all
from draw import *
from PIL import Image, ImageDraw
os.chdir(ROOT)
import orig
sys.path.insert(0, ROOT + '/saga')
import fx
Z = 4
W, H = 200, 112           # logical pixels: tall enough for the 96 px column
SKY, GRASS = (72, 144, 216), (36, 108, 36)
GROUND = 88
ENEMY = orig.frames(orig.tiles(2))[0]
EH = orig.frames(orig.tiles(2))[3]
S, A, B = star_all.BIG
# the column as in the game: two pillar pieces and the tongues on top (fx.flame32 / fx.flamecap32), 32 px wide
COL = fx.flamecap32(3) + fx.flame32(3) + fx.flame32(3)
FPAL = {15: (252, 252, 252), 7: (252, 216, 72), 3: (252, 144, 36), 8: (216, 36, 36), 4: (108, 18, 18)}
def column(im, x, flip, h=96):
    """the column rising out of the ground: its top h rows (tongues first) stand on the ground"""
    for y, r in enumerate(COL[:h]):
        for i, v in enumerate(r[::-1] if flip else r):
            if v: ImageDraw.Draw(im).rectangle([(x + i)*Z, (GROUND - h + y)*Z, (x + i)*Z + Z - 1, (GROUND - h + y)*Z + Z - 1], fill=FPAL[v])
import random, math
def flame(im, x0, h, seed):
    """a small tongue of fire h px tall standing on the ground: white-hot base, gold, orange, red tip"""
    if h < 2: return
    rnd = random.Random(seed)
    d = ImageDraw.Draw(im)
    for y in range(h):
        t = y / h                                          # 0 at the ground, 1 at the tip
        half = 4.0 * (1 - t) ** 0.8 + 0.5
        cx = x0 + 4 + math.sin(y / 2.0 + seed) * 0.8 * t
        for x in range(int(cx - half - 1), int(cx + half + 2)):
            dd = abs(x + 0.5 - cx) / half
            if dd > 1: continue
            heat = (1 - dd) * (1 - 0.6 * t) + rnd.uniform(-0.08, 0.08)
            col = (252, 252, 252) if heat > 0.75 else (252, 216, 72) if heat > 0.5 else (252, 144, 36) if heat > 0.28 else (216, 36, 36)
            gy = GROUND - 1 - y
            d.rectangle([x*Z, gy*Z, x*Z + Z - 1, gy*Z + Z - 1], fill=col)
def scene(hero, col_x=None, burnt=(), enemy=ENEMY, flip=False):
    im = Image.new('RGB', (W*Z, H*Z), SKY)
    d = ImageDraw.Draw(im)
    d.rectangle([0, (GROUND - 8)*Z, W*Z, H*Z], fill=GRASS)
    for bx in burnt:                                       # the burning trail on the ground
        d.rectangle([bx*Z, (GROUND - 2)*Z, (bx + 3)*Z, GROUND*Z], fill=(216, 108, 36) if (bx // 6) % 2 else (108, 36, 18))
    paste(im, hero, 12*Z, (GROUND - 24)*Z, Z)
    paste(im, [r[::-1] for r in enemy], 160*Z, (GROUND - 16)*Z, Z)
    if col_x is not None: column(im, col_x, flip, col_h)
    if extra: extra(im)
    return im
frames, dur = [], []
def add(im, ms): frames.append(im); dur.append(ms)
CYC = [S, A, B, A]                                          # in combat the engine cycles the three frames as he runs
def run_scene(hero, hx, **kw):
    im = scene(None, **kw)
    paste(im, hero, hx*Z, (GROUND - 24)*Z, Z)
    return im
import random, math
def flame(im, x0, h, seed):
    """a small tongue of fire h px tall standing on the ground: white-hot base, gold, orange, red tip"""
    if h < 2: return
    rnd = random.Random(seed)
    d = ImageDraw.Draw(im)
    for y in range(h):
        t = y / h                                          # 0 at the ground, 1 at the tip
        half = 4.0 * (1 - t) ** 0.8 + 0.5
        cx = x0 + 4 + math.sin(y / 2.0 + seed) * 0.8 * t
        for x in range(int(cx - half - 1), int(cx + half + 2)):
            dd = abs(x + 0.5 - cx) / half
            if dd > 1: continue
            heat = (1 - dd) * (1 - 0.6 * t) + rnd.uniform(-0.08, 0.08)
            col = (252, 252, 252) if heat > 0.75 else (252, 216, 72) if heat > 0.5 else (252, 144, 36) if heat > 0.28 else (216, 36, 36)
            gy = GROUND - 1 - y
            d.rectangle([x*Z, gy*Z, x*Z + Z - 1, gy*Z + Z - 1], fill=col)
def scene(hero, col_x=None, burnt=(), enemy=ENEMY, flip=False, ey=0, col_h=96, extra=None):
    im = Image.new('RGB', (W*Z, H*Z), SKY)
    d = ImageDraw.Draw(im)
    d.rectangle([0, (GROUND - 8)*Z, W*Z, H*Z], fill=GRASS)
    for bx, h, seed in burnt:                              # flames left burning on the ground behind the column
        flame(im, bx, h, seed)
    if hero is not None: paste(im, hero, 40*Z, (GROUND - 24)*Z, Z)
    paste(im, [r[::-1] for r in enemy], 160*Z, (GROUND - 16 + ey)*Z, Z)
    if col_x is not None: column(im, col_x, flip, col_h)
    if extra: extra(im)
    return im
for i, hx in enumerate(range(0, 41, 4)): add(run_scene(CYC[i % 4], hx), 90)      # runs in
add(scene(S), 250)
add(scene(B), 300)                                          # wind-up
add(scene(A), 120)                                          # throw
# the star flies off the hand in a short arc, falls on the ground and bursts - the column rises out of it
STARF = grid(star_all.FSTAR, 9)
LAND = 104                                                   # where it lands (the column's middle)
for k, (sx, sy) in enumerate(((66, GROUND - 32), (76, GROUND - 38), (86, GROUND - 36), (94, GROUND - 26), (100, GROUND - 15), (104, GROUND - 6))):
    def fly(im, sx=sx, sy=sy, k=k):
        paste(im, STARF, (sx - 4)*Z, (sy - 4)*Z, Z)
        d = ImageDraw.Draw(im)
        for j in range(k):                                  # sparks left behind
            d.rectangle([(sx - 6 - 3*j)*Z, (sy - 2 + 2*j)*Z, (sx - 6 - 3*j)*Z + Z - 1, (sy - 2 + 2*j)*Z + Z - 1], fill=(252, 216, 72))
    add(scene(star_all.THROWN if k < 2 else star_all.EMPTY, extra=fly), 65)
def burst(im):
    d = ImageDraw.Draw(im)
    for r, col in ((10, (216, 36, 36)), (7, (252, 144, 36)), (4, (252, 216, 72)), (2, (252, 252, 252))):
        d.ellipse([(LAND - r)*Z, (GROUND - r)*Z, (LAND + r)*Z, (GROUND + r // 2)*Z], fill=col)
add(scene(star_all.EMPTY, extra=burst), 80)
for h in (16, 32, 52, 72, 96):                              # the column grows up out of the burst
    add(scene(star_all.EMPTY, col_x=LAND - 16, col_h=h), 60)
spots = []                                                  # (x, frame it was lit)
def fires(f):
    out = []
    for i, (bx, f0) in enumerate(spots):
        age = f - f0
        h = int(17 - age * 0.6) + (f + i) % 3 - 1          # burns down, flickering
        if age >= 0 and h >= 2: out.append((bx, h, f * 7 + i))
    return out
f = 0
for k, x in enumerate(range(LAND - 16, 176, 5)):
    if k % 2 == 0: spots.append((x + 10, f))
    hit = x >= 146
    add(scene(star_all.EMPTY, col_x=x, burnt=fires(f), enemy=EH if hit else ENEMY, flip=(k // 2) % 2), 55); f += 1
add(scene(star_all.EMPTY, burnt=fires(f), enemy=EH), 200); f += 1
for k in range(14):                                         # the soldier lies, the flames burn down
    add(scene(star_all.EMPTY if k < 7 else S, burnt=fires(f), enemy=orig.frames(orig.tiles(2))[5]), 90); f += 1
add(scene(S), 500)
def save(path, fr, du):
    pal = [f.convert('P', palette=Image.ADAPTIVE, colors=64) for f in fr]
    pal[0].save(path, save_all=True, append_images=pal[1:], duration=du, loop=0, disposal=1, optimize=False)
save(ROOT + '/out/review/hero/star_battle.gif', frames, dur)
# map: walking in place on a tile, as the units do on the map (walk1 / walk2), and walking along
mf, md = [], []
for i in range(12):
    im = Image.new('RGB', (96*Z, 28*Z), (36, 108, 36))
    ImageDraw.Draw(im).rectangle([4*Z, 4*Z, 22*Z, 22*Z], outline=(30, 90, 30))
    paste(im, star_all.SMALL[i % 2], 5*Z, 5*Z, Z)                       # in place
    paste(im, star_all.SMALL[i % 2], (36 + i*4)*Z, 5*Z, Z)              # walking
    mf.append(im); md.append(250)
save(ROOT + '/out/review/hero/star_map.gif', mf, md)
print(len(frames))
