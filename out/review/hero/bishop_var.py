"""Dark Bishop 111: three concepts for the top-left of the 3/4 figure (user: the raised arm and the swept cowl
read as 'non-functional'). A: crozier moved to the far hand on the left, its blade fills the top-left, the near hand
holds the red orb in front. B: stiff high collar of the cope with a red lining and gold tips on both sides of the head.
C: a dark gold nimbus with red rays behind the mitre."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from draw import grid
W = 24
HEAD = [  # v9 3/4 head, cols 0-15
'..........kk....', '.........kpnk...', '.........kpynk..', '........kpnyyyk.', '........kpnnynk.',
'........kyyyyyk.', '.......nkbssrsk.', '.......nkbssssk.', '......npkkbsskkn']
BODY = [  # v10 straight robe, cols 0-17 (no staff, no hand)
'..kpppnnykkkynnnnk', '..kppppnnnyrynnnnk', '..kpppppnnnynnnnnk', '...kpnkuunnynynnnk', '...kpnkuunnynynnnk',
'...kpnkuunnynynnnk', '...kpnkuknnyyynnnk', '...kpnkuknnynynnnk', '...kpnkuknnynynnkk', '...kpnkuunnynynnnk',
'...kpnkuunnyrynnnk', '...kpnkuunnyrynnnk', '...kyykyyyyyryyyyk', '...kkkkdk...kdkkk.']
FIG = [r.ljust(W, '.') for r in HEAD + BODY] + ['...______________'.ljust(W, '.')]
def put(G, y, x, t):
    for i, c in enumerate(t):
        if c != ' ': G[y][x + i] = c
def shift(rows, dx): return [('.' * dx + r)[:W] if dx >= 0 else (r[-dx:] + '.' * -dx) for r in rows]
STAFF_R = ['..kkkkk.', '.kwllllk', '.kwkkyk.', '.kwkkrk.', '..k.kyk.']   # cols 16-23, haft col 21
# --- A: crozier on the left in the far hand, orb in the near hand
G = [list(r) for r in shift(FIG[:23], 3) + [FIG[23]]]
for y, t in enumerate(STAFF_R): put(G, y, 0, t[::-1])
for y in range(5, 23): put(G, y, 1, 'kbk')
for y in (10, 16, 21): put(G, y, 1, 'kyk')
put(G, 12, 1, 'kssk'); put(G, 13, 1, 'kssk')
put(G, 11, 20, 'kk'); put(G, 12, 19, 'krrk'); put(G, 13, 19, 'kwrbk'); put(G, 14, 19, 'krbbk'); put(G, 15, 19, 'kssk')
put(G, 10, 21, '*'); put(G, 11, 23, '*')
A = [''.join(r) for r in G]
# --- B: high collar of the cope, red lining, gold tips
G = [list(r) for r in FIG]
for y, t in enumerate(STAFF_R): put(G, y, 16, t)
for y in range(5, 23): put(G, y, 19, 'kbk')
for y in (10, 17, 20): put(G, y, 19, 'kyk')
put(G, 11, 18, 'kssk'); put(G, 12, 18, 'kssk')
put(G, 2, 5, 'y'); put(G, 3, 4, 'yr'); put(G, 4, 4, 'nr'); put(G, 5, 4, 'nrk'); put(G, 6, 4, 'nrr'); put(G, 7, 4, 'nrr')
put(G, 8, 3, 'nnr')
put(G, 3, 16, 'y'); put(G, 4, 15, 'ry'); put(G, 5, 15, 'rn'); put(G, 6, 15, 'rn'); put(G, 7, 15, 'rn')
B = [''.join(r) for r in G]
# --- C: dark nimbus behind the mitre
G = [list(r) for r in FIG]
for y, t in enumerate(STAFF_R): put(G, y, 16, t)
for y in range(5, 23): put(G, y, 19, 'kbk')
for y in (10, 17, 20): put(G, y, 19, 'kyk')
put(G, 11, 18, 'kssk'); put(G, 12, 18, 'kssk')
RING = {(0, 7): 'y', (0, 14): 'y', (1, 6): 'y', (1, 15): 'y', (2, 5): 'y', (3, 5): 'y', (4, 5): 'y', (5, 5): 'y',
        (6, 6): 'y', (2, 16): 'y', (3, 16): 'y', (4, 16): 'y', (5, 16): 'y', (6, 16): 'y',
        (0, 8): 'n', (1, 7): 'n', (2, 6): 'n', (3, 6): 'n', (4, 6): 'n', (5, 6): 'n', (1, 14): 'n', (2, 15): 'n', (3, 15): 'n',
        (4, 15): 'n', (5, 15): 'n', (0, 13): 'n', (0, 9): 'n',
        (3, 3): 'r', (1, 4): 'r', (5, 3): 'r'}
for (y, x), c in RING.items():
    if G[y][x] == '.': G[y][x] = c
C = [''.join(r) for r in G]
# C v2 (user: 'a girl and unclear red dots'): the ring framed the face like hair -> a filled dark halo disc with a gold rim
# behind the mitre, no red dots; a dark beard and a gaunt cheek make him a grim man
TOP = ['.......yyykkyyy..', '......ynnkpnknny.', '.....ynnnkpynknny', '.....ynnkpnyyykny', '.....ynnkpnnynkny',
       '.....ynnkyyyyykny', '......ynkbssrsky.', '.......ykbsssdky.', '......npkkdddkkn.']
TAIL = ['.kkkkk.', 'kwllllk', 'kwkkyk.', 'kwkkrk.', '.k.kyk.', '..kbk..', '..kbk..', '..kbk..', '..kbk..']
C = [t + u for t, u in zip(TOP, TAIL)] + C[9:]
C[9] = '..kpppnnykddynnnnk.kbk..'
for n in 'ABC':
    assert len(globals()[n]) == W and all(len(r) == W for r in globals()[n]), n
FRAMES = [grid(A, W), grid(B, W), grid(C, W)]
NUM = FRAMES[0]
