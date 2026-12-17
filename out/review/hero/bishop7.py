"""Dark Bishop 111 v9 (user: 'head strange and narrow; the hood is part of what? no pauldrons; is the staff magical?'):
wide hood framing the face, the same grey/navy cloth as the cope with a gold edge running from the hood rim down the
front of the cope (one garment); gold-rimmed brown pauldrons like the ancestor 46; staff = gold crescent cradle holding
a glowing cyan orb with sparkles; crimson robe, red eye, straight column below the shoulders."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from draw import grid
W = 24
def L(fig, tail):
    r = fig.ljust(W - len(tail), '.') + tail
    assert len(r) == W, (len(r), r)
    return r
H = 'kbk..'
# v11 (user: 'sick with scoliosis'): one vertical axis at col 10 for the mitre, the face, the hood, the brooch, the stole,
# the hem and the feet (checked with axis()); hood even on both sides with a gold rim around the face; 3/4 only in the eyes
R = "rryrb"
S = [
L('.........kpk', '+..*..+'),
L('........kpypk', '..kkk..'),
L('.......kpyyypk', '.kcwck.'),
L('.....kkkppyppkk', 'ykcuuky'),
L('....kldkyyyyykdnk', '.ykkky.'),
L('....kldybsrsrydnk', '..yby..'),
L('....kldybsssbydnk', '..kbk..'),
L('....kldybskksynnk', '.kbk..'),
L('...kllddkbdbkddnnk', '.kbk..'),
L('..kkkkkldkykdlkkkkk', H),
L('..kysbbykdrdkybbsyk', H),
L('..kybbbykdddkybbbyk', 'kssk.'),
L('...kyyyykryrkyyyyk', 'kssk.'),
L('...klddk' + R + 'knnnk', H),
L('...klddk' + R + 'knnnk', H),
L('...klddkyyyyyknnnk', H),
L('...klddkrkyrbknknk', H),
L('...klddk' + R + 'knknk', H),
L('...klddkrkyrbknknk', H),
L('...klddk' + R + 'knknk', H),
L('...klddkrkyrbknknk', H),
L('...kyyyyyyyyyyyyyk', H),
L('.....kddk...kddk', 'kdk..'),
'..________________......',
]
# detail pass (lint crumbs 7.5 -> target 14+): rivets and plate lines on the pauldrons, fold shadows in the cope,
# embroidered crosses on the stole, gems on the hem, light on the hood
def edit(rows, ed):
    R = [list(r) for r in rows]
    for y, x, t in ed:
        for i, c in enumerate(t):
            if c != ' ': R[y][x + i] = c
    return [''.join(r) for r in R]
S = edit(S, [
    (10, 4, 'w'), (10, 16, 's'), (11, 4, 'k'), (11, 16, 'k'), (10, 14, 'w'),       # rivets / plate line on the pauldrons
    (5, 5, 'w'), (8, 4, 'w'),                                                       # light on the hood
    (14, 6, 'n'), (15, 6, 'n'), (16, 6, 'n'), (17, 6, 'n'), (18, 6, 'n'), (19, 6, 'n'), (20, 6, 'n'),  # one fold in the far cope
    (13, 15, 'd'), (14, 15, 'd'),                                                   # fold and sheen in the near cope
    (21, 6, 'r'), (21, 10, 'r'), (21, 14, 'r'),                                    # gems on the hem
    (22, 6, 'l'), (22, 13, 'l'),                                                    # boot toe highlights
])
assert len(S) == W
NUM = grid(S, W)
FRAMES = [NUM]
def axis(rows):
    out = []
    for r in rows:
        xs = [i for i, c in enumerate(r[:19]) if c not in '._+*']
        out.append((min(xs) + max(xs)) / 2 if xs else None)
    return out
if __name__ == '__main__':
    for r in S:
        xs = [i for i, c in enumerate(r[:19]) if c not in '._+*']
        print(r, (min(xs), max(xs)) if xs else '')
