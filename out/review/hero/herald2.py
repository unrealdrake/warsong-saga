"""Herald 107 v2 - redrawn after "смешной": adult proportions of the original robed humans (44-46, 52),
the face in profile behind a silver half-mask (eye slit), dark hood, long dark coat with a crimson lining
and silver edge, a slender golden herald's trumpet with a hanging red pennant. Cast: trumpet to the lips,
sound rings. Fallen: the coat in a heap, the mask apart."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from draw import grid
ST = [
'.....kkkkk..kkk.',
'....knnddnk.kyyk',
'...knndlwwk.kwyk',
'...knnklkkk.kyk.',
'...knnkllwk.kyk.',
'...kkknkllkkryk.',
'.kkllkkkkkllkrrk',
'kdllnrrrrbnlkyrk',
'kdnnrryyrbnkwyk.',
'kdnnrrrrbbnkkyk.',
'kdnkrrkrrbnk.yk.',
'kdnkrrkrrbnk.yk.',
'kdnkrrkrbbnk.yk.',
'kdnnkrkrbknnkyk.',
'kdnnkrkrbknnkyk.',
'kkkkkkkkkkkkkkk.',
]

# ---- cast: the horn is lifted to the mask and blown; sound rings (pale glow, no outline) spread right
CAST = [
'.....kkkkk...+..',
'....knnddnk.+..+',
'...knndlwwkkk.+.',
'...knnklkkkyyk.+',
'...knnkllwyywk..',
'...kkknkllkyyk.+',
'.kkllkkkkklkk.+.',
'kdllnrrrrbnlk...',
'kdnnrryyrbnk....',
'kdnnrrrrbbnk....',
'kdnkrrkrrbnk....',
'kdnkrrkrrbnk....',
'kdnkrrkrbbnk....',
'kdnnkrkrbknnk...',
'kdnnkrkrbknnk...',
'kkkkkkkkkkkkk...',
]
# ---- fallen: the coat in a heap, the horn on the ground, the mask lying apart
FALL = ['.' * 16] * 9 + [
'................',
'..........kkk...',
'..kkkkkkk.kwlk..',
'.kdnnrrbbkklkk..',
'kdnnrryrrbkkkkkk',
'kdnnkrrbbnkyyyyk',
'kkkkkkkkkkkkkkkk',
]
W2 = ['.' * 16] + ST[0:13] + ST[14:16]
SMALL = [grid(ST, 16), grid(W2, 16)]
BATTLE = [grid(ST, 16), grid(CAST, 16), grid(FALL, 16)]
PROJ = grid([
'................',
'..+....+....+...',
'...+....+....+..',
'....+....+....+.',
'....+....+....+.',
'...+....+....+..',
'..+....+....+...',
'................',
], 16)
FRAMES = SMALL + BATTLE + [PROJ]
NUM_ST, NUM_CAST = BATTLE[0], BATTLE[1]
