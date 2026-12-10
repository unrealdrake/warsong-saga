import sys, os; sys.path.insert(0, '.')
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()):
    import tide10
from draw import *
from PIL import Image, ImageDraw
G = [list(r) for r in tide10.G]
def put(y, x, t):
    assert x + len(t) <= 24, (y, x, t)
    for i, c in enumerate(t):
        if c != ' ': G[y][x+i] = c
# face: brow line under the gold rim, an eye (white + pupil looking forward), nose, beard
put(7, 0, '...klldkbbbkkyk')
put(8, 0, '...kdldksbsskyk')
put(9, 0, '....kdkbsssk' + 'kyk')
put(10, 0, '.....kbbbbk.' + 'kyk')
# torso: round pauldron, chest plate with a light edge, narrower waist
put(11, 0, '..kwwlkllldk' + 'kyk')
put(12, 0, '.knwllkwllldk' + 'yk')
put(13, 0, '.knukllwlldkk' + 'yk')
# neck bends: the light edge moves inward lower down
G[15][12], G[15][13], G[15][14] = 'k', 'y', 'k'   # shaft was one pixel off here
for y in range(14, 17):
    G[y][15], G[y][16], G[y][17] = 'u', 'c', 'u'
# cleanup 2026-12-09: no 2x2 black blocks
G[5][11] = G[6][11] = 'd'
G[15][11] = G[16][11] = 'd'
# horns 2026-12-09: bone horns curving up and back (light left, shadow right) instead of a white spike / gold blob
for y, x in ((1, 2), (1, 3), (2, 1), (2, 2), (2, 3), (3, 2), (3, 3), (3, 4)): G[y][x] = '.'
put(0, 2, 'kk'); put(1, 2, 'ksk'); put(2, 2, 'ksbk'); put(3, 3, 'ksbkk')
for y, x in ((1, 17), (1, 18), (2, 17), (2, 18), (2, 19)): G[y][x] = '.'
put(3, 16, 'kk'); G[4][16] = 'u'
put(0, 18, 'kk'); put(1, 18, 'ksk'); put(2, 18, 'ksbk'); put(3, 18, 'ksbk')
G = [''.join(r) for r in G]
F = grid(G, 24)
if __name__ == '__main__':
    print('\n'.join(G))
    import orig
    os.chdir(ROOT)
    Z = 10; im = Image.new('RGB', (3*(24*Z+16) + 3*(24*2+8), 24*Z+30), (74,110,60))
    fr = (orig.frames(orig.tiles(22))[3], tide10.F, F)
    for i, f in enumerate(fr):
        paste(im, f, i*(24*Z+16), 24, Z); paste(im, f, 3*(24*Z+16) + i*(24*2+8), 24, 2)
    d = ImageDraw.Draw(im)
    for i, t in enumerate(('orig 22', 'v10', 'v12')): d.text((i*(24*Z+16)+4, 6), t, fill=(255,255,255))
    im.save(ROOT + '/out/review/hero/tide12.png')
