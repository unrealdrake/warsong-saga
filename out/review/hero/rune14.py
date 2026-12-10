import sys, os; sys.path.insert(0, '.')
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()):
    import rune13
from draw import *
from PIL import Image, ImageDraw
S = rune13.G
E = '.' * 24
rows = [E, E] + list(S[0:15]) + [S[i] for i in (15, 16, 18, 19, 21, 22)] + [S[23]]
G = [list(r) for r in rows]
def put(y, x, t):
    assert x + len(t) <= 24, (y, x, t)
    for i, c in enumerate(t):
        if c != ' ': G[y][x+i] = c
# clear the old small head
for y in range(0, 8):
    for x in range(0, 10): G[y][x] = '.'
# head at the size of the original rider's: navy hair with a blue sheen, silver circlet with a gold stone,
# 3/4 face - two eyes, nose shade, mouth; hair falls behind onto the cape
put(0, 4, 'kkkkkk')
put(1, 3, 'knnuunnk')
put(2, 2, 'knunnnnnk')
put(3, 2, 'knwwywllk')
put(4, 2, 'knnssssk'); G[4][10] = 'k'
put(5, 2, 'knnkssks'); G[5][10] = 'k'
put(6, 2, 'knnsssbs'); G[6][10] = 'k'
put(7, 1, 'krnksbsk')
G = [''.join(r) for r in G]
for i, r in enumerate(G): assert len(r) == 24, (i, r)
F = grid(G, 24)
if __name__ == '__main__':
    print('\n'.join(G))
    import orig
    os.chdir(ROOT)
    Z = 10; im = Image.new('RGB', (3*(24*Z+16) + 3*(24*2+8), 24*Z+30), (74,110,60))
    fr = (orig.frames(orig.tiles(16))[3], rune13.F, F)
    for i, f in enumerate(fr):
        paste(im, f, i*(24*Z+16), 24, Z); paste(im, f, 3*(24*Z+16) + i*(24*2+8), 24, 2)
    d = ImageDraw.Draw(im)
    for i, t in enumerate(('orig 16', 'v13', 'v14')): d.text((i*(24*Z+16)+4, 6), t, fill=(255,255,255))
    im.save(ROOT + '/out/review/hero/rune14.png')
