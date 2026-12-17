import sys, os; sys.path.insert(0, '.'); _H = os.getcwd()
sys.path[:0] = ['../spr', '../../../tools', '../../../saga']
import orig
os.chdir(_H)
from draw import *
from PIL import Image, ImageDraw
L = '.ldsbcuyrgGmpnkw'
# High King 92 v5 - every part placed by hand (polish of v4, "доработай все косяки"):
#  head = orig 8 battle frame rows 0-5 x0-12 pixel for pixel (crown); fur collar; steel breastplate with a blue gem,
#  gold pauldron, a visible arm and gold cuff; gold belt with a blue buckle; royal blue cape behind (lit edge, folds,
#  gold hem); dark-blue front panel with a gold edge; the near leg in plate from the hip (gold tasset, knee cop,
#  tapered greave, sabaton); sceptre: round blue orb with a white glint in a gold cup, gold shaft with navy bands,
#  gripped in the fist, pommel on the ground. Outline is automatic.
O = [''.join(L[v] for v in r) for r in orig.frames(orig.tiles(8))[3]]
W = 24
G = [list('.' * W) for _ in range(W)]
def put(y, x, t):
    for i, c in enumerate(t):
        if c != ' ': G[y][x + i] = c
for y in range(6):
    for x, c in enumerate(O[y][:13]):
        if c != '.': G[y + 1][x + 3] = c
# torso
G[6][8] = 'k'; G[6][9] = 'k'                         # no leftover red scarf under the chin (ancestor colour)
put(7,  4, 'kuukwwwwwkyyyk')
put(8,  3, 'kuunkwwllllkyyyk')
put(9,  3, 'kuunkwlllldkyybk')
put(10, 3, 'kuunklllldddkbbbk')
put(11, 3, 'kuunkyyyyyyk..kss')
put(12, 3, 'kuunkddddddk..kss')
# back cape: flares from the shoulders, lit edge u, shade n, a fold line, gold hem
for y in range(13, 22):
    w = 4 + (y - 13) // 3
    x0 = 7 - w - 1
    put(y, x0, 'k' + 'u' * (w - 2) + 'nn')
put(21, x0, 'k' + 'y' * (7 - x0 - 1))
# front panel (dark blue, gold edge at the opening)
for y in range(13, 22): put(y, 7, 'kunnyk')
# near leg in plate from the hip
LEG = [(13, 12, 'klldk'), (14, 12, 'klldk'), (15, 12, 'klldk'), (16, 12, 'klldk'), (17, 12, 'kwldk'),
       (18, 12, 'klldk'), (19, 12, 'klldk'), (20, 12, 'kldk'), (21, 12, 'kldk'), (22, 12, 'kddddk')]
for y, x, t in LEG: put(y, x, t)
put(22, 8, 'kddk')                                       # the far foot under the panel
# sceptre
put(1, 20, 'y')
put(2, 19, 'cuu'); put(3, 18, 'cwcun'); put(4, 18, 'ccuun'); put(5, 19, 'unn')
put(6, 18, 'yyyyy'); put(7, 19, 'yby')
for y in range(8, 22): put(y, 20, 'yb')
for y in (9, 15, 19): put(y, 20, 'nn')
put(22, 19, 'yyb')
# big crown (user: "и корону бы большую"): the figure is 2 rows shorter in the legs/cape (rows 14-15 dropped) and moves
# down 2 rows; a tall gold crown with three points and gems sits on the ancestor's crown band
G = [list('.' * W), list('.' * W)] + G[:14] + G[16:]
put(1, 8, 'y  y  y')
put(2, 7, 'yyy yyy y')
put(2, 7, 'yyyyyyyyy')
put(3, 7, 'ywrbycbyb')
S = [''.join(r) for r in G]
if __name__ == '__main__':
    print('\n'.join(S))
    os.chdir(ROOT)
    import king6
    Z = 10
    fr = [(grid(king6.S, 24), 'v6'), (grid(S, 24), 'High King v7')]
    im = Image.new('RGB', (2 * (24 * Z + 20) + 120, 24 * Z + 30), (74, 110, 60)); d = ImageDraw.Draw(im)
    x = 0
    for f, t in fr:
        paste(im, f, x, 24, Z); d.text((x + 4, 6), t, fill=(255, 255, 255)); x += 24 * Z + 20
    for i, (f, t) in enumerate(fr): paste(im, f, x + i * 52, 24, 2)
    im.save(ROOT + '/out/review/hero/king7.png')
