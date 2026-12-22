"""2026-12-22, fourth round ("не очень все равно", "даже раньше было лучше").
91 Baldarov and 94 Star Ranger: the approved figures stay pixel for pixel, only the legs go under cloth (the user's wish).
96 Spellblade and 108 Ash Wyrm: my recasts were weaker than the approved ones, the approved frames come back untouched."""
import sys
import detail as D
from detail import W, B, A, P, t, edit, trim, ROOT
N = {'.': '.'}
def cover(f, rows, x0, y0, blade=None):
    """rows of cloth from (x0, y0) to the ground; right of the cloth only the blade survives (columns >= blade)"""
    g = [list(r) for r in f]
    for j in range(24 - y0):
        r = rows[min(j, len(rows) - 1)] if y0 + j < 23 else 'k' * len(rows[-1]); y = y0 + j; end = x0 + len(r)
        for x in range(end, 24):
            keep = blade is not None and y <= 19 and (x >= blade and f[y][x] in 'lwd' or f[y][x] == 'k' and any(
                0 <= u < 24 and u >= blade and f[v][u] in 'lwd' and v <= 19 for u in (x-1, x, x+1) for v in (y-1, y, y+1)))
            if not keep: g[y][x] = '.'
        for i, c in enumerate(r): g[y][x0 + i] = c
    return [''.join(r) for r in g]
o = [t(f) for f in P.MOT0['91']['battle']]
ST = ['krrbbkbk', 'krrbbkbk', 'krrbbkbbk', 'krrbbkbbk', 'krrbbkbbk', 'krrbbkbbk', 'krrbbkbbk', 'krrbbkbbk']
LU = ['krrbbkbbk', 'krrbbkbbk', 'krrbbkbbbk', 'krrbbbkbbk', 'krrbbbkbbbk', 'krrrbbkbbbk', 'krrrbbkbbbbk', 'krrrbbbkbbbk']
B[91] = [cover(o[0], ST, 6, 15, 18), cover(o[1], ST, 6, 15), cover(o[2], ST, 6, 15), cover(o[3], LU, 7, 15), cover(o[4], LU[1:], 7, 16, 20), cover(o[5], ST, 6, 15, 18)]
D.fill                                                                 # the map steps with covered legs come from detail.py
o = [t(f) for f in P.MOT0['94']['battle']]
COAT = ['.kldnnkrnk', '.kldnnkrnk', '.kldnnkrnnk', '.kldnnnkrnk', 'kldnnnnkrnk', 'kldnnnnkrnk', 'kldnnnnkrnnk', 'kldnnnnkrnnk', '.kkkkkkkkkk']      # from the belt down: lit edge, shade, one red lining
def gown(f, x0, y0):
    g = [list(r) for r in f]; n = 24 - y0; rows = COAT[:n-1] + COAT[-1:]
    for j, r in enumerate(rows):
        g[y0 + j] = list(('.' * x0 + r).ljust(24, '.'))
    return [''.join(r) for r in g]
B[94] = [gown(o[i], x, 16 if i == 5 else 15) for i, x in enumerate((5, 4, 6, 5, 6, 4))]
for c, s in ((91, [22, 12]), (94, None)): A.SOCK.pop(c, None)
for c in (96, 108):
    W[c] = [t(f) for f in P.MOT0[str(c)]['walk']]; B[c] = [t(f) for f in P.MOT0[str(c)]['battle']]; A.SOCK.pop(c, None)
if __name__ == '__main__':
    if sys.argv[1] == '--embed': A.embed(sys.argv[2] if len(sys.argv) > 2 else ROOT)
    else: A.view(sys.argv[1], [int(v) for v in sys.argv[2].split(',')])
