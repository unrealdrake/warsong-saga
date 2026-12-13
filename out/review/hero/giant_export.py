"""Revenant 104 giant: the approved art (giant11 + the raised pose of giant_anim) -> saga/giant104.json
(palette-index grids, outlined by draw.grid). saga/giant104.py cuts it into the combat tiles."""
import sys, os, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from draw import grid, ROOT
from giant_poses import *
NOFLAME = noflame_grid()
out = dict(body=grid(GS, 48), noflame=grid(NOFLAME, 48), raised=grid(raised_grid(), 48), staff=grid(staff_grid(), 12),
           fist=grid(FIST, 8), eyes=EYES, up=UP,
           staff_x=36, fist_xy=(37, 6))
json.dump(out, open(ROOT + '/saga/giant104.json', 'w'), separators=(',', ':'))
print('ok', {k: (len(v), len(v[0])) for k, v in out.items() if isinstance(v, list) and v and isinstance(v[0], list)})
