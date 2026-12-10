import sys, os; sys.path.insert(0, '.')
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()):
    import rune7
from draw import *
from PIL import Image, ImageDraw
G = [list(r) for r in rune7.G]
def put(y, x, t):
    assert x + len(t) <= 24, (y, x, t)
    for i, c in enumerate(t):
        if c != ' ': G[y][x+i] = c
# muzzle: jaw curve, bridle strap, nostril, mouth line, chin
put(6, 16, 'wwwkwwl')
put(7, 15, 'llkwkwwwl')
put(8, 18, 'ddkld')
put(9, 19, 'dd')
put(5, 21, 'l')
# near legs light at the front edge, far legs in shadow; hooves
for y in range(16, 22):
    for x in (6, 7, 18, 19, 20):
        if G[y][x] in 'lw': G[y][x] = 'd'
put(17, 14, 'wd'); put(18, 14, 'wd'); put(19, 14, 'wd'); put(20, 14, 'ld'); put(21, 14, 'ld')
put(19, 2, 'wd'); put(20, 2, 'ld'); put(21, 2, 'ld')
put(22, 2, 'dd'); put(22, 6, 'dd'); put(22, 13, '.dd')
put(21, 18, '.'); put(20, 18, 'dd')
# hindquarter and belly: light from above, shadow under
put(15, 1, 'llld'); put(14, 11, 'wlllldd')
G = [''.join(r) for r in G]
F = grid(G, 24)
if __name__ == '__main__':
    print('\n'.join(G))
    import orig, sprites2_classes as SC
    os.chdir(ROOT)
    Z = 10; im = Image.new('RGB', (3*(24*Z+16) + 3*(24*2+8), 24*Z+30), (74,110,60))
    fr = (orig.frames(orig.tiles(16))[3], rune7.F, F)
    for i, f in enumerate(fr):
        paste(im, f, i*(24*Z+16), 24, Z); paste(im, f, 3*(24*Z+16) + i*(24*2+8), 24, 2)
    d = ImageDraw.Draw(im)
    for i, t in enumerate(('orig 16', 'v7', 'v8')): d.text((i*(24*Z+16)+4, 6), t, fill=(255,255,255))
    im.save(ROOT + '/out/review/hero/rune8.png')
