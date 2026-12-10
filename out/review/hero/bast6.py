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
# the ancestor's spear ran right in front of the face: remove it, close the face with an outline
for y in range(0, 10):
    for x in (13, 14, 15):
        G[y][x] = '.'
for y in range(3, 9):
    if G[y][12] != '.' and G[y][12] != 'k': G[y][13] = 'k'
put(3, 12, '.'); put(9, 12, 'kk.')
# armoured arm reaches forward to a halberd held clear of the face
put(9, 11, 'kllldk')
put(10, 13, 'dbkk')
for y in range(0, 10):
    G[y][16] = 'k'; G[y][17] = 's' if y % 2 else 'b'; G[y][18] = 'k'
put(9, 15, 'kllk')
put(0, 16, 'kwk')
put(1, 18, 'kk'); put(2, 18, 'wlk'); put(3, 18, 'wlldk'); put(4, 18, 'wlldk'); put(5, 18, 'wldk'); put(6, 18, 'kk')
put(2, 14, 'kk'); put(3, 14, 'kl'); put(4, 15, 'k')
# tower shield on the near side: steel rim, blue field lit from the upper left, gold boss
SH = {
10: "kyyyyyk",
11: "kyunnbk",
12: "kunynbk",
13: "kuyyybk",
14: "kunynbk",
15: "kunnnbk",
16: "kunnnbk",
17: "kybbbbk",
18: ".kkkkk.",
}
for y, r in SH.items():
    for i, c in enumerate(r):
        if c != '.': G[y][5+i] = c
# halberd butt ends at the gauntlet
put(10, 16, 'k')
# armoured beast: banded iron plates over the hump with a gold trim, two spikes on top; iron mask over the brow
put(11, 12, 'kdkdk')
put(12, 12, 'kwlllk')
put(13, 12, 'kllldbk')
put(14, 12, 'kyyyyybk')
put(15, 12, 'kwllllldk')
put(16, 12, 'kllddddk')
put(17, 12, 'kyyyyyk')
put(16, 20, 'k')
put(15, 20, 'k'); put(16, 17, 'dk'); 
for y in range(12, 18): G[y][12] = G[y][13]   # shield rim is the separator: no double black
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
    for i, t in enumerate(('orig 19', 'Bastion v6')): d.text((i*(24*Z+16)+4, 6), t, fill=(255,255,255))
    im.save(ROOT + '/out/review/hero/bast6.png')
