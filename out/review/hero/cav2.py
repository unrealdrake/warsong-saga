import sys, os; sys.path.insert(0, '.')
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()):
    import rune_frames, orig
from draw import *
from PIL import Image, ImageDraw
G = [list(r) for r in rune_frames.G_S]
def put(y, x, t):
    assert x + len(t) <= 24, (y, x, t)
    for i, c in enumerate(t):
        if c != ' ': G[y][x+i] = c
# no rune sword: clear the blade column, keep the head outline at x10
for y in range(0, 11):
    for x in (11, 12):
        if G[y][x] in 'kwcys': G[y][x] = '.'
put(7, 10, 'k'); put(8, 10, 'kll'); put(9, 10, 'lld'); put(10, 10, 'kld')
# gold crown on the ancestor's head
put(0, 3, 'kykykyk')
put(1, 3, 'kyyyyyk')
# royal purple cape with a gold hem (was red)
for y in range(8, 17):
    for x in range(0, 5):
        G[y][x] = {'r': 'p', 'b': 'n'}.get(G[y][x], G[y][x])
# big kite shield on the near side: gold rim, blue field lit from the upper left, gold cross
SH = {8: ".kkkkk.", 9: "kyyyyyk", 10: "yuuyunk"[:0] + "kuuynnk", 11: "kyyyyyk", 12: "kuuynnk", 13: ".kuynk.", 14: ".knynk.", 15: "..kyk..", 16: "...k..."}
for y, r in SH.items():
    for i, c in enumerate(r):
        if c != '.': G[y][4+i] = c
# couched lance: wooden shaft lit on top, ONE black line under it; no black slab across the unicorn's chest
import rune_frames as _R
for x in range(10, 24): G[13][x] = _R.G_S[13][x]
put(13, 17, 'kkkkkk')
put(14, 10, 'ksssssssssslwk')
put(15, 10, 'kbbbbbbbbbbkk')
G[13][22] = 'k'
# shoulders between head and shield instead of two black rows
put(8, 5, 'ywlll')
G[6][2] = 'p'   # the ancestor's red scarf dot -> cape purple
# cape ends in a gold hem above the unicorn's rump; the tail is white like the ancestor's (navy merged with the cape)
put(16, 0, 'kyyyk')
for y, c in ((17, 'w'), (18, 'l'), (19, 'd')): G[y][0] = c; G[y][1] = 'k' if y < 19 else G[y][1]
G[12][11] = 'd'; G[13][10] = 'd'   # cleanup: no 2x2 black
G = [''.join(r) for r in G]
F = grid(G, 24)
if __name__ == '__main__':
    for i, r in enumerate(G): print('%2d' % i, r)
    os.chdir(ROOT)
    Z = 10; im = Image.new('RGB', (3*(24*Z+16) + 3*(24*2+8), 24*Z+30), (74,110,60))
    fr = (orig.frames(orig.tiles(13))[3], rune_frames.FR24[0], F)
    for i, f in enumerate(fr):
        paste(im, f, i*(24*Z+16), 24, Z); paste(im, f, 3*(24*Z+16) + i*(24*2+8), 24, 2)
    d = ImageDraw.Draw(im)
    for i, t in enumerate(('orig 13', 'Rune Knight', 'Cavalier Lord v2')): d.text((i*(24*Z+16)+4, 6), t, fill=(255,255,255))
    im.save(ROOT + '/out/review/hero/cav2.png')
