import sys, os; sys.path.insert(0, '.'); _H = os.getcwd()
sys.path[:0] = ['../spr', '../../../tools', '../../../saga']
import orig
os.chdir(_H)
from draw import *
from PIL import Image, ImageDraw
# Revenant 104 v7 = E1 worked up by hand ("1-ый прикольно, дальше дорабатывай серьёзно"), big 24x24, facing right:
#  long bone horns (w lit, l, d at the base) curving off a black iron great helm (l lit upper left, d, black),
#  a visor slit with one red eye, breathing holes; a spiked collar of the blood-red cape rising behind the helm;
#  a spiked iron pauldron with a dull gold rim; black plate (l / d / black lines), gold belt; plate legs;
#  blood-red cape (r lit edge, b, black folds) with a ragged hem; an iron gauntlet on a black staff (l / d)
#  crowned with a small horned skull with red eye sockets.
W = 24
G = [list('.' * W) for _ in range(W)]
def put(y, x, t):
    for i, c in enumerate(t):
        if c != ' ' and 0 <= x + i < W and 0 <= y < W: G[y][x + i] = c
# cape behind: from the shoulders, flaring back wide, blood red (r lit, b), one fold, ragged hem
for y in range(9, 22):
    x0 = max(0, 5 - (y - 9) // 2)
    n = 7 - x0 - 1
    put(y, x0, 'k' + 'r' * max(1, n - 2) + 'b' * min(2, n - 1) + 'k')
for y in range(14, 21): G[y][3 - (y - 14) // 3] = 'b'
for x, h in ((0, 22), (1, 21), (2, 23), (3, 22), (4, 21), (5, 23), (6, 22)):
    for y in range(21, h + 1): put(y, x, 'b' if y < h else 'k')
# spiked collar rising behind the helm
put(3, 4, 'k'); put(4, 4, 'kr'); put(5, 3, 'krb'); put(6, 3, 'krb'); put(7, 3, 'krbk'); put(8, 3, 'krbbk')
# plate body with a dark-red tabard down the front
for y in range(13, 17): put(y, 7, 'kwlldk')
put(17, 7, 'kyyywyk')
for y in range(18, 22): put(y, 7, 'kllkrbk')
put(20, 7, 'kdk'); put(21, 7, 'kdk')
put(18, 13, 'kldk'); put(19, 13, 'kldk'); put(20, 13, 'kldk'); put(21, 13, 'kllk')
put(22, 6, 'kddk'); put(22, 12, 'klllldk')
put(23, 6, 'kkkk'); put(23, 12, 'kkkkkkk')
# pauldron: spikes, steel in 3 tones, a dull gold rim
put(9, 8, 'kl'); put(9, 11, 'kl')
put(10, 6, 'kklkklk')
put(11, 6, 'kwllllldk')
put(12, 6, 'kllddddddk')
put(13, 7, 'kyyyyyyyk')
# arm forward: iron vambrace, gauntlet on the staff
put(13, 14, 'kldk'); put(14, 14, 'klllldk'); put(15, 15, 'kddddk')
# staff
for y in range(5, 23): put(y, 19, 'd')
put(14, 18, 'klk'); put(15, 18, 'kdk')
put(23, 19, 'kk')
# horned skull on the staff
put(0, 17, 'w'); put(0, 23, 'w'); put(1, 17, 'l'); put(1, 23, 'l')
put(1, 18, 'kwwwk'); put(2, 18, 'wrwrw'); put(2, 17, 'k'); put(2, 23, 'k')
put(3, 18, 'kwlwk'); put(4, 18, 'kwkwk'); put(5, 19, 'kk')
# helm
put(3, 8, 'kkkkk')
put(4, 7, 'kwlllddk')
put(5, 6, 'kwllllddk')
put(6, 6, 'kwllldddk')
put(7, 6, 'kldkkkkrrk')
put(8, 6, 'kllddddk')
put(9, 7, 'kdkdkk')
put(10, 13, '')
# horns: back horn up-left, front horn up-right
for x, y, c in ((2, 0, 'w'), (2, 1, 'w'), (3, 1, 'l'), (3, 2, 'w'), (4, 2, 'l'), (4, 3, 'w'), (5, 3, 'l'), (6, 3, 'd'),
                (7, 3, 'd'),
                (15, 0, 'w'), (15, 1, 'w'), (14, 1, 'l'), (14, 2, 'w'), (13, 2, 'l'), (13, 3, 'w'), (12, 3, 'd'),
                (14, 3, 'l')):
    G[y][x] = c
for x in range(0, 22):
    if G[23][x] == '.': G[23][x] = '_'
S = [''.join(r) for r in G]
if __name__ == '__main__':
    print('\n'.join(S))
    os.chdir(ROOT)
    Z = 10
    im = Image.new('RGB', (24 * Z + 200, 24 * Z + 30), (74, 110, 60)); d = ImageDraw.Draw(im)
    d.text((4, 6), 'Revenant v7', fill=(255, 255, 255))
    paste(im, grid(S, 24), 0, 24, Z)
    paste(im, grid(S, 24), 24 * Z + 40, 24, 2)
    paste(im, grid(S, 24), 24 * Z + 40, 24 + 60, 4)
    im.save(ROOT + '/out/review/hero/rev7.png')
