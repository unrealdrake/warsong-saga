import sys, os, math; sys.path.insert(0, '.'); _H = os.getcwd()
sys.path[:0] = ['../spr', '../../../tools', '../../../saga']
import orig
os.chdir(_H)
from draw import *
from PIL import Image, ImageDraw
L = '.ldsbcuyrgGmpnkw'
# Hierophant 101 v14 (ancestor 28 Bishop), big 24x24; v12 "гора, бочка на колёсиках" ->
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
# cloak: shoulders a little wider than the head, gentle taper outward to the hem
for y in range(6, 23):
    t = (y - 6) / 16
    xl = round(3 - 1.4 * t); xr = round(13 + 1.4 * t)
    put(y, xl, 'km' + 'p' * (xr - xl - 4) + 'nnk')
for y in range(15, 22): G[y][7] = 'n'                               # one soft fold
put(22, 1, 'k' + 'y' * 13 + 'k')
# near arm: sleeve from the shoulder down to the elbow, forearm forward (black line separates it from the cloak)
put(8, 9, 'kpk'); put(9, 9, 'kppk'); put(10, 9, 'kpppk')
put(11, 9, 'kpppppk'); put(12, 9, 'knnnnnk'); put(13, 10, 'kkkkk')
# orb resting on the hand
CX, CY, R = 17.5, 8.5, 3.6
for y in range(W):
    for x in range(W):
        dx, dy = x - CX, y - CY; r = math.hypot(dx, dy)
        if r <= R: G[y][x] = 'l' if (r > R - 1.3 and dx + dy > 1.8) else 'w'
        elif r <= R + 0.8 and G[y][x] not in '.': G[y][x] = 'k'
for y, x in ((6, 17), (7, 18), (8, 17), (9, 18), (9, 16), (10, 17)): G[y][x] = 'c'
put(11, 15, 'sss'); put(12, 15, 'ssk'); put(12, 18, 'k'); put(11, 19, 's')    # palm under the orb, fingertips at its side
for pts in (((4, 17), (3, 18), (2, 17), (1, 18), (0, 19)),
            ((5, 21), (4, 22), (4, 23), (3, 23)),
            ((9, 22), (10, 23), (9, 23)),
            ((12, 20), (13, 21), (14, 21), (15, 22), (16, 22))):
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
    fr = [(orig.frames(orig.tiles(28))[3], 16, 'orig 28'), (grid(S, 24), 24, 'Hierophant v14')]
    im = Image.new('RGB', (16 * Z + 24 * Z + 40 + 120, 24 * Z + 30), (74, 110, 60)); d = ImageDraw.Draw(im)
    x = 0
    for f, w, t in fr:
        paste(im, f, x, 24 + (24 - len(f)) * Z, Z); d.text((x + 4, 6), t, fill=(255, 255, 255)); x += w * Z + 20
    paste(im, fr[0][0], x, 24 + 16, 2); paste(im, fr[1][0], x + 40, 24, 2)
    im.save(ROOT + '/out/review/hero/hiero14.png')
