"""Death Knight 105 v1 - colour over the part map dk1.PARTS (sprite-sanity): back-to-front order, the black
separator on the back part, three tones per part (lit top/left, mid, shadow bottom/right)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from draw import grid, M
from dk1 import PARTS
H, W = len(PARTS), len(PARTS[0])
ORDER = 'TFBMECLPKtnhoaSfW'                   # back to front
RANK = {c: i for i, c in enumerate(ORDER)}
TONE = {  # lit, mid, shadow
    'o': 'wwl', 'h': 'ldd', 'n': 'ddn', 't': 'ldn', 'a': 'ldn', 'f': 'ddn', 'S': 'bbb', 'W': 'wld',
    'K': 'rrb', 'P': 'rbb', 'B': 'ddn', 'M': 'ddn', 'C': 'lld', 'E': 'ddn', 'L': 'ldn', 'F': 'nnn', 'T': 'dkk',
}
def at(x, y): return PARTS[y][x] if 0 <= x < W and 0 <= y < H else '.'

def build():
    g = [['.'] * W for _ in range(H)]
    for y in range(H):
        for x in range(W):
            p = at(x, y)
            if p == '.': continue
            if p == 'g': g[y][x] = '_'; continue
            front = [at(x + dx, y + dy) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))]
            if any(q in RANK and RANK[q] > RANK[p] for q in front):
                g[y][x] = 'k'; continue                      # the separator goes on the back part
            lit = at(x, y - 1) != p or at(x - 1, y) != p
            dark = at(x, y + 1) != p or at(x + 1, y) != p
            t = TONE[p]
            g[y][x] = t[0] if lit else t[2] if dark else t[1]
    details(g)
    return [''.join(r) for r in g]

def details(g):
    # helm: a black visor slit, one red eye (side view), the glint on the brow
    for x in (8, 9, 10): g[4][x] = 'k'
    g[4][9] = 'r'
    # mane: black along the top of the neck
    for y, x in ((5, 19), (6, 17), (6, 18), (7, 17), (8, 16), (9, 16), (10, 15)):
        if PARTS[y][x] in 'ME': g[y][x] = 'k'
    g[7][20] = 'r'                                           # the horse's eye in the chanfron
    # caparison: two folds and a bone trim along the hem
    for y in range(12, 16):
        for x in (9, 12):
            if PARTS[y][x] == 'P': g[y][x] = 'k'
    for x in range(W):
        if PARTS[16][x] == 'P' or (PARTS[15][x] == 'P' and at(x, 16) != 'P'): pass
    for x in range(6, 17):
        y = 16 if PARTS[16][x] == 'P' else 15
        if PARTS[y][x] == 'P' and g[y][x] != 'k': g[y][x] = 'l'
    # scythe blade: the cutting edge (inner, lower side) gets the 1 px glints
    for x, y in ((17, 1), (20, 2)):
        if PARTS[y][x] == 'W': g[y][x] = 'w'

S = build()
NUM = grid(S, W)
if __name__ == '__main__':
    for i, r in enumerate(S): print('%2d %s' % (i, r))
