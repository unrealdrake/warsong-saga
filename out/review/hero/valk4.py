import sys, os; sys.path.insert(0, '.'); _H = os.getcwd()
sys.path[:0] = ['../spr', '../../../tools', '../../../saga']
import orig
os.chdir(_H)
from draw import *
from PIL import Image, ImageDraw
L = '.ldsbcuyrgGmpnkw'
# Valkyrie 109 (Vesna), small class 16x16. Ancestor 23 (rider on a white wyvern); user chose a PEGASUS,
# blonde hair and a winged helm. Rider's head = ancestor 23 walk1 rows 0-6 pixel for pixel, only recoloured:
# blue hair -> gold (u->y, c->w), the helm's horns -> small white wings (y->w, tips b/s->l).
O = [''.join(L[v] for v in r) for r in orig.frames(orig.tiles(23))[0]]
HEAD = {(1, 0): 'l', (6, 0): 'l', (7, 0): 'l', (2, 1): 'w', (7, 1): 'w', (3, 2): 'w', (6, 2): 'w', (8, 1): 'k', (9, 2): 'k', (9, 3): 'k'}
REC = {'u': 'y', 'c': 'y', 'n': 'b'}
G = [list('.' * 16) for _ in range(16)]
for y in range(7):
    for x in range(10):
        c = O[y][x]
        G[y][x] = HEAD.get((x, y), REC.get(c, c))
# pegasus head: a wedge hanging from the poll, ear up, one black eye, flat underside, nose at the frame edge;
# white horse shaded l/d. Rider: steel cuirass + blue cape. Wing: feathers shaded c/u, swept down-back,
# a black line between wing, rider and horse. Two near legs, bent in flight, dark hooves.
ART = {
0:  "..........w.....",
1:  "..........ww....",
2:  "..........wkw...",
3:  ".........wlwww..",
4:  ".........wldwww.",
5:  ".........wl.dwww",
6:  ".........wd..lll",
7:  "...ulwlk.wlk....",
8:  "..kunllkkwwwk...",
9:  ".wwkkkkkwwwwwk..",
10: "wwcwwcukwwwwllk.",
11: "wcwwcuklwwwlldk.",
12: "cwwcuk.kdlllddk.",
13: "wwcuk..kdk..kdlk",
14: "wcuk...kdk...kdk",
15: "cuk....kddk..kdd",
}
for y, r in ART.items():
    for x, c in enumerate(r):
        if c != '.': G[y][x] = c
G = [''.join(r) for r in G]
if __name__ == '__main__':
    print('\n'.join(G))
    os.chdir(ROOT)
    Z = 12; fr = [(orig.frames(orig.tiles(23))[0], 'orig 23'), (grid(G, 16), 'Valkyrie v4')]
    n = len(fr); im = Image.new('RGB', (n*(16*Z+16) + n*44, 16*Z+30), (74,110,60)); d = ImageDraw.Draw(im)
    for i, (f, t) in enumerate(fr):
        paste(im, f, i*(16*Z+16), 24, Z); d.text((i*(16*Z+16)+4, 6), t, fill=(255,255,255)); paste(im, f, n*(16*Z+16) + i*44, 24, 2)
    im.save(ROOT + '/out/review/hero/valk4.png')
