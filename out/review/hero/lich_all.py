"""Lich 106 (small class, ancestor 54): a skeletal sorcerer in a dark green hooded robe, bone face with one
red eye, bony hand on a staff crowned by a green soul-flame. Side view facing right, own pixels.
SMALL = [walk1, walk2], BATTLE = [stand, cast, fallen] 16x16, PROJ 16x8 green soul-flame."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from draw import grid
ST = [
'....kkkkk..kkk..',
'...kggGGnk.kcwk.',
'..kgGGkkkk.kcwck',
'..kgGkwwlk.kcck.',
'..kgGkllrk..kbk.',
'..kgGnkdlk..kbk.',
'.kgGGnkkyk.kkbk.',
'.kgGnGGnnGnwkbk.',
'.kgGkGGnGnkkkbk.',
'.kgGkGnGGnk.kbk.',
'.kgGkyyyynk.kbk.',
'.kgGnkGnkGnk.kbk',
'kgGGnkGnkGnnkkbk',
'kgGnkGGnkGGnnkbk',
'kgGkGGGGGGGGnkbk',
'kkkkkkkkkkkkkkkk',
]
def cp(g): return [list(r) for r in g]
# ---- cast: the bony hand lifts the staff, the soul-flame flares (pale blue glow '+', no outline), the eye flares
CAST = [
'....kkkkk.+wcw+.',
'...kggGGnk.kcwk+',
'..kgGGkkkk+kcck.',
'..kgGkwwlk..kbk.',
'..kgGklrrk.kwlk.',
'..kgGnkdlkkGkbk.',
'.kgGGnkkykGnkbk.',
'.kgGnGGnnGnk.bk.',
'.kgGkGGnGnk.kbk.',
'.kgGkGnGGnk.kbk.',
'.kgGkyyyynk.kbk.',
'.kgGnkGnkGnkkbk.',
'kgGGnkGnkGnnkbk.',
'kgGnkGGnkGGnnkk.',
'kgGkGGGGGGGGnk..',
'kkkkkkkkkkkkkk..',
]
# ---- fallen: the robe collapses, the skull rolls forward, the staff lies on the ground
FALL = ['.' * 16] * 9 + [
'................',
'..........kkk...',
'...kkkkk.kwlk...',
'..kgGGGGkklrk...',
'.kgGGnGGGnkkkkkk',
'kgGGnGGnGGnnkbbk',
'kkkkkkkkkkkkkkkk',
]
def folds(g):
    """light from the upper left: the dark-green pixel just right of a black fold line inside the robe gets the lit tone"""
    g = [list(r) for r in g]
    for y in range(7, 15):
        for x in range(2, 11):
            if g[y][x] == 'G' and g[y][x - 1] in 'kn' and g[y][x - 2] in 'Ggn': g[y][x] = 'g'
    return [''.join(r) for r in g]
ST, CAST = folds(ST), folds(CAST)
W2 = ['.' * 16] + ST[0:13] + ST[14:16]
SMALL = [grid(ST, 16), grid(W2, 16)]
BATTLE = [grid(ST, 16), grid(CAST, 16), grid(FALL, 16)]
PROJ = grid([
'................',
'.........kkkk...',
'...+..kkkccwwk..',
'.+..+ccccwwwwwk.',
'..+.+ccccwwwwwk.',
'...+..kkkccwwk..',
'.........kkkk...',
'................',
], 16)
FRAMES = SMALL + BATTLE + [PROJ]
NUM_ST, NUM_CAST = BATTLE[0], BATTLE[1]
