import sys, os; sys.path.insert(0, '.'); _H = os.getcwd()
sys.path[:0] = ['../spr', '../../../tools', '../../../saga']
import orig
os.chdir(_H)
from draw import *
from PIL import Image, ImageDraw
L = '.ldsbcuyrgGmpnkw'
# Revenant 104 v1 = the Pale King (enemy), big 24x24. Stat ancestor 60 Chaos is a 130-tile giant monster with no head
# to keep, so the head is the King's (class 8, as for the High King) drained like the Pale King's portrait
# (content.pale_gold: skin and hair to ghost greys, the gold crown kept), eyes ice-blue.
#  Black plate (l lit, d, black), a dark purple tabard, a tattered purple cape with a ragged hem, a long greatsword
#  held point-down before him (gold guard, pale steel blade with an ice-blue edge), cold wisps at his feet.
GH = {'s': 'l', 'b': 'd', 'r': 'n'}
O = [''.join(L[v] for v in r) for r in orig.frames(orig.tiles(8))[3]]
W = 24
G = [list('.' * W) for _ in range(W)]
def put(y, x, t):
    for i, c in enumerate(t):
        if c != ' ' and 0 <= x + i < W: G[y][x + i] = c
# tattered cape behind, flaring left, ragged hem
for y in range(7, 21):
    x0 = 6 - (y - 7) // 3
    put(y, x0, 'k' + 'p' * (8 - x0 - 2) + 'nk')
for x, h in ((1, 21), (2, 22), (3, 20), (4, 22), (5, 21), (6, 22), (7, 21)):
    for y in range(20, h + 1): put(y, x, 'p' if y < h else 'k')
# body: black plate, lit left
put(7, 7, 'kllldddk')
put(8, 6, 'klllddddk')
put(9, 6, 'kldwlddddk')
put(10, 6, 'klddlddddk')
put(11, 7, 'kyyyyyyk')                                      # pale-gold belt
for y in range(12, 21): put(y, 7, 'kp' + ('pp' if y < 16 else 'kp') + 'pnnk')   # purple tabard
put(12, 7, 'kppppnnk')
for y in range(17, 21): put(y, 14, 'kldk')                  # near greave
put(21, 7, 'kyyyyyyk')
put(22, 8, 'kddk'); put(22, 13, 'klldk')
put(23, 7, 'kkkk'); put(23, 13, 'kkkkk')
# arms forward to the hilt
put(9, 14, 'klldk'); put(10, 15, 'kllldk'); put(11, 16, 'kssk')
# greatsword point-down before him: pommel, grip, gold guard, long blade
put(7, 18, 'kyk'); put(8, 18, 'kdk'); put(9, 18, 'kdk'); put(10, 18, 'kdk')
put(11, 16, 'kllyyyyyk'[:0]); put(11, 15, 'kyyyyyyyk')
for y in range(12, 23): put(y, 17, 'kwlk')
put(22, 17, 'kwk'); put(23, 18, 'k')
for y in range(13, 22, 2): G[y][19] = 'c'                    # ice runes along the edge
# cold wisps
for x, y in ((21, 21), (22, 18), (20, 15), (1, 23), (12, 23)): 
    if G[y][x] == '.': G[y][x] = '+'
# head: the King's, drained (gold crown kept), ice eyes
for y in range(7):
    for x, c in enumerate(O[y][:13]):
        if c != '.':
            G[y][x + 4] = GH.get(c, c)
S = [''.join(r) for r in G]
if __name__ == '__main__':
    print('\n'.join(S))
    os.chdir(ROOT)
    Z = 10
    fr = [(orig.frames(orig.tiles(8))[3], 16, 'orig 8 (head)'), (grid(S, 24), 24, 'Revenant v1')]
    im = Image.new('RGB', (16 * Z + 24 * Z + 40 + 120, 24 * Z + 30), (74, 110, 60)); d = ImageDraw.Draw(im)
    x = 0
    for f, w, t in fr:
        paste(im, f, x, 24 + (24 - len(f)) * Z, Z); d.text((x + 4, 6), t, fill=(255, 255, 255)); x += w * Z + 20
    paste(im, fr[0][0], x, 24 + 16, 2); paste(im, fr[1][0], x + 40, 24, 2)
    im.save(ROOT + '/out/review/hero/rev1.png')
