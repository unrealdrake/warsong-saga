import sys, os; sys.path.insert(0, '.'); _H = os.getcwd()
sys.path[:0] = ['../spr', '../../../tools', '../../../saga']
import orig
os.chdir(_H)
from draw import *
from PIL import Image, ImageDraw
L = '.ldsbcuyrgGmpnkw'
# Archsage 100 v5 (ancestor 27 Arch Mage), big 24x24:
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
# mantle: dark purple (p lit, n shade) with a blood-red lining showing where it flares, spiked high collar behind the head
for y in range(8, 23):
    x0 = 5 - (y - 8) // 3
    w = 8 - x0 - 1
    put(y, x0, 'k' + 'p' * (w - 2) + 'nn')
for y in range(16, 23): put(y, 5 - (y - 8) // 3 + 1, 'r')         # red lining at the flare
for y in range(13, 23): put(y, 5 - (y - 8) // 3 + 3, 'n')         # fold
put(3, 4, 'p'); put(4, 4, 'pp'); put(5, 4, 'kpp'); put(6, 4, 'kpp'); put(7, 4, 'kppp')   # collar spike (far)
put(3, 18, 'p'); put(4, 17, 'pp'); put(5, 17, 'ppk'); put(6, 17, 'nk')                 # collar spike (near)
# robe: black-navy, lit u on the left, n mid, a gold seam down the front, gold hem
for y in range(8, 23):
    x1 = 16 + (y >= 15) + (y >= 19)
    put(y, 8, 'k' + 'u' + 'n' * (x1 - 10) + 'k')
for y in range(8, 22): put(y, 14 + (y >= 15) + (y >= 19), 'y')
put(7, 9, 'kyyyyk')                                                  # gold gorget
put(13, 9, 'kkkkk')                                                  # belt
put(13, 11, 'r')                                                     # red gem on the belt
put(22, 8, 'kyyyyyyyyyk')
# arms thrust forward, open hands, lightning gathering between them
put(9, 14, 'knnnk'); put(10, 14, 'knuunnyss'); put(11, 15, 'kknnyk')     # near forearm, cuff, hand
put(8, 15, 'kuuyss')                                                     # far forearm higher, hand
# the lightning: a white core, light-blue glow +, blue arcs to the hands
put(7, 20, 'c'); put(8, 21, 'cw'); put(9, 20, 'wwc'); put(10, 21, 'wc'); put(11, 20, 'c')
for x, y in ((22, 6), (23, 9), (19, 12), (22, 12), (21, 5)): G[y][x] = '+'
for x, y in ((23, 7), (20, 13)): G[y][x] = '*'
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
    fr = [(orig.frames(orig.tiles(27))[3], 16, 'orig 27'), (grid(S, 24), 24, 'Archsage v5')]
    im = Image.new('RGB', (16 * Z + 24 * Z + 40 + 120, 24 * Z + 30), (74, 110, 60)); d = ImageDraw.Draw(im)
    x = 0
    for f, w, t in fr:
        paste(im, f, x, 24 + (24 - len(f)) * Z, Z); d.text((x + 4, 6), t, fill=(255, 255, 255)); x += w * Z + 20
    paste(im, fr[0][0], x, 24 + 16, 2); paste(im, fr[1][0], x + 40, 24, 2)
    im.save(ROOT + '/out/review/hero/arch5.png')
