import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from draw import grid
S = [
'........................',
'..k............k........',
'..kk...........kl.......',
'..kdk..........klkkk....',
'..kblk..........kdllllkk',
'..kbblk.........kdrddllk',
'..kbrblk........kddkkkkk',
'..kbbrblk.......kddddk..',
'.kkbbbrblk....kllddbbk..',
'.kbkbbbrblk.kldddbbk....',
'.kbbkbbbrblkldddrbk.....',
'..kbbkbbbrbkldddbrbk....',
'...kkbbkbbdlkdddbrbk....',
'...kkkkkkkldlkddbrbk....',
'..kllldllldddldkbrbk....',
'.klddddddddddddkbrk.....',
'kldddddddddddddbrbk.....',
'kdkddddkkkkbrbrkdlk.....',
'kdkkdldk...kkkkkdldk....',
'kk..kdlk.......kdlk.....',
'....kdlk.......kdlk.....',
'...kdlk.........kdlk....',
'..kdkdkk.......kdkdkk...',
'........................',
]
for r in S: assert len(r) == 24, r
NUM = grid(S, 24)
def cp(g): return [list(r) for r in g]
def put(g, y, x, t):
    for i, c in enumerate(t):
        if c != ' ': g[y][x + i] = c
# ---- breath: the jaw opens, fire comes out (small, kept inside the frame)
A = cp(S)
put(A, 6, 16, 'kddkrryw')
put(A, 7, 16, 'kdddkry.')
put(A, 8, 15, 'kdkddk..')
A[5][18] = 'y'
# ---- rear: wing down-stroke - the wing swings down and back, level with the body
B = cp(S)
for y in range(0, 9):
    for x in range(0, 13): B[y][x] = '.'
for y, t in ((8, '..kkkkkk.....'), (9, 'kkdllllllkk..'), (10, 'kbbrbbrbbllk.'), (11, '.kbbrbbrbblk.'),
             (12, '..kkbbkbbkkdl'), (13, '....kkkkkkldl')):
    put(B, y, 0, t)
BIG = [grid([''.join(r) for r in g], 24) for g in (S, A, B)]
W1 = [
'.k.........k....',
'.kk.......kl....',
'.kdk......klkkk.',
'.kblk......kdllk',
'.kbblk.....kdrlk',
'.kbrblk....kdkkk',
'.kbbrblk..kddbk.',
'..kbbrblkkddbk..',
'...kkbblkdddbk..',
'...kkkldldddbbk.',
'..klddddddbrk...',
'.kldddddkbbkdk..',
'kldkkddkkkk.kdk.',
'kdk..kdlk....kdk',
'kk...kdk....kdk.',
'....kdkdk..kdkdk',
]
W2 = W1[:12] + [
'kldkkddkkkkkdk..',
'kdk...kdlk.kdk..',
'kk....kdk..kdk..',
'.....kdkdkkdkdk.',
]
for r in W1 + W2: assert len(r) == 16, r
SMALL = [grid(W1, 16), grid(W2, 16)]
PROJ = grid([
'................',
'..........kkk...',
'.......kkkyyrk..',
'.d.rr.kryywwyrk.',
'..d.rrkryywwyrk.',
'.......kkkyyrk..',
'..........kkk...',
'................',
], 16)
FRAMES = BIG + SMALL + [PROJ]
NUM_A, NUM_B, NUM_W1 = BIG[1], BIG[2], SMALL[0]
