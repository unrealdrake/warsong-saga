import sys, os; sys.path.insert(0, '.')
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()):
    import rune8
from draw import *
from PIL import Image, ImageDraw
G = [list(r) for r in rune8.G]
def put(y, x, t):
    assert x + len(t) <= 24, (y, x, t)
    for i, c in enumerate(t):
        if c != ' ': G[y][x+i] = c
# horse: no smile - straight closed mouth, nostril; gold chanfron, red plume
put(7, 17, 'l'); put(8, 18, 'dddld'); put(7, 22, 'k')
put(3, 18, 'y'); put(4, 18, 'y')
put(0, 14, 'krk'); put(1, 14, 'krrk'); put(2, 15, 'rk')
# grand red cape billowing back over the rump, gold hem, dark folds
put(5, 1, 'krrrk')
put(6, 0, 'krrbr'); put(7, 0, 'yrrbr'); put(8, 0, 'yrrbr'); put(9, 0, 'yrbbr')
put(10, 0, 'yrbrk'); put(11, 0, 'ybrrk'); put(12, 0, 'ybrk'); put(13, 0, 'yrk'); put(14, 0, 'yk')
# gold on the armour
put(6, 5, 'y'); put(7, 5, 'y')
# face: brow, shadowed eye, nose, mouth
put(2, 5, 'nnbbs'); put(3, 5, 'nsbsss'); put(4, 5, 'nssb')
# deeper shadows: under the saddle cloth, belly, hindquarter, chest
put(14, 1, 'ddddddd'); put(14, 11, 'llddddd'); put(15, 1, 'dddd'); put(10, 12, 'wwll'); put(11, 12, 'wwld'); put(12, 12, 'wlwd'); put(13, 12, 'lldd')
for y in range(16, 22):
    for x in (1, 2, 3):
        if G[y][x] == 'l': G[y][x] = 'd' if x == 3 else 'l'
# lifted far foreleg: forearm forward to the knee, cannon folded back, hoof tucked
for y in range(15, 23):
    for x in range(16, 22): G[y][x] = '.'
put(15, 14, 'dldd'); put(16, 16, 'dd'); put(17, 17, 'dd'); put(18, 18, 'dd'); put(19, 17, 'dd'); put(20, 16, 'kd')
G = [''.join(r) for r in G]
F = grid(G, 24)
if __name__ == '__main__':
    print('\n'.join(G))
    import orig
    os.chdir(ROOT)
    Z = 10; im = Image.new('RGB', (3*(24*Z+16) + 3*(24*2+8), 24*Z+30), (74,110,60))
    fr = (orig.frames(orig.tiles(16))[3], rune8.F, F)
    for i, f in enumerate(fr):
        paste(im, f, i*(24*Z+16), 24, Z); paste(im, f, 3*(24*Z+16) + i*(24*2+8), 24, 2)
    d = ImageDraw.Draw(im)
    for i, t in enumerate(('orig 16', 'v8', 'v10')): d.text((i*(24*Z+16)+4, 6), t, fill=(255,255,255))
    im.save(ROOT + '/out/review/hero/rune10.png')
