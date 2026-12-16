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
S = [
L('...........kk', '+..*..+'),
L('..........kpyk', '..kkk..'),
L('.........kpyyyk', '.kcwck.'),
L('......kkkkppynkk', 'ykcuuky'),
L('.....klldkyyyyknk', '.ykkky.'),
L('.....klldkbsrsknk', '..yby..'),
L('.....klddkbsssknk', '..kbk..'),
L('....kldddkbbsbkynk', '.kbk..'),
L('....klddddkbskynnk', '.kbk..'),
L('..kkkkklddkkkykkkkk', H),
L('.kysbbykddkrkyysbyk', H),
L('.kybbbykddkkkyybbyk', 'kssk.'),
L('..kyyyykdddkykyyyyk', 'kssk.'),
L('...klddnkrrybknnnk', H),
L('...klddnkrrybknnnk', H),
L('...klddnkyyyyknnnk', H),
L('...klddnkrrybknknk', H),
L('...klddnkrkybknknk', H),
L('...klddnkrrybknknk', H),
L('...klddnkrkybknknk', H),
L('...klddnkrrybknknk', H),
L('...kyyyyyyyyyyyyyk', H),
L('....kddk...kddk', 'kdk..'),
'..________________......',
]
assert len(S) == W
NUM = grid(S, W)
FRAMES = [NUM]
if __name__ == '__main__':
    for r in S:
        xs = [i for i, c in enumerate(r[:19]) if c not in '._+*']
        print(r, (min(xs), max(xs)) if xs else '')
