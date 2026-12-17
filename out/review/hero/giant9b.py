import sys, os; sys.path.insert(0, '.')
from draw import *
from PIL import Image, ImageDraw
import giant9, giant7base
# Revenant 104 giant v9b: v9 with the cape (and the collar) in black with a navy face and blue edges; tabard stays red.
W, H = 48, 80
G = [list(r) for r in giant9.S]
for y in range(H):
    for x in range(W):
        o = giant7base.OWN[y][x]
        if o in ('cape', 'collar') and G[y][x] in 'rb':
            G[y][x] = {'r': 'n', 'b': 'k'}[G[y][x]]
            if G[y][x] == 'n' and (x == 0 or giant7base.OWN[y][x - 1] != o): G[y][x] = 'u'
S = [''.join(r) for r in G]
if __name__ == '__main__':
    os.chdir(ROOT); Z = 6
    f = grid(S, W)
    a = Image.open(ROOT + '/out/review/hero/giant9.png')
    im = Image.new('RGB', (a.width * 2 + 10, a.height + 20), (40, 40, 40)); d = ImageDraw.Draw(im)
    b = Image.new('RGB', a.size, (74, 110, 60)); paste(b, f, 10, 10, Z); paste(b, f, W * Z + 30, 10, 2)
    im.paste(a, (0, 20)); im.paste(b, (a.width + 10, 20))
    d.text((4, 4), 'A: red cape (v9)', fill=(255, 255, 255)); d.text((a.width + 14, 4), 'B: black-blue cape', fill=(255, 255, 255))
    im.save(ROOT + '/out/review/hero/giant9_capes.png')
