"""Death Knight 105: all frames. Stand = dk2.S; strike: the scythe sweeps down in front of the horse;
rear: the horse rears (body lifts 1 px, near foreleg folds), scythe upright. Walk 16x16, projectile 16x8."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from draw import grid
import dk2
S = [list(r) for r in dk2.S]
def cp(g): return [r[:] for r in g]
def put(g, y, x, t):
    for i, c in enumerate(t):
        if c != ' ': g[y][x + i] = c

# ---- strike: the upright scythe is gone; the shaft goes from the fist down-forward across the chest,
# the blade hangs in front of the forelegs and curves back toward the horse
A = cp(S)
for y in range(0, 4):
    for x in range(13, 24): A[y][x] = '.'
for y in range(4, 8):
    for x in (13, 14): A[y][x] = '.'
put(A, 7, 12, 'k')
put(A, 4, 18, 'kk'); put(A, 3, 18, 'k'); A[4][22] = '.'        # ear tip above the head
for x, y in ((16, 11), (17, 11), (18, 12), (19, 12), (20, 13), (21, 13), (22, 14)):
    A[y][x] = 's'
    if A[y + 1][x] != '.': A[y + 1][x] = 'k'
    A[y - 1][x] = 'k' if A[y - 1][x] not in '.b' else A[y - 1][x]
put(A, 14, 23, 'k')
for x, y, c in ((23, 15, 'l'), (22, 15, 'w'), (23, 16, 'l'), (22, 16, 'l'), (22, 17, 'l'), (21, 17, 'w'),
                (21, 18, 'l'), (20, 18, 'w'), (20, 19, 'l'), (19, 19, 'w'), (18, 20, 'l')):
    A[y][x] = c
for x, y in ((21, 15), (21, 16), (20, 17), (19, 18)):
    if A[y][x] == '.': A[y][x] = 'k'

# ---- rear: the horse rears, the forehand rises 1 px, the near foreleg folds forward
B = [S[y + 1][:] if y < 16 else S[y][:] for y in range(24)]
# row 0 of S is only the outline of the horn tips and the blade
for y in range(17, 23):
    for x in range(13, 21): B[y][x] = '.'
put(B, 17, 13, 'kdnkkk')
put(B, 17, 18, 'llwk')
put(B, 18, 14, 'nkkkkdk')
put(B, 18, 19, 'ldk')
put(B, 19, 19, 'kk')
for y in (19, 20, 21): put(B, y, 13, 'kn')
put(B, 22, 12, 'kkk')
BIG = [grid([''.join(r) for r in g], 24) for g in (S, A, B)]
G_A, G_B = [''.join(r) for r in A], [''.join(r) for r in B]

# ---- walk 16x16 (map): rider and the head of the horse, scythe upright, 2 leg phases
W1 = [
'..k..k..kkkkkk..',
'..lkkl.kwwwwwlk.',
'..kllk.kdkkkkllk',
'..kdrk.kdkdk.kk.',
'.kkkkkkkdkdlk...',
'krkwdkkkdkdldk..',
'krkddkdwkndrdk..',
'krbkkkkkkndddlk.',
'kbrrrrrbkndkkdlk',
'knyyyyyykdnk.kk.',
'kdlllddddddk....',
'kdlddnnnnndk....',
'kkldkkkkkkldk...',
'.kldk....kldk...',
'.kldk....kldk...',
'.kdnk....kdnk...',
]
W2 = [
'................',
] + W1[:12] + [
'kkldkkkkkkkldk..',
'.kdlk...kldk....',
'..kkk...kkk.....',
]
for r in W1 + W2: assert len(r) == 16, r
SMALL = [grid(W1, 16), grid(W2, 16)]
# ---- projectile: a spinning scythe blade of pale steel trailing a dark wisp
PROJ = grid([
'................',
'.........kkkk...',
'......kkkwwllk..',
'.nnndkkdl...kk..',
'..nndkkdl..kwk..',
'......kkkwwllk..',
'.........kkkk...',
'................',
], 16)
if __name__ == '__main__':
    for g in (G_A, G_B):
        for i, r in enumerate(g): print('%2d %s' % (i, r))
        print()
NUM_A, NUM_B, NUM_W1, NUM_W2 = BIG[1], BIG[2], SMALL[0], SMALL[1]
