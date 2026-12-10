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
7:  "....kuukwwwwlyyk",
8:  "...kuunkllllyyyyk",
9:  "...kuunkyllldkyyk",
10: "...kuunkylldddkllk",
11: "...kuunkyyyyyyklss",
12: "...kuunkbyyuyybkss",
}
for y, r in BODY.items(): put(y, 0, r)
# blue cape wrapped in front, narrow, gold-edged pointed folds; the back cape (u lit, n shade) to the ground
for y in range(13, 22):
    w = 3 + (y - 13) // 3                              # the back cape flares downward
    put(y, 7 - w - 1, 'k' + 'u' * max(1, w - 2) + 'nn'[:min(2, w - 1)])
    e = 11 + (y - 13) // 4
    row = 'k'
    for x in range(8, e):
        row += 'u' if (x - 8) % 3 == 0 else 'n'
    put(y, 7, row + 'yk')                              # navy front panel, blue folds, gold edge at the opening
put(21, 1, 'kyyyyyk'); put(22, 1, 'kkkkkk')
put(21, 8, 'yyyy')
for y, x, t in ((16, 13, 'yld'), (17, 14, 'lld'), (18, 14, 'wld'), (19, 14, 'lld'), (20, 14, 'ld'), (21, 14, 'ld'),
                (22, 13, 'ddddd'), (22, 8, 'ddd')):
    put(y, x, t)
# sceptre: gold shaft (y lit, b shade) upright in the right hand, a blue orb in a gold crown at the top
for y in range(5, 23): put(y, 18, 'yb')
put(4, 17, 'kyyk'); put(3, 17, 'cwuk'); put(2, 17, 'cwcu'); put(1, 17, 'kcuk'); put(0, 18, 'yy')
S = [''.join(r) for r in G]
if __name__ == '__main__':
    print('\n'.join(S))
    os.chdir(ROOT)
    Z = 10
    fr = [(orig.frames(orig.tiles(8))[3], 'orig 8'), (grid(S, 24), 'High King v4')]
    im = Image.new('RGB', (16*Z + 24*Z + 40 + 120, 24*Z + 30), (74,110,60)); d = ImageDraw.Draw(im)
    x = 0
    for f, t in fr:
        paste(im, f, x, 24 + (24 - len(f)) * Z, Z); d.text((x + 4, 6), t, fill=(255,255,255)); x += len(f[0]) * Z + 20
    paste(im, fr[0][0], x, 24 + 16, 2); paste(im, fr[1][0], x + 44, 24, 2)
    im.save(ROOT + '/out/review/hero/king4.png')
