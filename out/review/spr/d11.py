import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.abspath(__file__ + '/../../../..').replace(os.sep, '/') + '/saga')
import look, orig, sprites5 as S5, sprites2_classes as SC
from sprites2 import colour
from sprites2 import ROBE
rows = [('o1', orig.frames(orig.tiles(1))[:2] + orig.frames(orig.tiles(1))[3:5]), ('o28', orig.frames(orig.tiles(28))[:2] + orig.frames(orig.tiles(28))[3:5])]
for c in [int(x) for x in sys.argv[2].split(',')]:
    base, head, weapon, shield, lk = SC.C[c]
    fr = S5.build(S5.ROBE if base is ROBE else S5.INF, head, weapon, shield)
    rows.append((str(c), [colour(f, lk) for f in fr]))
look.sheet(rows, sys.argv[1], Z=6)
