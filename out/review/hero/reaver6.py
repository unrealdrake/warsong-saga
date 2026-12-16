"""Reaver 115 v6 (mercenary, big 24x24): the horse is the original rider 38's horse in its own tones carried to grey-black
(s/w -> l, b -> d/n), chanfron with gold studs, fur on the saddle; the rider - dark green hood, profile face, red scarf,
brown leather jerkin, green breeches, brown boot. Weapon - a huge lance (user, v5: 'not a knife but a huge lance'):
stand - raised steeply forward past the horse's ears, broad leaf head and a red pennon; strike - couched forward over
the horse's chest past its muzzle, as the original 38; windup - raised upright. History: v1 'mush'; v2 bay 'naked';
v3 'blue not black'; v4 'weak shadows, no weapon'; v5 sabre 'a knife'."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from draw import grid
S0 = [
'........................',  # 0
'.......kkkk.............',  # 1
'......kggggk............',  # 2
'.....kggggGGk.....kk....',  # 3
'.....kgGkkssk....klk....',  # 4
'.....kGkssbkk....llk....',  # 5
'..rrrkkkkkkkk...ldldk...',  # 6
'.rrrrkssbbkksskkldbylk..',  # 7
'..rrksGbbbbsskkldllbldk.',  # 8
'....ksbGbbbkkklkdbllblk.',  # 9
'....ksbbGbbk.kkdllkdyblk',  # 10
'....ksbbbbGk.kddlkkkdllk',  # 11
'....kyyyyyyk.kkkkkkkkkk.',  # 12
'.kkkklwllGGGkkdldk......',  # 13
'kdlldllldGGgkddldk......',  # 14
'kdllkkkkkGGGkddldk......',  # 15
'kdllddddkbsbkddldk......',  # 16
'kdddddddkbbskdddlk......',  # 17
'kdddddddkkykkdddk.......',  # 18
'kkkkkkkkkdddkkdldk......',  # 19
'.k.kdlk......kdllk......',  # 20
'...kdlk......kdllk......',  # 21
'.kkkllkkkkkkkkkllkkkkk..',  # 22
'.kkkkkkkkkkkkkkkkkkkk...',  # 23
]

def _cp(g): return [list(r) for r in g]
def _put(g, pts, over=False):
    for x, y, c in pts:
        if over or g[y][x] == '.': g[y][x] = c
    return g

# stand: a huge lance from the fist up-forward over the horse's ears: 2 px shaft (light top, brown below), gold socket,
# broad leaf head reaching the top-right corner, red pennon behind the head (the scarf's colour)
LANCE_S = [(13, 6, 's'), (14, 6, 'b'), (14, 5, 's'), (15, 5, 'b'), (16, 5, 'b'), (15, 4, 's'), (16, 4, 's'),
           (17, 4, 'b'), (17, 3, 's'), (18, 3, 'b'), (18, 2, 's'), (19, 2, 'b'), (19, 1, 'y'), (20, 1, 'w'),
           (21, 1, 'l'), (20, 0, 'w'), (21, 0, 'w'), (22, 0, 'l'), (23, 0, 'l'),
           (17, 1, 'r'), (18, 1, 'r'), (16, 2, 'r'), (17, 2, 'r')]
S = [''.join(r) for r in _put(_cp(S0), LANCE_S, True)]
NUM = grid(S, 24)

# strike / wind-up: the same lance angle as the stand (the engine also runs these frames as the gallop cycle 0,1,2,1,
# so the lance must not jump): strike - lance thrust 1 px forward, wind-up - drawn 1 px back and down
def _lance(dx, dy):
    g = _cp(S0)
    pts = [(x + dx, y + dy, c) for x, y, c in LANCE_S if 0 <= x + dx < 24 and 0 <= y + dy < 24]
    if dx < 0: g[7][13] = 'k'
    return _put(g, pts, True)
A = _lance(1, 0); A[6][13] = 's'
G_A = [''.join(r) for r in A]
B = _lance(-1, 1)
G_B = [''.join(r) for r in B]
# 2026-12-16 gallop: the engine runs frames 0,1,2,1 (stand, strike, wind-up) while the troop moves, as the
# original riders' leg phases - user: 'horses and chimeras do not step, they float'. Legs differ per frame.
_GA = {20: '.kdlk.........kdllk.....', 21: 'kdlk...........kdlk.....', 22: '.lkkkkkkkkkkkkkkkkkkkk..'}
_GB = {19: 'kkkkkkkkkdddkkdllllk....', 20: '.k..kdlk.......kdlk.....', 21: '....kdlk................', 22: '.kkkkllkkkkkkkkkkkkkkk..'}
G_A = [(_GA[i] if i in _GA else r) for i, r in enumerate(G_A)]
G_B = [(_GB[i] if i in _GB else r) for i, r in enumerate(G_B)]
BIG = [grid(S, 24), grid(G_A, 24), grid(G_B, 24)]

# ---- walk 16x16 (map): the ancestor 76's walk (green-hooded rider on a bay) with the scarf and the raised lance
import orig
_L = '.ldsbcuyrgGmpnkw'
def _walk(i):
    g = [list(''.join(_L[v] for v in r)) for r in orig.frames(orig.tiles(76))[i]]
    top = 0 if i == 0 else 1
    for x, y, c in ((0, 4 + top, 'r'), (0, 5 + top, 'r'), (1, 5 + top, 'r')):
        if g[y][x] in '.k': g[y][x] = c
    # body under the hood: dark leather instead of the ancestor's green tunic
    for y in range(16):
        for x in range(16):
            if g[y][x] in 'gG' and y > 5 + top: g[y][x] = 'd' if g[y][x] == 'G' else 'l'
    # the lance raised over the horse's head: leaf head, brown shaft, red pennon
    g[top][11] = 'w'; g[top + 1][11] = 'b'
    for y in (top, top + 1):
        if g[y][12] == '.': g[y][12] = 'r'
    for y in range(16):                 # black horse, as in the battle frames
        for x in range(16):
            if (y > 9 or x > 8) and g[y][x] in 'bs' and not (x == 11 and y <= top + 1): g[y][x] = {'b': 'd', 's': 'l'}[g[y][x]]
    return [''.join(r) for r in g]
W1, W2 = _walk(0), _walk(1)
SMALL = [grid(W1, 16), grid(W2, 16)]
PROJ = grid([
'................',
'................',
'.rr.............',
'..rrkkkkkkkkkk..',
'.r..kbbbbbbbblwk',
'....kkkkkkkkkk..',
'................',
'................',
], 16)
