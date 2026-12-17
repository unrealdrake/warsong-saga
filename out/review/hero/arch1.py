import sys, os; sys.path.insert(0, '.'); _H = os.getcwd()
sys.path[:0] = ['../spr', '../../../tools', '../../../saga']
import orig
os.chdir(_H)
from draw import *
from PIL import Image, ImageDraw
L = '.ldsbcuyrgGmpnkw'
# Archsage 100 v1 (ancestor 27 Arch Mage), big 24x24:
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
# mantle behind: flares from the shoulders, lit edge m, mid p, shade n against the body
for y in range(7, 23):
    x0 = 6 - (y - 7) // 3
    put(y, x0, 'k' + 'm' + 'p' * (8 - x0 - 3) + 'nk')
put(22, 6 - 15 // 3, 'k' + 'y' * (8 - (6 - 15 // 3) - 1) + 'k')
# robe: grey, lit left (l), shade right (d), glint w; widening to the hem
for y in range(7, 23):
    x1 = 15 + (1 if y >= 16 else 0)
    row = 'l' * 3 + 'd' * (x1 - 9 - 3)
    put(y, 9, row)
for y in range(8, 11): put(y, 10, 'w')
# stole: red with a gold edge, from the collar to a gold fringe
for y in range(7, 20): put(y, 12, 'yr')
put(20, 12, 'yy'); put(21, 12, 'y y')
# sash
put(13, 9, 'kyyyyyk')
# collar and shoulders
put(7, 8, 'kyyk'); put(7, 13, 'yyk')
# hem and feet
put(22, 9, 'kkkkkkkk')
put(23, 14, 'kbbk')
for x in range(2, 20):
    if G[23][x] == '.': G[23][x] = '_'
# near arm out to the staff: sleeve d/l, gold cuff, hand s
put(9, 15, 'kldk'); put(10, 15, 'kllddyk'); put(11, 16, 'kkkkyss')
# staff
for y in range(7, 23): put(y, 20, 'b')
for y in (8, 15, 20): put(y, 20, 'y')
put(0, 19, 'kgk')
put(1, 18, 'kwggk')
put(2, 18, 'kgwgG')
put(3, 18, 'kggGk')
put(4, 18, 'ykGky')
put(5, 18, 'kyyyk')
put(6, 19, 'kbk')
# head pixel for pixel
for y in range(6):
    for x, c in enumerate(O[y][2:13]):
        if c != '.': G[y + 1][x + 6] = c
S = [''.join(r) for r in G]
if __name__ == '__main__':
    print('\n'.join(S))
    os.chdir(ROOT)
    Z = 10
    fr = [(orig.frames(orig.tiles(27))[3], 16, 'orig 27'), (grid(S, 24), 24, 'Archsage v1')]
    im = Image.new('RGB', (16 * Z + 24 * Z + 40 + 120, 24 * Z + 30), (74, 110, 60)); d = ImageDraw.Draw(im)
    x = 0
    for f, w, t in fr:
        paste(im, f, x, 24 + (24 - len(f)) * Z, Z); d.text((x + 4, 6), t, fill=(255, 255, 255)); x += w * Z + 20
    paste(im, fr[0][0], x, 24 + 16, 2); paste(im, fr[1][0], x + 40, 24, 2)
    im.save(ROOT + '/out/review/hero/arch1.png')
