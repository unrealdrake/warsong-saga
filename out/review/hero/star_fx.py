import sys, os; sys.path.insert(0, '.')
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()):
    import star4
from draw import *
from PIL import Image, ImageDraw
os.chdir(ROOT); sys.path.insert(0, ROOT + '/saga')
import orig, fx
# preview of the Star Ranger's magic strike: the pillar of fire (fx.flame32) from the sky onto the enemy
Z = 4; W, H = 200, 64
SKY, GRASS = (72, 144, 216), (36, 108, 36)
EN = orig.frames(orig.tiles(2))[0]; EH = orig.frames(orig.tiles(2))[3]
S = grid(star4.S, 24)
P = fx.flame32(3) + fx.flame32(4)
def scene(k=None, flash=False, enemy=EN):
    im = Image.new('RGB', (W*Z, H*Z), SKY); ImageDraw.Draw(im).rectangle([0, 40*Z, W*Z, H*Z], fill=GRASS)
    paste(im, S, 16*Z, 18*Z, Z); paste(im, [r[::-1] for r in enemy], 160*Z, 26*Z, Z)
    if k is not None: paste(im, P[:min(64, 16*(k+1))], 152*Z, 0, Z)
    if flash: im = Image.blend(im, Image.new('RGB', im.size, (255, 120, 40)), 0.45)
    return im
fr, du = [], []
def add(im, ms): fr.append(im); du.append(ms)
add(scene(), 500)
for k in range(4): add(scene(k), 70)
add(scene(3, flash=True), 90)
for _ in range(3): add(scene(3, enemy=EH), 100)
add(scene(enemy=EH), 300); add(scene(), 500)
fr[0].save(ROOT + '/out/review/hero/star_fire.gif', save_all=True, append_images=fr[1:], duration=du, loop=0)
fr[7].save(ROOT + '/out/review/hero/star_fire.png')
