import sys, os; sys.path.insert(0, '.'); _H = os.getcwd()
sys.path[:0] = ['../spr', '../../../tools', '../../../saga']
import io, contextlib
import orig
os.chdir(_H)
with contextlib.redirect_stdout(io.StringIO()):
    import king8
from draw import *
from PIL import Image, ImageDraw
# High King 92 - all frames. Big class: battle 24x24 [stand, strike, rear], map 16x16 walk1/walk2, projectile 16x8.
L = '.ldsbcuyrgGmpnkw'
def cp(g): return [list(r) for r in g]
def put(g, y, x, t):
    assert x + len(t) <= len(g[0]), (y, x, t)
    for i, c in enumerate(t):
        if c != ' ': g[y][x + i] = c
S = cp(king8.S)                                    # approved stand v8
HANDS = [(18, 13), (19, 13), (18, 14), (19, 14)]
def no_sceptre(g):
    h = cp(g)
    for y in range(24):
        for x in range(18, 24):
            if (x, y) not in HANDS: h[y][x] = '.'
    return h
# ---- strike: the sceptre swung forward, orb blazing (glow + sparks), shaft through the fist down to the hip
A = no_sceptre(S)
def line(x0, y0, x1, y1):
    n = max(abs(x1 - x0), abs(y1 - y0))
    return [(round(x0 + (x1 - x0) * i / n), round(y0 + (y1 - y0) * i / n)) for i in range(n + 1)]
for x, y in line(20, 9, 16, 21):
    if (x, y) not in HANDS and A[y][x] == '.': A[y][x] = 'y'
    if (x + 1, y) not in HANDS and x + 1 < 24 and A[y][x + 1] == '.': A[y][x + 1] = 'b'
put(A, 4, 19, 'cuu'); put(A, 5, 18, 'cwcun'); put(A, 6, 18, 'ccuun'); put(A, 7, 19, 'unn'); put(A, 8, 19, 'yyy')
for x, y in ((17, 5), (17, 6), (23, 5), (23, 6), (20, 3), (21, 3)): A[y][x] = '+'
A[2][23] = '*'; A[9][23] = '*'; A[2][17] = '*'
# ---- rear: the sceptre raised two rows with the fist, the orb glowing over the crown
B = no_sceptre(S)
for (x, y) in HANDS: B[y][x] = '.'
for y in range(3, 23):
    for x in range(18, 24):
        if (x, y) not in HANDS and S[y][x] != '.': B[y - 2][x] = S[y][x]
for x, y in HANDS: B[y - 2][x] = 's'
B[13][17] = '.'; B[14][17] = '.'                    # the fist moved up: no wrist left behind
for x, y in ((17, 3), (23, 3), (17, 4), (23, 4)): B[y][x] = '+'
BIG = [grid([''.join(r) for r in g], 24) for g in (S, A, B)]
# ---- walk 16x16: the ancestor's walk head (row 0 = the new gold crown band), ermine collar, blue tunic and cape,
# the near leg in plate, the sceptre upright on the right (where the ancestor holds his orb staff)
OW = [''.join(L[v] for v in r) for r in orig.frames(orig.tiles(8))[0]]
def walk(legs):
    g = [list('.' * 16) for _ in range(16)]
    for y in range(6):
        for x, c in enumerate(OW[y][:12]):
            if c != '.': g[y][x] = c
    put(g, 0, 4, 'ywrbycby')                     # the big crown's jewelled band
    g[5][4] = 'b'                                # no leftover red scarf
    rows = {6: ".kukwwwwwkyyk", 7: "kuukcuyunkyyk", 8: "kuukuuyunkbbk", 9: "kuukyyyyyk.ss", 10: "kuukkkkkkk.ss"}
    rows.update(legs)
    for y, r in rows.items(): put(g, y, 0, r)
    put(g, 1, 12, '.cu'); put(g, 2, 12, 'cwu'); put(g, 3, 12, 'cun'); put(g, 4, 12, 'yyy')
    for y in range(5, 15):
        if g[y][13] == '.': g[y][13] = 'y'
        if g[y][14] == '.': g[y][14] = 'b'
    g[11][13] = 'n'; g[11][14] = 'n'
    for y in (9, 10): g[y][13] = 'y'; g[y][14] = 'b'
    return [''.join(r) for r in g]
W1 = walk({11: "kuunkunnykldk", 12: "kuunkunnykldk", 13: "kunnkunnykwdk", 14: "kyyykunnykldk", 15: ".....kddkkddd"})
W2 = walk({11: "kuunkunnykld", 12: "kuunkunnykld", 13: "kunnkunnykwd", 14: "kyyykunnykld", 15: ".....kddkddk."})
SMALL = [grid(W1, 16), grid(W2, 16)]
# ---- projectile: a huge lightning bolt across the whole 16x8 box - thick white core, light blue glow, blue edge,
# no outline (like the original projectiles and the Valkyrie's bolt)
CORE = [(0, 3), (1, 3), (2, 3), (3, 3), (4, 4), (5, 5), (6, 5), (7, 5), (7, 4), (8, 3), (8, 2), (9, 1), (10, 1),
        (11, 1), (12, 2), (13, 3), (14, 4), (15, 4), (15, 3),
        (6, 6), (5, 7),                                   # a fork down from the low corner
        (10, 2), (11, 3)]                                 # a short fork off the high corner
_P = [['.'] * 16 for _ in range(8)]
for x, y in CORE: _P[y][x] = 'w'
for x, y in CORE:
    for dx, dy in ((0, -1), (0, 1), (-1, 0), (1, 0)):
        X, Y = x + dx, y + dy
        if 0 <= X < 16 and 0 <= Y < 8 and _P[Y][X] == '.': _P[Y][X] = 'c'
for x, y in ((4, 7), (12, 4), (0, 2)): _P[y][x] = 'u'
PROJ_R = [''.join(r) for r in _P]
_M = dict(zip(L, range(16)))
PROJ = [[_M[c] for c in r] for r in PROJ_R]
if __name__ == '__main__':
    for g in (A, B): print('\n'.join(''.join(r) for r in g)); print()
    print('\n'.join(W1)); print(); print('\n'.join(W2))
    os.chdir(ROOT)
    Og = orig.frames(orig.tiles(8))
    Z = 8; im = Image.new('RGB', (1300, 2*(24*Z+40) + 90), (74,110,60)); d = ImageDraw.Draw(im)
    for row, (sm, bg, lab) in enumerate(((Og[:3], Og[3:6], 'original 8'), (SMALL + [PROJ], BIG, 'High King 92 (new)'))):
        y = 10 + row*(24*Z+40); d.text((4, y), lab, fill=(255,255,255)); y += 16
        x = 0
        for f in sm: x += paste(im, f, x, y, Z) + 10
        x += 20
        for f in bg: x += paste(im, f, x, y, Z) + 10
    y = 2*(24*Z+40) + 20; d.text((4, y - 14), 'game scale', fill=(255,255,255)); x = 4
    for f in Og: x += paste(im, f, x, y, 2) + 8
    x += 30
    for f in SMALL + [PROJ] + BIG: x += paste(im, f, x, y, 2) + 8
    im.save(ROOT + '/out/review/hero/king_sheet.png')
