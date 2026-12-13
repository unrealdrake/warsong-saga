"""Revenant 104 v13: a gold circlet on the helmet (draft variants A/B/C), shown mirrored as in the game.
A: the brow band turns gold; B: + three prongs (a crown: he is the Pale King); C: + a red gem over the nose guard."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import giant13c as g13
from draw import M, paste

def crown(S, kind):
    g = [list(r) for r in S]
    for x in range(21, 27): g[10][x] = 'y'
    g[10][26] = 'b'                                     # the shaded end of the band (as the helmet's own 'n' side)
    if kind in 'BC':
        for x in (21, 23, 24): g[9][x] = 'y'
        g[9][26] = 'b'
        g[8][23] = g[8][24] = 'y'                       # the middle prong is taller
    if kind == 'C':
        g[10][23] = g[10][24] = 'r'
    return g

VARIANTS = {k: crown(g13.S, k) for k in 'ABC'}

if __name__ == '__main__':
    from PIL import Image, ImageDraw
    num = lambda g: [[M[c] if M[c] > 0 else 0 for c in r][::-1] for r in g]
    Z, HZ = 3, 10
    W, H = g13.W, g13.H
    keys = ['0'] + list('ABC')
    grids = {'0': g13.S, **VARIANTS}
    im = Image.new('RGB', (len(keys) * (W * Z + 20) + 10, H * Z + 24 * HZ + 50), (150, 120, 70))
    d = ImageDraw.Draw(im)
    for i, k in enumerate(keys):
        x0 = 10 + i * (W * Z + 20)
        d.text((x0, 4), {'0': 'now (blue band)', 'A': 'A gold band', 'B': 'B crown', 'C': 'C crown + gem'}[k], fill=(0, 0, 0))
        paste(im, num(grids[k]), x0, 20, Z)
        head = [r[W - 34:W - 14] for r in num(grids[k])[0:24]]      # mirrored: x 14..33 -> W-34..W-15
        paste(im, head, x0, H * Z + 40, HZ)
    im.save(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'giant13_crown.png'))
