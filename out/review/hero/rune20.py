import sys, os; sys.path.insert(0, '.')
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()):
    import rune19
from draw import *
from PIL import Image, ImageDraw
import orig
L = '.ldsbcuyrgGmpnkw'
O = [''.join(L[v] for v in r) for r in orig.frames(orig.tiles(16))[3]]
G = [list(r) for r in rune19.G]
# hero head: the ancestor's own head pixels (orig rows 1-7, x4-13) -> rows 0-6, x1-10
for y in range(0, 9):
    for x in range(0, 10): G[y][x] = '.'
for oy in range(1, 8):
    for ox in range(4, 14):
        c = O[oy][ox]
        if c != '.': G[oy-1][ox-3] = c
G[7][1:9] = list('.kkkkkk.')
# unicorn head: the original's raised head of thin strokes (orig rows 3-12, x14-23) -> rows 2-11
for y in range(0, 12):
    for x in range(14, 24): G[y][x] = '.'
for oy in range(3, 13):
    for ox in range(14, 24):
        c = O[oy][ox]
        if c != '.': G[oy-1][ox] = c
G = [''.join(r) for r in G]
F = grid(G, 24)
if __name__ == '__main__':
    for i, r in enumerate(G[:14]): print('%2d' % i, r)
    os.chdir(ROOT)
    Z = 10; im = Image.new('RGB', (3*(24*Z+16) + 3*(24*2+8), 24*Z+30), (74,110,60))
    fr = (orig.frames(orig.tiles(16))[3], rune19.F, F)
    for i, f in enumerate(fr):
        paste(im, f, i*(24*Z+16), 24, Z); paste(im, f, 3*(24*Z+16) + i*(24*2+8), 24, 2)
    d = ImageDraw.Draw(im)
    for i, t in enumerate(('orig 16', 'v19', 'v20')): d.text((i*(24*Z+16)+4, 6), t, fill=(255,255,255))
    im.save(ROOT + '/out/review/hero/rune20.png')
