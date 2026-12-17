"""Dark Bishop 111 (enemy commander, big 24x24): stand = bishop7 v11 (accepted 2026-12-16).
Frames: BIG [stand, cast (the orb blazes white), wind-up (the orb dims, sparks gather in)], SMALL walk 16x16 x2,
PROJ 16x8 (cyan orb bolt with a sparkling tail)."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import bishop7
from draw import grid
W = 24
S = list(bishop7.S)
def tails(rows, new):
    """replace the staff tail (cols 17-23) of the given rows"""
    R = list(rows)
    for y, t in new.items():
        assert len(t) == 7
        R[y] = R[y][:17] + t
    return R
# cast: the orb blazes, white core, cyan rays, sparks thrown out
CAST = tails(S, {
    0: '*.+w+.*',
    1: '.+cwc+.',
    2: '+cwwwc+',
    3: 'ykcwcky',
    4: '*ykkky*',
})
# wind-up: the orb goes dark blue, sparks drawn in from the edges
WIND = tails(S, {
    0: '+.....+',
    1: '..kkk..',
    2: '*kuuuk*',
    3: 'ykunuky',
    4: '+ykkky+',
})
def lift(rows, k=1):
    """the staff and the hand on it raised k rows (cols 17-23 moved up, the butt leaves the ground)"""
    R = list(rows)
    for y in range(W - 1):
        src = R[y + k][17:] if y + k < W - 1 else '.......'
        R[y] = R[y][:17] + src
    return R
# 2026-12-16 (user: 'the shots must come out of the staffs; in-between frames'): the staff is raised for the charge
# and the cast, the orb charges cyan (CHG, the extra frame) and blazes white (CAST); the shot leaves the orb
CHG = tails(lift(S), {
    0: '*.kkk.*',
    1: '+kcwck+',
    2: 'ykcccky',
    3: '*ykkky*',
})
CAST = tails(lift(S), {
    0: '*+cwc+*',
    1: '+cwwwc+',
    2: 'ykcwcky',
    3: '+ykkky+',
})
BIG = [grid(S, W), grid(CAST, W), grid(WIND, W), grid(CHG, W)]
NUM = BIG[0]
def L(body, tail):
    assert len(body) == 12 and len(tail) == 4, (body, tail)
    return body + tail
# walk 16x16: mitre, hood with a gold rim, red eye, gold-rimmed pauldrons, crimson stole, navy cope, orb staff
B = [
L('.....kpk....', '.c..'),
L('....kpypk...', 'cwc.'),
L('...kppyppk..', '.c..'),
L('..kldyyydnk.', 'yky.'),
L('..kldbsrdnk.', 'kbk.'),
L('..kldbssdnk.', 'kbk.'),
L('.kkkkkykkkkk', 'kbk.'),
L('.kysbkrkbsyk', 'kbk.'),
L('.kyyykyykyyk', 'ssk.'),
L('..kldkryrknk', 'ssk.'),
L('..kldkyyyknk', 'kbk.'),
L('..kldkryrknk', 'kbk.'),
L('..kldkryrknk', 'kbk.'),
L('..kldkryrknk', 'kbk.'),
L('..kyyyyyyyyk', 'kbk.'),
L('...kdk..kdk.', '.k..'),
]
B2 = list(B)
B2[15] = L('....kdkkdk..', '.k..')
SMALL = [grid(B, 16), grid(B2, 16)]
PROJ = grid([
'................',
'..........kkk...',
'..*..+..kkcwck..',
'.+..+..+kcwwwck.',
'..*..+..kkcwck..',
'..........kkk...',
'................',
'................',
], 16)
FRAMES = [BIG[0], BIG[2], BIG[3], BIG[1]] + SMALL + [PROJ]
