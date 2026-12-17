"""Revenant 104 v13 -> saga/giant104.json (palette-index grids as drawn: the outline is inside, no auto-outline).
saga/giant104.py cuts it into the combat tiles. Replaces giant_export.py (giant11)."""
import sys, os, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from draw import ROOT
import giant13_poses as P
out = dict(body=P.num(P.BODY), noflame=P.num(P.NOFLAME), raised=P.num(P.RAISED), staff=P.num(P.STAFF),
           fist=P.num(P.FIST), eyes=P.EYES, eyebox=P.EYEBOX, up=P.UP, staff_x=36, fist_xy=P.FIST_XY)
json.dump(out, open(ROOT + '/saga/giant104.json', 'w'), separators=(',', ':'))
print('ok', {k: (len(v), len(v[0])) for k, v in out.items() if isinstance(v, list) and v and isinstance(v[0], list)})
