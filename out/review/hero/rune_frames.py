import sys, os; sys.path.insert(0, '.')
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()):
    import rune20
from draw import *
S = [list(r) for r in rune20.G]
def cp(g): return [r[:] for r in g]
def put(g, y, x, t):
    assert x + len(t) <= 24, (y, x, t)
    for i, c in enumerate(t):
        if c != ' ': g[y][x+i] = c
# stand: shoulders under the head (row 8 was left empty)
put(S, 8, 0, 'krrbkywllk')
# cleanup 2026-12-09: no 2x2 black blocks
for y in (13, 14, 15):
    if S[y][10] == 'k' and S[y][11] == 'k': S[y][10] = 'd'
# ---- strike: arm raised, rune blade levelled forward over the unicorn's head
A = cp(S)
for y in range(0, 9):
    for x in (11, 12):
        if A[y][x] != '.' or True: A[y][x] = '.'
put(A, 0, 12, 'kykkkkkkk')
put(A, 1, 11, 'klywcwcwcwk')
put(A, 2, 11, 'klykkkkkkk')
put(A, 3, 11, 'ldk')
for y in (4, 5, 6): put(A, y, 11, 'ldk')
put(A, 7, 11, 'ld')
put(A, 8, 10, 'lld')
put(A, 3, 18, 'l')
# ---- rear: the unicorn rears, forelegs folded high, sword held up
B = cp(S)
for y in range(17, 23):
    for x in range(13, 24): B[y][x] = '.'
put(B, 16, 17, 'k')
put(B, 17, 14, 'lllllldk')
put(B, 18, 14, 'kdddddlldk')
put(B, 19, 14, 'k.ldk..lldk'[:10])
put(B, 20, 15, 'ldk...kkk')
put(B, 21, 15, 'kkk')
FR24 = [grid([''.join(r) for r in g], 24) for g in (S, A, B)]
G_S, G_A, G_B = (tuple(''.join(r) for r in g) for g in (S, A, B))
if __name__ == '__main__':
    for g in (G_A, G_B): print('\n'.join(g)); print()
    from PIL import Image, ImageDraw
    import orig
    os.chdir(ROOT)
    O = orig.frames(orig.tiles(16))[3:6]
    Z = 8; im = Image.new('RGB', (3*(24*Z+12) + 200, 2*(24*Z+12)), (74,110,60))
    for i, f in enumerate(O): paste(im, f, i*(24*Z+12), 0, Z)
    for i, f in enumerate(FR24): paste(im, f, i*(24*Z+12), 24*Z+12, Z)
    for i, f in enumerate(list(O) + FR24): paste(im, f, 3*(24*Z+12) + 8 + (i % 3)*60, 20 + (i // 3)*(24*Z+12), 2)
    im.save(ROOT + '/out/review/hero/rune_fr24.png')
