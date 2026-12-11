import sys, os, math; sys.path.insert(0, '.'); _H = os.getcwd()
sys.path[:0] = ['../spr', '../../../tools', '../../../saga']
import orig
os.chdir(_H)
from draw import *
from PIL import Image, ImageDraw
L = '.ldsbcuyrgGmpnkw'
# Hierophant 101 v10 (ancestor 28 Bishop), big 24x24: a slim tall mage in a purple cloak
#  (v9 "жирное непонятное" -> narrow silhouette) holding a big white orb in both hands, discharges crackling out of it.
#  head = orig 28 rows 0-5 cols 2-11 pixel for pixel; cloak m lit edge, p, n shade, one fold, gold hem and front trim.
O = [''.join(L[v] for v in r) for r in orig.frames(orig.tiles(28))[3]]
W = 24
G = [list('.' * W) for _ in range(W)]
def put(y, x, t):
    for i, c in enumerate(t):
        if c != ' ' and 0 <= x + i < W and 0 <= y < W: G[y][x + i] = c
HX, HY = 3, 2
# cloak: narrow, slightly widening to the ground
for y in range(8, 23):
    t = (y - 8) / 14
    xl = round(3 - 2 * t); xr = round(13 + 2 * t)
    row = 'k' + 'm' + 'p' * (xr - xl - 4) + 'nn' + 'k'
    put(y, xl, row)
    if y >= 13: G[y][xl + 4] = 'n'                                   # fold
    G[y][xr - 4] = 'y'                                               # gold front trim
    if y >= 15: G[y][xr - 3] = 'd'                                   # robe glimpsed in the opening
put(22, 1, 'k' + 'y' * 14 + 'k')
put(8, 5, 'kyyyyyk')                                                 # gold collar
# arms forward to the orb: purple sleeves, hands on the orb
put(10, 10, 'kmpppss')
put(11, 10, 'kppnnss')
put(12, 11, 'knnnk')
# big white orb: white, light-grey shade lower right, black outline by auto
CX, CY, R = 19.0, 11.5, 3.9
for y in range(W):
    for x in range(W):
        dx, dy = x - CX, y - CY
        r = math.hypot(dx, dy)
        if r <= R and x >= 16:
            G[y][x] = 'l' if (r > R - 1.3 and dx + dy > 1.5) else 'w'
# lightning crackling inside the orb
for y, x in ((9, 19), (10, 20), (11, 19), (12, 20), (12, 18), (13, 19)): G[y][x] = 'c'
# discharges: jagged arcs leaving the orb (glow '+', white tips '*', no outline)
for pts in (((7, 19), (6, 18), (5, 19), (4, 19), (3, 18)),
            ((9, 23), (8, 23), (7, 22)),
            ((15, 21), (16, 22), (17, 22), (18, 23)),
            ((15, 17), (16, 17), (17, 16), (18, 16))):
    for i, (y, x) in enumerate(pts):
        G[y][x] = '*' if i == len(pts) - 1 else '+'
# head pixel for pixel
for y in range(6):
    for x, c in enumerate(O[y][2:12]):
        if c != '.': G[y + HY][x + HX] = c
put(23, 9, 'kddk')
for x in range(1, 16):
    if G[23][x] == '.': G[23][x] = '_'
S = [''.join(r) for r in G]
if __name__ == '__main__':
    print('\n'.join(S))
    os.chdir(ROOT)
    Z = 10
    fr = [(orig.frames(orig.tiles(28))[3], 16, 'orig 28'), (grid(S, 24), 24, 'Hierophant v10')]
    im = Image.new('RGB', (16 * Z + 24 * Z + 40 + 120, 24 * Z + 30), (74, 110, 60)); d = ImageDraw.Draw(im)
    x = 0
    for f, w, t in fr:
        paste(im, f, x, 24 + (24 - len(f)) * Z, Z); d.text((x + 4, 6), t, fill=(255, 255, 255)); x += w * Z + 20
    paste(im, fr[0][0], x, 24 + 16, 2); paste(im, fr[1][0], x + 40, 24, 2)
    im.save(ROOT + '/out/review/hero/hiero10.png')
