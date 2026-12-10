import sys, os; sys.path.insert(0, '.'); _H = os.getcwd()
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()):
    import drag2, orig
os.chdir(_H)
from draw import *
from PIL import Image, ImageDraw
G = [list(r) for r in drag2.G]
def lance(y, x): return 10 <= y <= 12 and (x <= 5 or x >= 16)
def wyvern(y, x): return not lance(y, x) and (y >= 11 or (x >= 14 and y <= 10))
# black wyvern: white -> dark grey base, grey -> navy-black shadow, dark -> black;
# a grey rim light where the body meets the outline on the lit (upper/left) side
SRC = [r[:] for r in G]
for y in range(24):
    for x in range(24):
        if not wyvern(y, x): continue
        c = SRC[y][x]
        if c == 'w':
            lit = (y > 0 and SRC[y-1][x] == 'k') or (x > 0 and SRC[y][x-1] == 'k')
            G[y][x] = 'l' if lit else 'd'
        elif c == 'l': G[y][x] = 'p'
        elif c == 'd': G[y][x] = 'k' if False else 'n'
G = [''.join(r) for r in G]
F = grid(G, 24)
if __name__ == '__main__':
    for i, r in enumerate(G): print('%2d' % i, r)
    os.chdir(ROOT)
    Z = 10; im = Image.new('RGB', (3*(24*Z+16) + 3*(24*2+8), 24*Z+30), (74,110,60))
    for i, f in enumerate((orig.frames(orig.tiles(23))[3], drag2.F, F)):
        paste(im, f, i*(24*Z+16), 24, Z); paste(im, f, 3*(24*Z+16) + i*(24*2+8), 24, 2)
    d = ImageDraw.Draw(im)
    for i, t in enumerate(('orig 23', 'white (v2)', 'black (v3)')): d.text((i*(24*Z+16)+4, 6), t, fill=(255,255,255))
    im.save(ROOT + '/out/review/hero/drag5.png')
