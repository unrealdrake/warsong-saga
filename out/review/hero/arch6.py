import sys, os; sys.path.insert(0, '.'); _H = os.getcwd()
sys.path[:0] = ['../spr', '../../../tools', '../../../saga']
import orig
os.chdir(_H)
from draw import *
from PIL import Image, ImageDraw
L = '.ldsbcuyrgGmpnkw'
# Archsage 100 v6 (ancestor 27 Arch Mage), big 24x24:
#  head = orig 27 battle frame rows 0-5 cols 2-12 pixel for pixel (blue hair, gold circlet);
#  grey robe of the ancestor (3 tones, lit left), a red stole with gold fringe, gold sash;
#  a purple mantle with a gold hem flaring behind; the near arm out holding a tall staff:
#  dark wood with gold bands, a gold claw holding a big green crystal (the ancestor's green gem) with a white glint.
O = [''.join(L[v] for v in r) for r in orig.frames(orig.tiles(27))[3]]
W = 24
G = [list('.' * W) for _ in range(W)]
def put(y, x, t):
    for i, c in enumerate(t):
        if c != ' ': G[y][x + i] = c
# mantle: dark purple (p lit, n shade by the body) with a blood-red lining at the flaring edge, gold hem;
# spiked high collar behind the head
for y in range(8, 23):
    x0 = 5 - (y - 8) // 3
    put(y, x0, 'k' + ('r' if y >= 15 else 'p') + 'p' * (8 - x0 - 3) + 'n')
put(22, 1, 'kryyyyy')
put(3, 4, 'p'); put(4, 4, 'mp'); put(5, 4, 'kmp'); put(6, 4, 'kpp'); put(7, 4, 'kppp')   # collar spike (far)
put(3, 18, 'p'); put(4, 17, 'pp'); put(5, 17, 'ppk'); put(6, 17, 'nk')                 # collar spike (near)
# robe: black-navy in 3 tones - lit u band on the left, n mid, black folds; gold seam down the front, gold hem
for y in range(8, 23):
    x1 = 16 + (y >= 15) + (y >= 19)
    put(y, 8, 'k' + 'uu' + 'n' * (x1 - 11) + 'k')
for y in range(15, 22): put(y, 11, 'k'); put(y, 12, 'u')
for y in range(17, 22): put(y, 15, 'k')
for y in range(8, 22): put(y, 14 + (y >= 15) + (y >= 19), 'y')
put(7, 9, 'kyyyyk')                                                  # gold gorget
put(13, 8, 'kddddddk'); put(13, 11, 'r')                             # belt, red gem
put(22, 8, 'kyyyyyyyyyk')
# arms thrust forward: wide navy sleeves with gold cuffs, open hands, lightning between them
put(8, 14, 'kuuuuyss')                                                # far arm, higher
put(9, 14, 'knnnnkk')
put(10, 14, 'kuuunnyss')                                              # near arm
put(11, 14, 'knnnnnkk'); put(12, 15, 'knnk')                          # the sleeve hangs
# the lightning: jagged arcs from the palms to a white-hot knot
put(6, 21, 'c'); put(7, 20, 'cw'); put(8, 22, 'wc'); put(9, 21, 'wwc'); put(10, 22, 'w'); put(11, 21, 'cw'); put(12, 22, 'c')
for x, y in ((23, 5), (23, 10), (20, 13), (19, 6)): G[y][x] = '+'
for x, y in ((22, 4), (23, 13)): G[y][x] = '*'
# feet, shadow
put(23, 16, 'kddk')
for x in range(1, 22):
    if G[23][x] == '.': G[23][x] = '_'
# head pixel for pixel
for y in range(6):
    for x, c in enumerate(O[y][2:13]):
        if c != '.': G[y + 1][x + 6] = c
S = [''.join(r) for r in G]
if __name__ == '__main__':
    print('\n'.join(S))
    os.chdir(ROOT)
    Z = 10
    fr = [(orig.frames(orig.tiles(27))[3], 16, 'orig 27'), (grid(S, 24), 24, 'Archsage v6')]
    im = Image.new('RGB', (16 * Z + 24 * Z + 40 + 120, 24 * Z + 30), (74, 110, 60)); d = ImageDraw.Draw(im)
    x = 0
    for f, w, t in fr:
        paste(im, f, x, 24 + (24 - len(f)) * Z, Z); d.text((x + 4, 6), t, fill=(255, 255, 255)); x += w * Z + 20
    paste(im, fr[0][0], x, 24 + 16, 2); paste(im, fr[1][0], x + 40, 24, 2)
    im.save(ROOT + '/out/review/hero/arch6.png')
