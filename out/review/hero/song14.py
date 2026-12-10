import sys, os; sys.path.insert(0, '.'); _H = os.getcwd()
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()):
    import song13, orig
os.chdir(_H)
from draw import *
from PIL import Image, ImageDraw
# turned towards the viewer like Mina: both shoulders, white front panel down the middle,
# lit red on the left, purple shade on the right, gold pendant, belt and hem
BODY = {
5:  "kkrrrbsskpk",
6:  "krrrwyywppk",
7:  "krrrrwwprpk",
8:  "krrrrwcppyss",
9:  "kkyyyyyyypk",
10: ".ksbrwcppk.",
11: "..kkrwcppk.",
12: "...krwcppk.",
13: "...krwwcpk.",
14: "..krrwwcppk",
15: "..kyyyyyyyk",
}
G = [list(r) for r in song13.G]
for y, r in BODY.items():
    G[y][0:len(r)] = list(r)
for y in (5, 6, 7, 9, 10, 11, 12, 13, 14, 15):
    if G[y][11] not in 'k': G[y][11] = 'k'
G[7][11] = 'k'
G = [''.join(r) for r in G]
if __name__ == '__main__':
    print('\n'.join(G))
    os.chdir(ROOT)
    Z = 12; fr = [(orig.frames(orig.tiles(31))[0], 'orig 31'), (grid(song13.G, 16), 'before'), (grid(G, 16), 'turned to us')]
    n = len(fr); im = Image.new('RGB', (n*(16*Z+16) + n*44, 16*Z+30), (74,110,60)); d = ImageDraw.Draw(im)
    for i, (f, t) in enumerate(fr):
        paste(im, f, i*(16*Z+16), 24, Z); d.text((i*(16*Z+16)+4, 6), t, fill=(255,255,255)); paste(im, f, n*(16*Z+16) + i*44, 24, 2)
    im.save(ROOT + '/out/review/hero/song14.png')
