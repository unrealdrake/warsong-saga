import sys, os; sys.path.insert(0, '.')
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()):
    import tide_sheet, tide_proj
from draw import *
from PIL import Image, ImageDraw
os.chdir(ROOT)
import orig
Z = 4
W, H = 200, 64            # logical pixels
SKY, GRASS = (72, 144, 216), (36, 108, 36)
ENEMY = orig.frames(orig.tiles(2))[0]          # an original foot soldier as the target
EH = orig.frames(orig.tiles(2))[3]
S, A, B = tide_sheet.BIG
P = tide_proj.PX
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
add(scene(B), 350)                               # rear: jaws open
add(scene(A), 150)                               # strike
for x in range(38, 156, 8): add(scene(A if x < 70 else S, proj_x=x), 45)
add(scene(S, hit=True, enemy=EH), 200)
add(scene(S, enemy=EH), 300)
add(scene(S), 500)
frames[0].save(ROOT + '/out/review/hero/tide_battle.gif', save_all=True, append_images=frames[1:], duration=dur, loop=0)
# map: walk cycle on terrain, game scale x4
mf = []
for i in range(8):
    im = Image.new('RGB', (64*Z, 24*Z), (36, 108, 36))
    paste(im, tide_sheet.SMALL[i % 2], (8 + i*4)*Z, 4*Z, Z)
    mf.append(im)
mf[0].save(ROOT + '/out/review/hero/tide_map.gif', save_all=True, append_images=mf[1:], duration=220, loop=0)
print(len(frames))
