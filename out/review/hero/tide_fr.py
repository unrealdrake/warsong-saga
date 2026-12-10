import sys, os; sys.path.insert(0, '.')
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()):
    import tide8
from draw import *
from PIL import Image, ImageDraw
S = [list(r) for r in tide8.G]
def cp(g): return [r[:] for r in g]
def put(g, y, x, t):
    assert x + len(t) <= 24, (y, x, t)
    for i, c in enumerate(t):
        if c != ' ': g[y][x+i] = c
def clear_trident(g):
    for y in range(0, 17):
        for x in range(12, 20):
            if y <= 3 or x in (14, 15, 16):
                if g[y][x] in 'yk' and not (x >= 16 and y >= 3 and g[y][x] == 'k' and x != 14 and x != 16 and False):
                    pass
    # rebuild: drop the trident columns, keep the neck outline (x16 is the neck's left outline)
    for y in range(0, 4):
        for x in range(12, 19): g[y][x] = '.'
    for y in range(4, 17):
        g[y][14] = '.'; g[y][15] = '.'
# --- strike: trident thrust forward over the neck
A = cp(S); clear_trident(A)
for y in range(0, 4):           # restore fin pixels wiped above
    for x in range(19, 24): A[y][x] = S[y][x]
put(A, 13, 1, 'knuklwllldkk')          # arm reaching forward
put(A, 14, 1, 'knuklllddkdk')
put(A, 12, 11, 'kkkkkkkkk'); put(A, 13, 11, 'ssyyyyyyyy'); put(A, 14, 11, 'kkkkkkkkk')
put(A, 13, 11, 'ss')
put(A, 10, 20, 'kkkk'); put(A, 11, 20, 'kyyy'); put(A, 12, 20, 'kykk'); put(A, 13, 20, 'yyyy')
put(A, 14, 20, 'kykk'); put(A, 15, 20, 'kyyy'); put(A, 16, 20, 'kkkk')
put(A, 15, 11, 'k'); put(A, 15, 12, 'k')
# --- wind-up: trident drawn back and high, jaws wide open, tail tip lifted
B = cp(S)
put(B, 7, 17, 'kucuunkk'); put(B, 8, 16, 'kuukk...'); put(B, 9, 16, 'kunwkwk.'); put(B, 10, 16, 'kcuunk')
put(B, 21, 17, '.kk'); put(B, 20, 17, 'kck'); put(B, 19, 18, 'kwk')
FR = [S, A, B]
FR = [grid([''.join(r) for r in g], 24) for g in FR]
if __name__ == '__main__':
    os.chdir(ROOT)
    import orig
    O = orig.frames(orig.tiles(22))[3:6]
    Z = 8; im = Image.new('RGB', (3*(24*Z+12), 2*(24*Z+12) + 70), (74,110,60))
    for i, f in enumerate(O): paste(im, f, i*(24*Z+12), 0, Z)
    for i, f in enumerate(FR): paste(im, f, i*(24*Z+12), 24*Z+12, Z)
    for i, f in enumerate(O + FR): paste(im, f, i*56, 2*(24*Z+12) + 10, 2)
    im.save(ROOT + '/out/review/hero/tide_fr.png')
