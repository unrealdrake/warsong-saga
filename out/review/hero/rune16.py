import sys, os; sys.path.insert(0, '.')
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()):
    import rune15
from draw import *
from PIL import Image, ImageDraw
G = [list(r) for r in rune15.G]
def put(y, x, t):
    for i, c in enumerate(t): G[y][x+i] = c
# hair ends at the jaw; a black line closes the head off from the cape
put(6, 2, 'knnsssbs')
put(7, 0, '..kkksbsk')
# cape starts at the shoulders and is cut from the body by a black seam
put(8, 0, 'krrbk')
for y in (9, 10, 11): G[y][4] = 'k'
G = [''.join(r) for r in G]
F = grid(G, 24)
if __name__ == '__main__':
    print('\n'.join(G[:14]))
    import orig
    os.chdir(ROOT)
    Z = 10; im = Image.new('RGB', (3*(24*Z+16) + 3*(24*2+8), 24*Z+30), (74,110,60))
    fr = (orig.frames(orig.tiles(16))[3], rune15.F, F)
    for i, f in enumerate(fr):
        paste(im, f, i*(24*Z+16), 24, Z); paste(im, f, 3*(24*Z+16) + i*(24*2+8), 24, 2)
    d = ImageDraw.Draw(im)
    for i, t in enumerate(('orig 16', 'v15', 'v16')): d.text((i*(24*Z+16)+4, 6), t, fill=(255,255,255))
    im.save(ROOT + '/out/review/hero/rune16.png')
