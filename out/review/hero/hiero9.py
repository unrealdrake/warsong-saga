import sys, os; sys.path.insert(0, '.'); _H = os.getcwd()
sys.path[:0] = ['../spr', '../../../tools', '../../../saga']
import orig
os.chdir(_H)
from draw import *
from PIL import Image, ImageDraw
L = '.ldsbcuyrgGmpnkw'
# Hierophant 101 v9: a huge mage in a cloak (ancestor 28 Bishop), big 24x24, the whole frame tall:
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
# high stiff collar behind the head (purple panel, gold rim)
put(1, 2, 'y'); put(2, 2, 'yk'); put(3, 2, 'ymk'); put(4, 2, 'ympk'); put(5, 2, 'ympk'); put(6, 2, 'ympk')
# cloak: a tall bell from broad shoulders (row 7) to the ground
EDGE = {}
for y in range(7, 23):
    t = (y - 7) / 15
    xl = round(2 - 2 * t)
    xr = round(18 + 3 * t)
    EDGE[y] = (xl, xr)
    row = ''
    for x in range(xl + 1, xr):
        row += 'm' if x == xl + 1 else ('p' if x < 9 else 'n')
    put(y, xl, 'k' + row + 'k')
# fold lines fanning out downward
for y in range(12, 22):
    t = (y - 12) / 9
    G[y][round(5 - 1 * t)] = 'n'
# open front widening downward: gold trim on both edges, black robe inside with a grey lit fold
for y in range(10, 22):
    t = (y - 10) / 11
    a0 = round(10 - 1 * t); a1 = round(12 + 3 * t)
    G[y][a0] = 'y'
    for x in range(a0 + 1, a1): G[y][x] = 'l' if x == a0 + 1 else ('k' if (x == a1 - 1 and a1 - a0 > 3) else 'd')
    G[y][a1] = 'y'
    if a1 + 1 < EDGE[y][1]: G[y][a1 + 1] = 'p'                    # lit edge of the far cloak panel
put(22, EDGE[22][0], 'k' + 'y' * (EDGE[22][1] - EDGE[22][0] - 1) + 'k')
for x in range(0, 23):
    if G[23][x] == '.': G[23][x] = '_'
put(7, 6, 'kyyyyyyk')                                                # gold clasp collar
# raised near arm: bell sleeve rising to the right, hand under a big orb of holy light
put(4, 18, 'kssk')
put(5, 17, 'kpnnk')
put(6, 16, 'kppnk')
put(7, 15, 'kpppnk')
put(0, 19, 'yyy'); put(1, 18, 'ywwwy'); put(2, 18, 'ywwwy'); put(3, 19, 'yyy')
for x, y in ((17, 0), (23, 1), (23, 3), (17, 3), (22, 0), (21, 4)): G[y][x] = '+'
G[0][18] = '*'; G[0][22] = '*'
# head pixel for pixel
for y in range(6):
    for x, c in enumerate(O[y][2:12]):
        if c != '.': G[y + HY][x + HX] = c
S = [''.join(r) for r in G]
if __name__ == '__main__':
    print('\n'.join(S))
    os.chdir(ROOT)
    Z = 10
    fr = [(orig.frames(orig.tiles(28))[3], 16, 'orig 28'), (grid(S, 24), 24, 'Hierophant v9')]
    im = Image.new('RGB', (16 * Z + 24 * Z + 40 + 120, 24 * Z + 30), (74, 110, 60)); d = ImageDraw.Draw(im)
    x = 0
    for f, w, t in fr:
        paste(im, f, x, 24 + (24 - len(f)) * Z, Z); d.text((x + 4, 6), t, fill=(255, 255, 255)); x += w * Z + 20
    paste(im, fr[0][0], x, 24 + 16, 2); paste(im, fr[1][0], x + 40, 24, 2)
    im.save(ROOT + '/out/review/hero/hiero9.png')
