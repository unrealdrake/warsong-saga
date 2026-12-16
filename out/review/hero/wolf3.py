"""Dire Wolf 124 v3 (mercenary, big 24x24): wolf in profile, built from part spans (scratch painter) - tall ears,
long snout with an open snarl, gold eye, raised hackles, slim deep-chested body, bushy tail hanging, four legs with
the hock bend on the hind legs; charcoal fur, silver top light, far legs darker."""
import os, sys
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), '/tmp/claude-0/s/789093405263/scratchpad']
from draw import grid
from span import paint
FUR = ('l', 'd', 'n'); FAR = ('d', 'n', 'n')
def BODY(i, n, x, x0, x1):          # wolf coat: guard hairs on top, dark saddle patch, grey flank, pale belly
    if i == 0: return 'l' if x % 2 else 'd'
    if i == 1: return 'n' if x0 + 1 < x < x1 - 2 else 'd'
    if i == 2: return 'n' if x0 + 3 < x < x1 - 4 else 'd'
    if i == n - 1: return 'l'
    if i == n - 2: return 'l' if x % 2 == 0 else 'd'
    return 'd'
def NECK(i, n, x, x0, x1):          # dark mane on the nape, pale ruff on the throat
    if x == x1 or (x == x1 - 1 and i > 1): return 'l' if i < n - 1 else 'w'
    return 'n' if x == x0 else ('l' if i == 0 else 'd')
def HEAD(i, n, x, x0, x1):          # dark forehead, pale cheek and muzzle
    if i <= 1: return 'd' if x < x1 else 'l'
    return 'l' if x >= x0 + 1 else 'd'
def MANE(i, n, x, x0, x1):          # shaggy ruff: dark nape, grey, pale throat edge
    if x >= x1 - 1 and i > 1: return 'l' if (x + i) % 2 else 'w'
    if x == x0: return 'n'
    if i == 0: return 'l'
    return 'd' if (x + i) % 3 else 'l'
P = [
 ('farH',  {14: (8, 9), 15: (8, 9), 16: (8, 9), 17: (7, 8), 18: (7, 8), 19: (8, 9), 20: (8, 9)}, FAR, False),
 ('farF',  {14: (16, 17), 15: (16, 17), 16: (17, 18), 17: (17, 18), 18: (17, 18), 19: (17, 18), 20: (17, 18)}, FAR, False),
 ('tail',  {7: (0, 3), 8: (0, 3), 9: (1, 3)}, FUR, True),
 ('body',  {8: (4, 12), 9: (3, 13), 10: (3, 14), 11: (4, 14), 12: (5, 14), 13: (8, 14)}, BODY, True),
 ('hindN', {9: (2, 5), 10: (2, 6), 11: (2, 6), 12: (2, 6), 13: (3, 5), 14: (3, 5), 15: (2, 4), 16: (1, 3), 17: (1, 2), 18: (1, 2), 19: (2, 3), 20: (2, 3)}, FUR, True),
 ('foreN', {13: (13, 15), 14: (13, 15), 15: (13, 14), 16: (13, 14), 17: (13, 14), 18: (13, 14), 19: (13, 14), 20: (13, 14)}, FUR, True),
 ('mane',  {4: (14, 15), 5: (13, 17), 6: (12, 17), 7: (12, 18), 8: (12, 18), 9: (12, 18), 10: (13, 18), 11: (13, 18), 12: (14, 17), 13: (15, 16)}, MANE, True),
 ('head',  {5: (18, 20), 6: (17, 21), 7: (17, 22), 8: (18, 23), 9: (19, 23), 10: (20, 23), 11: (19, 22)}, HEAD, True),
 ('earB',  {2: (17, 17), 3: (17, 18), 4: (17, 18)}, FUR, False),
 ('earF',  {1: (20, 20), 2: (19, 20), 3: (19, 20), 4: (19, 20)}, FUR, False),
]
def _low(sp):                      # body 2 rows lower, legs 2 rows shorter
    out = {}
    for y, v in sp.items():
        if y <= 15: out[y + 2] = v
        elif y >= 18: out[y] = v
    return out
P = [(n, _low(sp), t, s) for n, sp, t, s in P]
# thicken the body down into the new rows: deeper chest
g = paint(P)
for x, y, c in [(20, 8, 'y'),               # eye
                (23, 10, 'w'),               # nose
                (20, 11, 'k'), (21, 11, 'w'), (22, 11, 'k'), (23, 11, 'w'),   # upper fangs in the snarl
                (20, 12, 'r'), (21, 12, 'r'), (22, 12, 'r'), (23, 12, '.'),
                (20, 13, 'w'), (21, 13, 'k'), (22, 13, 'w'),                 # lower fangs
                (14, 5, 'l'), (12, 6, 'l'), (11, 7, 'l'), (10, 9, 'l'), (8, 9, 'l'), (6, 9, 'l'),   # bristling hackles
                (2, 21, 'w'), (3, 21, 'w'), (8, 21, 'n'), (9, 21, 'n'), (13, 21, 'w'), (14, 21, 'w'), (17, 21, 'n'), (18, 21, 'n')]:
    g[y][x] = c
S = [''.join(r) for r in g]
NUM = grid(S, 24)
if __name__ == '__main__':
    for i, r in enumerate(S): print('%2d %s' % (i, r))

# strike: the lunge - body 1 px forward, the head drops 1 px into the bite, jaws wider
A = [list('.' + r[:23]) for r in S]
for y in range(14, 4, -1):
    for x in range(17, 24): A[y][x] = A[y - 1][x]
for x in range(17, 24): A[4][x] = '.'
G_A = [''.join(r) for r in A]
# windup: crouch - everything above the paws sinks 1 px, hackles up
G_B = S[:3] + ['.' * 24] + S[3:20] + S[21:]
BIG = [grid(S, 24), grid(G_A, 24), grid(G_B, 24)]

# ---- walk 16x16 (map): the same wolf scaled down by hand, trotting
W1 = [
'................',
'...........k.k..',
'..........kdkdk.',
'.......l.kdlldk.',
'.....l.lkddldyk.',
'..ll.lkddddllllw',
'.lddkdnnnndkkwkw',
'..lkddddddddkrrk',
'..ldkdldldllkwk.',
'..ld..kkkllkk...',
'..ld..kd.kd.kd..',
'.ld..kd..kd.kd..',
'.ld..kd..kd.kd..',
'..ld.kd..kd.kd..',
'..ww.ww..ww.ww..',
'................',
]
W2 = [
'................',
'................',
] + W1[1:10] + [
'..ld..kd.kd.kd..',
'.ld..kd...kd.kd.',
'..ld.kd..kd.kd..',
'.ww..ww.ww.ww...',
'................',
]
for r in W1 + W2: assert len(r) == 16, r
SMALL = [grid(W1, 16), grid(W2, 16)]
# ---- projectile: three claw rakes of torn air
PROJ = grid([
'.......kk.......',
'.....kkwk..kk...',
'...kkwwk.kkwk...',
'.kkwwkkkkwwk..kk',
'kwwkk.kkwwk.kkwk',
'.kk..kwwkk.kkwk.',
'.....kkk..kwwk..',
'..........kk....',
], 16)
