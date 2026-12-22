"""2026-12-22, sixth round (user: "все ещё не очень плащ, криоватый косой").
91 and 94: the cloak is a straight, symmetric trapezoid: both sides step on the same rows, the axis never moves, the folds are
vertical and hang from the shoulder, the hem dips at each fold. The head, the arm, the blade, the scarf stay approved."""
import sys
import cloak as K
from cloak import W, B, A, P, t, ROOT
PAL = {91: 'rb'}
def cloth(f, ax, y0, wid, folds, arm, clasp, col, blade=None, edge=None):
    """ax: left column of the axis pair; wid: [(first row, half width with the outline)]; folds: [(offset from ax, first row)];
    arm: {row: first column that stays in front}; blade: first column that stays below the arm"""
    lit, dark = col; g = [list(r) for r in f]
    for y in range(y0, 24):
        h = [w for r, w in wid if y >= r][-1]; a, b = ax + 1 - h, ax + h
        keep = arm.get(y, 24)
        if y not in arm and blade is not None and y <= 19:
            xs = [x for x in range(blade, 24) if f[y][x] in 'lwys']; keep = min(xs) - 1 if xs else 24
        left = clasp.get(y, 0)                              # columns < left stay (the scarf tail)
        for x in range(left, 24):
            if x >= keep: continue
            if a <= x <= b:
                c = lit
                if x >= b - 2: c = dark                     # the side away from the light
                if any(x == ax + o and y >= r for o, r in folds): c = dark
                if edge and c == lit: c = edge if x == a + 1 or any(x == ax + o + 1 and y >= r for o, r in folds) else lit
                if x in (a, b) or y == 23 or x == keep - 1 and keep <= b: c = 'k'
                if y == 22 and any(x == ax + o for o, r in folds): c = 'k'
                if y == 23 and x in (a, b): c = '.'
                g[y][x] = c
            else: g[y][x] = '.'
    return [''.join(r) for r in g]
o = [t(f) for f in P.MOT0['91']['battle']]
# seventh round ("справа низа как будто вообще нет, вырвали"): the cloth stands under the head AND the arm, not under the left edge
def c91(f, d, dy, blade):
    f = list(f); y = 7 + dy; a = 5 + d; f[y] = '.' * a + 'k' + f[y][a + 1:]        # the torn end of the old cape on the shoulder goes
    return cloth(f, 9 + d, 8 + dy, [(8 + dy, 5), (11 + dy, 6), (17 + dy, 7)], [(-3, 11 + dy), (1, 9 + dy)],
                 {y + dy: 12 + d for y in range(8, 14)}, {}, PAL[91], blade)
B[91] = [c91(o[0], 0, 0, 15), c91(o[1], -1, 0, None), c91(o[2], 1, 0, None), c91(o[3], 1, 0, None), c91(o[4], 1, 1, 18), c91(o[5], -1, 0, 14)]
o = [t(f) for f in P.MOT0['94']['battle']]
def c94(f, d, dy, tail):
    return cloth(f, 9 + d, 10 + dy, [(10 + dy, 5), (13 + dy, 6), (18 + dy, 7)], [(-3, 13 + dy), (1, 11 + dy)],
                 {y + dy: 13 + d for y in range(10, 13)}, tail, 'nn', None, 'u')
B[94] = [c94(o[0], 0, 0, {10: 3}), c94(o[1], -1, 0, {10: 3}), c94(o[2], 1, 0, {10: 5}), c94(o[3], 0, 0, {10: 3}), c94(o[4], 1, 0, {10: 5}), c94(o[5], -1, 2, {})]
w = [t(f) for f in P.MOT0['91']['walk']]
W[91] = [K.step(w[0], ['krrbrrrrbbk'] * 4 + ['.kkkkkkkkk.'], 1, 11, 12), K.step(w[1], ['krrbrrrrbbk'] * 4 + ['.kkkkkkkkk.'], 1, 11, 12)]
w = [t(f) for f in P.MOT0['94']['walk']]
W[94] = [K.step(w[0], ['kunnunnnnk'] * 4 + ['.kkkkkkkk.'], 2, 11, 12), K.step(w[1], ['kunnunnnnk'] * 4 + ['.kkkkkkkk.'], 2, 11, 12)]
if __name__ == '__main__':
    if sys.argv[1] == '--embed': A.embed(sys.argv[2] if len(sys.argv) > 2 else ROOT)
    else: A.view(sys.argv[1], [int(v) for v in sys.argv[2].split(',')])
