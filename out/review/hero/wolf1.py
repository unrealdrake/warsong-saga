"""Dire Wolf 124 (mercenary, big 24x24) v1: huge grey-black wolf on all fours (ancestor 82 is a werewolf - the
beast now runs on four legs), head low and snarling, red eye, white fangs, raised hackles, bushy tail, pale
underside; far legs darker. Own pixels."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from draw import grid
S = [
'........................',  # 0
'........................',  # 1
'........................',  # 2
'.................k.k....',  # 3
'................kdkdk...',  # 4
'.........k.k.k.kdlldk...',  # 5
'.......kkdkdkdkkdlllldkk',  # 6
'.....kkdllllllllldlrllll',  # 7
'....kdllllllldllldlllldl',  # 8
'...kdnllddddldddndkkkkkk',  # 9
'..kdlkdddlddddldnkwkwkk.',  # 10
'.kdlkkndddnddddnlkdddk..',  # 11
'.klk.kdddnnnnnddlwk.....',  # 12
'kdlk.kddnkkkkkkdlwk.....',  # 13
'kdk..kldk.kdnk.kdlkdnk..',  # 14
'.k...kddk.kdnk.kwlkdnk..',  # 15
'.....kdk..kdnk.kdlkdnk..',  # 16
'....kdk...kdnk.kdlkdnk..',  # 17
'....kdlk..kdnk.kdlkdnk..',  # 18
'.....kdlk.kdnk.kdlkdnk..',  # 19
'.....kdlk.kdnk.kdlkdnk..',  # 20
'....kwkwk.kwkwkwkwkwkwk.',  # 21
'........................',  # 22
'........................',  # 23
]
S = [r[:24] for r in S]
NUM = grid(S, 24)
if __name__ == '__main__':
    for i, r in enumerate(S): print('%2d %s' % (i, r))

# strike: the wolf lunges - whole body 1 px forward, the head dips 1 px into the bite
A = ['.' + r[:23] for r in S]
A = [list(r) for r in A]
for y in range(13, 2, -1):
    for x in range(16, 24): A[y][x] = A[y - 1][x]
for x in range(16, 24): A[2][x] = '.'
A[11][20:24] = list('wkwk')
# windup: crouch - the body sinks 1 px over bent legs
B = S[:3] + ['.' * 24] + S[3:15] + S[16:]
G_A, G_B = [''.join(r) for r in A], B
BIG = [grid(S, 24), grid(G_A, 24), grid(G_B, 24)]

# ---- walk 16x16 (map): trotting wolf, two leg phases
W1 = [
'................',
'................',
'............k.k.',
'......k.k.kkdkdk',
'....kkdkdkkdlldk',
'..kkdllllldllrlk',
'.kdllllddllllllw',
'kdlkddddddddkkkk',
'kdkdddnnnddkwkwk',
'kk.kdnkkkdddkk..',
'...kdk..kdllkk..',
'..kdk...kdlkdnk.',
'..kdk...kdlkdnk.',
'...kdk..kdlkdnk.',
'..kwkk.kwkkwkk..',
'................',
]
W2 = [
'................',
'................',
'................',
] + W1[2:12] + [
'..kdkk..kdlkdnk.',
'.kwkk..kwkk.kwk.',
'................',
]
for r in W1 + W2: assert len(r) == 16, r
SMALL = [grid(W1, 16), grid(W2, 16)]
# ---- projectile: three claw rakes
PROJ = grid([
'.......kk.......',
'.....kkwk..kk...',
'...kkwwk.kkwk...',
'.kkwwkkkkwwk..kk',
'kwwkk.kkwwk.kkwk',
'.kk..kwwkk.kkwk.',
'.....kkk..kwwk..',
'..........kk....',
], 16)
