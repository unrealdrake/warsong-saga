"""Warlord 110 (enemy commander, big 24x24), stand approved 2026-12-16 (cmd4 v7: triangular horns, red beard, fur
mantle, red cloak, bearded axe). Frames: BIG [stand, strike, wind-up], SMALL walk 16x16, PROJ 16x8 (spinning axe).
Strike: the axe chopped down and forward, the blade low in front. Wind-up: the axe raised back over the shoulder."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()):
    import cmd4
from draw import grid
W = 24
S = list(cmd4.WARLORD)
def body_only(rows):
    """the stand without the axe: columns 17+ cleared, the near fist kept"""
    R = [list(r) for r in rows]
    for y in range(W):
        for x in range(17, W):
            if R[y][x] != '_': R[y][x] = '.'
    for y in range(W):
        if R[y][16] == 'k' and y in (1, 2, 3, 4, 5, 6, 7, 8, 9): R[y][16] = '.'
    return R
def put(R, pts):
    for y, x, c in pts:
        if 0 <= y < W and 0 <= x < W: R[y][x] = c
def fin(R):
    r = [''.join(x) for x in R]
    assert len(r) == W and all(len(x) == W for x in r)
    return r
# strike: haft from the fist down-forward, bearded blade at the end, a white slash arc
R = body_only(S)
put(R, [(13, 16, 'k'), (14, 16, 's'), (14, 17, 's'), (15, 16, 's'), (15, 17, 's'), (16, 16, 'k')])
put(R, [(15, 18, 'b'), (16, 18, 'b'), (16, 19, 'b'), (17, 19, 'b'), (17, 20, 'b'), (18, 20, 'k')])
put(R, [(15, 22, 'k'), (16, 21, 'k'), (16, 22, 'l'), (16, 23, 'w'), (17, 21, 'd'), (17, 22, 'l'), (17, 23, 'w'),
        (18, 21, 'd'), (18, 22, 'l'), (18, 23, 'w'), (19, 21, 'd'), (19, 22, 'l'), (19, 23, 'l'), (20, 22, 'd'),
        (20, 23, 'l'), (21, 23, 'k')])
put(R, [(11, 21, '*'), (12, 22, '*'), (13, 23, '*')])                     # slash trail above the blade
STRIKE = fin(R)
# wind-up: fist raised to the shoulder, haft up and back, the blade high behind the horn
R = body_only(S)
put(R, [(10, 16, 's'), (10, 17, 's'), (11, 16, 's'), (11, 17, 's')])
put(R, [(12, 16, 'b'), (13, 15, 'b'),                                   # butt end below the fist
        (9, 18, 'b'), (8, 18, 'b'), (7, 19, 'b'), (6, 19, 'b'), (5, 20, 'b'), (4, 20, 'b'), (3, 21, 'b')])
put(R, [(0, 19, 'w'), (0, 20, 'l'), (1, 18, 'w'), (1, 19, 'l'), (1, 20, 'l'), (1, 21, 'd'), (2, 18, 'l'), (2, 19, 'l'),
        (2, 20, 'd'), (2, 22, 'y'), (3, 19, 'd'), (2, 21, 'b')])
WIND = fin(R)
# mid-swing (2026-12-16, user: 'the attack moves dumbly - add in-between frames'): the axe swung over the head and
# forward, the blade in front of the helm, a trail of the swing behind it; between the wind-up and the strike
R = body_only(S)
put(R, [(11, 16, 's'), (11, 17, 's'), (12, 16, 's'), (12, 17, 's'), (13, 15, 'b')])
put(R, [(10, 18, 'b'), (9, 18, 'b'), (9, 19, 'b'), (8, 19, 'b'), (8, 20, 'b'), (7, 20, 'k')])
put(R, [(5, 22, 'k'), (6, 21, 'k'), (6, 22, 'l'), (6, 23, 'w'), (7, 21, 'd'), (7, 22, 'l'), (7, 23, 'w'),
        (8, 21, 'd'), (8, 22, 'l'), (8, 23, 'w'), (9, 21, 'd'), (9, 22, 'l'), (9, 23, 'l'), (10, 22, 'd'),
        (10, 23, 'l'), (11, 23, 'k')])
put(R, [(1, 18, '*'), (2, 20, '*'), (3, 22, '*')])
MID = fin(R)
# BIG: stand, strike, wind-up (the engine's three frames), then the extra frame (tiles 37+, mechanics ATKX)
BIG = [grid(S, W), grid(STRIKE, W), grid(WIND, W), grid(MID, W)]
NUM = BIG[0]
# walk 16x16: horned helm, red beard, fur mantle, axe on the shoulder, red cloak; two leg phases
W1 = [
'..w.......w.....',
'..lk.kkkk.lk.kk.',
'...lkwllkl..kwk.',
'....kdydykk.kbk.',
'....kdskskk.kbk.',
'...kkrrsrkk.kbk.',
'..kbsbrrbsbkkbk.',
'.krbkwllldkbssk.',
'.krkdwlldkdkssk.',
'.krkyyyryykkkbk.',
'.krkbsbkbsbk.kbk',
'.krkkdlkkldk.kbk',
'..kk.kdk.kdk.kbk',
'....kddk.kddk.kk',
'..___________...',
'................',
]
W2 = list(W1)
W2[12] = '..kk..kdkkdk.kbk'
W2[13] = '.....kddkddk..kk'
SMALL = [grid(W1, 16), grid(W2, 16)]
PROJ = grid([
'................',
'.....kk.........',
'....kwlk...k....',
'...kwllkkk.kk...',
'...kllkbbbbbk...',
'....kdkkkk.kk...',
'.....kk.....k...',
'................',
], 16)
FRAMES = [BIG[0], BIG[2], BIG[3], BIG[1]] + SMALL + [PROJ]
