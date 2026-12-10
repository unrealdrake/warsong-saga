import sys, os; sys.path.insert(0, '.'); _H = os.getcwd()
sys.path[:0] = ['../spr', '../../../tools', '../../../saga']
import orig
os.chdir(_H)
from draw import *
from PIL import Image, ImageDraw
L = '.ldsbcuyrgGmpnkw'
O = [''.join(L[v] for v in r) for r in orig.frames(orig.tiles(23))[3]]
G = [list(r) for r in O]          # Lance and his white wyvern, pixel for pixel; new: wing, cape, dragon lance
def put(y, x, t):
    assert x + len(t) <= 24, (y, x, t)
    for i, c in enumerate(t):
        if c != ' ': G[y][x+i] = c
# a great membrane wing raised behind the rider: bone spars light, membrane grey, dark trailing edge
WING = {0: "k....", 1: "klk..", 2: "kdlk.", 3: "kddlk", 4: "kdldk", 5: "kddk."}
for y, r in WING.items():
    for i, c in enumerate(r):
        if c != '.' and G[y][i] == '.': G[y][i] = c
# red cape streaming back in the wind, gold hem
put(6, 1, 'kkkk')
put(7, 0, 'krrrbk')
put(8, 0, 'krbrrk')
put(9, 1, 'kyyyk')
# dragon lance: gold bands behind the head, long steel point with flanges
put(11, 1, 'sbsb')
put(10, 19, 'kkk'); put(11, 16, 'yyylwwk'); put(12, 19, 'kdk')
put(10, 22, 'k.'); put(12, 22, 'k.')
G = [''.join(r) for r in G]
F = grid(G, 24)
if __name__ == '__main__':
    for i, r in enumerate(G): print('%2d' % i, r)
    os.chdir(ROOT)
    Z = 10; im = Image.new('RGB', (2*(24*Z+16) + 2*(24*2+8), 24*Z+30), (74,110,60))
    for i, f in enumerate((orig.frames(orig.tiles(23))[3], F)):
        paste(im, f, i*(24*Z+16), 24, Z); paste(im, f, 2*(24*Z+16) + i*(24*2+8), 24, 2)
    d = ImageDraw.Draw(im)
    for i, t in enumerate(('orig 23', 'Dragon Lord v1')): d.text((i*(24*Z+16)+4, 6), t, fill=(255,255,255))
    im.save(ROOT + '/out/review/hero/drag1.png')
