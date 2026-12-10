import sys, os; sys.path.insert(0, '.'); _H = os.getcwd()
sys.path[:0] = ['../spr', '../../../tools', '../../../saga']
import orig
os.chdir(_H)
from draw import *
from PIL import Image, ImageDraw
L = '.ldsbcuyrgGmpnkw'
# Hierophant 101 v2 (ancestor 28 Bishop), big 24x24:
#  head = orig 28 battle frame rows 0-5 cols 2-11 pixel for pixel (blue hood, gold jewel);
#  a tall gold mitre with a white face and red cross rising above the hood;
#  a heavy magenta cape (m lit, p mid, n shade) with a gold hem behind; black-grey robe of the ancestor (3 tones),
#  a white stole with a gold edge down the front, light-blue cuffs (the ancestor's cyan);
#  the near arm forward gripping a tall gold staff topped by a radiant sun-ring with a white-hot core.
O = [''.join(L[v] for v in r) for r in orig.frames(orig.tiles(28))[3]]
W = 24
G = [list('.' * W) for _ in range(W)]
def put(y, x, t):
    for i, c in enumerate(t):
        if c != ' ': G[y][x + i] = c
HX, HY = 5, 5                                   # head offset
# cape behind: dark navy like the hood (u lit edge, n, black fold), magenta lining at the flare, gold hem
for y in range(10, 23):
    x0 = 5 - (y - 10) // 3
    put(y, x0, 'k' + ('m' if y >= 17 else 'u') + 'n' * max(1, 8 - x0 - 2) + 'k')
put(22, 1, 'kyyyyyy')
# broad cope shoulders with a gold edge
put(10, 6, 'kyyyyyyyyyyk')
put(11, 6, 'kmmmpppppnk')
# chasuble: magenta m lit left, p mid, n shade right; gold orphrey band with a white cross; widens down
for y in range(12, 20):
    x1 = 16 + (y >= 15) + (y >= 18)
    put(y, 7, 'k' + 'mm' + 'p' * (x1 - 10) + 'nk')
for y in range(11, 20): put(y, 11 + (y >= 16), 'yy')
put(13, 11, 'w'); put(12, 12, 'w'); put(13, 12, 'w'); put(14, 12, 'w'); put(13, 13, 'w')
put(19, 7, 'kyyyyyyyyyyyk')                                          # chasuble gold hem
# black-grey under-robe of the ancestor below it (l lit, d, black fold), cyan hem
for y in range(20, 23): put(y, 8, 'kllddddkddk')
put(22, 8, 'kccccccccck')
# near arm forward to the staff: magenta sleeve, gold cuff, hand on the shaft
put(12, 15, 'kpppnyss')
put(13, 15, 'kppnnk')
put(14, 16, 'knk')
# staff: gold shaft (y lit, b shade)
for y in range(8, 24): put(y, 20, 'yb')
put(12, 21, 's'); put(13, 21, 's')
# sun-ring on top: gold ring, white core, rays
put(0, 20, 'y')
put(1, 19, 'yyy')
put(2, 18, 'yywyy')
put(3, 17, 'yywwwyy')
put(4, 18, 'yywyy')
put(5, 19, 'yyy')
put(6, 20, 'yb'); put(7, 20, 'yb')
for x, y in ((17, 0), (23, 0), (16, 3), (17, 6), (23, 6)): G[y][x] = '+'
for x, y in ((22, 1), (18, 1)): G[y][x] = '*'
# mitre above the hood: tall, gold border, white panels, red cross, a gold knob on top
put(0, 12, 'y')
put(1, 11, 'ywy')
put(2, 10, 'ywrwy')
put(3, 10, 'yrrry')
put(4, 9, 'yywrwyy')
# feet, shadow
put(23, 15, 'kddk')
for x in range(1, 22):
    if G[23][x] == '.': G[23][x] = '_'
# head pixel for pixel
for y in range(6):
    for x, c in enumerate(O[y][2:12]):
        if c != '.': G[y + HY][x + HX] = c
S = [''.join(r) for r in G]
if __name__ == '__main__':
    print('\n'.join(S))
    os.chdir(ROOT)
    Z = 10
    fr = [(orig.frames(orig.tiles(28))[3], 16, 'orig 28'), (grid(S, 24), 24, 'Hierophant v2')]
    im = Image.new('RGB', (16 * Z + 24 * Z + 40 + 120, 24 * Z + 30), (74, 110, 60)); d = ImageDraw.Draw(im)
    x = 0
    for f, w, t in fr:
        paste(im, f, x, 24 + (24 - len(f)) * Z, Z); d.text((x + 4, 6), t, fill=(255, 255, 255)); x += w * Z + 20
    paste(im, fr[0][0], x, 24 + 16, 2); paste(im, fr[1][0], x + 40, 24, 2)
    im.save(ROOT + '/out/review/hero/hiero2.png')
