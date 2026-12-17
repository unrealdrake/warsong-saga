import sys, os, io, contextlib; sys.path.insert(0, '.'); _H = os.getcwd()
sys.path[:0] = ['../spr', '../../../tools', '../../../saga']
import orig
os.chdir(_H)
from draw import *
from PIL import Image, ImageDraw
with contextlib.redirect_stdout(io.StringIO()): import rev2
# Revenant 104 v4 - "страшный рогатый серьёзный": four original dark-lord sketches (big 24x24), dark colours, no cartoon
#  E1 horned helm: black iron helm, long bone horns, a visor slit with red eyes; black plate, blood-red cape with a
#     spiked collar; a tall black staff crowned with a horned skull
#  E2 horned skull: a skull with heavy ram horns, ice eye; bone pauldrons, black robe, purple cape; greatsword down
#  E3 horned hood: a black hood with horns through it, only two red eyes in the dark; long black-navy cloak;
#     a clawed hand raised with purple fire
#  E4 demon knight: full black plate, a horned great helm with a red slit, spiked pauldrons, red cape, greatsword up
W = 24
put, new, wisps = rev2.put, rev2.new, rev2.wisps
def stamp(G, rows, x0, y0):
    for y, r in enumerate(rows):
        for x, c in enumerate(r):
            if c != '.' and 0 <= x + x0 < W and 0 <= y + y0 < W: G[y + y0][x + x0] = c
def cloak(G, y0, xl0, xr0, xl1, xr1, lit, mid, shade, hem='y'):
    for y in range(y0, 23):
        t = (y - y0) / (22 - y0)
        xl = round(xl0 + (xl1 - xl0) * t); xr = round(xr0 + (xr1 - xr0) * t)
        n = xr - xl - 1
        put(G, y, xl, 'k' + lit + mid * max(0, n - 3) + shade * 2 + 'k')
    put(G, 22, round(xl1), 'k' + hem * (round(xr1) - round(xl1) - 1) + 'k')
HELM = ["w...........w",
        "lk.........kl",
        ".lk.......kl.",
        ".klkkkkkkklk.",
        "..kkdlllddkk.",
        "...kdllddddk.",
        "...kdldddddk.",
        "...kdkkkkrrk.",
        "...kddkddddk.",
        "....kdddkdk..",
        ".....kkkkk..."]
SKULLH = ["..kllk.......",
          ".kldddk......",
          "kldkkldk.....",
          "kdk..kwwwwwk.",
          "kdk.kwwwwwwwk",
          ".kk.klwwwkkwk",
          "....klwwwkcwk",
          "....kllwwwwwwk",
          ".....kllkwkwk",
          "......kwkwkwk",
          ".......kkkk.."]
HOOD = ["..l.......l..",
        "..lk.....kl..",
        "...lkkkkkl...",
        "..kdnnnnnnk..",
        ".kdnnnnnnnnk.",
        ".kdnkkkkkkk..",
        ".kdnkkkkrkr..",
        ".kdnkkkkkkk..",
        ".kdnnkkkkk...",
        "..kdnnnnk...."]
GREAT = ["w..........w.",
         "lk........kl.",
         ".lk......kl..",
         "..lkkkkkkl...",
         "..kdlllldk...",
         "..kdlddddk...",
         "..kdkkkrrk...",
         "..kdlddddk...",
         "..kddkkddk...",
         "...kkkkkk...."]
# E1
E1 = new()
cloak(E1, 8, 6, 15, 1, 17, 'r', 'b', 'b')
put(E1, 8, 6, 'kdllldddk'); put(E1, 9, 6, 'kdlllddddk'); put(E1, 10, 7, 'kddddddk')
for y in range(11, 22): put(E1, y, 8, 'kdlddk')
put(E1, 14, 8, 'kyyyyk')
put(E1, 5, 3, 'kb'); put(E1, 6, 3, 'kbb'); put(E1, 7, 4, 'kbbk')                    # spiked collar
stamp(E1, HELM, 4, 0)
put(E1, 10, 14, 'kdddss'); put(E1, 11, 15, 'kddk')
for y in range(4, 23): put(E1, y, 19, 'd')
stamp(E1, ["w...w", "lkkkl", "kwwwk", "kkwrk", ".kwk."], 17, 0)
wisps(E1, ((22, 2), (16, 2), (22, 6), (2, 23), (21, 21)))
# E2
E2 = new()
cloak(E2, 8, 6, 15, 1, 17, 'm', 'p', 'n')
for y in range(9, 22): put(E2, y, 8, 'kddddk')
put(E2, 8, 6, 'kwlllk'); put(E2, 9, 5, 'kwlldlk'); put(E2, 10, 6, 'kkkkkk')         # bone pauldron
put(E2, 14, 8, 'kyyyyk')
stamp(E2, SKULLH, 4, 0)
rev2.sword_down(E2)
wisps(E2, ((21, 21), (22, 18), (20, 15), (1, 23), (12, 23)))
# E3
E3 = new()
cloak(E3, 8, 4, 14, 1, 17, 'u', 'n', 'k', hem='p')
for y in range(10, 22): E3[y][9] = 'k'
stamp(E3, HOOD, 4, 0)
put(E3, 8, 13, 'knnk'); put(E3, 7, 15, 'knnk'); put(E3, 6, 17, 'kdk'); put(E3, 5, 17, 'dkd')   # arm raised, claw
stamp(E3, [".m.m.", "mpmpm", ".mpm.", "..m.."], 16, 0)
wisps(E3, ((21, 1), (15, 2), (22, 4), (2, 23), (20, 20)))
# E4
E4 = new()
cloak(E4, 8, 6, 15, 1, 17, 'r', 'b', 'b')
for y in range(9, 22): put(E4, y, 7, 'kllddddk')
put(E4, 8, 5, 'kwlllk'); put(E4, 7, 5, 'k.k.k'); put(E4, 9, 4, 'kllllldk'); put(E4, 10, 5, 'kddddk')  # spiked pauldron
put(E4, 14, 7, 'kyyyyyyk')
for y in range(17, 22): put(E4, y, 10, 'k')
stamp(E4, GREAT, 5, 0)
put(E4, 9, 14, 'klldk'); put(E4, 8, 16, 'kllk'); put(E4, 7, 18, 'kssk')
for y in range(0, 7): put(E4, y, 18, 'kwlk')
put(E4, 6, 16, 'kyyyyyk')
wisps(E4, ((2, 23), (21, 21)))
VARS = [(E1, 'E1 horned helm, staff'), (E2, 'E2 horned skull, sword'), (E3, 'E3 horned hood, dark fire'), (E4, 'E4 demon knight')]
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
    im.save(ROOT + '/out/review/hero/rev4.png')
