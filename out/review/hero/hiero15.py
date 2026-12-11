import sys, os, math; sys.path.insert(0, '.'); _H = os.getcwd()
sys.path[:0] = ['../spr', '../../../tools', '../../../saga']
import orig
os.chdir(_H)
from draw import *
from PIL import Image, ImageDraw
L = '.ldsbcuyrgGmpnkw'
# Hierophant 101 v15 (ancestor 28 Bishop), big 24x24, turned 45 degrees toward us like the Songkeeper:
#  head = orig 28 rows 0-5 cols 2-11 pixel for pixel; a tall narrow purple cloak open in front
#  (lit left panel m/p, shaded right panel n, gold-trimmed lapels, gold shoulder clasps and chain);
#  a dark-grey robe inside (l lit, d, black fold) with a gold centre stripe and gold belt;
#  the white orb held in front of the chest in both hands (one on each side, gold cuffs); discharges from it.
O = [''.join(L[v] for v in r) for r in orig.frames(orig.tiles(28))[3]]
W = 24
G = [list('.' * W) for _ in range(W)]
def put(y, x, t):
    for i, c in enumerate(t):
        if c != ' ' and 0 <= x + i < W and 0 <= y < W: G[y][x + i] = c
HX, HY = 4, 0
for y in range(6, 23):
    xl = 3 - (y >= 15) - (y >= 20); xr = 15 + (y >= 15) + (y >= 20)
    lap_l, lap_r = 6 - (y >= 17), 12 + (y >= 17)
    row = ''
    for x in range(xl, xr + 1):
        if x in (xl, xr): c = 'k'
        elif x == xl + 1: c = 'm'
        elif x < lap_l: c = 'p'
        elif x == lap_l or x == lap_r: c = 'y'                      # gold lapels
        elif x < lap_r:
            c = 'l' if x == lap_l + 1 else ('y' if x == 9 and y >= 16 else ('k' if x == lap_r - 1 else 'd'))
        else: c = 'n'
        row += c
    put(y, xl, row)
    if y >= 17: G[y][xl + 3] = 'k' if y >= 19 else G[y][xl + 3]   # fold on the lit cloak panel
# shoulders rounded, gold clasps joined by a chain under the collar
put(6, 3, '.k'); put(6, 14, 'k.')
put(7, 6, 'y'); put(7, 12, 'y')
put(6, 7, 'kyyyyk')
put(15, 7, 'kyywyyk'[:5]); put(15, 7, 'yyywy')                        # belt with a white buckle
put(22, 1, 'k' + 'y' * 17 + 'k')
# sleeves: from the shoulders down the cloak sides, gold cuffs, hands on the orb
put(8, 3, 'kppk'); put(9, 3, 'kppk'); put(10, 3, 'kppy'); put(11, 3, 'kkkys')
put(8, 13, 'knnk'); put(9, 13, 'knnk'); put(10, 13, 'ynnk'); put(11, 12, 'sykkk')
# orb in front of the chest
CX, CY, R = 9.5, 10.5, 3.3
for y in range(W):
    for x in range(W):
        dx, dy = x - CX, y - CY; r = math.hypot(dx, dy)
        if r <= R: G[y][x] = 'l' if (r > R - 1.2 and dx + dy > 1.6) else 'w'
        elif r <= R + 0.8 and G[y][x] not in '.s': G[y][x] = 'k'
for y, x in ((8, 9), (9, 10), (10, 9), (11, 10), (11, 8), (12, 9)): G[y][x] = 'c'
put(10, 5, 's'); put(11, 5, 's'); put(10, 14, 's'); put(11, 13, 's')
# discharges out of the orb
for pts in (((6, 13), (5, 14), (4, 15), (3, 15), (2, 16)),
            ((9, 17), (8, 18), (8, 19), (7, 20)),
            ((12, 17), (13, 18), (12, 19), (13, 20), (13, 21)),
            ((5, 3), (4, 2), (3, 2), (2, 1))):
    for i, (y, x) in enumerate(pts):
        if G[y][x] == '.': G[y][x] = '*' if i == len(pts) - 1 else '+'
for y in range(6):
    for x, c in enumerate(O[y][2:12]):
        if c != '.': G[y + HY][x + HX] = c
for x in range(1, 20):
    if G[23][x] == '.': G[23][x] = '_'
S = [''.join(r) for r in G]
if __name__ == '__main__':
    print('\n'.join(S))
    os.chdir(ROOT)
    Z = 10
    fr = [(orig.frames(orig.tiles(28))[3], 16, 'orig 28'), (grid(S, 24), 24, 'Hierophant v15')]
    im = Image.new('RGB', (16 * Z + 24 * Z + 40 + 120, 24 * Z + 30), (74, 110, 60)); d = ImageDraw.Draw(im)
    x = 0
    for f, w, t in fr:
        paste(im, f, x, 24 + (24 - len(f)) * Z, Z); d.text((x + 4, 6), t, fill=(255, 255, 255)); x += w * Z + 20
    paste(im, fr[0][0], x, 24 + 16, 2); paste(im, fr[1][0], x + 40, 24, 2)
    im.save(ROOT + '/out/review/hero/hiero15.png')
