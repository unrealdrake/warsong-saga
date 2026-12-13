"""Ash Wyrm 108 (big class): a wyrm of cooled ash - grey hide with glowing ember cracks, folded bat wings,
long neck, horned head facing right, ember in the throat. Own pixels (not a recolour of 59).
BIG = [stand, breath, rear] 24x24, SMALL walk 16x16, PROJ 16x8 ember spit."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from draw import grid
S = [
'..kk....................',
'..kdkk..................',
'..kdnnkk.......kk.......',
'...kdnnnkk....kldkk.....',
'...kdknnnnkk..kddllkkk..',
'....kdknnnnnk.kdddllllk.',
'....kdkknnnnnkkdkrddddlk',
'.....kdkknnnnkkddkkkkkkk',
'.....kddkknnnkddkyyyyk..',
'......kddkknnkddkkkkk...',
'.......kddkkkdddk.......',
'......kkdddddddrk.......',
'....kkdllllddddrdk......',
'...kdlldddrrdddddk......',
'..kdldddddddryddddk.....',
'.kdldkddrddddddkddk.....',
'kdldkdddyrddddkdldk.....',
'kdkkkdllllllllkdldk.....',
'kdk.kdldkkkkkkkdldk.....',
'.kk.kdldk.....kdldk.....',
'...kdldk......kdlk......',
'...kdlnk......kdlnk.....',
'..kwkwkk.....kwkwkk.....',
'........................',
]
NUM = grid(S, 24)
def cp(g): return [list(r) for r in g]
# ---- breath: the jaw opens, a tongue of fire leaves the throat
A = cp(S)
for x, y, c in ((17, 8, 'w'), (18, 8, 'y'), (19, 8, 'y'), (20, 8, 'y'), (21, 8, 'r'), (21, 7, 'y'), (22, 7, 'y'),
                (23, 7, 'w'), (22, 8, 'y'), (23, 8, 'y'), (22, 9, 'r'), (21, 9, 'k'), (23, 6, 'r'), (20, 9, 'k')):
    A[y][x] = c
A[6][17] = 'y'                                                  # the eye flares
# ---- rear: the wyrm flinches - body drops 1 px, the head dips, claws stay on the ground
B = [['.'] * 24] + [r[:] for r in S[:21]] + [S[22][:], ['.'] * 24]
BIG = [grid([''.join(r) for r in g], 24) for g in (S, A, B)]
# ---- walk 16x16 (map)
W1 = [
'.kk.............',
'.kdkk......kk...',
'..kdnkk...kldkk.',
'..kdnnnk..kddllk',
'...kdnnnk.kdrddk',
'...kddnnkkddkkkk',
'....kddnkddkyyk.',
'...kkkdddddrk...',
'..kdllldrdddk...',
'.kdldddddyddk...',
'kdldkdrdddkddk..',
'kdkkdllllllkdk..',
'kk.kdldkkkkdlk..',
'...kdlk...kdlk..',
'..kdlnk..kdlnk..',
'..kwkwk..kwkwk..',
]
W2 = W1[:12] + [
'kk.kdldkkkkdlk..',
'..kdlk...kdlk...',
'.kdlnk...kdlnk..',
'.kwkwk...kwkwk..',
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
NUM_A = BIG[1]
