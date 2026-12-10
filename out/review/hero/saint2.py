import sys, os; sys.path.insert(0, '.'); _H = os.getcwd()
sys.path[:0] = ['../spr', '../../../tools', '../../../saga']
import orig
os.chdir(_H)
from draw import *
from PIL import Image, ImageDraw
L = '.ldsbcuyrgGmpnkw'
# Sword Saint 91 (tier 3 of class 7), small class 16x16. Head = orig 7 walk1 rows 0-5 pixel for pixel
# (helm with gold horns, red plume). Body hand-drawn in clean shapes: red cape behind (r lit / b shade),
# steel cuirass (w / l / d, light upper-left), gold belt, steel tassets and greaves, dark boots;
# a long sword raised diagonally forward-up from the hand at the belt (white blade, grey edge, gold guard).
O = [''.join(L[v] for v in r) for r in orig.frames(orig.tiles(7))[0]]
G = [list(r) if y < 6 else list('.' * 16) for y, r in enumerate(O)]
BODY = {
6:  ".krrkkwwllk.....",
7:  "krrrkwwwlldk....",
8:  "krrrkwwlldk.....",
9:  "krrbkwllddk.....",
10: "krrbkyyyyyyk....",
11: "krbbklwwldkk....",
12: "krbbklwlldk.....",
13: ".kbkkwlkldk.....",
14: "..kkwlk.ldk.....",
15: "..kddk..kddk....",
}
for y, r in BODY.items():
    for x, c in enumerate(r):
        if c != '.': G[y][x] = c
SWORD = [(15, 2, 'w'), (14, 3, 'w'), (13, 4, 'w'), (12, 5, 'w'),     # blade, lit
         (15, 3, 'l'), (14, 4, 'l'), (13, 5, 'l'),                     # its shaded edge
         (10, 5, 'y'), (11, 6, 'y'), (12, 7, 'y'),                     # cross-guard across the blade's base
         (10, 7, 'b'), (9, 8, 's'), (10, 8, 'k'), (11, 7, 'k'), (12, 6, 'k'), (11, 5, 'k'), (13, 6, 'k')]
for x, y, c in SWORD: G[y][x] = c
G = [''.join(r) for r in G]
if __name__ == '__main__':
    print('\n'.join(G))
    os.chdir(ROOT)
    Z = 12; fr = [(orig.frames(orig.tiles(7))[0], 'orig 7'), (grid(G, 16), 'Sword Saint v2')]
    n = len(fr); im = Image.new('RGB', (n*(16*Z+16) + n*44, 16*Z+30), (74,110,60)); d = ImageDraw.Draw(im)
    for i, (f, t) in enumerate(fr):
        paste(im, f, i*(16*Z+16), 24, Z); d.text((i*(16*Z+16)+4, 6), t, fill=(255,255,255)); paste(im, f, n*(16*Z+16) + i*44, 24, 2)
    im.save(ROOT + '/out/review/hero/saint2.png')
