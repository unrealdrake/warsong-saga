import sys, os; sys.path.insert(0, '.'); _H = os.getcwd()
sys.path[:0] = ['../spr', '../../../tools', '../../../saga']
import orig
os.chdir(_H)
from draw import *
from PIL import Image, ImageDraw
L = '.ldsbcuyrgGmpnkw'
# Hierophant 101 v7: a huge mage in a cloak (ancestor 28 Bishop), big 24x24, the whole frame tall:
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
# cloak: trapezoid from broad shoulders (row 7) to the ground, sharp shoulder spikes
for y in range(6, 23):
    xl = 3 - (y - 6) // 6
    xr = 17 + (y - 6) // 8
    row = ''
    for x in range(xl, xr + 1):
        f = (x - xl) / max(1, xr - xl)
        c = 'm' if f < 0.2 else ('p' if f < 0.65 else 'n')
        row += c
    put(y, xl, 'k' + row[1:-1] + 'k')
# fold lines running down (black), longer lower
for x, y0 in ((6, 11), (9, 14), (15, 12)):
    for y in range(y0, 22): G[y][x] = 'k'
# open front: black-grey robe with a gold seam
for y in range(10, 22):
    put(y, 11, 'kddk'); G[y][12] = 'y'
# jagged hem: points with gold edge
put(22, 1, 'k' + 'y' * 19 + 'k')
for x in range(2, 21, 3):
    G[23][x] = 'k'
# shoulders: gold-rimmed spikes rising above the cloak line
put(5, 2, 'kyk'); put(4, 2, 'ky'); put(3, 2, 'y')
put(6, 2, 'kyyyk'); put(7, 3, 'kyyyk'[:4])
put(5, 16, 'kyk'); put(4, 17, 'yk'); put(3, 18, 'y')
put(6, 14, 'kyyyk')
put(7, 8, 'kyyyyk')                                                  # gold clasp collar
# raised near arm: purple sleeve up from the shoulder, hand holding a holy orb
for y in range(4, 9): put(y, 18, 'kpnk')
put(3, 18, 'kssk')
put(0, 18, ' yyy'); put(1, 17, 'ywwwy'); put(2, 17, 'ywwwy'); put(3, 18, 'kyyyk'[:5])
put(3, 18, 'ksssk')
for x, y in ((16, 0), (23, 1), (23, 4), (16, 3), (22, 0)): G[y][x] = '+'
G[0][20] = '*'
# head pixel for pixel
for y in range(6):
    for x, c in enumerate(O[y][2:12]):
        if c != '.': G[y + HY][x + HX] = c
S = [''.join(r) for r in G]
if __name__ == '__main__':
    print('\n'.join(S))
    os.chdir(ROOT)
    Z = 10
    fr = [(orig.frames(orig.tiles(28))[3], 16, 'orig 28'), (grid(S, 24), 24, 'Hierophant v7')]
    im = Image.new('RGB', (16 * Z + 24 * Z + 40 + 120, 24 * Z + 30), (74, 110, 60)); d = ImageDraw.Draw(im)
    x = 0
    for f, w, t in fr:
        paste(im, f, x, 24 + (24 - len(f)) * Z, Z); d.text((x + 4, 6), t, fill=(255, 255, 255)); x += w * Z + 20
    paste(im, fr[0][0], x, 24 + 16, 2); paste(im, fr[1][0], x + 40, 24, 2)
    im.save(ROOT + '/out/review/hero/hiero7.png')
