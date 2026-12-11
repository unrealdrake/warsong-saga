import sys, os; sys.path.insert(0, '.'); _H = os.getcwd()
sys.path[:0] = ['../spr', '../../../tools', '../../../saga']
import orig
os.chdir(_H)
from draw import *
from PIL import Image, ImageDraw
L = '.ldsbcuyrgGmpnkw'
# Hierophant 101 v8: a huge mage in a cloak (ancestor 28 Bishop), big 24x24, the whole frame tall:
#  head = orig 28 rows 0-5 cols 2-11 pixel for pixel at the very top; broad angular shoulders with gold-tipped spikes;
#  a vast purple cloak to the ground (m lit, p, n shade, black fold lines), a jagged pointed hem with gold edging;
#  the front opens on a black robe with a gold seam; the near hand raised high holding a white-gold orb of holy light.
O = [''.join(L[v] for v in r) for r in orig.frames(orig.tiles(28))[3]]
W = 24
G = [list('.' * W) for _ in range(W)]
def put(y, x, t):
    for i, c in enumerate(t):
        if c != ' ' and 0 <= x + i < W and 0 <= y < W: G[y][x + i] = c
HX, HY = 5, 1
# cloak: a tall bell from broad shoulders (row 6) to the ground, flaring out behind (left) and in front (right)
EDGE = {}
for y in range(6, 23):
    t = (y - 6) / 16
    xl = round(3 - 3 * t)
    xr = round(17 + 3 * t)
    EDGE[y] = (xl, xr)
    row = ''
    for x in range(xl + 1, xr):
        f = (x - xl) / (xr - xl)
        row += 'm' if x == xl + 1 else ('p' if f < 0.62 else 'n')
    put(y, xl, 'k' + row + 'k')
# single fold lines (dark), fanning out downward
for y in range(11, 22):
    t = (y - 11) / 10
    G[y][round(6 - 2 * t)] = 'n'
    G[y][round(14 + 2 * t)] = 'k'
# open front: black-grey robe with a gold seam
for y in range(12, 22):
    G[y][10] = 'k'; G[y][11] = 'd'; G[y][12] = 'y'; G[y][13] = 'k'
put(22, EDGE[22][0], 'k' + 'y' * (EDGE[22][1] - EDGE[22][0] - 1) + 'k')
put(21, EDGE[21][0], 'k'); 
for x in range(0, 23):
    if G[23][x] == '.': G[23][x] = '_'
# shoulders: gold-rimmed spikes rising above the cloak line
put(3, 2, 'y'); put(4, 2, 'ky'); put(5, 2, 'kyk'); put(6, 2, 'kyyyk')
put(7, 7, 'kyyyyyk')                                                 # gold clasp collar
# raised near arm: a wide bell sleeve up from the shoulder (p lit, n shade), hand holding a holy orb
put(6, 14, 'kyyyyk')
put(5, 15, 'kpppnk'); put(4, 16, 'kppnk'); put(3, 17, 'kpnk')
put(7, 15, 'kpppnk')
put(2, 18, 'kss')
put(0, 18, 'kyyk'); put(0, 19, 'yy'); put(1, 18, 'ywwy')
put(0, 18, '.yy'); put(1, 17, 'kywwy'); put(2, 17, 'kyss'); 
for x, y in ((16, 0), (22, 1), (21, 3), (17, 1), (22, 0), (15, 2)): G[y][x] = '+'
G[0][21] = '*'
# head pixel for pixel
for y in range(6):
    for x, c in enumerate(O[y][2:12]):
        if c != '.': G[y + HY][x + HX] = c
S = [''.join(r) for r in G]
if __name__ == '__main__':
    print('\n'.join(S))
    os.chdir(ROOT)
    Z = 10
    fr = [(orig.frames(orig.tiles(28))[3], 16, 'orig 28'), (grid(S, 24), 24, 'Hierophant v8')]
    im = Image.new('RGB', (16 * Z + 24 * Z + 40 + 120, 24 * Z + 30), (74, 110, 60)); d = ImageDraw.Draw(im)
    x = 0
    for f, w, t in fr:
        paste(im, f, x, 24 + (24 - len(f)) * Z, Z); d.text((x + 4, 6), t, fill=(255, 255, 255)); x += w * Z + 20
    paste(im, fr[0][0], x, 24 + 16, 2); paste(im, fr[1][0], x + 40, 24, 2)
    im.save(ROOT + '/out/review/hero/hiero8.png')
