import sys, os; sys.path.insert(0, '.')
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()):
    import king_all
from draw import *
from PIL import Image, ImageDraw
os.chdir(ROOT)
import orig
Z = 4
W, H = 200, 64            # logical pixels
SKY, GRASS = (72, 144, 216), (36, 108, 36)
ENEMY = orig.frames(orig.tiles(2))[0]          # an original foot soldier as the target
EH = orig.frames(orig.tiles(2))[3]
S, A, B = king_all.BIG
P = king_all.PROJ
def scene(hero, proj_x=None, hit=False, enemy=ENEMY):
    im = Image.new('RGB', (W*Z, H*Z), SKY)
    ImageDraw.Draw(im).rectangle([0, 40*Z, W*Z, H*Z], fill=GRASS)
    paste(im, hero, 16*Z, 18*Z, Z)
    e = [r[::-1] for r in enemy]                 # enemy faces left
    paste(im, e, 160*Z, 26*Z, Z)
    if proj_x is not None: paste(im, P, proj_x*Z, 24*Z, Z)
    if hit:
        d = ImageDraw.Draw(im)
        for k in range(6):
            d.rectangle([(164 + (k*5) % 12)*Z, (24 + (k*7) % 14)*Z, (165 + (k*5) % 12)*Z, (25 + (k*7) % 14)*Z], fill=(252,252,252))
    return im
frames, dur = [], []
def add(im, ms): frames.append(im); dur.append(ms)
for _ in range(2): add(scene(S), 300)
add(scene(B), 350)                               # rear
add(scene(A), 150)                               # strike
for x in range(38, 156, 8): add(scene(A if x < 70 else S, proj_x=x), 45)
add(scene(S, hit=True, enemy=EH), 200)
add(scene(S, enemy=EH), 300)
add(scene(S), 400)
# MAGIC STRIKE (High King: fx.CLASS_KIND[92] = 'bolt'): the 32 px lightning from the sky onto the enemy, white flash
sys.path.insert(0, ROOT + '/saga')
import fx
BOLT = fx.bolt32(5) + fx.bolt32(6)                  # two 32x32 pieces stacked = the whole 64 px height
def strike(hero, k, flash=False):
    im = scene(hero, enemy=EH if k > 1 else ENEMY)
    rows = BOLT[:min(64, 16 * (k + 1))]
    paste(im, rows, 152 * Z, 0, Z)
    if flash:
        im = Image.blend(im, Image.new('RGB', im.size, (255, 255, 255)), 0.55)
    return im
add(scene(B), 300)
add(scene(A), 120)
for k in range(4): add(strike(A, k), 60)
add(strike(A, 3, flash=True), 80)
for k in range(3): add(strike(S, 3), 90)
add(scene(S, hit=True, enemy=EH), 200)
add(scene(S), 500)
frames[0].save(ROOT + '/out/review/hero/king_battle.gif', save_all=True, append_images=frames[1:], duration=dur, loop=0)
# map: walk cycle on terrain, game scale x4
mf = []
for i in range(8):
    im = Image.new('RGB', (64*Z, 24*Z), (36, 108, 36))
    paste(im, king_all.SMALL[i % 2], (8 + i*4)*Z, 4*Z, Z)
    mf.append(im)
mf[0].save(ROOT + '/out/review/hero/king_map.gif', save_all=True, append_images=mf[1:], duration=220, loop=0)
print(len(frames))
