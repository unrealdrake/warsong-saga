"""Grave Lord 112 (enemy commander, big 24x24): stand = cmd4 GRAVE ('норм', 2026-12-16), the shroud hem straightened
(lint flagged a flare: rows 18-21 were wider than the shoulders). Bone crown, skull face with a green eye, dark navy
shroud, vertebra sash, a pale hand holding the chain of a gold censer with green soul fire.
Frames: BIG [stand, cast (the censer bursts in green fire), wind-up (the censer smoulders, smoke rising)],
SMALL walk 16x16 x2, PROJ 16x8 (green soul fire with a skull face)."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()):
    import cmd4
from draw import grid
W = 24
def edit(rows, ed):
    R = [list(r) for r in rows]
    for y, x, t in ed:
        for i, c in enumerate(t):
            if c != ' ': R[y][x + i] = c
    r = [''.join(x) for x in R]
    assert len(r) == W and all(len(x) == W for x in r)
    return r
S = edit(cmd4.GRAVE, [
    (18, 0, '..kdnn'), (19, 0, '..kdn'), (20, 0, '..kdn'), (21, 0, '..kdn'),     # straight hem, no flare
    (22, 0, '..kdk.kdk..kdk..'),                                                # three ragged shroud tails
    (14, 23, '.'), (15, 22, '.'), (16, 23, '.'),                                 # no cyan glow at a green censer
    (16, 18, 'G'),                                                               # a green wisp over the censer
])
CAST = edit(S, [
    (11, 21, 'g'), (12, 22, 'g'), (13, 22, 'G'), (12, 23, '*'),                  # green fire rising out of the censer
    (13, 18, 'g'), (14, 17, 'gG'), (15, 17, 'Gg'), (16, 17, 'gG'), (14, 23, 'g'), (15, 22, 'gG'), (16, 22, 'gg'),
    (10, 18, '*'), (9, 22, '*'),
    (19, 19, 'www'), (18, 20, 'g'), (20, 20, 'w'),                               # white-hot core
    (4, 11, 'w'),                                                                # the eye flares
])
WIND = edit(S, [
    (18, 20, 'G'), (19, 19, 'GGG'), (20, 19, 'GGG'),                             # smouldering
    (13, 22, 'd'), (11, 21, 'd'), (12, 22, '.'),                                 # smoke rising
])
# 2026-12-16 extra frame: the censer flares up, green sparks rising - between the smoulder and the burst
CHG = edit(S, [
    (18, 20, 'g'), (19, 19, 'gwg'), (20, 19, 'ggg'),
    (15, 22, 'g'), (16, 22, 'G'), (13, 22, '*'), (14, 17, '*'),
    (4, 11, 'g'),
])
BIG = [grid(S, W), grid(CAST, W), grid(WIND, W), grid(CHG, W)]
NUM = BIG[0]
# walk 16x16: bone crown, skull face, navy shroud, sash, censer on a chain in front
G1 = [
'.....w.w.w......',
'....kwkwkwk.....',
'....kdllllk.....',
'....kdkwkgk.....',
'....kdlldk......',
'...kdnnkkkk.....',
'..kdnnnkwwnk....',
'..kdnnwlknndk...',
'..kdnwlknnnkdk..',
'..kdwlknnnnklwk.',
'..kdnknnnnnkkdk.',
'..kdnknnnnnk.kdk',
'..kdnknnndnkkyyk',
'..kdnknndnnkygwk',
'..kdnnnnnnnkkyyk',
'...kdk.kdk.kdk..',
]
G2 = list(G1)
G2[15] = '....kdkkdkkdk...'
SMALL = [grid(G1, 16), grid(G2, 16)]
PROJ = grid([
'................',
'.........gg.....',
'..*..G.ggGggk...',
'.*..G.gGwkwGgk..',
'..*..G.gGkGgk...',
'.........gg.....',
'................',
'................',
], 16)
FRAMES = [BIG[0], BIG[2], BIG[3], BIG[1]] + SMALL + [PROJ]
