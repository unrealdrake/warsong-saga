import sys, os; sys.path.insert(0, '.'); _H = os.getcwd()
sys.path[:0] = ['../spr', '../../../tools', '../../../saga']
import orig
os.chdir(_H)
from draw import *
from PIL import Image, ImageDraw
L = '.ldsbcuyrgGmpnkw'
# Archsage 100 v4 (ancestor 27 Arch Mage), big 24x24:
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
# mantle behind: from both shoulders, flaring to the ground; purple p, the shade n only by the body, gold hem
for y in range(8, 23):
    x0 = 5 - (y - 8) // 4
    w = 8 - x0 - 1
    put(y, x0, 'k' + 'p' * (w - 1) + 'n')
for y in range(15, 22): put(y, 5 - (y - 8) // 4 + 2, 'n')          # one fold
put(22, 2, 'kyyyyyy')
put(7, 5, 'kmppk'); put(8, 5, 'kmp')                                 # far shoulder, light on top
# robe: grey of the ancestor, lit left l, mid d, shade on the right edge
for y in range(8, 23):
    x1 = 16 + (y >= 15) + (y >= 19)
    put(y, 8, 'k' + 'll' + 'd' * (x1 - 11) + 'k')
for y in range(9, 12): put(y, 9, 'w')
# stole: red with a gold edge, ending in a gold fringe
for y in range(8, 20): put(y, 12, 'ry')
put(20, 12, 'yy'); put(21, 12, 'y y')
# sash
put(13, 8, 'kbbbbbbbk'); put(13, 12, 'ry')
# high gold collar
put(7, 9, 'kyyyyk')
# near shoulder: mantle over it, gold edge
put(7, 14, 'kppk'); put(8, 14, 'kpppk'); put(9, 14, 'kyyyk')
# near arm to the staff: wide bell sleeve (l lit, d shade), gold cuff, hand s on the staff
put(10, 15, 'klldk'); put(11, 15, 'kllddyss'); put(12, 15, 'kldddyk'); put(13, 15, 'klddddk'); put(14, 16, 'kkkkk')
# hem, feet, shadow
put(22, 8, 'kdddddddddk')
put(23, 16, 'kbbk')
for x in range(1, 22):
    if G[23][x] == '.': G[23][x] = '_'
# staff: wood lit s / shade b, gold bands; a gold claw holding a big faceted green crystal, white glint
for y in range(7, 23): put(y, 21, 'sb')
for y in (8, 16): put(y, 21, 'yy')
put(0, 21, 'g')
put(1, 20, 'gwG')
put(2, 19, 'gwgGG')
put(3, 19, 'yggGy')
put(4, 19, 'ygGGy')
put(5, 20, 'yGy')
put(6, 20, 'yyy')
for x, y in ((19, 0), (23, 1)): G[y][x] = '*'
# head pixel for pixel
for y in range(6):
    for x, c in enumerate(O[y][2:13]):
        if c != '.': G[y + 1][x + 6] = c
S = [''.join(r) for r in G]
if __name__ == '__main__':
    print('\n'.join(S))
    os.chdir(ROOT)
    Z = 10
    fr = [(orig.frames(orig.tiles(27))[3], 16, 'orig 27'), (grid(S, 24), 24, 'Archsage v4')]
    im = Image.new('RGB', (16 * Z + 24 * Z + 40 + 120, 24 * Z + 30), (74, 110, 60)); d = ImageDraw.Draw(im)
    x = 0
    for f, w, t in fr:
        paste(im, f, x, 24 + (24 - len(f)) * Z, Z); d.text((x + 4, 6), t, fill=(255, 255, 255)); x += w * Z + 20
    paste(im, fr[0][0], x, 24 + 16, 2); paste(im, fr[1][0], x + 40, 24, 2)
    im.save(ROOT + '/out/review/hero/arch4.png')
