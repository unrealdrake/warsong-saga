"""Revenant 104 giant: the approved art (giant11 + the raised pose of giant_anim) -> saga/giant104.json
(palette-index grids, outlined by draw.grid). saga/giant104.py cuts it into the combat tiles."""
import sys, os, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from draw import grid, ROOT
import giant11, giant7base
GS = giant11.S
NOFLAME = [''.join('.' if (y <= 13 and x <= 13 and c in 'pmw') else c for x, c in enumerate(r)) for y, r in enumerate(GS)]
EYES = [(x, 19) for x in range(20, 34) if GS[19][x] in 'rw']
UP = 15
SKULL = {(x, y) for y in range(0, 14) for x in range(36, 48)
         if giant7base.OWN[y][x] in ('skull', 'sh1', 'sh2') or (x in (42, 43) and y >= 11)}
def raised_grid():                                # as giant_anim.raised_grid (the approved finale)
    g = [list(r) for r in GS]
    for (x, y) in SKULL: g[y][x] = '.'
    for y in range(11, 80):
        for x in (42, 43): g[y][x] = '.'
    for y in range(36, 44):
        for x in range(28, 45): g[y][x] = '.' if x >= 37 else ('k' if y in (36, 43) or x == 28 else 'd')
    for j, r in enumerate([' kunndk'] * 7 + [' kunnddk'] * 4):
        for i, c in enumerate(r):
            if c != ' ' and g[11 + j][37 + i] in '.kdn': g[11 + j][37 + i] = c
    return [''.join(r) for r in g]
def staff_grid():
    h = 80 - 11 + 14
    g = [['.'] * 12 for _ in range(h)]
    for (x, y) in SKULL:
        if y < 14: g[y][x - 36] = GS[y][x]
    for y in range(14, h):
        g[y][6] = 'l' if y < 30 else 'd'; g[y][7] = 'd'
        if y in (16, 40, 60): g[y][5:9] = list('kyyk')
    return [''.join(r) for r in g]
out = dict(body=grid(GS, 48), noflame=grid(NOFLAME, 48), raised=grid(raised_grid(), 48), staff=grid(staff_grid(), 12),
           fist=grid(['.kkkkkk.', 'kuunnnnk', 'kunknknk', 'kunknknk', 'kddddddk', '.kyyyybk'], 8), eyes=EYES, up=UP,
           staff_x=36, fist_xy=(37, 6))
json.dump(out, open(ROOT + '/saga/giant104.json', 'w'), separators=(',', ':'))
print('ok', {k: (len(v), len(v[0])) for k, v in out.items() if isinstance(v, list) and v and isinstance(v[0], list)})
