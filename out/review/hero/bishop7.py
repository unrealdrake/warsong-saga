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
