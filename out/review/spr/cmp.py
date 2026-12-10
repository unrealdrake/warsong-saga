import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.abspath(__file__ + '/../../../..').replace(os.sep, '/') + '/saga')
import look, orig, sprites5 as S5, sprites2_classes as SC
from sprites2 import colour
rows=[]
for o in [0,1,2,3,5,9]:
    try: rows.append(('o%d'%o, orig.frames(orig.tiles(o))[:2]+orig.frames(orig.tiles(o))[3:5]))
    except Exception as e: print(o,e)
for c in [91,97,110,120]:
    base, head, weapon, shield, lk = SC.C[c]
    fr=S5.build(S5.INF, head, weapon, shield)
    rows.append((str(c),[colour(f,lk) for f in fr][:4]))
look.sheet(rows, sys.argv[1], Z=8)
