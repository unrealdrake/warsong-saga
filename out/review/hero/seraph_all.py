import sys, os; sys.path.insert(0, '.'); _H = os.getcwd()
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()):
    import seraph5, orig
os.chdir(_H)
from draw import *
from PIL import Image, ImageDraw
L = '.ldsbcuyrgGmpnkw'
W1 = seraph5.G                                   # approved main frame: hovering, wing raised
def ed(rows): return [list(r) for r in rows]
def st(G): return [''.join(r) for r in G]
WING = seraph5.WING
# walk2 (flight on the map): wing down-stroke - the same wing two rows lower, tips nearly reach the ground shadow
G = ed(W1)
for y in range(0, 14):
    for x in range(0, 4): G[y][x] = '.'
G[0][4] = '.'
for y, r in WING.items():
    for i, c in enumerate(r):
        if y + 2 < 15: G[y+2][i] = c
for y in (10, 12, 13): G[y][3] = 'k'              # keep the robe's back outline in front of the lowered wing
W2 = st(G)
# battle stand = main frame
STAND = W1
# attack: the trident head glows - white-hot tines, gold light between them instead of black, white sparks
# over the tips and a blue glow at its back (no outline on light); wing raised
G = ed(W1)
for y in range(0, 5):
    for x in range(12, 16): G[y][x] = '.'
for y, r in ((0, '.*+*'), (1, '+wyw'), (2, '+wyw'), (3, 'kkwk'), (4, 'kywy')):
    for i, c in enumerate(r):
        if c != '.': G[y][12+i] = c
ATK = st(G)
# fallen: her own fallen head (orig 32 frame 5), white robe lying out to the right (gold belt, gold hem),
# the wing folded on top of her
O5 = [''.join(L[v] for v in r) for r in orig.frames(orig.tiles(32))[5]]
G = ed(O5)
for y in range(7, 16):
    for x in range(6, 16): G[y][x] = '.'
G[7][1] = '.'; G[7][2] = '.'                     # drop her old staff tip (orig yellow/white) above the head
LWING = {                                        # folded wing lying on her: rounded at the shoulder, tapering right,
7:  "..kkk.....",                                # lit top (w), blue shade below, tips sloping down to the right
8:  ".kwwwkk...",
9:  "kwwcwwwkk.",
10: "kcuucuuuck",
}
for y, r in LWING.items():
    for i, c in enumerate(r):
        if c != '.': G[y][6+i] = c
ROBE = {
11: "kkkkkkkk..",                                  # skirt flares down to the ground, gold hem on a diagonal
12: "kwwwywyk..",
13: "kwcwywcyk.",
14: "kcccyccuyk",
15: ".kkkkkkkkk",
}
for y, r in ROBE.items():
    for i, c in enumerate(r):
        if c != '.': G[y][6+i] = c
FALL = st(G)
# projectile: a bolt of holy light - white core, gold rim, blue trail, sparkles (no outline, like the originals)
PROJ_R = [
    "..........w.....",
    ".........ywy.....",
    ".c.c..cywwwyc...",
    "ccccwwwwwwwwwyw.",
    ".c.c..cywwwyc...",
    ".........ywy....",
    "..........w.....",
    "................",
]
M2 = dict(zip(L, range(16)))
PROJ = [[M2[c] for c in r[:16]] for r in PROJ_R]
SMALL = [grid(W1, 16), grid(W2, 16)]
BATTLE = [grid(STAND, 16), grid(ATK, 16), grid(FALL, 16)]
if __name__ == '__main__':
    for n, g in (('W2', W2), ('ATK', ATK), ('FALL', FALL)): print(n); print('\n'.join(g))
    os.chdir(ROOT)
    of = orig.frames(orig.tiles(32))
    Z = 10
    rows = [[(of[0], 'orig walk1'), (of[1], 'walk2'), (of[3], 'stand'), (of[4], 'attack'), (of[5], 'fallen'), (of[2], 'proj')],
            [(SMALL[0], 'walk1'), (SMALL[1], 'walk2'), (BATTLE[0], 'battle stand'), (BATTLE[1], 'attack'), (BATTLE[2], 'fallen'), (PROJ, 'proj')]]
    im = Image.new('RGB', (6*(16*Z+12) + 6*40, 2*(16*Z+24)), (74,110,60)); d = ImageDraw.Draw(im)
    for j, row in enumerate(rows):
        for i, (f, t) in enumerate(row):
            y = j*(16*Z+24) + 16
            paste(im, f, i*(16*Z+12), y, Z); d.text((i*(16*Z+12)+2, y-14), t, fill=(255,255,255)); paste(im, f, 6*(16*Z+12) + i*40, y, 2)
    im.save(ROOT + '/out/review/hero/seraph_sheet.png')
