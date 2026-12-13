"""Star Ranger 94 v6 - the black suit modelled (sprite-sanity audit 2026-12-13: black 0.64, 2x2 black blocks 84 px:
the coat and legs were one black mass with 1 px grey lines).  Every fold gets a half-tone: grey lit stripe ('d'),
then navy ('n'), then the black cloth - black stays the suit's colour (approved: a black suit), the folds read."""
import os, sys, io, contextlib
HERE = os.path.dirname(os.path.abspath(__file__)); _cwd = os.getcwd()
sys.path[:0] = [HERE, HERE + '/../spr', HERE + '/../../../tools', HERE + '/../../../saga']
with contextlib.redirect_stdout(io.StringIO()):
    import star_all
os.chdir(_cwd)
K, N, D = 14, 13, 2

def cloth(f, y0, y1, skip=lambda x, y: False):
    """a fold: grey lit stripe (d) -> navy half-tone (n) -> black shadow (k); the cloth stays black"""
    h, w = len(f), len(f[0])
    g = [r[:] for r in f]
    for y in range(y0, min(y1, h)):
        for x in range(1, w - 1):
            if f[y][x] == K and f[y][x - 1] == D and f[y][x + 1] != 0 and not skip(x, y):
                g[y][x] = N
    return g

def right_fold(f):
    g = [r[:] for r in f]
    for y in range(14, 21):                  # the right flap had no fold at all: one more, like the others
        if g[y][15] == K and g[y][16] == K and g[y][17] not in (0,):
            g[y][15], g[y][16] = D, N
    return g
BIG = [right_fold(cloth(f, 7, 22, lambda x, y: x >= 15 and y <= 11)) for f in star_all.BIG]
SMALL = [cloth(f, 6, 16, lambda x, y: x >= 11 and y <= 10) for f in star_all.SMALL]
PROJ = star_all.PROJ
