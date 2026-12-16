"""Reaver 115 (mercenary, big 24x24) v1: raider on a bay horse - green hood (ancestor 76), red scarf streaming
back, fur collar, leather jerkin, curved sabre raised forward; round buckler on the far arm. Own pixels;
layout of the original riders (13, 38): rider left, the horse's head to the upper right, ground line."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from draw import grid
S = [
'..............k.........',  # 0
'.......kkkk..kwk........',  # 1
'......kggggk.kwk........',  # 2
'.....kggggGGkkl...kk....',  # 3
'.....kgGkkssklk..knsk...',  # 4
'.....kGkssbkkwk.knssbk..',  # 5
'.rrrrkkkkkkkklk.knskssk.',  # 6
'rrrrrrlllwlkkyyknssssbsk',  # 7
'.rr.kdldlllsskkknsssssbk',  # 8
'....kkdkkldlkkkknnsbbssk',  # 9
'...krrrkldldkbkknsbkkbbk',  # 10
'..krrrrkdlddkbbknbk..kk.',  # 11
'..krryrkkyyykkkkk.......',  # 12
'..krrrrkkdddkbsbk.......',  # 13
'.kkkrrkkkdddksbsk.......',  # 14
'kssbkkkkkddnkbbsk.......',  # 15
'ksbsbsbbkbbkksbsk.......',  # 16
'nkbbbbbbkbbkbbbbsk......',  # 17
'nkbbbbbbkkkkbbbbnk......',  # 18
'knnnbbbbnnnnnbbnk.......',  # 19
'kkknnkkkkkkkkknnbk......',  # 20
'...kbnk......kbsk.......',  # 21
'..kkbnk......kbsk.......',  # 22
'.kkkddkkkkkkkkkddkkkkk..',  # 23
]
NUM = grid(S, 24)
NUM = grid(S, 24)
if __name__ == '__main__':
    for i, r in enumerate(S): print('%2d %s' % (i, r))

# ---- strike and windup: the sabre leaves its upright place (blade x13-15 rows 0-7)
def _cp(g): return [list(r) for r in g]
def _put(g, y, x, t):
    for i, c in enumerate(t):
        if c != ' ': g[y][x + i] = c
def _noblade(g):
    for y, xs in ((0, (14,)), (1, (13, 14, 15)), (2, (13, 14, 15)), (3, (13, 14)), (4, (13, 14)), (5, (13, 14)), (6, (13, 14))):
        for x in xs: g[y][x] = '.'
    for y in (3, 4, 5, 6): g[y][12] = 'k'
    _put(g, 7, 12, 'kkk')
    return g
# strike: arm thrust forward-up, the blade cuts forward over the horse's ears
A = _noblade(_cp(S))
_put(A, 6, 12, 'ss')
_put(A, 5, 13, ' yk')
for x, y, c in ((15, 4, 'l'), (16, 4, 'w'), (17, 3, 'l'), (18, 3, 'w'), (19, 2, 'l'), (20, 2, 'w'), (21, 1, 'w'), (22, 1, 'l')):
    A[y][x] = c
# windup: the sabre swung back behind the shoulders, blade pointing back past the scarf
B = _noblade(_cp(S))
_put(B, 7, 11, 'kkk')
for x, y, c in ((5, 5, 'y'), (4, 4, 'w'), (3, 4, 'l'), (2, 3, 'w'), (1, 3, 'l'), (0, 2, 'w')):
    B[y][x] = c
B[6][6] = 's'
G_A, G_B = [''.join(r) for r in A], [''.join(r) for r in B]
BIG = [grid(S, 24), grid(G_A, 24), grid(G_B, 24)]

# ---- walk 16x16 (map): the big stand scaled down by hand - hood, scarf, sabre, buckler, bay horse
W1 = [
'....kkk...k.....',
'...kgggk..w.....',
'...kgGssk.w..k..',
'rr.kGksskkl.knk.',
'rrrkkkkkkyykknsk',
'.rrkllwlsskknssk',
'...kdldlkkknsssk',
'..krrkdlkbknsbsk',
'..kryrkdkbbnkkk.',
'..krrkddkbsnk...',
'kbbkkkdkbbbsk...',
'kbsbbbkbbbbsk...',
'knbbbbbbbbbnk...',
'.kkbnkkkkbnk....',
'..kbnk..kbnk....',
'..kddk..kddk....',
]
W2 = ['................'] + W1[:12] + [
'knbbbbbbbbbbnk..',
'.kdbnk...kbndk..',
'..kkk.....kkk...',
]
for r in W1 + W2: assert len(r) == 16, r
SMALL = [grid(W1, 16), grid(W2, 16)]
# ---- projectile: a thrown javelin with a red streamer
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
