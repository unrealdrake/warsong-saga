"""Herald 107 v6 - user: "face not visible, more airiness". Hood of ancestor 52 pixel for pixel, but the face under it
is now an open pale mask in profile (forehead, one eye slit, cheek, chin). Airy silhouette: narrow waist with a gold
belt, the coat skirt opens and flares below (legs in the split), a scarf-cape streams back in the wind with a crimson
lining, the pennant flies. Horn and walk/cast/fallen frames as in v5."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import herald5 as H5
from draw import grid
S = [r for r in H5.S[:6]] + [
'...kdllwkkkklllldk.kykry',
'.kkdlwlllkrrklllldkkykrb',
'krrkcllldkrrrbkldlnkkbyy',
'.krkcunkkrryrbkkklwkykk.',
'.kbkkcunkrrrrbkunkkkyk..',
'..krkcunkrrrbkunkk.kyk..',
'..kkunkyyyyyykunkk.kbk..',
'...kcunkkrkrbkkunk.kyk..',
'..kcuunkkrkrbkkunnkkyk..',
'..kcunrk.krbk.krunkkyk..',
'.kcunrk..kdk..kkrunkbk..',
'.kcuurk..kdk...krunkyk..',
'kcuunrk..kdk...kkrnkyk..',
'kcunnrk..kddk...krnkyk..',
'kkkkkkk..kbbk...kkkkbk..',
'........kbbbk...........',
'........kkkk............',
]
S = [r for r in S]
def face(rows):
    g = [list(r) for r in rows]
    for y, x, t in ((1, 11, 'ss'), (2, 9, 'bssss'), (3, 9, 'kkkwk'), (4, 9, 'bssss'), (5, 10, 'bsk')):
        for i, c in enumerate(t): g[y][x + i] = c
    g[4][14] = 'k'; g[3][14] = 'k'
    return [''.join(r) for r in g]
S = face(S)
# scarf-cape streaming back: crimson lining on the inner edge
for r in S: assert len(r) == 24, r
NUM = grid(S, 24)
def cast():
    top = face(H5.CAST[:9])
    # airy scarf on the left as in the stance
    top[6] = S[6][:3] + top[6][3:]
    top[7] = S[7][:3] + top[7][3:]
    top[8] = S[8][:4] + top[8][4:]
    low = [r[:20] + '.' * 4 for r in S[9:]]       # horn moved up to the mouth
    low = [r[:19] + '.' + r[20:] if 1 <= i <= 5 else r for i, r in enumerate(low)]   # drop the horn's outline
    low[0] = S[9][:14] + 'kunk' + '.' * 6           # hand left the hip: coat edge closes
    return top + low
CAST = cast()
S = S + ['.' * 24] * (24 - len(S)); CAST = CAST + ['.' * 24] * (24 - len(CAST))
NUM = grid(S, 24)
FALL = H5.FALL
BIG = [grid(S, 24), grid(CAST, 24), grid(FALL, 24)]
def sface(rows):
    g = [list(r) for r in rows]
    for y, x, t in ((2, 6, 'bsss'), (3, 6, 'kkwk'), (4, 5, 'kbsss'), (5, 6, 'bsk')):
        for i, c in enumerate(t): g[y][x + i] = c
    return [''.join(r) for r in g]
W1, W2 = sface(H5.W1), sface(H5.W2)
SMALL, PROJ = [grid(W1, 16), grid(W2, 16)], H5.PROJ
FRAMES = BIG + SMALL + [PROJ]
if __name__ == '__main__':
    for i, r in enumerate(S): print('%2d %s' % (i, r))
