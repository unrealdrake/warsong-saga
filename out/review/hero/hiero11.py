import sys, os, math; sys.path.insert(0, '.'); _H = os.getcwd()
sys.path[:0] = ['../spr', '../../../tools', '../../../saga']
import orig
os.chdir(_H)
from draw import *
from PIL import Image, ImageDraw
L = '.ldsbcuyrgGmpnkw'
# Hierophant 101 v11 (ancestor 28 Bishop), big 24x24: the slim mage turned 3/4 toward us (45 degrees),
#  holding the big white orb in front of his chest with both hands (near hand on its right, far hand under it);
#  discharges crackle out of the orb. head = orig 28 rows 0-5 cols 2-11 pixel for pixel.
O = [''.join(L[v] for v in r) for r in orig.frames(orig.tiles(28))[3]]
W = 24
G = [list('.' * W) for _ in range(W)]
def put(y, x, t):
    for i, c in enumerate(t):
        if c != ' ' and 0 <= x + i < W and 0 <= y < W: G[y][x + i] = c
HX, HY = 4, 1
# cloak in 3/4: lit left panel (m edge, p), front opening with gold trims at the middle, shaded right panel (n)
for y in range(7, 23):
    t = (y - 7) / 15
    xl = round(4 - 2 * t); xr = round(17 + 2 * t)
    mid = round(10 + 0.5 * t)                                      # front opening, a little right of centre
    row = []
    for x in range(xl, xr + 1):
        if x in (xl, xr): c = 'k'
        elif x == xl + 1: c = 'm'
        elif x < mid: c = 'p'
        elif x == mid: c = 'y'
        elif x == mid + 1: c = 'd'
        elif x == mid + 2: c = 'y'
        elif x == mid + 3: c = 'p'
        else: c = 'n'
        row.append(c)
    put(y, xl, ''.join(row))
    if y >= 15: G[y][xl + 4] = 'n'                                 # fold on the lit panel
    if y >= 17: G[y][xr - 2] = 'k'                                 # fold on the shaded panel
put(22, 2, 'k' + 'y' * 17 + 'k')
put(7, 7, 'kyyyyyyk')                                              # gold collar
# the orb in front of the chest, a thin black ring between it and the body
CX, CY, R = 14.5, 11.5, 3.8
for y in range(W):
    for x in range(W):
        dx, dy = x - CX, y - CY; r = math.hypot(dx, dy)
        if r <= R: G[y][x] = 'l' if (r > R - 1.3 and dx + dy > 1.5) else 'w'
        elif r <= R + 0.75 and G[y][x] != '.': G[y][x] = 'k'
# far arm: sleeve from the left shoulder across the body, hand cupping the orb from below
put(14, 7, 'kpppk'); put(15, 8, 'kppps'); put(16, 10, 'ksssssk')
# near arm: sleeve from the right shoulder down the orb's right side, hand on it
put(7, 17, 'kpk'); put(8, 18, 'kpnk'); put(9, 18, 'kpnk'); put(10, 18, 'kpk')
put(11, 18, 'sk'); put(12, 18, 'sk')
# lightning inside the orb
for y, x in ((9, 14), (10, 15), (11, 14), (12, 15), (12, 13), (13, 14)): G[y][x] = 'c'
# discharges: jagged arcs leaving the orb (glow '+', white tips '*', no outline)
for pts in (((6, 15), (5, 16), (4, 15), (3, 16), (2, 17)),
            ((8, 19), (7, 20), (7, 21), (6, 22)),
            ((11, 21), (12, 22), (11, 23)),
            ((15, 19), (16, 20), (17, 20), (18, 21))):
    for i, (y, x) in enumerate(pts):
        if G[y][x] == '.': G[y][x] = '*' if i == len(pts) - 1 else '+'
# head pixel for pixel
for y in range(6):
    for x, c in enumerate(O[y][2:12]):
        if c != '.': G[y + HY][x + HX] = c
# feet, shadow
put(23, 7, 'kdk'); put(23, 12, 'kddk')
for x in range(1, 21):
    if G[23][x] == '.': G[23][x] = '_'
S = [''.join(r) for r in G]
if __name__ == '__main__':
    print('\n'.join(S))
    os.chdir(ROOT)
    Z = 10
    fr = [(orig.frames(orig.tiles(28))[3], 16, 'orig 28'), (grid(S, 24), 24, 'Hierophant v11')]
    im = Image.new('RGB', (16 * Z + 24 * Z + 40 + 120, 24 * Z + 30), (74, 110, 60)); d = ImageDraw.Draw(im)
    x = 0
    for f, w, t in fr:
        paste(im, f, x, 24 + (24 - len(f)) * Z, Z); d.text((x + 4, 6), t, fill=(255, 255, 255)); x += w * Z + 20
    paste(im, fr[0][0], x, 24 + 16, 2); paste(im, fr[1][0], x + 40, 24, 2)
    im.save(ROOT + '/out/review/hero/hiero11.png')
