import sys, os; sys.path.insert(0, '.')
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()):
    import rune14
from draw import *
from PIL import Image, ImageDraw
G = [list(r) for r in rune14.G]
HEAD = {   # x12..x23: a long wedge-shaped horse head hanging from the poll, eye high, flat underside, no mouth line
1:  "....rk......",
2:  "...rrkwk....",
3:  "...krkwlk...",
4:  "...kuwwwlk..",
5:  "..kuwkwwwlk.",
6:  "..kulwwwwwlk",
7:  ".kuyllwwwwwl",
8:  ".kuyddlllwwd",
9:  "kuylddddllld",
10: "kuyllkkdddd.",
11: "kuywldk.....",
}
for y, r in HEAD.items():
    assert len(r) == 12, (y, r)
    for i, c in enumerate(r):
        x = 12 + i
        if x <= 12 and G[y][x] in 'kwcy' and c == '.': continue   # keep the sword column
        G[y][x] = c
G = [''.join(r) for r in G]
F = grid(G, 24)
if __name__ == '__main__':
    print('\n'.join(G))
    import orig
    os.chdir(ROOT)
    Z = 10; im = Image.new('RGB', (3*(24*Z+16) + 3*(24*2+8), 24*Z+30), (74,110,60))
    fr = (orig.frames(orig.tiles(16))[3], rune14.F, F)
    for i, f in enumerate(fr):
        paste(im, f, i*(24*Z+16), 24, Z); paste(im, f, 3*(24*Z+16) + i*(24*2+8), 24, 2)
    d = ImageDraw.Draw(im)
    for i, t in enumerate(('orig 16', 'v14', 'v15')): d.text((i*(24*Z+16)+4, 6), t, fill=(255,255,255))
    im.save(ROOT + '/out/review/hero/rune15.png')
