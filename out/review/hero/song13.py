import sys, os; sys.path.insert(0, '.'); _H = os.getcwd()
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()):
    import song12, orig
os.chdir(_H)
from draw import *
from PIL import Image, ImageDraw
BODY = {                     # x0-10; red over-robe (r lit, p shade, n deep fold) open at the front over a white underdress
5:  ".kunkwwssk.",
6:  ".kunkryrpk.",           # gold pendant on the chest
7:  ".kunkrrpyss",           # sleeve, gold cuff, hand on the staff
8:  ".kunkrrppk.",
9:  "..kukyyyyk.",           # gold belt
10: "..knkrrpwk.",
11: "...krrpwck.",
12: "...krrpwck.",
13: "..krrrpwck.",
14: "..krrpnwcck",
15: ".kyyyyyyyyk",           # gold hem
}
G = [list(r) for r in song12.V['red']]
for y, r in BODY.items():
    G[y][0:11] = list(r)
G[7][11] = 's'
G = [''.join(r) for r in G]
if __name__ == '__main__':
    print('\n'.join(G))
    os.chdir(ROOT)
    Z = 12; fr = [(orig.frames(orig.tiles(31))[0], 'orig 31'), (grid(song12.V['red'], 16), 'before'), (grid(G, 16), 'red, reworked')]
    n = len(fr); im = Image.new('RGB', (n*(16*Z+16) + n*44, 16*Z+30), (74,110,60)); d = ImageDraw.Draw(im)
    for i, (f, t) in enumerate(fr):
        paste(im, f, i*(16*Z+16), 24, Z); d.text((i*(16*Z+16)+4, 6), t, fill=(255,255,255)); paste(im, f, n*(16*Z+16) + i*44, 24, 2)
    im.save(ROOT + '/out/review/hero/song13.png')
