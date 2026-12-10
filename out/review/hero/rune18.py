import sys, os; sys.path.insert(0, '.')
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()):
    import rune17
from draw import *
from PIL import Image, ImageDraw
G = [list(r) for r in rune17.G]
for y in range(0, 8):
    for x in range(0, 10): G[y][x] = '.'
HEAD = {          # side view, facing right: hair and ear at the back, ONE eye at the front, nose out, mouth, chin; x1..x9
0: "..kkkk...",
1: ".knuunk..",
2: "knnnnnnk.",
3: "knnwwwyk.",
4: "knnbsssk.",
5: "knnssksk.",
6: "knnsssssk",
7: "knnssbsk.",
8: ".kkksskk.",
}
for y, r in HEAD.items():
    for i, c in enumerate(r):
        if c != '.': G[y][1+i] = c
G = [''.join(r) for r in G]
F = grid(G, 24)
if __name__ == '__main__':
    print('\n'.join(G[:10]))
    import orig
    os.chdir(ROOT)
    Z = 10; im = Image.new('RGB', (3*(24*Z+16) + 3*(24*2+8), 24*Z+30), (74,110,60))
    fr = (orig.frames(orig.tiles(16))[3], rune17.F, F)
    for i, f in enumerate(fr):
        paste(im, f, i*(24*Z+16), 24, Z); paste(im, f, 3*(24*Z+16) + i*(24*2+8), 24, 2)
    d = ImageDraw.Draw(im)
    for i, t in enumerate(('orig 16', 'v17', 'v18')): d.text((i*(24*Z+16)+4, 6), t, fill=(255,255,255))
    im.save(ROOT + '/out/review/hero/rune18.png')
