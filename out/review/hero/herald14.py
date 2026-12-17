"""Herald 107 v14 - user: "slimmer still". Robe 9-10 px wide, narrower mantle, the hood one pixel narrower.
v13 - user: "slimmer". Projectile back to v11 (ghost mask). The robe and mantle are 4-5 px narrower (shoulders and hem), the same parts.
v12 - user: "violet orbs should be". The projectile is three glowing violet orbs (a big one in front,
two smaller ones following), each a sphere lit from the top-left: white glint, magenta, purple, navy shade.
v11 - user: "the shot is weak". The projectile is a ghostly white mask with burning magenta eyes
flying at the enemy on a heavy trail of purple smoke; the cast flare is stronger. Figure as v10.
v10 - user: "more detailed". v9 + hood highlight and rim, mask with a mouth line and shading, a
brooch at the throat, scalloped silver edge of the mantle, robe folds, a chain belt with a scroll sealed in white
wax (the story: "a seal of white wax... a mask"), an embroidered hem, staff wraps and a framed gem.
v9 - user on v8: "should be turned at least a little toward us". 3/4 view: the white mask almost
frontal (two eye slits with magenta glints, a nose ridge, cheeks narrowing to the chin) framed by the hood on both
sides; the robe seen from the front, open in the middle with silver edges, mantle over both shoulders, the far hand
on the staff. Cast / fall / walk follow.
v8 - user on v7: "make him anew". From the story: "a figure in a white mask", "came and went like
smoke", a whisperer. Tall thin figure: deep purple hood, smooth white mask in profile with a dark eye slit and a
magenta glint, long purple robe to the ground with a silver edge at the opening and hem, boot toes and a ground
shadow (he stands), a wide sleeve, a pale hand on a tall silver staff with a crescent and a magenta gem.
CAST: the free hand thrust forward, purple smoke-whispers; FALL: empty robe, the white mask lying beside it."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from draw import grid
S0 = [
#    012345678901234567890123
    '........................',  # 0
    '.........pppnn.....lwl..',  # 1  hood, crescent
    '........ppppnnnn..lkmkl.',  # 2  gem framed in the crescent
    '.......pppkkkkknk..ldl..',  # 3  hood rim over the brow
    '.......ppknwwwwlk...ld..',  # 4  white mask, forehead lit from the left
    '.......pnknkmwmlk...ld..',  # 5  two eye slits with glints, nose ridge
    '.......ppknwwwlldk..ld..',  # 6  cheeks, shade on the far side
    '.......pnknlwwldk...ld..',  # 7  smooth, expressionless
    '......ppnkknlldkk...ld..',  # 8  chin
    '.......pnnnkldlknpk.ld..',  # 9  silver brooch at the throat
    '......ppnppnknnnpk..ld..',  # 10 mantle folds
    '......ldldlldldldpppkd..',  # 11 scalloped silver edge; far sleeve
    '.......pnpnknnn..kpnwlwk',  # 12 robe open in the middle (dark); pale hand round the staff
    '.......ppnnkpnn...kkwlk.',  # 13 cuff
    '.......lnlnknln.....dd..',  # 14 dark belt with silver links; staff wrap
    '.......pwpnkpnn.....ld..',  # 15 scroll sealed in white wax on the hip
    '.......pspnkpnn.....ld..',  # 16
    '.......pspnkpnk.....ld..',  # 17 folds
    '.......pnpnkpnkn....dd..',  # 18 staff wrap
    '......ppnpnkpnknk...ld..',  # 19
    '......ldldlkldldlk..ld..',  # 20 embroidered hem
    '........kdl.kdl.....dd..',  # 21 boot toes with a highlight
    '.....___________...___..',  # 22
    '........................',  # 23
]
S = [r[:7] + '.' + r[8:] if 3 <= i <= 8 else (r[:8] + '.' + r[9:] if i == 2 else r) for i, r in enumerate(S0)]   # hood 1 px narrower
S = [r[:6] + '..' + 'p' + r[9:] if 3 <= i <= 8 else r for i, r in enumerate(S)]   # lit left edge of the hood
for r in S: assert len(r) == 24, r
def edit(rows, ed):
    g = [list(r) for r in rows]
    for y, x, t in ed:
        for i, c in enumerate(t):
            if c != ' ': g[y][x + i] = c
    return [''.join(r) for r in g]
# CAST: the gem of the staff flares white (a four-ray glint), the eye in the slit burns
CAST = edit(S, [(2, 20, 'w'), (0, 20, '*'), (2, 17, '*'), (2, 23, '*'), (4, 19, '* *'), (1, 18, '*'), (1, 22, '*'), (3, 18, 'm'), (3, 22, 'm')])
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
# REAR (the big-class handler shows its third frame as the wind-up before the strike, not as a death frame):
# the staff lifted one row, the gem gathering violet light
R = [list(r) for r in S]
for y in range(0, 22):
    for x in range(17, 24):
        R[y][x] = S[y + 1][x] if y + 1 < 22 else '.'
R[21][20] = '.'; R[21][21] = '.'
REAR = edit([''.join(r) for r in R], [(1, 20, 'm'), (0, 19, 'm'), (0, 21, 'm'), (2, 18, 'p'), (2, 22, 'p')])
for r in REAR: assert len(r) == 24, r
BIG = [NUM, grid(CAST, 24), grid(REAR, 24)]      # FALL kept for reference (big frames have no death frame)
W1 = [
    '.....ppnn...lwl.',
    '....pppnnn..lml.',
    '....pnwwlnk..l..',
    '....pnmwmnk..l..',
    '....pnwldnk..l..',
    '...ppnnddnpk.l..',
    '..pppppnnnppkwk.',
    '..ldlldlldllkl..',
    '..pppplnlnnk.l..',
    '..pnppln.lnk.l..',
    '.ppnppln.lnnkl..',
    '.pnpppln.lnnkl..',
    '.ldldldlkldlkl..',
    '....dd...dd..d..',
    '.___________.__.',
    '................',
]
W2 = edit(W1, [(13, 0, '...dd.....dd.d..')])
for r in W1 + W2: assert len(r) == 16, r
def slim(rows):   # walk frames: the robe one pixel narrower on the left, its new edge lit
    out = []
    for i, r in enumerate(rows):
        if 6 <= i <= 12:
            j = len(r) - len(r.lstrip('.'))
            if j < 8: r = r[:j] + '.' + r[j + 1:]
        out.append(r)
    return out
W1, W2 = slim(W1), slim(W2)
SMALL = [grid(W1, 16), grid(W2, 16)]
import io as _io, contextlib as _cl
with _cl.redirect_stdout(_io.StringIO()):
    import herald11
PROJ = herald11.PROJ          # user: the v11 shot (ghost mask on a smoke trail) was better than the violet orbs
FRAMES = BIG + SMALL + [PROJ]
