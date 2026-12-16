"""Reaver 115 v2 (mercenary, big 24x24): the bay horse is the original rider 38's horse (pixels, minus the lance and
the shield); the rider is new - dark green hood, profile face, red scarf (the one warm accent), dark leather jerkin,
gold belt, curved sabre raised; green saddle cloth with a gold edge. User: v1 'mush, colours not good'."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from draw import grid
S = [
'..............k.........',  # 0
'.......kkkk..kw.........',  # 1
'......kggggk.kw.........',  # 2
'.....kggggGGkkl...kk....',  # 3
'.....kgGkkssklk..ksk....',  # 4
'.....kGkssbkkwk.kssk....',  # 5
'..rrrkkkkkkkklkksbsbk...',  # 6
'.rrrrkllddkkyykksbyssk..',  # 7
'..rrklbddddsskksbssksbk.',  # 8
'....kldbdddkkkskbyssysk.',  # 9
'....klddbddk.kkbsskbsssk',  # 10
'....klddddbk.kbbsbkkbssk',  # 11
'....kyyyyyyk.kkkkkkkkkk.',  # 12
'.kkkkGgGGdddkkbsbk......',  # 13
'.kbskGGGGdddkbbsbk......',  # 14
'kbsbkyyyykddkbbsbk......',  # 15
'kbsbbbbbkklkbbbsbk......',  # 16
'kbbbbsbbkkdkbbbbsk......',  # 17
'kbbbbsbbkkykkbbbk.......',  # 18
'kbkkkbbbbbbbbkbsbk......',  # 19
'.k.kbsk......kbssk......',  # 20
'...kbsk......kbssk......',  # 21
'.kkkswkkkkkkkkkswkkkkk..',  # 22
'.kkkkkkkkkkkkkkkkkkkk...',  # 23
]
NUM = grid(S, 24)

def _cp(g): return [list(r) for r in g]
def _noblade(g):
    for y, xs in ((0, (14,)), (1, (13, 14, 15)), (2, (13, 14, 15)), (3, (13, 14)), (4, (13, 14)), (5, (13, 14)), (6, (13, 14))):
        for x in xs: g[y][x] = '.'
    for y in (3, 4, 5, 6): g[y][12] = 'k'
    g[7][12:14] = list('kk')
    return g
# strike: the arm thrusts forward-up, the sabre cuts forward over the horse's ears
A = _noblade(_cp(S))
A[6][12:14] = list('ss'); A[5][13:16] = list('kyk')
for x, y, c in ((15, 4, 'l'), (16, 4, 'w'), (17, 3, 'l'), (18, 2, 'w'), (19, 2, 'l'), (20, 1, 'w'), (21, 1, 'l')):
    A[y][x] = c
# windup: the sabre swung back over the shoulder, blade pointing back past the scarf
B = _noblade(_cp(S))
B[8][11:13] = list('dk')
B[6][6] = 's'
for x, y, c in ((5, 5, 'y'), (4, 4, 'w'), (3, 4, 'l'), (2, 3, 'w'), (1, 3, 'l'), (0, 2, 'w')):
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
