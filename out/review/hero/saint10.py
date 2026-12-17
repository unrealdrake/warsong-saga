import sys, os; sys.path.insert(0, '.'); _H = os.getcwd()
sys.path[:0] = ['../spr', '../../../tools', '../../../saga']
os.chdir(_H)
from draw import *
from PIL import Image, ImageDraw
import saint9
# Sword Saint v10: v9 still read as hunched - the cape bulged out behind the shoulders, past the back of the helm.
# Now the cape hangs straight down under the back of the head (no shoulder bulge) and flares only below the waist;
# the armour/legs move 1px right so the head sits over the back, the sword is redrawn from the new hands.
W = 24
B = [list(r) for r in saint9.S]
for x in range(15, W):                       # drop the old sword
    for y in range(11, W):
        if B[y][x] in 'wly': B[y][x] = '.'
CAPE = {7: "....kr", 8: "...krr", 9: "...krr", 10: "...krb", 11: "...krb", 12: "...krb", 13: "..krrb", 14: "..krrb",
        15: "..krbb", 16: "..krbb", 17: ".krrbb", 18: ".krrbb", 19: ".krbbb", 20: "krrbbb", 21: "kyrbbb",
        22: "kyyyyy", 23: ".kkkkk"}
G = [list(r) for r in saint9.S[:7]] + [list('.' * W) for _ in range(7, W)]
for y in range(7, W):
    body = B[y][5:W - 1]
    G[y] = list(CAPE[y]) + body
    G[y] = (G[y] + ['.'] * W)[:W]
for x, y in ((16, 12), (17, 12), (16, 13)): G[y][x] = 'y'
for i in range(7):
    G[13 + i][17 + i] = 'w'; G[14 + i][17 + i] = 'l'
S = [''.join(r) for r in G]
if __name__ == '__main__':
    print('\n'.join(S))
    os.chdir(ROOT)
    Z = 10
    import saint6
    fr = [(grid(saint6.S, 24), 'v6'), (grid(saint9.S, 24), 'v9'), (grid(S, 24), 'v10')]
    im = Image.new('RGB', (24*Z*3 + 40 + 150, 24*Z + 30), (74,110,60)); d = ImageDraw.Draw(im)
    x = 0
    for f, t in fr:
        paste(im, f, x, 24, Z); d.text((x + 4, 6), t, fill=(255,255,255)); x += 24 * Z + 20
    for i, (f, t) in enumerate(fr): paste(im, f, x + i * 50, 24, 2)
    im.save(ROOT + '/out/review/hero/saint10.png')
