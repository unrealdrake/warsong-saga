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
CYC = [S, A, B, A]                                          # in combat the engine cycles the three frames as he runs
def run_scene(hero, hx, **kw):
    im = scene(None, **kw)
    paste(im, hero, hx*Z, (GROUND - 24)*Z, Z)
    return im
def scene(hero, col_x=None, burnt=(), enemy=ENEMY, flip=False, ey=0):
    im = Image.new('RGB', (W*Z, H*Z), SKY)
    d = ImageDraw.Draw(im)
    d.rectangle([0, (GROUND - 8)*Z, W*Z, H*Z], fill=GRASS)
    for k, bx in enumerate(burnt):                           # the burning trail on the ground
        d.rectangle([bx*Z, (GROUND - 2)*Z, (bx + 4)*Z, GROUND*Z], fill=(232, 120, 36) if k % 2 else (150, 40, 20))
    if hero is not None: paste(im, hero, 40*Z, (GROUND - 24)*Z, Z)
    paste(im, [r[::-1] for r in enemy], 160*Z, (GROUND - 16 + ey)*Z, Z)
    if col_x is not None: column(im, col_x, flip)
    return im
for i, hx in enumerate(range(0, 41, 4)): add(run_scene(CYC[i % 4], hx), 90)      # runs in
add(scene(S), 250)
add(scene(B), 300)                                          # wind-up
add(scene(A), 120)                                          # throw
burnt = []
for k, x in enumerate(range(58, 176, 5)):
    burnt.append(x + 12)
    hit = x >= 146
    add(scene(A if k < 4 else S, col_x=x, burnt=burnt[:-1], enemy=EH if hit else ENEMY, flip=(k // 2) % 2), 55)
add(scene(S, burnt=burnt, enemy=EH), 200)
add(scene(S, burnt=burnt, enemy=orig.frames(orig.tiles(2))[5], ey=0), 600)       # the soldier falls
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
