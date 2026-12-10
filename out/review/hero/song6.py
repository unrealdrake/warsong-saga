import sys, os; sys.path.insert(0, '.'); _H = os.getcwd()
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()):
    import song5, orig
os.chdir(_H)
from draw import *
from PIL import Image, ImageDraw
L = '.ldsbcuyrgGmpnkw'
def frm(n): return [list(''.join(L[v] for v in r)) for r in orig.frames(orig.tiles(31))[n]]
def dress(G, robe):
    for y in range(5, 16):
        for x in range(0, 11): G[y][x] = song5.ROBES[robe].get(G[y][x], G[y][x])
    G[9][5:9] = list('yyyy')
    for x in range(4, 9):
        if G[15][x] not in 'k.': G[15][x] = 'y'
def put(G, y, x, t):
    for i, c in enumerate(t):
        if c != ' ': G[y][x+i] = c
# B: navy dress, tall golden crescent-moon staff
B = frm(0)
for y in range(0, 7):
    for x in range(11, 16): B[y][x] = '.'
dress(B, 'navy')
put(B, 0, 11, 'kkk'); put(B, 1, 11, 'kyyk'); put(B, 2, 11, 'kyk'); put(B, 3, 11, 'kyyk'); put(B, 4, 11, 'kkyk')
put(B, 5, 11, 'kyk'); put(B, 6, 11, 'ksk')
# C: red dress, no staff - one hand raised in song, two golden notes in the air
C = frm(0)
for y in range(0, 16):
    for x in range(11, 16): C[y][x] = '.'
dress(C, 'red')
put(C, 4, 9, 'kk'); put(C, 3, 10, 'kck'); put(C, 2, 11, 'ksk'); put(C, 1, 11, 'kk')
put(C, 5, 10, 'ck')
put(C, 0, 13, 'kyk'); put(C, 1, 13, 'kyk'); put(C, 2, 12, 'kyyk'); put(C, 3, 12, 'kkk')
put(C, 6, 13, 'kk'); put(C, 7, 13, 'kyk'); put(C, 8, 12, 'kyyk'); put(C, 9, 12, 'kkk')
for y in range(6, 16):
    if C[y][10] == '.' and C[y][9] not in '.': C[y][10] = 'k'
V = {'A: red + harp': song5.V['red'], 'B: navy + moon staff': [''.join(r) for r in B], 'C: red + song, no staff': [''.join(r) for r in C]}
if __name__ == '__main__':
    for k, g in V.items(): print(k); print('\n'.join(g))
    os.chdir(ROOT)
    Z = 12; n = 1 + len(V); im = Image.new('RGB', (n*(16*Z+16) + n*(16*2+8), 16*Z+30), (74,110,60)); d = ImageDraw.Draw(im)
    fr = [(orig.frames(orig.tiles(31))[0], 'orig 31')] + [(grid(g, 16), k) for k, g in V.items()]
    for i, (f, t) in enumerate(fr):
        paste(im, f, i*(16*Z+16), 24, Z); paste(im, f, n*(16*Z+16) + i*(16*2+8), 24, 2); d.text((i*(16*Z+16)+4, 6), t, fill=(255,255,255))
    im.save(ROOT + '/out/review/hero/song6.png')
