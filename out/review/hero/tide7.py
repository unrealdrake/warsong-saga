"""Tide Lord 98 v7 - sprite-sanity audit 2026-12-13: the hole inside the serpent's coils under the rider (rows
18-22) was a 3x9 black block; it is dark water now (navy), the black outline along the coils stays."""
import os, sys, io, contextlib
HERE = os.path.dirname(os.path.abspath(__file__)); _cwd = os.getcwd()
sys.path[:0] = [HERE, HERE + '/../spr', HERE + '/../../../tools', HERE + '/../../../saga']
with contextlib.redirect_stdout(io.StringIO()):
    import tide_sheet, tide_proj2
os.chdir(_cwd)
K, N = 14, 13

def water(f, y0=18, y1=23, x0=2, x1=16):
    g = [r[:] for r in f]
    for y in range(y0, y1):
        for x in range(x0, x1):
            if f[y][x] == K and all(f[y + dy][x + dx] in (K,) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, -1), (1, -1), (-1, 1))):
                g[y][x] = N
    return g

BIG = [water(f) for f in tide_sheet.BIG]
SMALL = tide_sheet.SMALL
PROJ = tide_proj2.PXS['wave']
