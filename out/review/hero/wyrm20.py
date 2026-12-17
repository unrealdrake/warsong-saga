"""Ash Wyrm 108 v20 - variant C (lindworm) chosen. user: "let it breathe a huge fire as its attack". Attack frame:
the jaws gape, a cone of fire roars from the mouth to the edge of the frame; the projectile is a big flame filling
the whole 16x8. Walk frames redrawn as the lindworm.
v19C - user: "the claws are unclear". Forelegs redrawn by joints: shoulder at the chest, forearm
angled forward, a broad foot with three toes, each ending in a curved white claw on the ground; far leg darker.
v18C - lower body variant C (user: "the bottom is like a blunt heel, give 3 variants").
v17 - user on v16: "the flat bottom is strange". The body before the neck rises in an arch (a
serpent's hump): its underside shows the ember belly plates, ground shows through under the arch; the tail end goes
down to the ground on the left with an ember tip.
v16 - user: "more detailed". v15 + brow ridge, nostril, teeth, a second horn, a dorsal ridge of
spines along the neck and back, scale glints and two ember cracks in the hide, shade at the wing root, an ember
tail tip.
v15 - user on v14: "the twisted bottom is ugly": one smooth body instead of two coils - from the
rearing neck it lies along the ground tapering left, the tail lifts in a hook at the end; ember belly plates along the
underside. Rest as v14.
v14 - user on v12: "like a dog". A wyrm is a serpent: a winged serpent with no legs. Coils lie on
the ground (two bands), the fore-body rears up like a cobra in an S, wedge head with swept-back horns and a red eye,
one huge membrane wing spread above the back (wrist claw on top, three fingers fanning back, scalloped edge),
ember belly plates on the rearing front. Hand-drawn; outline is automatic."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from draw import grid
S = [
#    012345678901234567890123
    '.........ww.............',  # 0  wrist claw
    '.llllllllll.....w.......',  # 1  leading finger, horn tip
    '..bbbbbbbll......w......',  # 2
    '....bbbbldl......lw.....',  # 3
    '....bbbldbl.....lldll...',  # 4  head top
    '...bbblbbbl....ldlrdlll.',  # 5  eye r
    '..bblbbbbdl....ddddddddw',  # 6  snout
    '.lbbbbbbldl.....dnkkkkk.',  # 7  mouth line, second finger tip at x1
    '....bbbbldl.....ddnnnn..',  # 8  jaw
    '.....bblbdl....dddn.....',  # 9  neck
    '....bblbbdl...lddkb.....',  # 10 belly plates with lines
    '...lbbbbbdl..lddyr......',  # 11 third finger tip
    '......bbbbl..lddkb......',  # 12
    '.......bbbldlddyr.......',  # 13 wing root on the back
    '..........llddkbn.......',  # 14 lindworm: two forelegs under the chest
    '..........lddyrn........',  # 15
    '....lllllllddkbn........',  # 16 the serpent body trails back
    '.lllddddddddddyrn.......',  # 17
    'lddnnnnnnndkllldk.......',  # 18 near shoulder (lit), far shoulder behind
    '.nn......kdnkldddk......',  # 19 forearms angle forward
    '.........kdnkkllddk.....',  # 20 near foot: broad, three toes
    '........kwkwk.wkwkw.....',  # 21 curved white claws on the ground
    '.___________________....',  # 22
    '........................',  # 23
]
for r in S: assert len(r) == 24, r
def edit(rows, ed):
    g = [list(r) for r in rows]
    for y, x, t in ed:
        for i, c in enumerate(t):
            if c != ' ': g[y][x + i] = c
    return [''.join(r) for r in g]
# A: breath - jaw drops, fire in the mouth
S = edit(S, [
    (3, 15, 'ld'), (4, 17, 'kd'), (6, 21, 'k'), (7, 18, 'kwkwk'),             # second horn, brow, nostril, teeth
    (9, 14, 'd'), (11, 12, 'd'),                                          # spines on the neck
    (12, 8, 'k'),                                                           # shade at the wing root
])
def wing_shade(rows):   # a shade line under each finger bone of the membrane
    g = [list(r) for r in rows]
    for y in range(2, 13):
        for x in range(0, 10):
            if rows[y][x] == 'l' and y + 1 < 14 and rows[y + 1][x] == 'b':
                g[y + 1][x] = 'k'
    return [''.join(r) for r in g]
S = wing_shade(S)
A = edit(S, [
    (3, 22, '.r'), (4, 21, '.ry'), (5, 21, 'ryy'), (6, 15, 'dddddkryw'),          # upper jaw short, fire above it
    (7, 16, 'dkyywwww'), (8, 16, 'dkryywww'),                                    # the roar from the gaping mouth
    (9, 14, 'ddddnkryyw'), (10, 18, 'krryyw'), (11, 20, 'krry'), (12, 21, 'rr'), # lower jaw dropped, the cone widens
])
# B: wing down-stroke - wing swept low and back over the coils
B = edit(S, [(y, 0, '.' * 12) for y in range(0, 15)] + [
    (7, 9, 'l'), (8, 8, 'ld'),
    (9, 0, 'wllllllldl'),
    (10, 1, 'bbbbbldbl'),
    (11, 2, 'bbbldbbbl'),
    (12, 0, 'lbbbldbbbbl'),
    (13, 2, 'bbldbbbbldl'),
    (14, 0, 'lbbbbbbbbb'),
    (15, 3, 'bb'),
])
for r in A + B: assert len(r) == 24, r
NUM = grid(S, 24)
BIG = [NUM, grid(A, 24), grid(B, 24)]
W1 = [
    '.......w........',
    '.lllllll...w....',
    '..bbbbll...lw...',
    '...bbldl..llrll.',
    '..bbldbl..dddddw',
    '.bbbbbdl...dnkk.',
    '...bbbbl..ddn...',
    '....bbbl.ldyr...',
    '........lldkb...',
    '.........ldyr...',
    '..lllllllldkb...',
    'llddddddddkldk..',
    '.nn....kdnkldk..',
    '......kwkwkwkwk.',
    '................',
    '................',
]
W2 = edit(W1, [(y, 0, '.' * 8) for y in range(0, 9)] + [
    (3, 7, 'l'), (4, 6, 'ld'),
    (5, 0, 'wllllld'),
    (6, 1, 'bbbldbl'),
    (7, 0, 'lbbldbbl'),
    (8, 1, 'bbbbbbl'),
    (11, 0, '.lddddddd'), (12, 0, 'nn.....'), (12, 10, 'kldk'), (13, 6, 'kwkwk.kwk'),
])
assert len(W1) == len(W2) == 16
for r in W1 + W2: assert len(r) == 16, r
import wyrm12
SMALL = [grid(W1, 16), grid(W2, 16)]
PROJ = grid([
    '........rr.rrr..',
    '...rr..ryyryyrr.',
    'rrryyrryywwwyyr.',
    '.ryyywwwwwwwwyyr',
    'rryyywwwwwwwwyyr',
    '..rryyyyywwwyyr.',
    '....rr.ryyryyrr.',
    '........rr..r...',
], 16)
FRAMES = BIG + SMALL + [PROJ]
