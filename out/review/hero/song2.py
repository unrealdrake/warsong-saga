import sys, os; sys.path.insert(0, '.'); _H = os.getcwd()
sys.path[:0] = ['../spr', '../../../tools', '../../../saga']
import orig
os.chdir(_H)
from draw import *
from PIL import Image, ImageDraw
L = '.ldsbcuyrgGmpnkw'
def frm(n): return [list(''.join(L[v] for v in r)) for r in orig.frames(orig.tiles(31))[n]]
G = frm(0)                     # Mina, pixel for pixel; new: lyre-staff, gold-trimmed robe
def put(y, x, t):
    assert x + len(t) <= 16, (y, x, t)
    for i, c in enumerate(t):
        if c != ' ': G[y][x+i] = c
# the staff head becomes a golden lyre with silver strings
for y in range(0, 6):
    for x in range(11, 16): G[y][x] = '.'
put(0, 10, 'kkkkkk')
put(1, 10, 'yyyyyy')
put(2, 10, 'ykwkwy')
put(3, 10, 'ykwkwy')
put(4, 10, 'kyklyk')
put(5, 10, '.kyyk.')
put(6, 11, 'ksk.')
# gold belt and a gold hem on the robe
put(9, 5, 'yyyy')
put(15, 4, 'yyyy')
G = [''.join(r) for r in G]
F = grid(G, 16)
if __name__ == '__main__':
    for i, r in enumerate(G): print('%2d' % i, r)
    os.chdir(ROOT)
    Z = 14; im = Image.new('RGB', (2*(16*Z+16) + 2*(16*2+8), 16*Z+30), (74,110,60))
    for i, f in enumerate((orig.frames(orig.tiles(31))[0], F)):
        paste(im, f, i*(16*Z+16), 24, Z); paste(im, f, 2*(16*Z+16) + i*(16*2+8), 24, 2)
    d = ImageDraw.Draw(im)
    for i, t in enumerate(('orig 31 (Mina)', 'Songkeeper v2')): d.text((i*(16*Z+16)+4, 6), t, fill=(255,255,255))
    im.save(ROOT + '/out/review/hero/song2.png')
