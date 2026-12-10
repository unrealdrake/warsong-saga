import sys, os; sys.path.insert(0, '.'); _H = os.getcwd()
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()):
    import drag5, drag2, orig
os.chdir(_H)
from draw import *
from PIL import Image, ImageDraw
G = [list(r) for r in drag5.G]          # variant C: black wyvern with purple shadows
def put(y, x, t):
    assert x + len(t) <= 24, (y, x, t)
    for i, c in enumerate(t):
        if c != ' ': G[y][x+i] = c
# very long dragon lance, fully visible across the whole frame, couched in front of rider and wyvern:
# gold pommel at the back, wooden shaft, gold bands, long tapering steel point
put(10, 0, 'k' * 24)
put(11, 0, 'yksbsbsbsbsbsbsyyyyllwwk')
put(12, 0, 'k' * 23); G[12][23] = '.'
put(10, 23, '.'); put(10, 18, 'kkk'); put(12, 18, 'kkk')
put(9, 19, 'k'); put(13, 19, 'k')
G = [''.join(r) for r in G]
F = grid(G, 24)
if __name__ == '__main__':
    for i, r in enumerate(G): print('%2d' % i, r)
    os.chdir(ROOT)
    Z = 10; im = Image.new('RGB', (3*(24*Z+16) + 3*(24*2+8), 24*Z+30), (74,110,60))
    for i, f in enumerate((orig.frames(orig.tiles(23))[3], drag5.F, F)):
        paste(im, f, i*(24*Z+16), 24, Z); paste(im, f, 3*(24*Z+16) + i*(24*2+8), 24, 2)
    d = ImageDraw.Draw(im)
    for i, t in enumerate(('orig 23', 'C', 'C + long lance')): d.text((i*(24*Z+16)+4, 6), t, fill=(255,255,255))
    im.save(ROOT + '/out/review/hero/drag6.png')
