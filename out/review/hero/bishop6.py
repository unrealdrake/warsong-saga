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
S = [
'.........kk.....' + '..kkkkk.',
'........kpnk....' + '.kwllllk',
'........kpnyk...' + '.kwkkyk.',
'.......kppyyyk..' + '.kwkkrk.',
'.......kpnnynk..' + '.+k.kyk.',
'.......kyyyyyk..' + '+...kbk.',
'.......kbsskrk..' + '....kbk.',
'.......kbsssbk..' + '....kbk.',
'.......kbbsbsk..' + '....kbk.',
'........kbssk...' + '....kbk.',
'...kldddddkkkynnnnk' + T,
'..klddddddyrynnnnnk' + T,
cope(1, 6, 'ry', 4) + 'kssk.',
cope(1, 6, 'ry', 4) + 'kssk.',
cope(1, 5, 'rryb', 3) + T,
cope(1, 5, 'yyyy', 3) + T,
cope(1, 3, 'krrryb', 3) + T,
cope(1, 4, 'rrrybb', 2) + T,
cope(1, 4, 'rkrybb', 2) + T,
cope(1, 5, 'rrrybb', 3, True) + T2,
cope(1, 5, 'rkrybb', 3, True) + T2,
'.kyyyyyykyyyyyykyyyk' + T2,
'..kkkkk.kddkkddk.kk.' + 'kdk.',
'..________________......',
]
S = [r[:6] + 'n' + r[7:] if 12 <= i <= 20 and r[6] == 'd' else r for i, r in enumerate(S)]
for r in S: assert len(r) == W, (len(r), r)
NUM = grid(S, W)
FRAMES = [NUM]
