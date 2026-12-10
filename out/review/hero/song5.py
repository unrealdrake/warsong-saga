import sys, os; sys.path.insert(0, '.'); _H = os.getcwd()
sys.path[:0] = ['../spr', '../../../tools', '../../../saga']
import orig
os.chdir(_H)
from draw import *
from PIL import Image, ImageDraw
L = '.ldsbcuyrgGmpnkw'
def frm(n): return [list(''.join(L[v] for v in r)) for r in orig.frames(orig.tiles(31))[n]]
HARP = {                       # tall triangular harp: thick gold soundbox at the back, thin curved neck, thin pillar, white strings
3:  "....kk.",
4:  "kkkkyk.",
5:  "kyyykyk",
6:  "kywkwyk",
7:  "kywkwyk",
8:  "kywkwyk",
9:  "kywkyk.",
10: "kywkyk.",
11: "kywyk..",
12: "kyyk...",
13: ".kk....",
}
ROBES = {'red': {'c': 'r', 'd': 'p', 'n': 'p'}, 'navy': {'c': 'u', 'd': 'n', 'w': 'c'}}
def make(robe):
    G = frm(0)                 # Mina's own head, pixel for pixel
    for y in range(0, 16):     # no staff
        for x in range(11, 16): G[y][x] = '.'
    for y in range(5, 16):     # new dress
        for x in range(0, 11):
            G[y][x] = ROBES[robe].get(G[y][x], G[y][x])
    for y in range(9, 16):
        if G[y][10] != '.': G[y][10] = 'k' if G[y][10] in 'ck' else G[y][10]
    G[9][5:9] = list('yyyy')
    for x in range(4, 9):
        if G[15][x] not in 'k.': G[15][x] = 'y'
    for y, r in HARP.items():
        for i, c in enumerate(r):
            if c != '.': G[y+2][8+i] = c
    return [''.join(r) for r in G]
V = {k: make(k) for k in ROBES}
if __name__ == '__main__':
    for k, g in V.items(): print(k); print('\n'.join(g))
    os.chdir(ROOT)
    Z = 12; n = 1 + len(V); im = Image.new('RGB', (n*(16*Z+16) + n*(16*2+8), 16*Z+30), (74,110,60)); d = ImageDraw.Draw(im)
    fr = [(orig.frames(orig.tiles(31))[0], 'orig 31')] + [(grid(g, 16), 'robe: ' + k) for k, g in V.items()]
    for i, (f, t) in enumerate(fr):
        paste(im, f, i*(16*Z+16), 24, Z); paste(im, f, n*(16*Z+16) + i*(16*2+8), 24, 2); d.text((i*(16*Z+16)+4, 6), t, fill=(255,255,255))
    im.save(ROOT + '/out/review/hero/song5.png')
