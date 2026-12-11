import sys, os, math; sys.path.insert(0, '.'); _H = os.getcwd()
sys.path[:0] = ['../spr', '../../../tools', '../../../saga']
import orig
os.chdir(_H)
from draw import *
from PIL import Image, ImageDraw
L = '.ldsbcuyrgGmpnkw'
# Hierophant 101 v12 (ancestor 28 Bishop), big 24x24, 3/4 toward us; v11 "скомканный" -> clean big shapes:
#  one-colour purple cloak (p) with only a 1px lit edge (m), a shade edge (n) and a gold hem; no trims, no folds;
#  a big white orb in front of the chest, the near hand on its right, the far hand under it; discharges.
O = [''.join(L[v] for v in r) for r in orig.frames(orig.tiles(28))[3]]
W = 24
G = [list('.' * W) for _ in range(W)]
def put(y, x, t):
    for i, c in enumerate(t):
        if c != ' ' and 0 <= x + i < W and 0 <= y < W: G[y][x + i] = c
HX, HY = 4, 1
for y in range(7, 23):
    t = (y - 7) / 15
    xl = round(4 - 2 * t); xr = round(16 + 2 * t)
    put(y, xl, 'km' + 'p' * (xr - xl - 3) + 'nk')
put(22, 2, 'k' + 'y' * 16 + 'k')
# near sleeve: a purple bulge from the right shoulder down to the orb's right side
put(7, 16, 'kpk'); put(8, 17, 'kpnk'); put(9, 18, 'kpnk'); put(10, 19, 'kpk')
# orb
CX, CY, R = 14.5, 12.5, 4.3
for y in range(W):
    for x in range(W):
        dx, dy = x - CX, y - CY; r = math.hypot(dx, dy)
        if r <= R: G[y][x] = 'l' if (r > R - 1.3 and dx + dy > 1.8) else 'w'
        elif r <= R + 0.8 and G[y][x] != '.': G[y][x] = 'k'
for y, x in ((10, 14), (11, 15), (12, 14), (13, 15), (13, 13), (14, 14)): G[y][x] = 'c'
# hands: near on the right side, far under the orb
put(11, 19, 'sk'); put(12, 19, 'sk'); put(13, 19, 'k')
put(17, 11, 'ksssk')
# discharges
for pts in (((7, 15), (6, 16), (5, 15), (4, 16), (3, 17)),
            ((9, 20), (8, 21), (8, 22), (7, 23)),
            ((14, 20), (15, 21), (14, 22), (15, 23)),
            ((17, 18), (18, 19), (19, 19), (20, 20))):
    for i, (y, x) in enumerate(pts):
        if G[y][x] == '.': G[y][x] = '*' if i == len(pts) - 1 else '+'
for y in range(6):
    for x, c in enumerate(O[y][2:12]):
        if c != '.': G[y + HY][x + HX] = c
put(23, 7, 'kdk'); put(23, 12, 'kddk')
for x in range(1, 20):
    if G[23][x] == '.': G[23][x] = '_'
S = [''.join(r) for r in G]
if __name__ == '__main__':
    print('\n'.join(S))
    os.chdir(ROOT)
    Z = 10
    fr = [(orig.frames(orig.tiles(28))[3], 16, 'orig 28'), (grid(S, 24), 24, 'Hierophant v12')]
    im = Image.new('RGB', (16 * Z + 24 * Z + 40 + 120, 24 * Z + 30), (74, 110, 60)); d = ImageDraw.Draw(im)
    x = 0
    for f, w, t in fr:
        paste(im, f, x, 24 + (24 - len(f)) * Z, Z); d.text((x + 4, 6), t, fill=(255, 255, 255)); x += w * Z + 20
    paste(im, fr[0][0], x, 24 + 16, 2); paste(im, fr[1][0], x + 40, 24, 2)
    im.save(ROOT + '/out/review/hero/hiero12.png')
