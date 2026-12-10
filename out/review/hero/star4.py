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
# the star tilted like an X (user: "слегка в наклоне"): four 2px blades round a gold hub, lit upper-left
STAR = {(18, 9): 'y', (19, 9): 'y', (18, 10): 'y', (19, 10): 'b'}
for (bx, by), cols, tip in (((16, 7), 'wwwl', (15, 6)), ((20, 7), 'wlld', (22, 6)), ((16, 11), 'lldd', (15, 13)),
                            ((20, 11), 'lddd', (22, 13))):
    for i, (dx, dy) in enumerate(((0, 0), (1, 0), (0, 1), (1, 1))): STAR[(bx + dx, by + dy)] = cols[i]
    STAR[tip] = cols[0]
for y in range(4, 15):
    for x in range(15, 24):
        if not (x == 15 and y > 10): G[y][x] = '.'
for (x, y), c in STAR.items(): G[y][x] = c
G[10][15] = 'd'; G[10][16] = 'd'; G[9][17] = 's'; G[10][17] = 's'; G[11][15] = 'k'
# black costume (user): cloak and jerkin recoloured from my own v3 parts - lit edge d, body n (near-black navy),
# folds k; the hood/head stays the ancestor's
MAP = {'l': 'l', 'd': 'd', 's': 'l', 'b': 'd'}
MAP2 = {'l': 'd', 'd': 'k', 's': 'd', 'b': 'k'}
for y in range(7, 24):
    for x in range(0, 24):
        if x >= 15 and y < 14: continue                 # the star and the arm
        if G[y][x] in MAP2 and not (y == 10 and x in (16, 17)): G[y][x] = MAP2[G[y][x]]
for y, x, c in ((18, 16, 'w'),): G[y][x] = 'l'           # the boot's knee glint stays a glint
S = [''.join(r) for r in G]
if __name__ == '__main__':
    print('\n'.join(S))
    os.chdir(ROOT)
    Z = 10
    import star3
    fr = [(grid(star3.S, 24), 'v3'), (grid(S, 24), 'Star Ranger v4')]
    im = Image.new('RGB', (24*Z*2 + 40 + 120, 24*Z + 30), (74,110,60)); d = ImageDraw.Draw(im)
    x = 0
    for f, t in fr:
        paste(im, f, x, 24 + (24 - len(f)) * Z, Z); d.text((x + 4, 6), t, fill=(255,255,255)); x += len(f[0]) * Z + 20
    paste(im, fr[0][0], x, 24, 2); paste(im, fr[1][0], x + 44, 24, 2)
    im.save(ROOT + '/out/review/hero/star4.png')
