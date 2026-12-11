import sys, os, math; sys.path.insert(0, '.'); _H = os.getcwd()
sys.path[:0] = ['../spr', '../../../tools', '../../../saga']
import orig
os.chdir(_H)
from draw import *
from PIL import Image, ImageDraw
L = '.ldsbcuyrgGmpnkw'
# Hierophant 101 v13 (ancestor 28 Bishop), big 24x24; v12 "гора, бочка на колёсиках" ->
#  a narrow tall cloak with straight sides (one purple, 1px lit edge, shade edge, gold hem), no feet showing;
#  the white orb held out in front, resting in both hands cupped under it (purple sleeves reach forward);
#  discharges crackle out of it. head = orig 28 rows 0-5 cols 2-11 pixel for pixel.
O = [''.join(L[v] for v in r) for r in orig.frames(orig.tiles(28))[3]]
W = 24
G = [list('.' * W) for _ in range(W)]
def put(y, x, t):
    for i, c in enumerate(t):
        if c != ' ' and 0 <= x + i < W and 0 <= y < W: G[y][x + i] = c
HX, HY = 3, 0
for y in range(6, 23):
    xl = 4 - (y >= 18); xr = 12 + (y >= 18)
    put(y, xl, 'km' + 'p' * (xr - xl - 3) + 'nk')
put(22, 3, 'k' + 'y' * 9 + 'k')
# sleeves reaching forward under the orb, hands cupping it from below
put(12, 12, 'kpppk')
put(13, 12, 'kppnnnk')
put(14, 13, 'knnnk')
CX, CY, R = 17.5, 9.5, 3.8
for y in range(W):
    for x in range(W):
        dx, dy = x - CX, y - CY; r = math.hypot(dx, dy)
        if r <= R: G[y][x] = 'l' if (r > R - 1.3 and dx + dy > 1.8) else 'w'
        elif r <= R + 0.8 and G[y][x] not in '.': G[y][x] = 'k'
for y, x in ((7, 17), (8, 18), (9, 17), (10, 18), (10, 16), (11, 17)): G[y][x] = 'c'
put(13, 14, 'sk'); put(12, 14, 's'); put(13, 18, 'kssk'); put(12, 20, 's')
put(14, 18, 'kk')
for pts in (((4, 17), (3, 18), (2, 17), (1, 18), (0, 19)),
            ((6, 21), (5, 22), (5, 23), (4, 23)),
            ((10, 22), (11, 23), (10, 23)),
            ((14, 21), (15, 22), (16, 22), (17, 23))):
    for i, (y, x) in enumerate(pts):
        if G[y][x] == '.': G[y][x] = '*' if i == len(pts) - 1 else '+'
for y in range(6):
    for x, c in enumerate(O[y][2:12]):
        if c != '.': G[y + HY][x + HX] = c
for x in range(2, 16):
    if G[23][x] == '.': G[23][x] = '_'
S = [''.join(r) for r in G]
if __name__ == '__main__':
    print('\n'.join(S))
    os.chdir(ROOT)
    Z = 10
    fr = [(orig.frames(orig.tiles(28))[3], 16, 'orig 28'), (grid(S, 24), 24, 'Hierophant v13')]
    im = Image.new('RGB', (16 * Z + 24 * Z + 40 + 120, 24 * Z + 30), (74, 110, 60)); d = ImageDraw.Draw(im)
    x = 0
    for f, w, t in fr:
        paste(im, f, x, 24 + (24 - len(f)) * Z, Z); d.text((x + 4, 6), t, fill=(255, 255, 255)); x += w * Z + 20
    paste(im, fr[0][0], x, 24 + 16, 2); paste(im, fr[1][0], x + 40, 24, 2)
    im.save(ROOT + '/out/review/hero/hiero13.png')
