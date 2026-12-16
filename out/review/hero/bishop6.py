"""Dark Bishop 111 v6 = concept 5 (user: 'the last one is not bad, but not turned 45 degrees and the face is ugly'):
turned 3/4 to the right - the far (left) side shows the grey cope, the robe opening and the gold stole shift right,
the near side shows the dark lining; mitre side panel + front panel with the cross; clean 3/4 face (glowing red eye,
shaded jaw, short dark pointed beard); crozier with a crescent blade glowing pale blue; crimson robe to the floor."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from draw import grid
W = 24
def cope(lit, d, robe, right, flare=False):
    """one body row: far cope (lit edge + d fill), robe opening, near cope (n), all outlined"""
    s = ('.k' if flare else '..k') + 'l' + 'd' * d + 'k' + robe + 'k' + 'n' * right + 'k'
    return s
T, T2 = '.kbk.', 'kbk.'
def seg(x0, *parts, tail=''):
    r = '.' * x0 + ''.join(parts)
    return r.ljust(W - len(tail), '.')[:W - len(tail)] + tail
TT = '.kbk.'
# v8 (user: 'head like a stump, thin; study the original - the space behind the neck is filled by a hood'):
# the face sits inside a deep hood of the same cloth as the cope; the hood falls from the mitre to the shoulders,
# so the outline widens smoothly head -> shoulders (bell), no neck, no pin head on a wide body
S = [
'...........kk...' + '..kkkkk.',
'..........kpyk..' + '.kwllllk',
'.........kpyyyk.' + '.kwkkyk.',
'......kkkkppynk.' + '.kwkkrk.',
'.....klldkyyyyk.' + '..k.kyk.',
'.....klddkbsrsnk' + '.+..kbk.',
'.....klddkbsssnk' + '+...kbk.',
'....kldddkbbsbnk' + '....kbk.',
'....klddddkbsknnk' + '...kbk.',
'...kllddddkkknnnnk' + '..kbk.',
seg(2, 'k', 'l', 'dddddd', 'y', 'r', 'y', 'nnnnn', 'k', tail='.kbk.'),         # widest: the shoulders (17)
seg(2, 'k', 'l', 'dddddd', 'k', 'r', 'k', 'nnnnn', 'k', tail='kssk.'),
seg(3, 'k', 'l', 'dd', 'n', 'k', 'rr', 'y', 'b', 'k', 'nnn', 'k', tail='kssk.'),  # body: straight, 15 wide
seg(3, 'k', 'l', 'dd', 'n', 'k', 'rr', 'y', 'b', 'k', 'nnn', 'k', tail=TT),
seg(3, 'k', 'l', 'dd', 'n', 'k', 'yy', 'y', 'y', 'k', 'nnn', 'k', tail=TT),
seg(3, 'k', 'l', 'dd', 'n', 'k', 'rr', 'y', 'b', 'k', 'nkn', 'k', tail=TT),
seg(3, 'k', 'l', 'dd', 'n', 'k', 'rk', 'y', 'b', 'k', 'nkn', 'k', tail=TT),
seg(3, 'k', 'l', 'dd', 'n', 'k', 'rr', 'y', 'b', 'k', 'nkn', 'k', tail=TT),
seg(3, 'k', 'l', 'dd', 'n', 'k', 'rk', 'y', 'b', 'k', 'nkn', 'k', tail=TT),
seg(3, 'k', 'l', 'dd', 'n', 'k', 'rr', 'y', 'b', 'k', 'nkn', 'k', tail=TT),
seg(3, 'k', 'l', 'dd', 'n', 'k', 'rk', 'y', 'b', 'k', 'nkn', 'k', tail=TT),
seg(3, 'k', 'yyyyyyyyyyyyy', 'k', tail=TT),
seg(4, 'kddk', '...', 'kddk', tail='.kdk.'),
'..________________......',
]
S = [list(r) for r in S]
for y, x, t in ():
    for i, c in enumerate(t):
        if c != '.': S[y][x + i] = c
S = [''.join(r) for r in S]
assert len(S) == W, len(S)
for r in S: assert len(r) == W, (len(r), r)
NUM = grid(S, W)
FRAMES = [NUM]
if __name__ == '__main__':
    for r in S:
        body = r[:19]; xs = [i for i, c in enumerate(body) if c not in '._+*']
        print(r, (min(xs), max(xs)) if xs else '')
