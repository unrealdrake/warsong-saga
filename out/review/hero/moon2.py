"""Moon Lord 123 v2 (mercenary commander, big 24x24): menacing werewolf lord - charcoal fur with moonlit silver rims,
head thrust forward with the jaws wide open (red mouth, white fangs), gold eye, ears laid back, far arm raised with
claws over the shoulder, near arm reaching forward with long white claws, pale ruff on the chest, torn dark-purple
mantle behind, wide crouched stance. User: v1 'not dangerous, weak'."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from draw import grid
S = [
'...w.w.w....k.k.........',  # 0
'...lklkl...kdkdk........',  # 1
'...kdddk..kdldlk........',  # 2
'....kdlk.kdldldkk.......',  # 3
'....kdlk.kldddddlkkk....',  # 4
'...kpkdlkldddyddddllkk..',  # 5
'..kpykdkldddddddddlwk...',  # 6
'..kpnnkldddkkkwkwkwk....',  # 7
'.kppnnkllddkrrrrrrk.....',  # 8
'.kpnnkllldddkwkwkwk.....',  # 9
'.kpnnklwlldddkddddk.....',  # 10
'.kpnnkldwdlldkkkdnk.....',  # 11
'.kpnnklllldddnddddddlw..',  # 12
'.kpnnkdllllddnkdnnnnkkk.',  # 13
'.kpnnkddlldddnk.kkkkdlw.',  # 14
'.kppnnkddddddnk.........',  # 15
'..kpnnkkdddddkk.........',  # 16
'..kpnnkddddkddddk.......',  # 17
'..kpnpkdddk.kdddk.......',  # 18
'..kpkpkdnk...kdnk.......',  # 19
'..kk.kdnk....kdnk.......',  # 20
'....kdnk.....kdlk.......',  # 21
'...kwkwk....kwkwk.......',  # 22
'........................',  # 23
]
NUM = grid(S, 24)
if __name__ == '__main__':
    for i, r in enumerate(S): print('%2d %s' % (i, r))

def _sh(g, rows, dx):
    g = list(g)
    for y in rows: g[y] = ('.' * dx + g[y][:24 - dx]) if dx > 0 else (g[y][-dx:] + '.' * -dx)
    return g
# strike: lunges 1 px forward, the raised claw comes down in front of the face
A = _sh(S, range(0, 17), 1)
A = [list(r) for r in A]
for y in range(0, 5):
    for x in range(3, 10): A[y][x] = '.'
for y in (3, 4): A[y][10] = 'k'
A[5][4:10] = list('kpkdlk'); A[4][5:9] = list('kdlk')
G_A = [''.join(r) for r in A]
# windup: the near arm drawn back against the chest, claws cocked
B = [list(r) for r in S]
for y in range(12, 15):
    for x in range(14, 24): B[y][x] = '.'
B[12][13:17] = list('nkdk'); B[13][13:17] = list('nklw'); B[14][13:17] = list('nkk.')
G_B = [''.join(r) for r in B]
BIG = [grid(S, 24), grid(G_A, 24), grid(G_B, 24)]

# ---- walk 16x16 (map): raised claw, snarling head, mantle, two leg phases
W1 = [
'..w.w...k.k.....',
'..lkl..kdkdk....',
'..kdk.kdldlkk...',
'.kpdkkdddyddlwk.',
'kppkkddddkkwkkk.',
'kpnkdldkrrrrk...',
'kpnklwlldkwkk...',
'kpnkllldddddlw..',
'kpnkdlldnkkkk...',
'kpnkdddddk......',
'.kpkdddkddk.....',
'.kpkddk.kddk....',
'.kk.kdk..kdk....',
'...kdnk..kdnk...',
'..kdnk...kdnk...',
'..kwkk..kwkk....',
]
W2 = ['................'] + W1[:13] + [
'..kdnkk.kdnk....',
'..kwkk.kwkk.....',
]
for r in W1 + W2: assert len(r) == 16, r
SMALL = [grid(W1, 16), grid(W2, 16)]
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
