"""Dire Wolf 124 - five different concepts for the user to choose from (stand frames only):
A running wolf (gallop), B howling wolf sitting, C wolf facing the viewer, D two-headed wolf, E war wolf in barding."""
import os, sys
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), '/tmp/claude-0/s/789093405263/scratchpad']
from draw import grid
from span import paint
FUR = ('l', 'd', 'n'); FAR = ('d', 'n', 'n'); PALE = ('w', 'l', 'd')
def off(sp, dy=0, dx=0): return {y + dy: (a + dx, b + dx) for y, (a, b) in sp.items()}
def put(g, L):
    for x, y, c in L: g[y][x] = c
    return g
def BODY(i, n, x, x0, x1):
    if i == 0: return 'l' if x < x1 - 2 else 'd'
    if i == 1: return 'n' if x0 + 2 < x < x1 - 3 else 'd'
    if i == n - 1: return 'l'
    return 'd'

# ---- A: running, legs stretched fore and aft, tail streaming, head low and forward
A = paint([
 ('fF', off({13: (13, 14), 14: (12, 13), 15: (11, 12), 16: (10, 11)}, 4), FAR, False),
 ('fH', off({13: (7, 8), 14: (8, 9), 15: (9, 10), 16: (10, 12)}, 4), FAR, False),
 ('tail', off({8: (0, 2), 9: (0, 4), 10: (1, 3)}, 4), FUR, True),
 ('body', off({9: (5, 15), 10: (4, 16), 11: (4, 16), 12: (5, 15), 13: (7, 13)}, 4), BODY, True),
 ('hN', off({12: (3, 5), 13: (2, 4), 14: (1, 3), 15: (0, 2), 16: (0, 1)}, 4), FUR, True),
 ('nF', off({12: (15, 16), 13: (16, 17), 14: (17, 18), 15: (18, 19), 16: (19, 21)}, 4), FUR, True),
 ('neck', off({8: (14, 16), 9: (15, 17), 10: (15, 17)}, 4), FUR, True),
 ('head', off({7: (16, 19), 8: (16, 22), 9: (17, 23), 10: (18, 21)}, 4), FUR, True),
 ('ears', off({5: (16, 16), 6: (16, 17)}, 4), FUR, False),
])
put(A, [(18, 11, 'y'), (23, 13, 'w'), (20, 14, 'w'), (5, 13, 'l'), (7, 13, 'l'), (9, 13, 'l')])

# ---- B: howling, sitting on the haunches, muzzle to the sky
B = paint([
 ('tail', {19: (0, 3), 20: (0, 5)}, FUR, True),
 ('fF', {13: (15, 16), 14: (15, 16), 15: (15, 16), 16: (15, 16), 17: (15, 16), 18: (15, 16), 19: (15, 16), 20: (15, 16)}, FAR, False),
 ('haunch', {13: (4, 9), 14: (3, 10), 15: (2, 10), 16: (2, 11), 17: (2, 11), 18: (3, 11), 19: (4, 12), 20: (5, 13)}, FUR, True),
 ('body', {7: (9, 13), 8: (8, 14), 9: (7, 14), 10: (6, 14), 11: (5, 14), 12: (5, 14)}, BODY, True),
 ('nF', {12: (12, 14), 13: (12, 14), 14: (13, 14), 15: (13, 14), 16: (13, 14), 17: (13, 14), 18: (13, 14), 19: (13, 14), 20: (13, 14)}, FUR, True),
 ('neck', {4: (11, 12), 5: (10, 14), 6: (10, 14)}, FUR, True),
 ('head', {0: (18, 19), 1: (16, 19), 2: (15, 18), 3: (13, 17), 4: (13, 16)}, FUR, True),
 ('ears', {1: (12, 12), 2: (12, 13)}, FUR, False),
])
put(B, [(15, 3, 'y'), (19, 0, 'w'), (17, 2, 'k'), (18, 1, 'r'), (17, 1, 'l'), (16, 2, 'l'), (13, 6, 'l'), (14, 7, 'l'), (14, 9, 'w'), (14, 10, 'l'),
        (13, 20, 'w'), (14, 20, 'w'), (15, 20, 'n'), (16, 20, 'n'), (12, 20, 'w'), (11, 20, 'l')])

# ---- C: facing the viewer - tall ears, ragged cheeks, long pale muzzle with a black nose, fangs, pale chest
C = [list(r) for r in ['.....k............k.....', '....kdk..........kdk....', '....kddk........kddk....', '...kdnndk......kdnndk...', '...kdnnldkkkkkkdlnndk...', '..kkdllllllddlllllldkk..', '.kddkdlllllddllllldkddk.', 'kdlldkyklldlldllkykdlldk', '.kddldkkllllllllkkdlddk.', '..kddlldllwkkwlldllddk..', '..kdddlllwwwwwwllldddk..', '...kddkkwkrrrrkwkkddk...', '...kdddkkwrrrrwkkdddk...', '..kdldddkkkkkkkkdddldk..', '.kdlllldwwllllwwdlllldk.', '.kddllldwwlddlwwdlllddk.', '.kdddlldwllddllwdlldddk.', '..kddddkkllkkllkkddddk..', '....kdlk.kdlldk.kldk....', '....kdlk.kdlldk.kldk....', '....kdlk.kdlldk.kldk....', '...kwkwk.kwkkwk.kwkwk...', '........................', '........................']]

# ---- D: two-headed wolf - one head forward and low, one high and behind, snarling
D = paint([
 ('fH', {14: (8, 9), 15: (8, 9), 16: (8, 9), 17: (8, 9), 18: (8, 9), 19: (8, 9), 20: (8, 9)}, FAR, False),
 ('fF', {15: (16, 17), 16: (16, 17), 17: (16, 17), 18: (16, 17), 19: (16, 17), 20: (16, 17)}, FAR, False),
 ('tail', {9: (0, 3), 10: (0, 2), 11: (0, 2), 12: (0, 1)}, FUR, True),
 ('body', {9: (4, 13), 10: (3, 15), 11: (3, 15), 12: (4, 15), 13: (6, 15), 14: (9, 14)}, BODY, True),
 ('hN', {11: (2, 6), 12: (2, 6), 13: (3, 5), 14: (3, 5), 15: (2, 4), 16: (2, 3), 17: (2, 3), 18: (2, 3), 19: (3, 4), 20: (3, 4)}, FUR, True),
 ('nF', {14: (13, 14), 15: (13, 14), 16: (13, 14), 17: (13, 14), 18: (13, 14), 19: (13, 14), 20: (13, 14)}, FUR, True),
 ('neck2', {4: (11, 13), 5: (11, 13), 6: (11, 14), 7: (11, 14), 8: (11, 14), 9: (12, 14)}, FUR, True),
 ('head2', {1: (12, 15), 2: (12, 17), 3: (13, 18), 4: (14, 17)}, FUR, True),
 ('neck1', {8: (15, 17), 9: (15, 18), 10: (15, 18), 11: (16, 18)}, FUR, True),
 ('head1', {8: (18, 20), 9: (18, 22), 10: (19, 23), 11: (19, 22), 12: (19, 21)}, FUR, True),
 ('ear2', {0: (12, 12)}, FUR, False), ('ear1', {7: (18, 18)}, FUR, False),
])
put(D, [(15, 2, 'r'), (18, 3, 'w'), (16, 4, 'w'), (20, 9, 'r'), (23, 10, 'w'), (21, 11, 'k'), (22, 11, 'w'), (20, 12, 'w'),
        (2, 21, 'w'), (3, 21, 'w'), (13, 21, 'w'), (14, 21, 'w'), (8, 21, 'n'), (9, 21, 'n'), (16, 21, 'n'), (17, 21, 'n')])

# ---- E: war wolf - leather barding with bronze studs on the back, spiked iron collar, red eye, stalking low
E = paint([
 ('fH', {15: (8, 9), 16: (8, 9), 17: (8, 9), 18: (8, 9), 19: (8, 9), 20: (8, 9)}, FAR, False),
 ('fF', {15: (17, 18), 16: (17, 18), 17: (17, 18), 18: (17, 18), 19: (17, 18), 20: (17, 18)}, FAR, False),
 ('tail', {10: (0, 2), 11: (0, 2), 12: (0, 1), 13: (0, 1)}, FUR, True),
 ('body', {10: (3, 14), 11: (3, 15), 12: (3, 15), 13: (5, 15), 14: (8, 14)}, BODY, True),
 ('bard', {8: (5, 12), 9: (4, 13), 10: (4, 13), 11: (5, 12)}, ('s', 'b', 'b'), True),
 ('hN', {12: (2, 6), 13: (2, 6), 14: (3, 5), 15: (3, 5), 16: (2, 4), 17: (2, 3), 18: (2, 3), 19: (3, 4), 20: (3, 4)}, FUR, True),
 ('nF', {14: (14, 16), 15: (14, 15), 16: (14, 15), 17: (14, 15), 18: (14, 15), 19: (14, 15), 20: (14, 15)}, FUR, True),
 ('neck', {9: (14, 16), 10: (14, 17), 11: (15, 17), 12: (15, 17)}, FUR, True),
 ('collar', {9: (16, 16), 10: (17, 17), 11: (18, 18), 12: (18, 18)}, ('l', 'l', 'd'), True),
 ('head', {10: (18, 21), 11: (19, 23), 12: (19, 23), 13: (20, 22)}, FUR, True),
 ('ears', {8: (18, 18), 9: (18, 19)}, FUR, False),
])
put(E, [(20, 11, 'r'), (23, 11, 'w'), (21, 13, 'w'), (6, 9, 'y'), (9, 9, 'y'), (12, 9, 'y'), (7, 11, 'y'), (10, 11, 'y'),
        (15, 8, 'w'), (17, 9, 'w'), (19, 11, 'w'), (2, 21, 'w'), (3, 21, 'w'), (14, 21, 'w'), (15, 21, 'w'), (8, 21, 'n'), (9, 21, 'n'), (17, 21, 'n'), (18, 21, 'n')])
V = {k: [''.join(r) for r in g] for k, g in zip('ABCDE', (A, B, C, D, E))}
NUM = {k: grid(v, 24) for k, v in V.items()}
if __name__ == '__main__':
    for k, v in V.items():
        print(k)
        for i, r in enumerate(v): print('%2d %s' % (i, r))
