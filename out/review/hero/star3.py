import sys, os; sys.path.insert(0, '.'); _H = os.getcwd()
sys.path[:0] = ['../spr', '../../../tools', '../../../saga']
import orig
os.chdir(_H)
from draw import *
from PIL import Image, ImageDraw
L = '.ldsbcuyrgGmpnkw'
# Star Ranger 94 v2 - a shadow ranger. Head = orig 9 battle frame rows 0-5, cols 3-15 pixel for pixel (the hood).
# Dark grey hooded cloak behind (l lit, d shade, flaring), one clean red scarf tail streaming back, brown leather
# jerkin with a lit edge and red lacing, a gold belt clasp, the cloak wrapped in front to the shins with a red edge,
# the near leg in a dark boot, the forearm forward holding a big four-bladed steel star with a gold hub.
O = [''.join(L[v] for v in r) for r in orig.frames(orig.tiles(9))[3]]
W = 24
G = [list('.' * W) for _ in range(W)]
def put(y, x, t):
    for i, c in enumerate(t):
        if c != ' ': G[y][x + i] = c
for y in range(6):
    for x, c in enumerate(O[y][3:16]):
        if c != '.': G[y + 1][x + 3] = c
SPEC = {
 7:  [(4, 'krrrkrrrrrrk')],
 8:  [(1, 'krrrk'), (5, 'kldksbbbbkllk')],
 9:  [(0, 'krbk'), (4, 'klldksbrbbkllk')],
 10: [(4, 'klldksbbbbkbbbs')],
 11: [(4, 'klddksbrbbkkkk')],
 12: [(4, 'klddkkyykkk')],
}
for y, parts in SPEC.items():
    for x, t in parts: put(y, x, t)
for y in range(13, 22):                                  # cloak behind (flaring) and wrapped in front
    w = 2 + (y - 13) // 3
    put(y, 8 - w - 1, 'k' + 'l' + 'd' * (w - 1))
    put(y, 8, 'kldldrk' if y < 17 else 'kldlddrk')
put(21, 3, 'k' + 'l' * 4); put(22, 3, 'kkkk')
for y, x, t in ((15, 14, 'kbbk'), (16, 14, 'kbbk'), (17, 15, 'kdlk'), (18, 15, 'kdwk'), (19, 15, 'kdlk'), (20, 15, 'kddk'),
                (21, 15, 'kddk'), (22, 14, 'kddddk'), (22, 9, 'kddk')):
    put(y, x, t)
# the star: four 2px steel blades (lit w, l, shade d) round a 2x2 gold hub, pinwheel tips; the fist holds the left blade
STAR = {(20, 5): 'w', (20, 6): 'w', (21, 6): 'l', (20, 7): 'w', (21, 7): 'l', (20, 8): 'l', (21, 8): 'l',
        (16, 9): 'w', (17, 9): 'w', (18, 9): 'w', (19, 9): 'l', (17, 10): 'l', (18, 10): 'l', (19, 10): 'l',
        (20, 9): 'y', (21, 9): 'y', (20, 10): 'y', (21, 10): 'b',
        (22, 9): 'l', (23, 9): 'l', (22, 10): 'd', (23, 10): 'd', (22, 11): 'd',
        (20, 11): 'd', (21, 11): 'd', (20, 12): 'd', (21, 12): 'd', (21, 13): 'd'}
for y in range(4, 15):
    for x in range(16, 24): G[y][x] = '.'
for (x, y), c in STAR.items(): G[y][x] = c
G[10][15] = 's'; G[11][15] = 'k'
S = [''.join(r) for r in G]
if __name__ == '__main__':
    print('\n'.join(S))
    os.chdir(ROOT)
    Z = 10
    fr = [(orig.frames(orig.tiles(9))[3], 'orig 9'), (grid(S, 24), 'Star Ranger v3')]
    im = Image.new('RGB', (16*Z + 24*Z + 40 + 120, 24*Z + 30), (74,110,60)); d = ImageDraw.Draw(im)
    x = 0
    for f, t in fr:
        paste(im, f, x, 24 + (24 - len(f)) * Z, Z); d.text((x + 4, 6), t, fill=(255,255,255)); x += len(f[0]) * Z + 20
    paste(im, fr[0][0], x, 24 + 16, 2); paste(im, fr[1][0], x + 44, 24, 2)
    im.save(ROOT + '/out/review/hero/star3.png')
