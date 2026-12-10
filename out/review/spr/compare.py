import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.abspath(__file__ + '/../../../..').replace(os.sep, '/') + '/saga')
import look, orig, sprites4, sprites2_classes as SC
from sprites2 import colour, INF, ROBE
from sprites2_more import RIDER, WOLF
names = {91:'Warlord',92:'King',94:'Ranger',97:'Guardian',100:'Archsage',101:'Hierophant',102:'Songkeeper',104:'Prince',106:'Lich',107:'Herald',110:'Berserker',111:'Dark Bishop',112:'Grave Lord',117:'Mercenary',119:'Arbalest',120:'Templar',93:'Rune Knight',95:'Cavalier',105:'Death Knight',118:'Paladin',123:'Moon Lord',124:'Dire Wolf'}
def old(c):
    base, head, weapon, shield, lk = SC.C[c]
    if base is WOLF:
        fr = SC.build(SC.mirrored(base), head, weapon, shield, face_right=True)
    else:
        b = {id(INF): sprites4.INF, id(ROBE): sprites4.ROBE, id(RIDER): sprites4.RIDER}[id(base)]
        fr = sprites4.build(b, head, weapon, shield)
    return [colour(f, lk) for f in fr]
blank = [[0]*4 for _ in range(16)]
which = sys.argv[2]
rows = []
if which == 'a':
    for o in (1, 2, 3, 28):
        F = orig.frames(orig.tiles(o)); rows.append(('ORIG', F[:2] + F[3:5]))
    ids = [91, 92, 94, 97, 104, 110, 117, 119, 120]
else:
    for o in (12, 15, 28):
        F = orig.frames(orig.tiles(o)); rows.append(('ORIG', F[:2] + F[3:5]))
    ids = [100, 101, 102, 106, 107, 111, 112, 93, 95, 105, 118, 123, 124]
for c in ids:
    rows.append((names[c], old(c)[:4] + [blank] + SC.pixels(c)[:4]))
look.sheet(rows, sys.argv[1], Z=5)
