import sys, os; sys.path.insert(0, '.'); _H = os.getcwd()
sys.path[:0] = ['../spr', '../../../tools', '../../../saga']
import orig
os.chdir(_H)
from draw import *
from PIL import Image, ImageDraw
L = '.ldsbcuyrgGmpnkw'
# Sword Saint 91 v3: final tier of class 7 (red samurai). Head = orig 7 rows 0-5 pixel for pixel.
# Black-lacquered lamellar armour (k/d plates, l highlight upper-left, red lacing), gold trim,
# dark-red cape behind, long nodachi. Two stances: A raised (hasso), B lowered forward like the ancestor.
O = [''.join(L[v] for v in r) for r in orig.frames(orig.tiles(7))[0]]
def base():
    return [list(r) if y < 6 else list('.' * 16) for y, r in enumerate(O)]
BODY = {
6:  "krrkkdlddyk.....",
7:  "krrkllddyyk.....",
8:  "krrkrrrrrkk.....",
9:  "krbkldddkssk....",
10: "krbkrrrrrkkk....",
11: "krbkyyyyyyk.....",
12: "krbkldkkldk.....",
13: "kybkrrk.krrk....",
14: ".kykdlk..kdlk...",
15: "..kkkkk..kkkkk..",
}
def body(G):
    for y, r in BODY.items():
        for x, c in enumerate(r):
            if c != '.': G[y][x] = c
A_SWORD = [(15, 1, 'w'), (14, 2, 'w'), (13, 3, 'w'), (12, 4, 'w'), (11, 5, 'w'),
           (15, 2, 'l'), (14, 3, 'l'), (13, 4, 'l'), (12, 5, 'l'),
           (14, 1, 'k'), (13, 2, 'k'), (12, 3, 'k'), (11, 4, 'k'), (10, 5, 'k'), (15, 0, 'k'),
           (15, 3, 'k'), (14, 4, 'k'), (13, 5, 'k'),
           (10, 6, 'y'), (11, 6, 'y'), (12, 6, 'k'), (11, 7, 'k'), (10, 7, 'r'), (9, 8, 'r'), (10, 8, 'k')]
B_SWORD = [(11, 10, 'r'), (12, 10, 'y'), (12, 9, 'y'), (12, 11, 'k'), (13, 11, 'w'), (14, 12, 'w'), (15, 13, 'w'),
           (13, 12, 'l'), (14, 13, 'l'), (15, 14, 'l'), (14, 11, 'k'), (15, 12, 'k'), (13, 13, 'k'), (14, 14, 'k'),
           (13, 10, 'k'), (13, 9, 'k'), (11, 11, 'k')]
def make(sw):
    G = base(); body(G)
    for x, y, c in sw: G[y][x] = c
    return [''.join(r) for r in G]
A = make(A_SWORD); B = make(B_SWORD)
if __name__ == '__main__':
    print('\n'.join(A)); print(); print('\n'.join(B))
    os.chdir(ROOT)
    Z = 12; fr = [(orig.frames(orig.tiles(7))[0], 'orig 7'), (grid(A, 16), 'A raised'), (grid(B, 16), 'B lowered')]
    n = len(fr); im = Image.new('RGB', (n*(16*Z+16) + n*44, 16*Z+30), (74,110,60)); d = ImageDraw.Draw(im)
    for i, (f, t) in enumerate(fr):
        paste(im, f, i*(16*Z+16), 24, Z); d.text((i*(16*Z+16)+4, 6), t, fill=(255,255,255)); paste(im, f, n*(16*Z+16) + i*44, 24, 2)
    im.save(ROOT + '/out/review/hero/saint3.png')
