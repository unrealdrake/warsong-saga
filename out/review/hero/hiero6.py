import sys, os; sys.path.insert(0, '.'); _H = os.getcwd()
sys.path[:0] = ['../spr', '../../../tools', '../../../saga']
import orig
os.chdir(_H)
from draw import *
from PIL import Image, ImageDraw
L = '.ldsbcuyrgGmpnkw'
# Hierophant 101 v6 = concept A (war-priest) in purple, ancestor 28 Bishop, big 24x24:
#  head = orig 28 rows 0-5 cols 2-11 pixel for pixel; steel pauldrons with gold rims;
#  purple robe (m lit band, p mid, n shade, black folds), gold sun on the chest, gold belt and hem;
#  dark steel cape (l lit edge, d) with a gold hem; a great war-hammer: gold haft, steel head with gold bands
#  and a white-hot sun rune, a spike on top.
O = [''.join(L[v] for v in r) for r in orig.frames(orig.tiles(28))[3]]
W = 24
G = [list('.' * W) for _ in range(W)]
def put(y, x, t):
    for i, c in enumerate(t):
        if c != ' ' and 0 <= x + i < W and 0 <= y < W: G[y][x + i] = c
# cape behind
for y in range(9, 23):
    x0 = 5 - (y - 9) // 4
    put(y, x0, 'kl' + 'd' * (7 - x0 - 2) + 'k')
put(22, 2, 'kyyyyy')
# purple robe
for y in range(9, 23):
    xr = 15 + (y >= 16) + (y >= 20)
    put(y, 7, 'k' + 'm' + 'p' * (xr - 7 - 4) + 'nn' + 'k')
for y in range(17, 22): put(y, 11, 'n')
for y in range(19, 22): put(y, 14, 'k')
put(15, 7, 'kyyyyyyyyk'[:9] + 'k'); put(15, 11, 'w')                          # gold belt, buckle glint
put(22, 7, 'k' + 'y' * 10 + 'k')
put(11, 10, 'kyk'); put(12, 9, 'kywyk'); put(13, 10, 'kyk')                    # gold sun on the chest
# pauldrons: steel 3 tones (l lit, d, black) with gold rims
put(8, 5, 'kllllk'); put(9, 4, 'klllldk'); put(10, 4, 'kdddddk'); put(11, 5, 'kyyyyk')
put(8, 13, 'klllk'); put(9, 13, 'kllddk'); put(10, 14, 'kyyk')
# near arm forward: steel vambrace, hand on the haft
put(11, 15, 'kllldss'[:5] + 'k'); put(12, 15, 'kdddk')
# hammer: gold haft (y lit, s shade), pommel; hand on the haft
for y in range(7, 22): put(y, 19, 'ys')
put(22, 18, 'kyyk')
put(11, 20, 's'); put(12, 20, 's')
# hammer head: spike, steel block (l lit, d shade) with gold bands, a white-hot sun rune in the middle
put(0, 19, 'wl')
for i, r in enumerate(('klllldk', 'kyyyyyk', 'klwwwdk', 'kllwldk', 'kyyyyyk', 'kdddddk')): put(1 + i, 16, r)
for x, y in ((23, 3), (15, 0), (23, 7), (21, 0)): G[y][x] = '+'
# head pixel for pixel
for y in range(6):
    for x, c in enumerate(O[y][2:12]):
        if c != '.': G[y + 2][x + 6] = c
# feet, shadow
put(23, 15, 'kddk')
for x in range(2, 20):
    if G[23][x] == '.': G[23][x] = '_'
S = [''.join(r) for r in G]
if __name__ == '__main__':
    print('\n'.join(S))
    os.chdir(ROOT)
    Z = 10
    fr = [(orig.frames(orig.tiles(28))[3], 16, 'orig 28'), (grid(S, 24), 24, 'Hierophant v6')]
    im = Image.new('RGB', (16 * Z + 24 * Z + 40 + 120, 24 * Z + 30), (74, 110, 60)); d = ImageDraw.Draw(im)
    x = 0
    for f, w, t in fr:
        paste(im, f, x, 24 + (24 - len(f)) * Z, Z); d.text((x + 4, 6), t, fill=(255, 255, 255)); x += w * Z + 20
    paste(im, fr[0][0], x, 24 + 16, 2); paste(im, fr[1][0], x + 40, 24, 2)
    im.save(ROOT + '/out/review/hero/hiero6.png')
