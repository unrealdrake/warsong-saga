"""Reaver 115 v5 (mercenary, big 24x24): the bay horse is the original rider 38's horse (pixels, minus the lance and
the shield); the rider is new - dark green hood, profile face, red scarf (the one warm accent), dark leather jerkin,
gold belt, curved sabre raised; green saddle cloth with a gold edge. User: v1 'mush, colours not good'; v3: v2's bay 'naked' -> black horse with barding; v4: v3 'horse blue not black, rider merges with the peytral, leg too thin' - black horse in dark grey with grey glints (navy only in the belly shadow), chanfron only, thigh 3 px, brown boot."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from draw import grid
S = [
'...............w........',  # 0
'.......kkkk...wl........',  # 1
'......kggggk..wl........',  # 2
'.....kggggGGkwl...kk....',  # 3
'.....kgGkksskwl..klk....',  # 4
'.....kGkssbkkwl..llk....',  # 5
'..rrrkkkkkkkkl..ldldk...',  # 6
'.rrrrkssbbkkyyykldbylk..',  # 7
'..rrksGbbbbsskkldllbldk.',  # 8
'....ksbGbbbkkklkdbllblk.',  # 9
'....ksbbGbbk.kkdllkdyblk',  # 10
'....ksbbbbGk.kddlkkkdllk',  # 11
'....kyyyyyyk.kkkkkkkkkk.',  # 12
'.kkkklwllGGGkkdldk......',  # 13
'kdlldllldGGgkddldk......',  # 14
'kdllkkkkkGGGkddldk......',  # 15
'kdllddddkbsbkddldk......',  # 16
'kdddddddkbbskdddlk......',  # 17
'kdddddddkkykkdddk.......',  # 18
'kkkkkkkkkdddkkdldk......',  # 19
'.k.kdlk......kdllk......',  # 20
'...kdlk......kdllk......',  # 21
'.kkkllkkkkkkkkkllkkkkk..',  # 22
'.kkkkkkkkkkkkkkkkkkkk...',  # 23
]
NUM = grid(S, 24)

def _cp(g): return [list(r) for r in g]
BLADE = [(15, 0), (14, 1), (15, 1), (14, 2), (15, 2), (13, 3), (14, 3), (13, 4), (14, 4), (13, 5), (14, 5), (13, 6)]
def _noblade(g):
    for x, y in BLADE: g[y][x] = '.'
    for y in (3, 4, 5, 6): g[y][12] = 'k'
    g[7][12:15] = list('kkk')
    return g
# strike: the arm thrusts forward-up, the broad sabre cuts forward over the horse's ears
A = _noblade(_cp(S))
A[6][12:14] = list('ss'); A[5][13:16] = list('kyy')
for x, y, c in ((16, 4, 'w'), (16, 5, 'l'), (17, 3, 'w'), (17, 4, 'l'), (18, 2, 'w'), (18, 3, 'l'), (19, 2, 'w'),
                (19, 3, 'l'), (20, 1, 'w'), (20, 2, 'l'), (21, 1, 'w'), (22, 1, 'l')):
    A[y][x] = c
# windup: the sabre swung back over the shoulder, blade pointing back past the scarf
B = _noblade(_cp(S))
B[8][11:13] = list('dk'); B[6][6] = 's'
for x, y, c in ((5, 5, 'y'), (4, 5, 'y'), (4, 4, 'w'), (3, 4, 'w'), (4, 3, 'l'), (2, 3, 'w'), (3, 3, 'l'), (1, 3, 'w'),
                (2, 2, 'l'), (0, 2, 'w'), (1, 2, 'l')):
    B[y][x] = c
G_A, G_B = [''.join(r) for r in A], [''.join(r) for r in B]
BIG = [grid(S, 24), grid(G_A, 24), grid(G_B, 24)]

# ---- walk 16x16 (map): the ancestor 76's walk (green-hooded rider on a bay) with the scarf and the raised sabre
import orig
_L = '.ldsbcuyrgGmpnkw'
def _walk(i):
    g = [list(''.join(_L[v] for v in r)) for r in orig.frames(orig.tiles(76))[i]]
    top = 0 if i == 0 else 1
    for x, y, c in ((0, 4 + top, 'r'), (0, 5 + top, 'r'), (1, 5 + top, 'r')):
        if g[y][x] in '.k': g[y][x] = c
    # body under the hood: dark leather instead of the ancestor's green tunic
    for y in range(16):
        for x in range(16):
            if g[y][x] in 'gG' and y > 5 + top: g[y][x] = 'd' if g[y][x] == 'G' else 'l'
    for y, x in ((0, 11), (1, 11)):
        g[y + top][x] = 'w' if y == 0 else 'l'
    for y in range(16):                 # black horse, as in the battle frames
        for x in range(16):
            if (y > 9 or x > 8) and g[y][x] in 'bs': g[y][x] = {'b': 'd', 's': 'l'}[g[y][x]]
    return [''.join(r) for r in g]
W1, W2 = _walk(0), _walk(1)
SMALL = [grid(W1, 16), grid(W2, 16)]
PROJ = grid([
'................',
'................',
'.rr.............',
'..rrkkkkkkkkkk..',
'.r..kbbbbbbbblwk',
'....kkkkkkkkkk..',
'................',
'................',
], 16)
