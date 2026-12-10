import sys, os; sys.path.insert(0, '.')
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()):
    import rune10
from draw import *
from PIL import Image, ImageDraw
G = [list(r) for r in rune10.G]
def put(y, x, t):
    assert x + len(t) <= 24, (y, x, t)
    for i, c in enumerate(t):
        if c != ' ': G[y][x+i] = c
# face: rounded head, dark hair falling behind, blue band, 3/4 face with two eyes, nose shade, mouth
for y in range(0, 6):
    for x in range(1, 10): G[y][x] = '.'
put(0, 4, 'knnnk')
put(1, 3, 'knuuuuk')
put(2, 2, 'knnsssbk')
put(3, 2, 'knnkskbs')
put(4, 2, 'knnssbsk')
put(5, 1, 'krnnsbsk')
# muzzle: rounded blunt end, flat underside, no mouth line
put(6, 22, 'd'); put(7, 21, 'kl'); put(7, 23, '.')
put(8, 18, 'ddlld'); put(8, 23, '.')
put(9, 19, 'ddd'); put(9, 22, '.')
# legs: side view - two near legs clear, the far ones only peek out dark behind them
rows = {
15: "nlllddd.......lldd......",
16: "nllldd" + "d" + ".......lld.d.....",
17: "n.lld." + "d" + ".......lld.dd....",
18: "nwld.." + "d" + ".......wld..dd...",
19: "..wld." + "d" + ".......ld..dd....",
20: "..ld.." + "d" + ".......ld.kk.....",
21: "..ld.." + "d" + ".......ld........",
22: "..kk.." + "k" + ".......kk........",
}
for y, r in rows.items():
    assert len(r) == 24, (y, len(r), r); G[y] = list(r)
G = [''.join(r) for r in G]
F = grid(G, 24)
if __name__ == '__main__':
    print('\n'.join(G))
    import orig
    os.chdir(ROOT)
    Z = 10; im = Image.new('RGB', (3*(24*Z+16) + 3*(24*2+8), 24*Z+30), (74,110,60))
    fr = (orig.frames(orig.tiles(16))[3], rune10.F, F)
    for i, f in enumerate(fr):
        paste(im, f, i*(24*Z+16), 24, Z); paste(im, f, 3*(24*Z+16) + i*(24*2+8), 24, 2)
    d = ImageDraw.Draw(im)
    for i, t in enumerate(('orig 16', 'v10', 'v13')): d.text((i*(24*Z+16)+4, 6), t, fill=(255,255,255))
    im.save(ROOT + '/out/review/hero/rune13.png')
