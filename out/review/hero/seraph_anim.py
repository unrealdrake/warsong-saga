import sys, os; sys.path.insert(0, '.')
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()):
    import seraph_all
from draw import *
from PIL import Image, ImageDraw
os.chdir(ROOT)
import orig
Z = 4; W, H = 200, 64
SKY, GRASS = (72, 144, 216), (36, 108, 36)
ENEMY = orig.frames(orig.tiles(2))[0]; EH = orig.frames(orig.tiles(2))[3]
S, A, F = seraph_all.BATTLE; P = seraph_all.PROJ
def scene(hero, proj_x=None, hit=False, enemy=ENEMY):
    im = Image.new('RGB', (W*Z, H*Z), SKY)
    ImageDraw.Draw(im).rectangle([0, 40*Z, W*Z, H*Z], fill=GRASS)
    paste(im, hero, 20*Z, 25*Z, Z)
    paste(im, [r[::-1] for r in enemy], 160*Z, 25*Z, Z)
    if proj_x is not None: paste(im, P, proj_x*Z, 26*Z, Z)
    if hit:
        d = ImageDraw.Draw(im)
        for k in range(6):
            d.rectangle([(164 + (k*5) % 12)*Z, (26 + (k*7) % 14)*Z, (165 + (k*5) % 12)*Z, (27 + (k*7) % 14)*Z], fill=(252,252,252))
    return im
fr, du = [], []
def add(im, ms): fr.append(im); du.append(ms)
for _ in range(2): add(scene(S), 300)
add(scene(A), 250)
for x in range(36, 156, 8): add(scene(A if x < 70 else S, proj_x=x), 45)
add(scene(S, hit=True, enemy=EH), 200); add(scene(S, enemy=EH), 300); add(scene(S), 400)
add(scene(F), 700)
fr[0].save(ROOT + '/out/review/hero/seraph_battle.gif', save_all=True, append_images=fr[1:], duration=du, loop=0)
mf = []
for i in range(8):
    im = Image.new('RGB', (64*Z, 24*Z), GRASS); paste(im, seraph_all.SMALL[i % 2], (8 + i*4)*Z, 4*Z, Z); mf.append(im)
mf[0].save(ROOT + '/out/review/hero/seraph_map.gif', save_all=True, append_images=mf[1:], duration=220, loop=0)
print('ok')
