import sys, os; sys.path.insert(0, '.')
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()):
    import tide_heads as tide11
from draw import *
S = [list(r) for r in tide11.G]
def cp(g): return [r[:] for r in g]
def put(g, y, x, t):
    assert x + len(t) <= len(g[0]), (y, x, t)
    for i, c in enumerate(t):
        if c != ' ': g[y][x+i] = c
def no_trident(g):
    h = cp(g)
    for y in range(0, 3):
        for x in range(10, 17): h[y][x] = '.'
    h[2][16] = 'k'
    for y in range(3, 17):
        h[y][13] = '.'
        if y <= 11: h[y][12] = '.'; h[y][14] = '.' if g[y][15] == 'k' else h[y][14]
        elif g[y][15] == 'k': h[y][14] = '.'
    return h
# ---- strike: trident levelled and driven forward over the neck
A = no_trident(S)
put(A, 13, 10, 'dl')
put(A, 14, 11, 'dk.')
put(A, 12, 12, 'kkkkkkkk')
put(A, 13, 12, 'ssyyyyyy')
put(A, 14, 12, 'kkkkkkkk')
put(A, 10, 20, 'kkkk'); put(A, 11, 19, 'kyyyw'); put(A, 12, 19, 'kykkk')
put(A, 13, 19, 'yyyyw'[:5]); put(A, 14, 19, 'kykkk'); put(A, 15, 19, 'kyyyw'); put(A, 16, 20, 'kkkk')
# the serpent's own head/horn is no longer hidden behind the trident head in the strike frame
for y in range(1, 11):
    for x in range(14, 24): A[y][x] = tide11.O[y][x] if not (y >= 10 and x >= 19) else A[y][x]
# ---- rear: jaws wide open, tail tip lifted, trident raised
B = cp(S)
put(B, 8, 15, 'kucwkwkw.'); put(B, 9, 15, 'kuccck...'); put(B, 10, 15, 'kcwcuwkwk'); put(B, 11, 19, 'kkkk')
put(B, 20, 17, 'kk'); put(B, 19, 18, 'kck'); put(B, 18, 21, '..'); put(B, 21, 18, '.kck')
FR24 = [grid([''.join(r) for r in g], 24) for g in (S, A, B)]
if __name__ == '__main__':
    for g in (A, B): print('\n'.join(''.join(r) for r in g)); print()
    from PIL import Image
    import orig
    os.chdir(ROOT)
    O = orig.frames(orig.tiles(22))[3:6]
    Z = 8; im = Image.new('RGB', (3*(24*Z+12) + 200, 2*(24*Z+12)), (74,110,60))
    for i, f in enumerate(O): paste(im, f, i*(24*Z+12), 0, Z)
    for i, f in enumerate(FR24): paste(im, f, i*(24*Z+12), 24*Z+12, Z)
    for i, f in enumerate(list(O) + FR24): paste(im, f, 3*(24*Z+12) + 8 + (i % 3)*60, 20 + (i // 3)*(24*Z+12), 2)
    im.save(ROOT + '/out/review/hero/tide_fr24.png')
