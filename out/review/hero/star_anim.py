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
def column(im, x, flip):
    for y, r in enumerate(COL):
        for i, v in enumerate(r[::-1] if flip else r):
            if v: ImageDraw.Draw(im).rectangle([(x + i)*Z, (GROUND - 96 + y)*Z, (x + i)*Z + Z - 1, (GROUND - 96 + y)*Z + Z - 1], fill=FPAL[v])
def scene(hero, col_x=None, burnt=(), enemy=ENEMY, flip=False):
    im = Image.new('RGB', (W*Z, H*Z), SKY)
    d = ImageDraw.Draw(im)
    d.rectangle([0, (GROUND - 8)*Z, W*Z, H*Z], fill=GRASS)
    for bx in burnt:                                       # the burning trail on the ground
        d.rectangle([bx*Z, (GROUND - 2)*Z, (bx + 3)*Z, GROUND*Z], fill=(216, 108, 36) if (bx // 6) % 2 else (108, 36, 18))
    paste(im, hero, 12*Z, (GROUND - 24)*Z, Z)
    paste(im, [r[::-1] for r in enemy], 160*Z, (GROUND - 16)*Z, Z)
    if col_x is not None: column(im, col_x, flip)
    return im
frames, dur = [], []
def add(im, ms): frames.append(im); dur.append(ms)
for _ in range(2): add(scene(S), 300)
add(scene(B), 350)
add(scene(A), 150)
burnt = []
for k, x in enumerate(range(30, 172, 6)):
    burnt.append(x - 2)
    hit = x >= 148
    add(scene(A if x < 60 else S, col_x=x, burnt=burnt[:-3], enemy=EH if hit else ENEMY, flip=(x // 8) % 2), 60)
add(scene(S, burnt=burnt, enemy=EH), 250)
add(scene(S, enemy=EH), 300)
add(scene(S), 400)
frames[0].save(ROOT + '/out/review/hero/star_battle.gif', save_all=True, append_images=frames[1:], duration=dur, loop=0)
mf = []
for i in range(8):
    im = Image.new('RGB', (64*Z, 24*Z), (36, 108, 36))
    paste(im, star_all.SMALL[i % 2], (8 + i*4)*Z, 4*Z, Z)
    mf.append(im)
mf[0].save(ROOT + '/out/review/hero/star_map.gif', save_all=True, append_images=mf[1:], duration=220, loop=0)
print(len(frames))
