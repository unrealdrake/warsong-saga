import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.abspath(__file__ + '/../../../..').replace(os.sep, '/') + '/saga')
import importlib, look, orig, sprites5 as S5, sprites2_classes as SC
from sprites2 import colour, INF, ROBE
cl = [int(c) for c in sys.argv[2].split(',')]
rows = []
for c in cl:
    base, head, weapon, shield, lk = SC.C[c]
    b = S5.INF if base is INF else S5.ROBE
    fr = S5.build(b, head, weapon, shield)
    if c in SC.WINGED:
        import sprites4; fr = sprites4.with_wings(fr)
    old = orig.frames(SC.resource(c))
    rows.append(('%d' % c, [colour(f, lk) for f in fr] + [[[0]]] + old[:2] + old[3:6]))
look.sheet(rows, sys.argv[1], Z=5)
