import sys, os; sys.path.insert(0, '.'); _H = os.getcwd()
sys.path[:0] = ['../spr', '../../../tools', '../../../saga']
import orig
os.chdir(_H)
from draw import *
from PIL import Image, ImageDraw
L = '.ldsbcuyrgGmpnkw'
# High King 92 (final tier of class 8), big class: 24x24 battle stance draft.
# Head = orig 8 battle frame rows 0-5, cols 0-12 pixel for pixel (blue-and-gold crown). New: gilded steel breastplate,
# ermine collar, royal blue cape with gold hem, the cape wrapped in front (like the approved Sword Saint), a near leg
# in plate, and the ancestor's orb staff grown into a tall royal sceptre with a glowing blue orb.
O = [''.join(L[v] for v in r) for r in orig.frames(orig.tiles(8))[3]]
W = 24
G = [list('.' * W) for _ in range(W)]
HX, HY = 3, 1
for y in range(6):
    for x, c in enumerate(O[y][:13]):
        if c != '.': G[y + HY][x + HX] = c
def put(y, x, t):
    for i, c in enumerate(t):
        if c != ' ': G[y][x + i] = c
BODY = {
7:  "....kunkwwwwyyk",
8:  "...kuunkwlllyyyk",
9:  "...kuunkyllldyyk",
10: "...kuunkylldddyk",
11: "...kuunkyyyyyyykss",
12: "...kuunkbyyuyybkss",
}
for y, r in BODY.items(): put(y, 0, r)
# blue cape wrapped in front, gold-edged pointed folds; the back cape continues to the ground
for y in range(13, 22):
    e = 13 + (y - 13) // 4
    row = 'kuun' + 'k'
    for x in range(8, e + 1):
        k = (x - 8) % 4
        row += 'u' if k in (0, 1) else ('n' if k == 2 else 'k')
    put(y, 2 if y >= 16 else 3, ('k' if y >= 16 else '') + row + 'k')
put(21, 1, 'kyyyyy'); put(22, 1, 'kkkkkk')
put(21, 8, 'yy'); put(21, 12, 'yy'); put(20, 10, 'y'); put(20, 14, 'y')
for y, x, t in ((16, 15, 'yld'), (17, 15, 'lld'), (18, 15, 'wld'), (19, 15, 'lld'), (20, 16, 'ld'), (21, 16, 'ld'),
                (22, 15, 'ddddd'), (22, 9, 'ddd')):
    put(y, x, t)
# sceptre: gold shaft (y lit, b shade) upright in the right hand, a blue orb in a gold crown at the top
for y in range(5, 23): put(y, 19, 'yb')
put(4, 18, 'kyyk'); put(3, 18, 'cwuk'); put(2, 18, 'cwcu'); put(1, 18, 'kcuk'); put(0, 19, 'yy')
put(11, 18, 's'); put(12, 18, 's')
S = [''.join(r) for r in G]
if __name__ == '__main__':
    print('\n'.join(S))
    os.chdir(ROOT)
    Z = 10
    fr = [(orig.frames(orig.tiles(8))[3], 'orig 8'), (grid(S, 24), 'High King v1')]
    im = Image.new('RGB', (16*Z + 24*Z + 40 + 120, 24*Z + 30), (74,110,60)); d = ImageDraw.Draw(im)
    x = 0
    for f, t in fr:
        paste(im, f, x, 24 + (24 - len(f)) * Z, Z); d.text((x + 4, 6), t, fill=(255,255,255)); x += len(f[0]) * Z + 20
    paste(im, fr[0][0], x, 24 + 16, 2); paste(im, fr[1][0], x + 44, 24, 2)
    im.save(ROOT + '/out/review/hero/king1.png')
