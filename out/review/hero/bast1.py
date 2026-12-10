import sys, os; sys.path.insert(0, '.'); _H = os.getcwd()
sys.path[:0] = ['../spr', '../../../tools', '../../../saga']
import orig
os.chdir(_H)
from draw import *
from PIL import Image, ImageDraw
L = '.ldsbcuyrgGmpnkw'
O = [''.join(L[v] for v in r) for r in orig.frames(orig.tiles(19))[3]]
G = [list(r) for r in O]          # Bayard and his orange beast, pixel for pixel; new: halberd, tower shield, barding
def put(y, x, t):
    assert x + len(t) <= 24, (y, x, t)
    for i, c in enumerate(t):
        if c != ' ': G[y][x+i] = c
# halberd: axe blade on the spear shaft
put(1, 15, 'kk'); put(2, 15, 'llk'); put(3, 15, 'wldk'); put(4, 15, 'lldk'); put(5, 15, 'llk'); put(6, 15, 'kk')
# tower shield on the near side: steel rim, blue field lit from the upper left, gold boss
SH = {
10: "kkkkkkk",
11: "klllllk",
12: "kucuunk",
13: "kcuyunk",
14: "kuyyynk",
15: "kuuyunk",
16: "kuuunnk",
17: "kunnnnk",
18: "kdddddk",
19: ".kkkkk.",
}
for y, r in SH.items():
    for i, c in enumerate(r):
        if c != '.': G[y][5+i] = c
# steel barding plate on the beast's back, gold rivets
put(12, 12, 'kwllldk')
put(13, 12, 'kldydlk')
put(14, 12, 'kkkkkkk')
G = [''.join(r) for r in G]
F = grid(G, 24)
if __name__ == '__main__':
    for i, r in enumerate(G): print('%2d' % i, r)
    os.chdir(ROOT)
    Z = 10; im = Image.new('RGB', (2*(24*Z+16) + 2*(24*2+8), 24*Z+30), (74,110,60))
    fr = (orig.frames(orig.tiles(19))[3], F)
    for i, f in enumerate(fr):
        paste(im, f, i*(24*Z+16), 24, Z); paste(im, f, 2*(24*Z+16) + i*(24*2+8), 24, 2)
    d = ImageDraw.Draw(im)
    for i, t in enumerate(('orig 19', 'Bastion v1')): d.text((i*(24*Z+16)+4, 6), t, fill=(255,255,255))
    im.save(ROOT + '/out/review/hero/bast1.png')
