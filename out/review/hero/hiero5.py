import sys, os; sys.path.insert(0, '.'); _H = os.getcwd()
sys.path[:0] = ['../spr', '../../../tools', '../../../saga']
import orig
os.chdir(_H)
from draw import *
from PIL import Image, ImageDraw
L = '.ldsbcuyrgGmpnkw'
# Hierophant 101 v5: two slim, dark concepts (v4 "стог сена": the round halo + wide red robe read as a haystack)
#  A - war-priest: steel pauldrons with gold rims, black-navy robe, gold sun on the chest, a great gold war-hammer
#  B - dark prophet: three-pointed gold crown over the hood, narrow black-navy robe, gold censer on a chain with holy fire
O = [''.join(L[v] for v in r) for r in orig.frames(orig.tiles(28))[3]]
W = 24
def new():
    return [list('.' * W) for _ in range(W)]
def put(G, y, x, t):
    for i, c in enumerate(t):
        if c != ' ' and 0 <= x + i < W and 0 <= y < W: G[y][x + i] = c
def head(G, HX, HY):
    for y in range(6):
        for x, c in enumerate(O[y][2:12]):
            if c != '.': G[y + HY][x + HX] = c
def shadow(G, a, b):
    for x in range(a, b):
        if G[23][x] == '.': G[23][x] = '_'
def robe(G, y0, xl, xr0, lit='u', mid='n'):
    # black-navy robe in 3 tones: u lit band left, n mid, black fold line; gold hem
    for y in range(y0, 23):
        xr = xr0 + (y >= 16) + (y >= 20)
        put(G, y, xl, 'k' + lit * 2 + mid * (xr - xl - 3) + 'k')
    for y in range(17, 22): put(G, y, xl + 4, 'k')
    put(G, 22, xl, 'k' + 'y' * (xr0 + 2 - xl - 1) + 'k')

# ---- A: war-priest with a hammer
A = new()
for y in range(9, 23):                                   # short dark-red cape behind, gold hem
    x0 = 5 - (y - 9) // 4
    put(A, y, x0, 'kd' + 'k' * 0 + 'd' * (7 - x0 - 2) + 'k')
put(A, 22, 2, 'kyyyyy')
robe(A, 9, 7, 15, 'r', 'b')
for y in range(9, 22):                                    # crimson: red mid, brown-red shade only near the right edge
    xs = [x for x in range(8, W) if A[y][x] == 'b']
    for x in xs[:-2]: A[y][x] = 'r'
put(A, 12, 10, 'kyk'); put(A, 13, 9, 'kywyk'); put(A, 14, 10, 'kyk')          # gold sun on the chest
put(A, 8, 5, 'kllllk'); put(A, 9, 4, 'klllldk'); put(A, 10, 4, 'kdddddk'); put(A, 11, 5, 'kyyyyk')   # pauldron
put(A, 8, 13, 'klllk'); put(A, 9, 13, 'kllddk'); put(A, 10, 14, 'kyyk')      # near pauldron
put(A, 11, 15, 'kllldss'); put(A, 12, 15, 'kdddk')                             # arm (steel vambrace)
for y in range(3, 24): put(A, y, 20, 'yb')                                     # hammer haft
put(A, 11, 21, 's'); put(A, 12, 21, 's')
put(A, 0, 17, 'kkkkkkk'); put(A, 1, 17, 'kllllldk'[:7]); put(A, 2, 17, 'klwyldk'); put(A, 3, 17, 'klyyydk'); put(A, 4, 17, 'kdddddk'); put(A, 5, 17, 'kkkkkkk')
G = A
for x, y in ((16, 1), (16, 4)): A[y][x] = '+'
head(A, 6, 2)
put(A, 23, 15, 'kddk'); shadow(A, 2, 20)

# ---- B: dark prophet with a censer
B = new()
for y in range(9, 23):                                   # long narrow navy cape, magenta lining edge, gold hem
    x0 = 6 - (y - 9) // 4
    put(B, y, x0, 'km' + 'n' * (7 - x0 - 2) + 'k')
put(B, 22, 2, 'kyyyyyy')
robe(B, 9, 7, 14, 'l', 'd')
for y in range(9, 22): put(B, y, 12 + (y >= 16) + (y >= 20), 'y')              # gold seam
put(B, 8, 8, 'kyyyyyk')                                                        # gold collar
put(B, 0, 10, 'y'); put(B, 0, 13, 'y'); put(B, 0, 16, 'y')                   # three-pointed crown on the hood
put(B, 1, 10, 'yy'); put(B, 1, 13, 'w'); put(B, 1, 15, 'yy')
put(B, 2, 10, 'yyyryyy')
put(B, 10, 14, 'kllddyss')                                                     # arm out
put(B, 11, 14, 'kdddkk')
for y in range(12, 17): put(B, y, 21, 'l')                                     # chain
put(B, 17, 19, 'kyyyk'); put(B, 18, 18, 'kywyssk'[:6]); put(B, 19, 18, 'kyyssk'); put(B, 20, 19, 'kssk')  # censer
put(B, 16, 20, '*'); put(B, 15, 18, '+'); put(B, 14, 19, '+'); put(B, 13, 17, '*'); put(B, 21, 22, '+')
head(B, 6, 3)
put(B, 23, 14, 'kddk'); shadow(B, 2, 19)

SA = [''.join(r) for r in A]; SB = [''.join(r) for r in B]
if __name__ == '__main__':
    print('\n'.join(SA)); print(); print('\n'.join(SB))
    os.chdir(ROOT)
    Z = 10
    fr = [(orig.frames(orig.tiles(28))[3], 16, 'orig 28'), (grid(SA, 24), 24, 'A: war-priest'), (grid(SB, 24), 24, 'B: prophet')]
    im = Image.new('RGB', (16 * Z + 48 * Z + 60 + 140, 24 * Z + 30), (74, 110, 60)); d = ImageDraw.Draw(im)
    x = 0
    for f, w, t in fr:
        paste(im, f, x, 24 + (24 - len(f)) * Z, Z); d.text((x + 4, 6), t, fill=(255, 255, 255)); x += w * Z + 20
    paste(im, fr[1][0], x, 24, 2); paste(im, fr[2][0], x + 60, 24, 2)
    im.save(ROOT + '/out/review/hero/hiero5.png')
