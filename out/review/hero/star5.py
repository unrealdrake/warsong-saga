import sys, os; sys.path.insert(0, '.'); _H = os.getcwd()
sys.path[:0] = ['../spr', '../../../tools', '../../../saga']
import io, contextlib
os.chdir(_H)
with contextlib.redirect_stdout(io.StringIO()):
    import star4
from draw import *
from PIL import Image, ImageDraw
# Star Ranger 94 v5 idea (user: "может, сюрикен не в тему?"): instead of the steel shuriken a five-pointed star of
# fire held up in the open hand - white-hot heart, gold body, red rim, sparks; he hurls it and the column rises.
def cp(g): return [list(r) for r in g]
S = cp(star4.S)
for y in range(0, 15):
    for x in range(15, 24):
        if not (x == 15 and y > 10): S[y][x] = '.'
STAR = ["....r....",
        "....y....",
        "...ryr...",
        "ryyywyyyr",
        ".ryywwyr.",
        "..yywyy..",
        "..yyryy..",
        ".ryr.ryr.",
        ".r.....r."]
for dy, row in enumerate(STAR):
    for dx, c in enumerate(row):
        if c != '.': S[2 + dy][15 + dx] = c
S[11][17] = 's'; S[11][18] = 's'; S[10][15] = 'd'; S[10][16] = 'd'; S[11][16] = 'd'   # open hand under the star
for x, y in ((14, 2), (23, 1), (22, 11), (14, 8)): S[y][x] = '*'
S = [''.join(r) for r in S]
if __name__ == '__main__':
    os.chdir(ROOT)
    Z = 10
    fr = [(grid(star4.S, 24), 'v4: shuriken'), (grid(S, 24), 'v5: star of fire')]
    im = Image.new('RGB', (24*Z*2 + 40 + 120, 24*Z + 30), (74,110,60)); d = ImageDraw.Draw(im)
    x = 0
    for f, t in fr:
        paste(im, f, x, 24, Z); d.text((x + 4, 6), t, fill=(255,255,255)); x += 24 * Z + 20
    paste(im, fr[0][0], x, 24, 2); paste(im, fr[1][0], x + 54, 24, 2)
    im.save(ROOT + '/out/review/hero/star5.png')
