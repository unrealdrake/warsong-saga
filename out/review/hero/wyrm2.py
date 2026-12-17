"""Ash Wyrm 108 v2 - redrawn after "смешной": composition of the original drakes 57/58 (diagonal: head and neck
up-right, low body down-left, tail trailing), own pixels. Ash-grey scaled hide (d/l), ember belly (r/y),
raised bat wing with ribs, horned wedge head with an ember in the jaw."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from draw import grid
S = [
'........................',
'.kk..............k......',
'.kdkk...........klk.....',
'.kndlkk........kldkkk...',
'.knndlkk......kdllldkk..',
'.knnndlkk.....kddkykllk.',
'.knknndlkk....kdddddlddk',
'.knknnndlk.....kdkkkkkkk',
'.knnknnndlk....kddryrk..',
'.kkknknnndlk..kddkkkk...',
'..kknnknnddlkkddryk.....',
'....kkknknddlddryk......',
'......kkklldddryyk......',
'.....klldkddddkryykk....',
'....klddddkdddkrykdk....',
'...kldkdddddryk.kdlk....',
'..kldddkdryryk..kdlk....',
'.kldddkdyryykk.kdlk.....',
'kldkkkdkkkkk..klkld.....',
'kdlk.kdlk...............',
'kdk..kdlk...............',
'kk..kdlnk...............',
'...klkld................',
'........................',
]
NUM = grid(S, 24)
def cp(g): return [list(r) for r in g]
def put(g, y, x, t):
    for i, c in enumerate(t):
        if c != ' ': g[y][x + i] = c
# ---- breath: the jaw drops open, fire pours out of the throat
A = cp(S)
put(A, 7, 16, 'dkkrryw')
put(A, 8, 15, 'kddddkry')
put(A, 6, 23, 'k')
A[5][18] = 'w'                                                   # the eye flares
# ---- rear: the wyrm flinches - head pulled back 1 px, the wing folds in (tip column gone)
B = cp(S)
for y in range(1, 10):
    row = S[y]
    for x in range(13, 24): B[y][x - 1] = row[x] if x < 24 else '.'
    B[y][23] = '.'
for y in range(1, 11):
    if B[y][1] != '.': B[y][1] = '.'
    if B[y][2] in 'nd': B[y][2] = 'k'
BIG = [grid([''.join(r) for r in g], 24) for g in (S, A, B)]
W1 = [
'.k.........k....',
'.kdk......kldk..',
'.kndk....kdllkk.',
'.knndk...kdkylk.',
'.knnndk..kddddlk',
'.kknnndk..kdkkkk',
'..kknndkkddryk..',
'....kkdlddryk...',
'...kldddkryyk...',
'..kldkddryyk.k..',
'.kldddkryykkdlk.',
'kldkdyryykkdlk..',
'kdkkkkkkk.klld..',
'kdk.kdlk........',
'kk..kdlk........',
'...klkld........',
]
W2 = W1[:12] + [
'kdkkkkkkkklld...',
'kdk..kdlk.......',
'kk...kdlk.......',
'....klkld.......',
]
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
