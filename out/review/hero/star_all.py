import sys, os; sys.path.insert(0, '.'); _H = os.getcwd()
sys.path[:0] = ['../spr', '../../../tools', '../../../saga']
import io, contextlib
import orig
os.chdir(_H)
with contextlib.redirect_stdout(io.StringIO()):
    import star4, star5
from draw import *
from PIL import Image, ImageDraw
# Star Ranger 94 - all frames. Big class: battle 24x24 [stand, strike, rear], map 16x16 walk1/walk2, projectile 16x8.
# Attack in the game: Ganelon's sweeping column, of fire (mechanics.py). v5 (user): a five-pointed star of fire
# instead of the steel shuriken - he hurls it and the column rises.
L = '.ldsbcuyrgGmpnkw'
def cp(g): return [list(r) for r in g]
def put(g, y, x, t):
    assert x + len(t) <= len(g[0]), (y, x, t)
    for i, c in enumerate(t):
        if c != ' ': g[y][x + i] = c
S = cp(star5.S)                                     # approved stand v5 (v4 body, star of fire)
def no_star(g):
    h = cp(g)
    for y in range(0, 14):
        for x in range(15, 24):
            if not (x == 15 and y > 10): h[y][x] = '.'
    return h
FSTAR = star5.STAR                                   # 9x9: white heart, gold, red rim
def star_at(g, x0, y0, rows=FSTAR):
    for dy, row in enumerate(rows):
        for dx, c in enumerate(row):
            if c != '.' and 0 <= y0 + dy < 24 and 0 <= x0 + dx < 24: g[y0 + dy][x0 + dx] = c
# ---- strike: the arm flung forward, the star leaving the open hand up and ahead, sparks behind it
A = no_star(S)
put(A, 9, 16, 'dddddd'); put(A, 10, 15, 'ddddddds')            # the arm flung straight out, the hand open
SMALLSTAR = ["...r...", "..ryr..", "ryywyyr", ".rywyr.", ".yyryy.", "ry...yr"]
star_at(A, 17, 1, SMALLSTAR)                                     # the star flying off, already smaller
for x, y in ((15, 4), (16, 7), (14, 2), (23, 8)): A[y][x] = '*'
# ---- rear: the star held up and blazing brighter - flame tongues licking off its points
B = no_star(S)
for x, y in ((15, 10), (16, 10), (16, 11)): B[y][x] = 'd'
B[11][17] = 's'; B[11][18] = 's'
star_at(B, 15, 2)
for (x, y), c in {(19, 1): 'r', (18, 0): 'r', (20, 1): 'y', (15, 4): 'r', (23, 4): 'r', (16, 11): 'd',
                  (14, 5): 'r', (22, 9): 'r', (16, 9): 'r'}.items():
    if B[y][x] == '.' or c == 'd': B[y][x] = c
for x, y in ((14, 1), (23, 0), (23, 7), (13, 7)): B[y][x] = '*'
# not a game frame: the stand with the hand empty, for the animation while the thrown star burns
S0 = no_star(S)
for x, y in ((15, 10), (16, 10), (16, 11)): S0[y][x] = 'd'
S0[11][17] = 's'; S0[11][18] = 's'
EMPTY = grid([''.join(r) for r in S0], 24)
A0 = no_star(A)                                      # the arm still out, the star already gone (animation only)
put(A0, 9, 16, 'dddddd'); put(A0, 10, 15, 'ddddddds')
THROWN = grid([''.join(r) for r in A0], 24)
# the game's strike frame is the throw with the hand already empty: the star flies on as the fire column's object
BIG = [grid([''.join(r) for r in g], 24) for g in (S, A0, B)]
# ---- walk 16x16: the ancestor's walk head rows 0-5 pixel for pixel, the v4 body: black cloak flaring behind,
# red scarf, black jerkin with red lacing, gold belt, cloak wrapped in front with a red edge, the star in the hand
OW = [[''.join(L[v] for v in r) for r in orig.frames(orig.tiles(9))[k]] for k in (0, 1)]
def walk(k, legs, dy=0):
    g = [list('.' * 16) for _ in range(16)]
    o = OW[0]
    for y in range(5):
        for x, c in enumerate(o[y][:13]):
            if c != '.': g[y + dy][x] = c
    body = {5: ".kkkkdksykkk", 6: "krrrkrrrrrrk", 7: "krkkdkkdkkdd", 8: "..kddkkdkrkk",
            9: "..kddkyyykk", 10: "..kdkkdkdrk", 11: ".kddkkdkdrk", 12: ".kddkkdkdrk"}
    body.update(legs)
    for y, r in sorted(body.items()):
        Y = y + dy if y < 13 else y                  # the legs stay on the ground, the body bobs
        if Y < 16: put(g, Y, 0, r)
    for (x, y), c in {(13, 5): 'r', (13, 6): 'y', (11, 7): 'y', (12, 7): 'y', (13, 7): 'w', (14, 7): 'y', (15, 7): 'y',
                      (12, 8): 'y', (13, 8): 'w', (14, 8): 'y', (12, 9): 'y', (14, 9): 'y', (11, 9): 'r', (15, 9): 'r',
                      (12, 10): 's', (13, 10): 's'}.items():
        if 0 <= y + dy < 16: g[y + dy][x] = c
    return [''.join(r) for r in g]
W1 = walk(0, {13: ".kddkdkkdrk", 14: "..kdk...kdk", 15: ".kddk...kddk"})
W2 = walk(1, {7: "krr.dkkdkkdd", 12: ".kdddkkdrk", 13: "..kddkdrk", 14: "...kdkdk", 15: "..kddkddk"}, 1)
SMALL = [grid(W1, 16), grid(W2, 16)]
# ---- projectile: the star spinning white-hot, a tail of fire behind it (no outline, like the original projectiles)
_P = [['.'] * 16 for _ in range(8)]
for dy, row in enumerate(["...r...", "..ryr..", "ryywyyr", ".rywyr.", ".yyryy.", "ry...yr"]):
    for dx, c in enumerate(row):
        if c != '.': _P[1 + dy][9 + dx] = c
for y, t in ((2, "...r.r.rr"), (3, ".r.rryyyyw"), (4, "..r.rryyyw"), (5, "....r.rr")):
    for x, c in enumerate(t):
        if c != '.' and _P[y][x] == '.': _P[y][x] = c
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
