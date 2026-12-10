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
# a long nodachi lowered forward at 45 degrees.
O = saint3.O
W = 24
G = [list('.' * W) for _ in range(W)]
HX, HY = 6, 3
for y in range(6):
    for x, c in enumerate(O[y]):
        if c != '.': G[y + HY][x + HX] = c
BODY = {
9:  ".....krkkdllddyyk.......",
10: "....krrkklldddyyyk......",
11: "....krrkklddddkyyk......",
12: "...krrbkkrrrrrkdkk......",
13: "...krrbkkldddkkdssk.....",
14: "...krrbkkrrryrkkssk.....",
15: "...krrbkkldldkk.........",
16: "...krbbkkldkldk.........",
17: "...krbbkkdlkkdlk........",
18: "..krrbbkkldk.kdlk.......",
19: "..krrbbk.kldk.kdlk......",
20: "..krrbbk.kldk..kdlk.....",
21: "..kyrbbk.kldk..kldk.....",
22: "..kyyyyk.kddk..kkddk....",
23: "...kkkk..kkkk...kkkkk...",
}
for y, r in BODY.items():
    for x, c in enumerate(r):
        if c != '.': G[y][x] = c
def line(x0, y0, x1, y1):
    pts = []; n = max(abs(x1 - x0), abs(y1 - y0))
    for i in range(n + 1):
        pts.append((round(x0 + (x1 - x0) * i / n), round(y0 + (y1 - y0) * i / n)))
    return pts
for y in range(10, 18):          # single 1px black line between cape and armour (no double black column)
    if G[y][7] == 'k' and G[y][8] == 'k': G[y][7] = G[y][6]
# room for a long blade: whole figure 2px to the left, then the nodachi lowered forward at 45 degrees
# (like the ancestor's sword): hilt out of the hands, gold guard, 2px blade (lit w above, shade l below)
G = [r[2:] + ['.', '.'] for r in G]
G[15][16] = 'r'
for x, y in ((17, 15), (18, 15), (17, 16)): G[y][x] = 'y'
for i in range(6):
    G[16 + i][18 + i] = 'w'; G[17 + i][18 + i] = 'l'
S = [''.join(r) for r in G]
if __name__ == '__main__':
    print('\n'.join(S))
    os.chdir(ROOT)
    Z = 10
    import saint6
    fr = [(grid(saint6.S, 24), 'v6'), (grid(S, 24), 'v7 sword 45')]
    im = Image.new('RGB', (24*Z*2 + 60 + 120, 24*Z + 30), (74,110,60)); d = ImageDraw.Draw(im)
    x = 0
    for f, t in fr:
        paste(im, f, x, 24 + (24 - len(f)) * Z, Z); d.text((x + 4, 6), t, fill=(255,255,255)); x += len(f[0]) * Z + 20
    paste(im, fr[0][0], x, 24, 2); paste(im, fr[1][0], x + 44, 24, 2)
    im.save(ROOT + '/out/review/hero/saint7.png')
