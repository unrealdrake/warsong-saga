"""Herald 107 v8 - user on v7: "make him anew". From the story: "a figure in a white mask", "came and went like
smoke", a whisperer. Tall thin figure: deep purple hood, smooth white mask in profile with a dark eye slit and a
magenta glint, long purple robe to the ground with a silver edge at the opening and hem, boot toes and a ground
shadow (he stands), a wide sleeve, a pale hand on a tall silver staff with a crescent and a magenta gem.
CAST: the free hand thrust forward, purple smoke-whispers; FALL: empty robe, the white mask lying beside it."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from draw import grid
S = [
#    012345678901234567890123
    '........................',  # 0
    '..........ppn......lwl..',  # 1  hood top, crescent
    '.........ppppn....l.m.l.',  # 2
    '........pppppnnk...ldl..',  # 3  hood brim over the mask
    '........pppppnwwk...l...',  # 4  white mask: forehead
    '.......ppppppnkmk...l...',  # 5  eye slit with a magenta glint
    '.......pppppnnwwl...l...',  # 6  cheek
    '.......pppppnndlk...l...',  # 7  chin
    '......nnnnnnnkk.....l...',  # 8  shoulders under the hood
    '.....ppppppppkk.....l...',  # 9  mantle
    '....pppppppppnppppk.l...',  # 10 mantle, sleeve reaches forward
    '....lllllllllkpppnnkwk..',  # 11 silver edge of the mantle, sleeve
    '.....pppppnnkkpnnnlwwk..',  # 12 robe; cuff and pale hand on the staff
    '.....pppppnnlkpnnnk.l...',  # 13 front edge in silver; bell sleeve hangs
    '.....ppnpppnlk.kkkk.l...',  # 14 fold
    '....pppnpppnnlk.....l...',  # 15
    '....pppnppppnlk.....l...',  # 16
    '....ppnpppppnnlk....l...',  # 17
    '...pppnppppnnnlk....l...',  # 18
    '...ppnpppppnnnnlk...l...',  # 19
    '...lllllllllllllk...l...',  # 20 silver hem
    '.........dd..ddd....d...',  # 21 boot toes
    '..______________..____..',  # 22
    '........................',  # 23
]
for r in S: assert len(r) == 24, r
def edit(rows, ed):
    g = [list(r) for r in rows]
    for y, x, t in ed:
        for i, c in enumerate(t):
            if c != ' ': g[y][x + i] = c
    return [''.join(r) for r in g]
# CAST: the gem of the staff flares white (a four-ray glint), the eye in the slit burns
CAST = edit(S, [(2, 20, 'w'), (0, 20, '*'), (2, 17, '*'), (2, 23, '*'), (4, 19, '* *'), (5, 15, 'w')])
FALL = [
    '........................',
] * 15 + [
    '........................',  # 15
    '........................',  # 16
    '..........pppn..........',  # 17 the hood fallen flat
    '......ppppppppnk....ww..',  # 18 the white mask lies beside the robe
    '....pppppnpppnnnk..wkml.',  # 19
    '...lllllllllllllk...wl..',  # 20
    '.lwllllllllllllllll.....',  # 21 the staff on the ground
    '..__________________....',  # 22
    '........................',  # 23
]
for r in CAST + FALL: assert len(r) == 24, r
NUM = grid(S, 24)
BIG = [NUM, grid(CAST, 24), grid(FALL, 24)]
W1 = [
    '.....ppn....lwl.',
    '....ppppn...lml.',
    '...pppppnwk..l..',
    '...ppppnkmk..l..',
    '...ppppnnwl..l..',
    '..nnnnnnkk...l..',
    '.ppppppkpppnkwk.',
    '.lllllllkpnk.l..',
    '..ppppnlk....l..',
    '..pppnnlk....l..',
    '.pppnpnnlk...l..',
    '.ppnppnnlk...l..',
    '.lllllllllk..l..',
    '...dd..ddd...d..',
    '.__________.___.',
    '................',
]
W2 = edit(W1, [(10, 0, '..pppnpnnlk.'), (11, 0, '.pppnppnnlk.'), (12, 0, '.llllllllllk'), (13, 0, '....ddd.dd..')])
for r in W1 + W2: assert len(r) == 16, r
SMALL = [grid(W1, 16), grid(W2, 16)]
PROJ = grid([
    '................',
    '..........pp....',
    '.pp.....pmmwp...',
    'p..pp..pm..wp.p.',
    '.....pmm....pmp.',
    '................',
    '................',
    '................',
], 16)
FRAMES = BIG + SMALL + [PROJ]
