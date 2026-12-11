import sys, os; sys.path.insert(0, '.'); _H = os.getcwd()
sys.path[:0] = ['../spr', '../../../tools', '../../../saga']
import orig
os.chdir(_H)
from draw import *
from PIL import Image, ImageDraw
# Revenant 104 v8 = E1 redrawn from scratch, every part placed by hand (v5-v7 too dark and blocky), facing right:
#  black iron great helm (w glint, l lit upper left, d, black lines), visor slit with one red eye, breathing holes;
#  two long bone horns (w lit / l / d base); a spiked blood-red collar behind; a big rounded pauldron (w/l/d) with
#  a dull gold rim; steel chest, gold belt with a white buckle, a red tabard between plate thighs; plate legs;
#  a wide blood-red cape (r, b shade by the body, one fold) with a ragged hem; iron gauntlet on a thin black staff
#  topped by a small horned skull with red eye sockets.
W = 24
G = [list('.' * W) for _ in range(W)]
def put(y, x, t):
    for i, c in enumerate(t):
        if c != ' ' and 0 <= x + i < W and 0 <= y < W: G[y][x + i] = c
# cape
for y in range(8, 22):
    xl = max(0, 4 - (y - 8) // 3)
    put(y, xl, 'k' + 'r' * (7 - xl - 2) + 'b')
    if y >= 13: G[y][xl + 2] = 'b'
for x, h in ((0, 23), (1, 22), (2, 22), (3, 23), (4, 22), (5, 22), (6, 23)):
    for y in range(22, h + 1): G[y][x] = 'r' if y < h else 'k'
for x in (0, 3, 6): G[22][x] = 'b'
# collar behind the helm
put(4, 4, 'k'); put(5, 3, 'kr'); put(6, 3, 'krr'); put(7, 2, 'krrb')
# legs and tabard
for y in range(14, 17): put(y, 7, 'kwllddk')
put(17, 7, 'kyyywyk')
for y in range(18, 22): put(y, 7, 'kllkrbk')
put(18, 13, 'kldk'); put(19, 13, 'kldk'); put(20, 13, 'kldk'); put(21, 13, 'kldk')
put(22, 6, 'kddk'); put(22, 12, 'kwllldk')
put(23, 6, 'kkkk'); put(23, 12, 'kkkkkkk')
# pauldron
put(9, 5, 'kw')
put(10, 5, 'kwlllldk')
put(11, 4, 'kwllllllddk')
put(12, 4, 'klllldddddk')
put(13, 5, 'kyyyyyyyyk')
# forearm forward, gauntlet on the staff
put(13, 14, 'kk'); put(14, 13, 'kwllllk'); put(15, 14, 'kdddddk')
# staff
for y in range(5, 23): G[y][20] = 'd'
put(14, 19, 'klk'); put(15, 19, 'kdk'); put(23, 19, 'kkk')
# horned skull
G[0][17] = 'w'; G[0][23] = 'w'; G[1][17] = 'l'; G[1][23] = 'l'
put(1, 18, 'kwwwk'); put(2, 18, 'wrwrw'); put(3, 18, 'kwlwk'); put(4, 19, 'wkw')
# helm
put(3, 8, 'kkkkk')
put(4, 7, 'kwllldk')
put(5, 6, 'kwlllddk')
put(6, 6, 'klllddddk')
put(7, 6, 'kldkkkkrk')
put(8, 6, 'klldddddk')
put(9, 7, 'kdkdkdk')
put(10, 8, 'kkkkk')
# horns
for x, y, c in ((3, 0, 'w'), (3, 1, 'l'), (4, 1, 'w'), (4, 2, 'l'), (5, 2, 'w'), (5, 3, 'd'), (6, 3, 'l'), (7, 3, 'k'),
                (6, 4, 'd'),
                (14, 0, 'w'), (13, 1, 'w'), (14, 1, 'l'), (12, 2, 'w'), (13, 2, 'l'), (12, 3, 'l'), (13, 3, 'd'),
                (13, 4, 'd')):
    G[y][x] = c
for x in range(0, 22):
    if G[23][x] == '.': G[23][x] = '_'
S = [''.join(r) for r in G]
if __name__ == '__main__':
    print('\n'.join(S))
    os.chdir(ROOT)
    Z = 10
    im = Image.new('RGB', (24 * Z + 200, 24 * Z + 30), (74, 110, 60)); d = ImageDraw.Draw(im)
    d.text((4, 6), 'Revenant v8', fill=(255, 255, 255))
    paste(im, grid(S, 24), 0, 24, Z)
    paste(im, grid(S, 24), 24 * Z + 40, 24, 2)
    paste(im, grid(S, 24), 24 * Z + 40, 24 + 60, 4)
    im.save(ROOT + '/out/review/hero/rev8.png')
