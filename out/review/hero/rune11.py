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
# face, 3/4 to the right like the originals: hair, blue band, two dark eyes, nose shade, mouth, chin
put(0, 3, 'knnnnnk')
put(1, 3, 'knuuuuu'); put(1, 10, 'k')
put(2, 3, 'knsssss'); put(2, 10, 'k')
put(3, 3, 'knskskk'[:6] + 's'); put(3, 10, 'k')
put(3, 3, 'knsksks')
put(4, 3, 'knssbss')
put(5, 1, 'krrksbsk')
# horse muzzle with a flat underside (no upturned 'smile'): short straight mouth slit at the front
for y in range(5, 10):
    for x in range(17, 24): G[y][x] = '.'
put(5, 17, 'wwwwlk')
put(6, 16, 'wwwkwwlk')
put(7, 15, 'lllwkwwdk')
put(8, 13, 'yld..dllkdk')
put(9, 18, 'kddddk')
# legs: each leg separate, light front edge, dark back edge, hock / knee, black hooves
rows = {
15: "nlldd" + "........." + "lddd" + "......",
16: "n.lld.ld......ld.dd.....",
17: "n.ld..ld......ld..ld....",
18: "nwd...ld......ldd.ld....",
19: "n.ld...ld.....ld.dd.....",
20: "..ld...ld.....ld.kk.....",
21: "..ld...ld.....ld........",
22: "..kk...kk.....kk........",
}
for y, r in rows.items():
    assert len(r) == 24, (y, len(r)); G[y] = list(r)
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
    for i, t in enumerate(('orig 16', 'v10', 'v11')): d.text((i*(24*Z+16)+4, 6), t, fill=(255,255,255))
    im.save(ROOT + '/out/review/hero/rune11.png')
