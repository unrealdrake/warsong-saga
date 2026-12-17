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
put(7,  4, 'kuukwwwwwlyyyk')
put(8,  3, 'kuunkwllllkyybk')
put(9,  3, 'kuunkllullklldk')
put(10, 3, 'kuunklldldklldk')
put(11, 3, 'kuunkyyyyykdyyss')
put(12, 3, 'kuunkbyuybkkyyss')
# back cape: flares from the shoulders, lit edge u, shade n, a fold line, gold hem
for y in range(13, 22):
    w = 4 + (y - 13) // 3
    x0 = 7 - w - 1
    put(y, x0, 'k' + 'u' * (w - 2) + 'nn')
put(21, x0, 'k' + 'y' * (7 - x0 - 1))
# front panel (dark blue, gold edge at the opening)
for y in range(13, 22): put(y, 7, 'kunnyk')
# near leg in plate from the hip
LEG = [(13, 12, 'kyybk'), (14, 12, 'klldk'), (15, 12, 'klldk'), (16, 12, 'klldk'), (17, 12, 'kwldk'),
       (18, 12, 'klldk'), (19, 12, 'klldk'), (20, 12, 'kldk'), (21, 12, 'kldk'), (22, 12, 'kddddk')]
for y, x, t in LEG: put(y, x, t)
put(22, 8, 'kddk')                                       # the far foot under the panel
# sceptre
put(1, 19, 'y')
put(2, 18, 'cuu'); put(3, 17, 'cwcun'); put(4, 17, 'ccuun'); put(5, 18, 'unn')
put(6, 17, 'yyyyy'); put(7, 18, 'yby')
for y in range(8, 22): put(y, 19, 'yb')
for y in (9, 15, 19): put(y, 19, 'nn')
put(22, 18, 'yyb')
S = [''.join(r) for r in G]
if __name__ == '__main__':
    print('\n'.join(S))
    os.chdir(ROOT)
    import king4
    Z = 10
    fr = [(grid(king4.S, 24), 'v4'), (grid(S, 24), 'High King v5')]
    im = Image.new('RGB', (2 * (24 * Z + 20) + 120, 24 * Z + 30), (74, 110, 60)); d = ImageDraw.Draw(im)
    x = 0
    for f, t in fr:
        paste(im, f, x, 24, Z); d.text((x + 4, 6), t, fill=(255, 255, 255)); x += 24 * Z + 20
    for i, (f, t) in enumerate(fr): paste(im, f, x + i * 52, 24, 2)
    im.save(ROOT + '/out/review/hero/king5.png')
