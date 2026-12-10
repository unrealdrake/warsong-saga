import sys, os; sys.path.insert(0, '.'); _H = os.getcwd()
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()):
    import song14, orig
os.chdir(_H)
from draw import *
from PIL import Image, ImageDraw
L = '.ldsbcuyrgGmpnkw'
W1 = song14.G
def ed(rows): return [list(r) for r in rows]
def st(G): return [''.join(r) for r in G]
# walk2: the gown sways back, staff lifts one row
G = ed(W1)
for y in range(13, 16):
    G[y][0:11] = list((''.join(G[y][1:11]) + '.'))
W2 = st(G)
# battle stand: she levitates - the skirt is shorter by 3 rows, a gap, a soft pool of light under her (no outline)
def lev(rows):
    G = ed(rows[:11]) + ed([rows[13], rows[14], rows[15]])
    G[13][11:16] = list('.kkk.')
    G += [list('.' * 16), list('....++*++.......')]
    return G
G = lev(W1)
STAND = st(G)
# attack: staff thrust high, crescent flares white, two sparks
G = lev(W1)
for y, r in ((0, 'kkk.'), (1, 'kwwk'), (2, 'kwk.'), (3, 'kwwk'), (4, 'kkwk')):
    for i, c in enumerate(r):
        if c != '.': G[y][11+i] = c
G[0][15] = '*'; G[2][15] = '*'; G[5][15] = '+'
ATK = st(G)
# fallen: Mina's own fallen head (orig frame 5), red gown lying out to the right
O5 = [''.join(L[v] for v in r) for r in orig.frames(orig.tiles(31))[5]]
FALL = O5[:11] + [
    "ucubbskryykkkkk.",
    "uuubsbkrrrrrrppk",
    "nuucuukrrrppwwyk",
    "knuuuukrpppnwcyk",
    ".kknnnkkkkkkkkkk",
]
# projectile: two beamed golden notes trailing light sparkles (no outline, like the original sparkle)
PROJ_R = [
    "................",
    ".........yyyyyy.",
    ".........ybbbby.",
    "..c..c...y....y.",
    ".cwccwc..y....y.",
    "..c..c.yyy..yyy.",
    ".......bbb..bbb.",
    "................",
]
M2 = dict(zip(L, range(16)))
PROJ = [[M2[c] for c in r] for r in PROJ_R]
SMALL = [grid(W1, 16), grid(W2, 16)]
BATTLE = [grid(STAND, 16), grid(ATK, 16), grid(FALL, 16)]
if __name__ == '__main__':
    for n, g in (('W2', W2), ('STAND', STAND), ('ATK', ATK), ('FALL', FALL)): print(n); print('\n'.join(g))
    os.chdir(ROOT)
    of = orig.frames(orig.tiles(31))
    Z = 10
    rows = [[(of[0], 'orig walk1'), (of[1], 'walk2'), (of[3], 'stand'), (of[4], 'attack'), (of[5], 'fallen'), (of[2], 'proj')],
            [(SMALL[0], 'walk1'), (SMALL[1], 'walk2'), (BATTLE[0], 'battle stand'), (BATTLE[1], 'attack'), (BATTLE[2], 'fallen'), (PROJ, 'proj')]]
    im = Image.new('RGB', (6*(16*Z+12) + 6*40, 2*(16*Z+24)), (74,110,60)); d = ImageDraw.Draw(im)
    for j, row in enumerate(rows):
        for i, (f, t) in enumerate(row):
            y = j*(16*Z+24) + 16
            paste(im, f, i*(16*Z+12), y, Z); d.text((i*(16*Z+12)+2, y-14), t, fill=(255,255,255)); paste(im, f, 6*(16*Z+12) + i*40, y, 2)
    im.save(ROOT + '/out/review/hero/song_sheet.png')
