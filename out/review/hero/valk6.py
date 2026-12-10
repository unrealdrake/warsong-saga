import sys, os; sys.path.insert(0, '.'); _H = os.getcwd()
sys.path[:0] = ['../spr', '../../../tools', '../../../saga']
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()):
    import orig, valk4, drag_all
os.chdir(_H)
from draw import *
from PIL import Image, ImageDraw
L = '.ldsbcuyrgGmpnkw'
# Valkyrie 109 (Vesna) on the original BOSS dragon, class 59 (user's choice; pegasus/wyvern variants rejected:
# "это гриф, а не дракон"). Dragon = orig 59 walk1 pixel for pixel (head, eye, snout, wing, claws); Vesna's head
# (valk4 = orig 23 rider head, blonde, winged helm) sits on its back at the top left, in front of the crest's
# left end. Variant 'dark' recolours the dragon towards black: white -> grey, grey -> dark grey, dark -> navy.
D = [list(''.join(L[v] for v in r)) for r in orig.frames(orig.tiles(59))[0]]
SMALLER = False
CLEAN = False
RIDER = {
0:  "w.kkkk..",
1:  "lkwlllk.",
2:  "ykylwlk.",
3:  "bkyyssk.",
4:  "bkybksk.",
5:  "bkyysk..",
6:  "bkuullk.",
7:  "bkuuwlk.",
8:  "bkkkkk..",
9:  "bk......",
10: "k.......",
}
def build(dark):
    G = [r[:] for r in D]
    if dark:
        S = [r[:] for r in G]
        for y in range(16):
            for x in range(16):
                c = S[y][x]
                lit = (y > 0 and S[y-1][x] == 'k') or (x > 0 and S[y][x-1] == 'k')
                if c == 'w': G[y][x] = 'w' if lit else 'l'
                elif c == 'l': G[y][x] = 'd'
                elif c == 'd': G[y][x] = 'd' if CLEAN else 'n'
    if SMALLER:                                        # user: Vesna smaller + a spear. Hand-drawn 4px head:
        for y, r in RIDER.items():                     # winged steel helm, blonde hair, one eye, blue cape,
            for x, c in enumerate(r):                  # steel cuirass; spear upright at the left edge
                if c != '.': G[y][x] = c
        return [''.join(r) for r in G]
    for y in range(7):                                 # Vesna's head, shifted 1 px left
        for x in range(9):
            c = valk4.G[y][x + 1]
            if c != '.': G[y][x] = c
    for x in range(1, 8): G[7][x] = 'k' if G[7][x] in '.k' else G[7][x]
    return [''.join(r) for r in G]
VARS = [(build(False), 'E boss dragon 59'), (build(True), 'F boss dragon, dark')]
SMALLER = True
G = build(True)                                         # main frame: F + smaller Vesna + spear (valk7)
VARS.append((G, 'G dark, small Vesna, spear'))
# H: clean dark dragon (2 greys + black, no navy speckle) and a brighter Vesna: white helm, cape with a light edge
CLEAN = True
RIDER = {
0:  "w.kkkk..",
1:  "lkwwwlk.",
2:  "ykywllk.",
3:  "bkyyssk.",
4:  "bkybksk.",
5:  "bkyysk..",
6:  "bkcuwlk.",
7:  "bkculdk.",
8:  "bkkkkk..",
9:  "bk......",
10: "k.......",
}
G = build(True)
VARS.append((G, 'H clean dark, bright Vesna'))
# I: spear moved to the right of her (in front of the crest's left end), bigger face: 3 px of skin, eye in the
# middle, chin; head moved to the left edge where the spear was; the shaft ends at her hand (row 7)
RIDER = {
0:  ".kkkk.wk",
1:  "kwwwlklk",
2:  "kylldkbk",
3:  "kyssskbk",
4:  "kyskskbk",
5:  "kysskkbk",
6:  "kcuulkbk",
7:  "kculdkk.",
8:  ".kkkk...",
}
G = build(True)
VARS.append((G, 'I spear right, bigger face'))
# J: user - "the spear is not vertical but long, across the whole dragon" + "the flat head is still ugly".
# Round head: helm dome (narrow top, widest at the brim), blonde hair falling behind onto the shoulders,
# profile face (3 px skin, eye, chin narrower), cape + cuirass. Long lance on row 8 across the frame,
# drawn with Dragon Lord's lance() (gold butt, brown shaft, gold collar, steel point).
RIDER = {
0:  "..kkkk..",
1:  ".kwwwlk.",
2:  "kwwllldk",
3:  "kyysssk.",
4:  "kyysksk.",
5:  "kyybsk..",
6:  "kyyuwk..",
7:  "kuuulk..",
}
G = [list(r) for r in build(True)]
below = G[9][:]
drag_all.lance(G, 8, 16)
for x in range(16):                    # no black band under the lance: keep the dragon's row 9, black only next to light
    G[9][x] = 'k' if below[x] in 'wl' else below[x]
G = [''.join(r) for r in G]
VARS.append((G, 'J round head, long lance'))
if __name__ == '__main__':
    for g, t in VARS: print(t); print('\n'.join(g))
    os.chdir(ROOT)
    for i, (g, t) in enumerate(VARS):
        Z = 20; f0 = orig.frames(orig.tiles(59))[0]; f = grid(g, 16)
        im = Image.new('RGB', (2*16*Z + 140, 16*Z + 40), (74,110,60)); d = ImageDraw.Draw(im)
        paste(im, f0, 10, 30, Z); d.text((10, 8), 'orig 59', fill=(255,255,255))
        paste(im, f, 16*Z + 30, 30, Z); d.text((16*Z + 30, 8), t, fill=(255,255,255))
        paste(im, f0, 2*16*Z + 50, 30, 4); paste(im, f, 2*16*Z + 50, 30 + 16*4 + 10, 4)
        im.save(ROOT + '/out/review/hero/valk6_' + 'EFGHIJ'[i] + '.png')

# K: user - "looks like an old man" (white helm dome read as grey hair). Young woman: no helm dome; long blonde
# hair (gold, brown strands below) from the crown down to the shoulders, a small white wing at the temple,
# small profile face (forehead, eye, cheek, chin); hair 3 tones: white glint on the crown, gold, brown at the back.
RIDER = {
0:  ".kkkk...",
1:  "kwywyk..",
2:  "kwyyyyk.",
3:  "kyyyssk.",
4:  "kbybksk.",
5:  "kbyysk..",
6:  "kbyuuk..",
7:  "kbuuwk..",
}
G = [list(r) for r in build(True)]
below = G[9][:]
drag_all.lance(G, 8, 16)
for x in range(16):
    G[9][x] = 'k' if below[x] in 'wl' else below[x]
G = [''.join(r) for r in G]
VARS.append((G, 'K young, long hair'))
if __name__ == '__main__':
    os.chdir(ROOT)
    Z = 20; f0 = orig.frames(orig.tiles(59))[0]; f = grid(G, 16)
    im = Image.new('RGB', (2*16*Z + 140, 16*Z + 40), (74,110,60)); d = ImageDraw.Draw(im)
    paste(im, f0, 10, 30, Z); d.text((10, 8), 'orig 59', fill=(255,255,255))
    paste(im, f, 16*Z + 30, 30, Z); d.text((16*Z + 30, 8), 'K young, long hair', fill=(255,255,255))
    paste(im, f0, 2*16*Z + 50, 30, 4); paste(im, f, 2*16*Z + 50, 30 + 16*4 + 10, 4)
    im.save(ROOT + '/out/review/hero/valk6_K.png')

# L: user - "stupid yellow head, make the head in Tiberon's style". Head = orig 22 (Tiberon) walk1 rows 0-8,
# cols 0-10 pixel for pixel: closed steel helm, gold rim, small face below. Horns -> white wings (w lit, l shade),
# a blonde braid falls from under the helm at the back. Lance lowered to row 10 under her.
T = [''.join(L[v] for v in r) for r in orig.frames(orig.tiles(22))[0]]
G = [list(r) for r in build(True)]
# M (user: "do it all"): 1) the wing (his horn) shrinks to 2 px growing from the helm, black next to the dragon's
# crest, which is restored; 2) shoulders blue (c lit, u shade) for Vesna's colour; 3) the dragon's brown wing
# leftover under the lance -> dragon grey; 4) his left horn pixel back to grey; 5) black above the lance only
# where it meets something light; 6) blonde braid down her back.
WINGS = {(7, 0): 'l', (8, 0): 'w', (9, 0): 'k'}
for y in range(8):                                                # helm, visor, face, shoulders: cols 0-8 only
    for x in range(9):                                            # (cols 9+ are his sea serpent)
        G[y][x] = WINGS.get((x, y), T[y][x])
G[0][9] = 'k'
for y, x, c in ((4, 1, 'y'), (5, 1, 'y'), (6, 1, 'y'), (7, 1, 'b')):   # braid
    G[y][x] = c
for x in range(2, 8):                                             # blue shoulders
    G[5][x] = {'l': 'c', 'd': 'u'}.get(G[5][x], G[5][x])
G[4][3] = 'c'; G[6][2] = 'c'
above, below = G[7][:], G[9][:]
drag_all.lance(G, 8, 16)                                          # lance where his trident was
for x in range(16):
    G[7][x] = 'k' if above[x] in 'wlcsbyu.' or x >= 15 else above[x]
    G[9][x] = 'k' if below[x] in 'wl' else below[x]
for y in range(9, 12):
    for x in range(0, 4):
        if G[y][x] == 'b': G[y][x] = 'd'
G = [''.join(r) for r in G]
VARS.append((G, 'M cleaned, braid, blue'))
if __name__ == '__main__':
    print('\n'.join(G))
    os.chdir(ROOT)
    Z = 20; f0 = orig.frames(orig.tiles(59))[0]; f = grid(G, 16)
    im = Image.new('RGB', (2*16*Z + 140, 16*Z + 40), (74,110,60)); d = ImageDraw.Draw(im)
    paste(im, f0, 10, 30, Z); d.text((10, 8), 'orig 59', fill=(255,255,255))
    paste(im, f, 16*Z + 30, 30, Z); d.text((16*Z + 30, 8), 'M cleaned, braid, blue', fill=(255,255,255))
    paste(im, f0, 2*16*Z + 50, 30, 4); paste(im, f, 2*16*Z + 50, 30 + 16*4 + 10, 4)
    im.save(ROOT + '/out/review/hero/valk6_M.png')
