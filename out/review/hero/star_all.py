import sys, os; sys.path.insert(0, '.'); _H = os.getcwd()
sys.path[:0] = ['../spr', '../../../tools', '../../../saga']
import io, contextlib
import orig
os.chdir(_H)
with contextlib.redirect_stdout(io.StringIO()):
    import star4
from draw import *
from PIL import Image, ImageDraw
# Star Ranger 94 - all frames. Big class: battle 24x24 [stand, strike, rear], map 16x16 walk1/walk2, projectile 16x8.
# Attack in the game: Ganelon's sweeping column, of fire (mechanics.py) - so the star is thrown white-hot.
L = '.ldsbcuyrgGmpnkw'
def cp(g): return [list(r) for r in g]
def put(g, y, x, t):
    assert x + len(t) <= len(g[0]), (y, x, t)
    for i, c in enumerate(t):
        if c != ' ': g[y][x + i] = c
S = cp(star4.S)                                     # approved stand v4
def no_star(g):
    h = cp(g)
    for y in range(0, 14):
        for x in range(15, 24):
            if not (x == 15 and y > 10): h[y][x] = '.'
    return h
# ---- strike: the arm flung forward, the star leaving the hand white-hot, fire licking its blades
A = no_star(S)
put(A, 9, 15, 'kkkkk'); put(A, 10, 15, 'dddds'); put(A, 11, 16, 'kkkk')
for (x, y), c in {(20, 6): 'w', (21, 6): 'w', (20, 7): 'w', (21, 7): 'y',
                  (19, 5): 'y', (22, 5): 'y', (19, 8): 'y', (22, 8): 'r',
                  (18, 4): 'r', (23, 4): 'r', (18, 9): 'r', (23, 9): 'r'}.items(): A[y][x] = c
for x, y in ((17, 3), (21, 3), (16, 6), (23, 11)): A[y][x] = '*'
# ---- rear: the arm raised, the big star of the stand held high over the shoulder (moved 5 rows up)
B = no_star(S)
STAR = {(18, 4): 'y', (19, 4): 'y', (18, 5): 'y', (19, 5): 'b'}
for (bx, by), cols, tip in (((16, 2), 'wwwl', (15, 1)), ((20, 2), 'wlld', (22, 1)), ((16, 6), 'lldd', (15, 8)),
                            ((20, 6), 'lddd', (22, 8))):
    for i, (dx, dy) in enumerate(((0, 0), (1, 0), (0, 1), (1, 1))): STAR[(bx + dx, by + dy)] = cols[i]
    STAR[tip] = cols[0]
for (x, y), c in STAR.items(): B[y][x] = c
for x, y in ((15, 10), (16, 10), (16, 9), (17, 9)): B[y][x] = 'd'
B[8][17] = 's'; B[8][18] = 's'
B[0][17] = '*'; B[3][23] = '*'
BIG = [grid([''.join(r) for r in g], 24) for g in (S, A, B)]
# ---- walk 16x16: the ancestor's walk head rows 0-5 pixel for pixel, the v4 body: black cloak flaring behind,
# red scarf, black jerkin with red lacing, gold belt, cloak wrapped in front with a red edge, the star in the hand
OW = [[''.join(L[v] for v in r) for r in orig.frames(orig.tiles(9))[k]] for k in (0, 1)]
def walk(k, legs, dy=0):
    g = [list('.' * 16) for _ in range(16)]
    o = OW[0]
    for y in range(5):
        for x, c in enumerate(o[y][:13]):
            if c != '.': g[y + dy][x] = c
    body = {5: ".kkkkdksykkk", 6: "krrrkrrrrrrk", 7: "krkkdkkdkkdds", 8: "..kddkkdkrkk",
            9: "..kddkyyykk", 10: "..kdkkdkdrk", 11: ".kddkkdkdrk", 12: ".kddkkdkdrk"}
    body.update(legs)
    for y, r in sorted(body.items()):
        Y = y + dy if y < 13 else y                  # the legs stay on the ground, the body bobs
        if Y < 16: put(g, Y, 0, r)
    for (x, y), c in {(14, 7): 'y', (13, 7): 'y', (13, 6): 'w', (15, 6): 'l', (13, 8): 'l', (15, 8): 'd',
                      (12, 5): 'w'}.items():
        if 0 <= y + dy < 16: g[y + dy][x] = c
    return [''.join(r) for r in g]
W1 = walk(0, {13: ".kddkdkkdrk", 14: "..kdk...kdk", 15: ".kddk...kddk"})
W2 = walk(1, {7: "krr.dkkdkkdds", 12: ".kdddkkdrk", 13: "..kddkdrk", 14: "...kdkdk", 15: "..kddkddk"}, 1)
SMALL = [grid(W1, 16), grid(W2, 16)]
# ---- projectile: the star spinning white-hot, a tail of fire behind it (no outline, like the original projectiles)
_P = [['.'] * 16 for _ in range(8)]
for (x, y), c in {(12, 3): 'w', (13, 3): 'w', (12, 4): 'w', (13, 4): 'y', (11, 2): 'y', (14, 2): 'l', (11, 5): 'l',
                  (14, 5): 'y', (10, 1): 'w', (15, 1): 'l', (10, 6): 'd', (15, 6): 'w'}.items(): _P[y][x] = c
for y, t in ((2, "....r.rrr"), (3, ".r.rryyywwww"), (4, "..r.rrryyyww"), (5, ".....r.rr")):
    for x, c in enumerate(t):
        if c != '.': _P[y][x] = c
PROJ_R = [''.join(r) for r in _P]
_M = dict(zip(L, range(16)))
PROJ = [[_M[c] for c in r] for r in PROJ_R]
if __name__ == '__main__':
    for g in (A, B): print('\n'.join(''.join(r) for r in g)); print()
    print('\n'.join(W1)); print(); print('\n'.join(W2)); print(); print('\n'.join(PROJ_R))
    os.chdir(ROOT)
    Og = orig.frames(orig.tiles(9))
    Z = 8; im = Image.new('RGB', (1300, 2*(24*Z+40) + 90), (74,110,60)); d = ImageDraw.Draw(im)
    for row, (sm, bg, lab) in enumerate(((Og[:3], Og[3:6], 'original 9 Ranger'), (SMALL + [PROJ], BIG, 'Star Ranger 94 (new)'))):
        y = 10 + row*(24*Z+40); d.text((4, y), lab, fill=(255,255,255)); y += 16
        x = 0
        for f in sm: x += paste(im, f, x, y, Z) + 10
        x += 20
        for f in bg: x += paste(im, f, x, y, Z) + 10
    y = 2*(24*Z+40) + 20; d.text((4, y - 14), 'game scale', fill=(255,255,255)); x = 4
    for f in Og: x += paste(im, f, x, y, 2) + 8
    x += 30
    for f in SMALL + [PROJ] + BIG: x += paste(im, f, x, y, 2) + 8
    im.save(ROOT + '/out/review/hero/star_sheet.png')
