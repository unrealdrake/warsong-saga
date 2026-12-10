import sys, os; sys.path.insert(0, '.'); _H = os.getcwd()
sys.path[:0] = ['../spr', '../../../tools', '../../../saga']
import orig
os.chdir(_H)
from draw import *
from PIL import Image, ImageDraw
L = '.ldsbcuyrgGmpnkw'
O = [''.join(L[v] for v in r) for r in orig.frames(orig.tiles(32))[0]]
G = [list(('.' + r)[:16]) for r in O]          # her own head and staff, shifted right 1 px to make room for the wings
for y in range(6, 16):
    for x in range(0, 12): G[y][x] = '.'
BODY = {                                        # white robe (w lit, c shade), thin gold stole down the front, gold belt; she hovers
6:  "..kwwwkyykcck",
7:  "..kwwwwwyccck",
8:  "..kwwwwwyccyss",
9:  "..kkyyyyyyyck",
10: "...ksbwwycck",
11: "....kwwycck",
12: "...kwwwyccck",
13: "...kyyyyyyyk",
15: ".....____",
}
for y in range(9, 14): G[y][12] = '.'
for y, r in BODY.items():
    for i, c in enumerate(r):
        if c != '.': G[y][i] = c
for y in range(13, 16):                          # staff shaft ends with her
    for x in range(12, 16): G[y][x] = '.' if y > 13 else G[y][x]
WING = {                                         # raised wing behind her back: feather tips zigzag on the outer edge, grey shade towards the body
0:  ".kk.",
1:  "kwwk",
2:  "kwwl",
3:  ".kwl",
4:  "kwwl",
5:  ".kwl",
6:  "kwld",
7:  ".kld",
8:  "kld.",
9:  ".kd.",
}
for y, r in WING.items():
    for i, c in enumerate(r):
        if G[y][i] == '.' : G[y][i] = c
G = [''.join(r) for r in G]
if __name__ == '__main__':
    print('\n'.join(G))
    os.chdir(ROOT)
    Z = 12; fr = [(orig.frames(orig.tiles(32))[0], 'orig 32'), (grid(G, 16), 'Seraph v2')]
    n = len(fr); im = Image.new('RGB', (n*(16*Z+16) + n*44, 16*Z+30), (74,110,60)); d = ImageDraw.Draw(im)
    for i, (f, t) in enumerate(fr):
        paste(im, f, i*(16*Z+16), 24, Z); d.text((i*(16*Z+16)+4, 6), t, fill=(255,255,255)); paste(im, f, n*(16*Z+16) + i*44, 24, 2)
    im.save(ROOT + '/out/review/hero/seraph2.png')
