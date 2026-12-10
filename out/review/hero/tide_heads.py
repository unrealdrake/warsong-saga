# Tide Lord with the ancestor's (class 22) own heads: Tiberon's closed horned helm and the serpent's head, pixel for pixel
import sys, os, io, contextlib; sys.path.insert(0, '.'); _H = os.getcwd()
with contextlib.redirect_stdout(io.StringIO()):
    import tide11
os.chdir(_H)
from draw import *
import orig
os.chdir(_H)
L = '.ldsbcuyrgGmpnkw'
O = [''.join(L[v] for v in r) for r in orig.frames(orig.tiles(22))[3]]
OW = [''.join(L[v] for v in r) for r in orig.frames(orig.tiles(22))[0]]
G = [list(r) for r in tide11.G]
T = [r[:] for r in G]                      # keep a copy for the trident
# rider head: clear rows 0-10 left of the trident, paste orig rows 4-12 x5-13 at rows 2-10 x2-10
for y in range(0, 11):
    for x in range(0, 12): G[y][x] = '.'
for oy in range(4, 13):
    for ox in range(5, 14):
        c = O[oy][ox]
        if c != '.': G[oy-2][ox-3] = c
# serpent head: clear x15-23 rows 0-11, paste orig rows 1-11 x14-23 in place
for y in range(0, 12):
    for x in range(15, 24): G[y][x] = '.'
for oy in range(1, 12):
    for ox in range(15, 24):
        c = O[oy][ox]
        if c != '.': G[oy][ox] = c
# the trident stays in front (near side): re-apply its head and shaft
for y in range(0, 4):
    for x in range(10, 17):
        if T[y][x] != '.' and (x <= 16 and y <= 2 or 12 <= x <= 14): G[y][x] = T[y][x]
for y in range(0, 18):
    for x in (12, 13, 14):
        G[y][x] = T[y][x]
G = [''.join(r) for r in G]
# walk 16x16: the ancestor's walk heads (rows 0-6) on the new body
W = open(_H + '/tide16b.txt').read().split('\n')
WK = OW[0:7] + [OW[7][0:8] + W[7][8:], '.kdlldk.' + W[8][8:]] + W[9:]
for r in WK: assert len(r) == 16, r
F = grid(G, 24); F16 = grid(WK, 16)
if __name__ == '__main__':
    for i, r in enumerate(G[:14]): print('%2d' % i, r)
    for r in WK: print(r)
    from PIL import Image, ImageDraw
    import importlib.util
    spec = importlib.util.spec_from_file_location('old', _H + '/tide11_pre_horn.py'); old = importlib.util.module_from_spec(spec)
    with contextlib.redirect_stdout(io.StringIO()): spec.loader.exec_module(old)
    old16 = grid(open(_H + '/tide16b_pre_horn.txt').read().split('\n'), 16)
    Z = 10; im = Image.new('RGB', (3*(24*Z+16) + 3*(16*6+10), 24*Z+30), (74,110,60)); d = ImageDraw.Draw(im)
    for i, (f, t) in enumerate(((orig.frames(orig.tiles(22))[3], 'orig 22'), (old.F, 'approved before'), (F, 'new: orig heads'))):
        paste(im, f, i*(24*Z+16), 24, Z); d.text((i*(24*Z+16)+4, 6), t, fill=(255,255,255))
    x0 = 3*(24*Z+16)
    for i, f in enumerate((orig.frames(orig.tiles(22))[0], old16, F16)): paste(im, f, x0 + i*(16*6+10), 24, 6)
    d.text((x0+4, 6), 'walk: orig / before / new', fill=(255,255,255))
    im.save(ROOT + '/out/review/hero/tide_heads.png')
