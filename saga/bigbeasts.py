"""24x24 combat frames of the beasts (2026-12-09), grown from their approved 16x16 map figures.

Each 16x16 figure is scaled by 3/2 (every second row and column doubled), its black lines are thinned back to one
pixel and a fresh one-pixel outline is drawn, so the big figure keeps the small one's shapes and colours.
Frames: stand, strike (lunges forward, 2 px), rear (rises 1 px)."""
import os, importlib.util
from sprites6 import M

def _B():
    sp = importlib.util.spec_from_file_location('beasts15', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'beasts15.py'))
    m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m.B

def grow(rows):
    idx = [0, 0, 1, 2, 2, 3, 4, 4, 5, 6, 6, 7, 8, 8, 9, 10, 10, 11, 12, 12, 13, 14, 14, 15]
    g = [[rows[idx[y]][idx[x]] for x in range(24)] for y in range(24)]
    # thin the doubled black lines back to one pixel
    def col(r, x): return r[x] if 0 <= x < 24 else '.'
    for pairs, get, setp in (('x', None, None), ('y', None, None)):
        for i in range(23):
            if idx[i] != idx[i + 1]: continue
            for j in range(24):
                if pairs == 'x':
                    A, Bq = g[j][i], g[j][i + 1]; L, R = col(g[j], i - 1), col(g[j], i + 2)
                else:
                    A, Bq = g[i][j], g[i + 1][j]; L = g[i - 1][j] if i > 0 else '.'; R = g[i + 2][j] if i + 2 < 24 else '.'
                if A != 'k' or Bq != 'k': continue
                if L == '.' and R not in '.k': newA, newB = 'k', R
                elif R == '.' and L not in '.k': newA, newB = L, 'k'
                elif L not in '.k' and R not in '.k': newA, newB = 'k', R
                else: continue
                if pairs == 'x': g[j][i], g[j][i + 1] = newA, newB
                else: g[i][j], g[i + 1][j] = newA, newB
    out = g
    return [''.join(r) for r in out]

def shift(rows, dx=0, dy=0):
    E = '.' * 24
    rows = [E] * dy + rows[:24 - dy] if dy >= 0 else rows[-dy:] + [E] * -dy
    if dx > 0: rows = [('.' * dx + r)[:24] for r in rows]
    return rows

def frames(cid):
    s = _B()[cid].strip('\n').split('\n')
    g = grow(s)
    return [g, shift(g, dx=2), shift(g, dy=-1)]

def to_px(rows): return [[M[c] for c in r] for r in rows]
