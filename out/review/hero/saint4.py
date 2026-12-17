import sys, os; sys.path.insert(0, '.'); _H = os.getcwd()
sys.path[:0] = ['../spr', '../../../tools', '../../../saga']
import orig
os.chdir(_H)
from draw import *
from PIL import Image, ImageDraw
import saint3
L = '.ldsbcuyrgGmpnkw'
# Sword Saint 91, 24x24 battle stance draft: orig 7 head pixel for pixel (rows 0-5 -> rows 3-8, cols +4),
# tall black-lacquered samurai armour with red lacing and gold trim, big dark-red cape with gold hem,
# a long nodachi raised in both hands to the upper right.
O = saint3.O
W = 24
G = [list('.' * W) for _ in range(W)]
HX, HY = 4, 3
for y in range(6):
    for x, c in enumerate(O[y]):
        if c != '.': G[y + HY][x + HX] = c
BODY = {
9:  "...krrrkkdllldddyk......",
10: "..krrrkkllldddyyyk......",
11: "..krrrkrrrrrrrkyyk......",
12: "..krrbkllddddddkkk......",
13: ".krrrbkrrrrrrrrkssk.....",
14: ".krrrbklddddddkkssk.....",
15: ".krrrbkyyyyyyyyk........",
16: ".krrbbkldlkkldlk........",
17: ".krrbbkrrrkkrrrk........",
18: "krrrbbkldlk.kldk........",
19: "krrrbbkldlk.kdlk........",
20: "krrbbbkldlk..kdlk.......",
21: "kyrbbbkldlk..kldlk......",
22: "kyyyybkddk...kkddk......",
23: ".kkkkkkkkkk..kkkkkk.....",
}
for y, r in BODY.items():
    for x, c in enumerate(r):
        if c != '.': G[y][x] = c
def line(x0, y0, x1, y1):
    pts = []; n = max(abs(x1 - x0), abs(y1 - y0))
    for i in range(n + 1):
        pts.append((round(x0 + (x1 - x0) * i / n), round(y0 + (y1 - y0) * i / n)))
    return pts
# upright nodachi held before the body: hilt in the hands, gold guard, long 2px blade (lit w, shade l) to the top
G[12][19] = 'r'; G[11][19] = 'r'; G[12][18] = 'k'; G[11][18] = 'k'
for x in (18, 19, 20, 21): G[10][x] = 'y'
for y in range(0, 10):
    G[y][19] = 'w'; G[y][20] = 'l'
G[0][20] = '.'
S = [''.join(r) for r in G]
if __name__ == '__main__':
    print('\n'.join(S))
    os.chdir(ROOT)
    Z = 10
    fr = [(grid(saint3.A, 16), 'small A'), (grid(S, 24), 'battle 24x24 B')]
    im = Image.new('RGB', (16*Z + 24*Z + 60 + 120, 24*Z + 30), (74,110,60)); d = ImageDraw.Draw(im)
    x = 0
    for f, t in fr:
        paste(im, f, x, 24 + (24 - len(f)) * Z, Z); d.text((x + 4, 6), t, fill=(255,255,255)); x += len(f[0]) * Z + 20
    paste(im, fr[0][0], x, 24 + 8*2, 2); paste(im, fr[1][0], x + 44, 24, 2)
    im.save(ROOT + '/out/review/hero/saint4.png')
