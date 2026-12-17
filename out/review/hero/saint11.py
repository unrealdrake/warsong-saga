import sys, os; sys.path.insert(0, '.'); _H = os.getcwd()
sys.path[:0] = ['../spr', '../../../tools', '../../../saga']
import io, contextlib
os.chdir(_H)
with contextlib.redirect_stdout(io.StringIO()):
    import saint_all
from draw import *
from PIL import Image, ImageDraw
# Sword Saint lower body, two directions (the long coat read as "on wheels", the plain legs as felt boots):
#  A - wide A-stance: short gold-hemmed tassets, legs apart, knee cops, tapered greaves, dark boots planted outward
#  C - the red cloak wraps the front down to the shins in pointed folds; the near leg steps out through the slit
def base():
    g = [r[:] for r in saint_all.S]
    for y in range(13, 24):
        for x in range(0 if y >= 21 else 6, 19):
            if x >= 16 and g[y][x] in 'wly': continue
            if x < 6 and y < 21: continue
            g[y][x] = '.'
    return g
def put(g, y, x, t):
    for i, c in enumerate(t):
        if c != ' ': g[y][x + i] = c
def cape_bottom(g):                   # the back cape, as approved
    put(g, 21, 0, 'kyrbbb'); put(g, 22, 0, 'kyyyyy')
A = base(); cape_bottom(A)
put(A, 13, 6, 'kldddkldddk'); put(A, 14, 6, 'kldddkldddk'); put(A, 15, 6, 'kyyyykyyyyk')
for y, x, t in ((16, 7, 'ldd'), (17, 7, 'ldd'), (18, 6, 'lwd'), (19, 6, 'ldd'), (20, 6, 'ld'), (21, 5, 'kdd'), (22, 4, 'dddd'),
                (16, 12, 'lld'), (17, 12, 'lld'), (18, 13, 'wld'), (19, 13, 'lld'), (20, 14, 'ld'), (21, 14, 'ddd'),
                (22, 14, 'ddddd')):
    put(A, y, x, t)
C = base(); cape_bottom(C)
for y in range(13, 22):
    e = 12 + (y - 13) // 4                                     # the cloak's front edge widens downward
    row = 'k'
    for x in range(7, e + 1):
        k = (x - 7) % 4
        row += 'r' if k in (0, 1) else ('b' if k == 2 else 'k')
    put(C, y, 6, row + 'k')
put(C, 21, 7, 'yy'); put(C, 21, 11, 'yy'); put(C, 20, 9, 'y'); put(C, 20, 13, 'y')  # pointed gold-edged folds
for y, x, t in ((16, 14, 'lld'), (17, 14, 'lld'), (18, 14, 'wld'), (19, 14, 'lld'), (20, 15, 'ld'), (21, 15, 'ld'),
                (22, 14, 'ddddd'), (22, 8, 'ddd')):
    put(C, y, x, t)
VARS = {'A': A, 'C': C}
if __name__ == '__main__':
    for k, g in VARS.items(): print(k); print('\n'.join(''.join(r) for r in g))
    os.chdir(ROOT)
    Z = 12
    fr = [(grid([''.join(r) for r in saint_all.S], 24), 'coat (no)'), (grid([''.join(r) for r in A], 24), 'A stance'),
          (grid([''.join(r) for r in C], 24), 'C cloak')]
    im = Image.new('RGB', (len(fr) * (24 * Z + 20) + 160, 24 * Z + 30), (74, 110, 60)); d = ImageDraw.Draw(im)
    x = 0
    for f, t in fr:
        paste(im, f, x, 24, Z); d.text((x + 4, 6), t, fill=(255, 255, 255)); x += 24 * Z + 20
    for i, (f, t) in enumerate(fr): paste(im, f, x + i * 52, 24, 2)
    im.save(ROOT + '/out/review/hero/saint11.png')
