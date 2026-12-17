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
HEAD = {(1, 0): 'l', (6, 0): 'l', (7, 0): 'l', (2, 1): 'w', (7, 1): 'w', (3, 2): 'w', (6, 2): 'w', (9, 2): 'l', (9, 3): 'w'}
REC = {'u': 'y', 'c': 'w', 'n': 'b'}
G = [list('.' * 16) for _ in range(16)]
for y in range(7):
    for x in range(10):
        c = O[y][x]
        G[y][x] = HEAD.get((x, y), REC.get(c, c))
# pegasus + wing + rider's steel cuirass, drawn by hand (auto outline adds the black edges)
ART = {
0:  "............l...",
1:  "...........wwl..",
2:  "...........wwwl.",
3:  "..........wkwwwl",
4:  "..........wwwwww",
5:  "..........kwllll",
6:  "...klwlk..kwdkk.",
7:  "..kllwwlkwwwk...",
8:  ".kwwwwlkwwwwlk..",
9:  "kwwlwwkwwwwwlk..",
10: "wwlwwkwwwwwlldk.",
11: "wlwwkkwwwwllddk.",
12: "lwwkdkllddkwlk..",
13: "wwk.kddk..kwlk..",
14: "lk...kdk..kwdk..",
15: "k.....kk..kkkk..",
}
for y, r in ART.items():
    for x, c in enumerate(r):
        if c != '.': G[y][x] = c
G = [''.join(r) for r in G]
if __name__ == '__main__':
    print('\n'.join(G))
    os.chdir(ROOT)
    Z = 12; fr = [(orig.frames(orig.tiles(23))[0], 'orig 23'), (grid(G, 16), 'Valkyrie v1')]
    n = len(fr); im = Image.new('RGB', (n*(16*Z+16) + n*44, 16*Z+30), (74,110,60)); d = ImageDraw.Draw(im)
    for i, (f, t) in enumerate(fr):
        paste(im, f, i*(16*Z+16), 24, Z); d.text((i*(16*Z+16)+4, 6), t, fill=(255,255,255)); paste(im, f, n*(16*Z+16) + i*44, 24, 2)
    im.save(ROOT + '/out/review/hero/valk1.png')
