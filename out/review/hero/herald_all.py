"""Herald 107 (small class, ancestor 52): the Masked Herald - white porcelain mask with a black eye slit,
dark hair, a high flared collar, a long dark coat with silver edges and a crimson lining, a golden war-horn.
Cast: the horn is raised to the mask's mouth and blown (pale sound rings). Fallen: the coat in a heap,
the mask lying apart. SMALL = [walk1, walk2], BATTLE = [stand, cast, fallen] 16x16, PROJ 16x8 sound rings."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from draw import grid
ST = [
'.....kkkk.......',
'....knnnnk......',
'...knnwwwwk.....',
'...knwkwkwk.....',
'...knwwwwlk.....',
'.kdkknlwlkdk....',
'.kldkkkkkdlk....',
'.kldrrnddnnkk...',
'.kdnrrnddnkyyk..',
'.kdnrrnddkyywyk.',
'.kdnrrllllkyykk.',
'.kdnrrndnnkkk...',
'.kdnrrnddnnk....',
'kldnrrnddnnk....',
'kldnrrnddnnnk...',
'kkkkkkkkkkkkk...',
]
CAST = [
'.....kkkk..+....',
'....knnnnkkk.+..',
'...knnwwwwkyk..+',
'...knwkwkyywk.+.',
'...knwwwyyyk..+.',
'.kdkknlwlkdk..+.',
'.kldkkkkdlk....+',
'.kldrrnddnk.....',
'.kdnrrnddnk.....',
'.kdnrrnddnk.....',
'.kdnrrllllk.....',
'.kdnrrndnnk.....',
'.kdnrrnddnnk....',
'kldnrrnddnnk....',
'kldnrrnddnnnk...',
'kkkkkkkkkkkkk...',
]
FALL = ['.' * 16] * 9 + [
'................',
'..........kkk...',
'..kkkkkkk.kwwk..',
'.kdnnrrddkwkwk..',
'kldnrrnddnkkkyk.',
'kldnnrrnddnkyyk.',
'kkkkkkkkkkkkkkk.',
]
W2 = ['.' * 16] + ST[0:13] + ST[14:16]
SMALL = [grid(ST, 16), grid(W2, 16)]
BATTLE = [grid(ST, 16), grid(CAST, 16), grid(FALL, 16)]
PROJ = grid([
'................',
'..+..+....+.....',
'...+..+....+....',
'....+..+....+...',
'....+..+....+...',
'...+..+....+....',
'..+..+....+.....',
'................',
], 16)
FRAMES = SMALL + BATTLE + [PROJ]
NUM_ST, NUM_CAST = BATTLE[0], BATTLE[1]
