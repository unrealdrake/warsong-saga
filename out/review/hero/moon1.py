"""Moon Lord 123 (mercenary commander, big 24x24) v1: werewolf lord (ancestors 49/82 are werewolves) - silver-grey
fur, gold eye, wolf head in profile with ears up, white ruff, hunched broad chest, long arm with claws,
torn purple mantle with a gold crescent clasp, digitigrade legs. Own pixels."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from draw import grid
S = [
'..............k..k......',  # 0
'.............klkkdk.....',  # 1
'............kldllldk....',  # 2
'...........kllwllldk....',  # 3
'..........kkllllykdlkk..',  # 4
'....kkk..kpkldlllllllwk.',  # 5
'...kppnkkppkkdllkkkkkkk.',  # 6
'..kpmpnnpykwkldkwkwk....',  # 7
'..kmnnnppkwlwlkdkkk.....',  # 8
'.kppnnppkwlllwldk.......',  # 9
'.kpmnnpkllwllldldk......',  # 10
'.kppnnpkdlllllkddlk.....',  # 11
'.kpnnnpkkdlllkk.kdlk....',  # 12
'.kppnnnpkkddkk...kdlk...',  # 13
'.kpnnnppkdllldk..kdlk...',  # 14
'..kpnnnpkdlldlk..klwlk..',  # 15
'..kppnnkdllkdlk..kwkwk..',  # 16
'..kpnnpkdlk.kdlk........',  # 17
'..kpnpnkdlk..kdlk.......',  # 18
'..kpk.kkdlk...kdlk......',  # 19
'..kk.kdlkk....kdlk......',  # 20
'....kdllk....kdllk......',  # 21
'...kwkwk....kwkwkk......',  # 22
'........................',  # 23
]
NUM = grid(S, 24)
if __name__ == '__main__':
    for i, r in enumerate(S): print('%2d %s' % (i, r))

def _noarm(g):
    g = [list(r) for r in g]
    for y in range(11, 17):
        for x in range(15, 24): g[y][x] = '.'
    g[11][15] = 'k'; g[12][14] = 'k'
    return g
# strike: the near arm slashes forward, claws spread
A = _noarm(S)
A[10] = list(S[10][:15] + 'dlllllwk.')
A[11][15:24] = list('kkddddkwk')
A[12][19:23] = list('kwkw')
A[9][21:23] = list('kw')
# windup: the arm cocked back against the chest, claws ready
B = _noarm(S)
B[11][15:18] = list('dlk'); B[12][14:18] = list('kdlk'); B[13][14:18] = list('kwkw')
G_A, G_B = [''.join(r) for r in A], [''.join(r) for r in B]
BIG = [grid(S, 24), grid(G_A, 24), grid(G_B, 24)]

# ---- walk 16x16 (map): head in profile, mantle, arm, two leg phases
W1 = [
'.........k..k...',
'........klkkdk..',
'.......kllwlldk.',
'..kkk.kkllylkdkk',
'.kpppkpkldllllwk',
'.kpmnpkwkddkkkkk',
'.kpnnkwllwdk....',
'.kpnnkllllldk...',
'.kpnnkdllkkdlk..',
'.kpnnkddlk.kdlk.',
'.kpnnkdlldk.kwwk',
'..kpnkdllkdk....',
'..kpkkdlk.kdk...',
'..kk.kdlk..kdk..',
'....kdlk..kdlk..',
'....kwkk..kwkk..',
]
W2 = ['................'] + W1[:13] + [
'...kdlkk.kdlkk..',
'...kwkk..kwkk...',
]
for r in W1 + W2: assert len(r) == 16, r
SMALL = [grid(W1, 16), grid(W2, 16)]
# ---- projectile: a crescent of moonlight
PROJ = grid([
'..........kkk...',
'........kkcwwk..',
'..+....kcwkkk...',
'.+...kkcwk......',
'..+..kcwwk......',
'......kkcwkk....',
'........kcwwk...',
'..........kkk...',
], 16)
