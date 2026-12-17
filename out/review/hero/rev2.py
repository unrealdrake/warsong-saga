import sys, os, io, contextlib; sys.path.insert(0, '.'); _H = os.getcwd()
sys.path[:0] = ['../spr', '../../../tools', '../../../saga']
import orig
os.chdir(_H)
import sprites2_classes as SC
from draw import *
from PIL import Image, ImageDraw
with contextlib.redirect_stdout(io.StringIO()): import rev1
L = '.ldsbcuyrgGmpnkw'
# Revenant 104 v2: four concepts side by side for the user to choose ("покажи как каждый может выглядеть"):
#  A Pale King (rev1: the King's head drained, black plate, tattered purple cape, greatsword point-down)
#  B skeleton king: a skull in a gold crown, ice-blue glowing eye socket, the same black plate / cape / greatsword
#  C demon after Chaos (60): a hunched horned dark beast, red eyes, blue fire, claws forward
#  D the present 104 (grey-hatted knight, pale bearded face, magenta chest) redrawn big: its 16x16 head kept, sword up
W = 24
def new(): return [list('.' * W) for _ in range(W)]
def put(G, y, x, t):
    for i, c in enumerate(t):
        if c != ' ' and 0 <= x + i < W and 0 <= y < W: G[y][x + i] = c
def body(G, cape='p', capesh='n', plate=('l', 'd'), tab=('p', 'n'), y0=7):
    for y in range(y0, 21):
        x0 = 6 - (y - y0) // 3
        put(G, y, x0, 'k' + cape * (8 - x0 - 2) + capesh + 'k')
    for x, hh in ((1, 21), (2, 22), (3, 20), (4, 22), (5, 21), (6, 22), (7, 21)):
        for y in range(20, hh + 1): put(G, y, x, cape if y < hh else 'k')
    a, b = plate
    put(G, 7, 7, 'k' + a * 3 + b * 3 + 'k'); put(G, 8, 6, 'k' + a * 3 + b * 4 + 'k')
    put(G, 9, 6, 'k' + a + b + 'w' + a + b * 4 + 'k'); put(G, 10, 6, 'k' + a + b * 2 + a + b * 4 + 'k')
    put(G, 11, 7, 'kyyyyyyk')
    for y in range(12, 21): put(G, y, 7, 'k' + tab[0] * 4 + tab[1] * 2 + 'k')
    for y in range(16, 21): G[y][9] = 'k'
    for y in range(17, 21): put(G, y, 14, 'k' + a + b + 'k')
    put(G, 21, 7, 'kyyyyyyk'); put(G, 22, 8, 'kddk'); put(G, 22, 13, 'k' + a * 2 + b + 'k')
    put(G, 23, 7, 'kkkk'); put(G, 23, 13, 'kkkkk')
def sword_down(G):
    put(G, 9, 14, 'k' + 'lld' + 'k'); put(G, 10, 15, 'klllk'); put(G, 11, 16, 'kssk')
    put(G, 7, 18, 'kyk'); put(G, 8, 18, 'kdk'); put(G, 9, 18, 'kdk'); put(G, 10, 18, 'kdk')
    put(G, 11, 15, 'kyyyyyyyk')
    for y in range(12, 23): put(G, y, 17, 'kwlk')
    put(G, 22, 17, 'kwk')
    for y in range(13, 22, 2): G[y][19] = 'c'
def wisps(G, pts):
    for x, y in pts:
        if G[y][x] == '.': G[y][x] = '+'
# A
A = [list(r) for r in rev1.S]
# B skeleton king
B = new(); body(B); sword_down(B)
SK = ["..y.y.y..",
      ".kyyryyk.",
      "kwwwwwwwk",
      "klwwwkkwk",
      "klwwwkcwk",
      "kllwwwwwwk",
      ".kllkwkwk",
      "..kwkwkwk",
      "...kkkk.."]
for y, r in enumerate(SK):
    for x, c in enumerate(r):
        if c != '.': B[y][x + 7] = c
wisps(B, ((21, 21), (22, 18), (20, 15), (1, 23), (12, 23), (4, 3), (19, 4)))
# C demon after Chaos: hunched horned beast
C = new()
rows = {0: "..............kw......",
        1: ".............klwk..k...",
        2: "...........kkddlwkklk..",
        3: "..........kddddddkllk..",
        4: ".........kdlddddddkk...",
        5: "........kdlldddrdrdk...",
        6: "......kkdlldddddddddk..",
        7: ".....kddlldddkwkwkwkk..",
        8: "....kdllldddddkkkkkk...",
        9: "...kdllldddddddddk.....",
        10: "..kdllldddddddcddddk...",
        11: "..kdlldddddddcucdkkdk..",
        12: "..kdlldddddddducdkwkwk.",
        13: "..kdllddddddddddk.k.k..",
        14: "..kdlldddddddddddk.....",
        15: "..kdlddddkkddddddk.....",
        16: "..kdldddk..kdddddk.....",
        17: "...kdddk...kddddk......",
        18: "...kdddk....kdddk......",
        19: "..kdddk.....kdddk......",
        20: "..kdddk.....kddddk.....",
        21: ".kwkwk.....kwkwkk......",
        22: "................"}
for y, r in rows.items():
    for x, c in enumerate(r):
        if c != '.' and x < W: C[y][x] = c
for x, y in ((1, 9), (0, 12), (1, 15), (19, 9), (21, 3), (3, 6), (22, 15)): C[y][x] = '+'
for x, y in ((2, 11), (1, 13)): C[y][x] = '*'
# D the present look, big: its 16x16 head kept, grey armour, magenta chest, sword raised
O = [''.join(L[v] for v in r) for r in SC.pixels(104)[0]]
D = new()
body(D, cape='d', capesh='k', plate=('l', 'd'), tab=('m', 'p'))
for y in range(7):
    for x, c in enumerate(O[y][:11]):
        if c != '.': D[y + 1][x + 5] = c
put(D, 9, 14, 'kllk'); put(D, 8, 16, 'kllk'); put(D, 7, 18, 'kssk')
for y in range(0, 7): put(D, y, 18, 'kwlk')
put(D, 7, 16, 'kyyyyyyk'[:0]); put(D, 6, 16, 'kyyyyyk')
VARS = [(A, 'A Pale King'), (B, 'B skeleton king'), (C, 'C demon (Chaos)'), (D, 'D present look, big')]
if __name__ == '__main__':
    os.chdir(ROOT)
    Z = 9
    im = Image.new('RGB', (4 * (24 * Z + 30) + 20, 24 * Z + 110), (74, 110, 60)); d = ImageDraw.Draw(im)
    for i, (g, t) in enumerate(VARS):
        S = [''.join(r) for r in g]
        x = 10 + i * (24 * Z + 30)
        d.text((x, 6), t, fill=(255, 255, 255))
        paste(im, grid(S, 24), x, 24, Z)
        paste(im, grid(S, 24), x + 80, 24 * Z + 36, 2)
    im.save(ROOT + '/out/review/hero/rev2.png')
