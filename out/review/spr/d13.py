import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.abspath(__file__ + '/../../../..').replace(os.sep, '/') + '/saga')
import look, orig, sprites4, sprites5 as S5, sprites2_classes as SC
from sprites2 import colour
R = dict(sprites4.RIDER, head=[(0, 0), (0, 0), (0, 0), (0, 0), None])
rows = [('o', orig.frames(orig.tiles(12))[:2])]
for c in [93, 95, 96, 105, 115, 118]:
    base, head, weapon, shield, lk = SC.C[c]
    rows.append((str(c), [colour(f, lk) for f in S5.build(R, head, weapon, shield)]))
look.sheet(rows, sys.argv[1], Z=6)
