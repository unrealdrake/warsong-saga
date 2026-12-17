import sys, os; sys.path.insert(0, '.'); _H = os.getcwd()
sys.path[:0] = ['../spr', '../../../tools', '../../../saga']
import io, contextlib
import orig
os.chdir(_H)
with contextlib.redirect_stdout(io.StringIO()):
    import saint10
from draw import *
from PIL import Image, ImageDraw
# Sword Saint 91 - all frames. Big class: battle 24x24 [stand, strike, rear], map 16x16 walk1/walk2, projectile 16x8.
L = '.ldsbcuyrgGmpnkw'
def cp(g): return [list(r) for r in g]
def put(g, y, x, t):
    assert x + len(t) <= len(g[0]), (y, x, t)
    for i, c in enumerate(t):
        if c != ' ': g[y][x + i] = c
S = cp(saint10.S)                                   # approved stand v10
# armoured legs (user: the grey legs read as trousers): a lamellar armour skirt (kusazuri) with red lacing and a
# gold hem down to the knees, gold knee plates, steel greaves, dark sabatons
# long armoured coat over the legs (user: the legs looked like felt boots): dark steel plates hanging to the ankles
# in three panels (lit edge l, body d, black fold lines), flaring slightly, gold hem, only the sabaton toes show
for y in range(13, 24):
    for x in range(6, 19):
        if S[y][x] not in 'wl' or x < 16: S[y][x] = '.'
for y in range(13, 21):
    w = 10 + (y - 13) // 3                         # 10..12 wide from col 6
    row = ''
    for i in range(w):
        if i == 0 or i == w - 1 or i in (3, 7): row += 'k'
        elif i in (1, 4, 8): row += 'l'
        else: row += 'd'
    put(S, y, 6, row)
put(S, 13, 6, 'krrrkrrrkk')                         # red lacing under the sash
put(S, 21, 6, 'kyyyyyyyyyyk')                      # gold hem
put(S, 22, 7, 'dd'); put(S, 22, 13, 'dddd')          # sabaton toes
S[13][16] = 'y'                                    # the sword's guard
for y in range(12, 24):                                # stand: the lowered nodachi ends in a tip at (22,18)
    for x in range(16, 24):
        if S[y][x] in 'wl': S[y][x] = '.'
for i in range(6):
    S[13 + i][17 + i] = 'w'
    if i < 5: S[14 + i][17 + i] = 'l'
# ---- lower body = variant C (user's pick from saint11): the red cloak wraps the front down to the shins in pointed,
# gold-edged folds; the near leg in plate steps out through the slit
for y in range(13, 24):
    for x in range(0 if y >= 21 else 6, 19):
        if x >= 16 and S[y][x] in 'wly': continue
        S[y][x] = '.'
put(S, 21, 0, 'kyrbbb'); put(S, 22, 0, 'kyyyyy')
for y in range(13, 22):
    e = 12 + (y - 13) // 4                                     # the cloak's front edge widens downward
    row = 'k'
    for x in range(7, e + 1):
        k = (x - 7) % 4
        row += 'r' if k in (0, 1) else ('b' if k == 2 else 'k')
    put(S, y, 6, row + 'k')
put(S, 21, 7, 'yy'); put(S, 21, 11, 'yy'); put(S, 20, 9, 'y'); put(S, 20, 13, 'y')
for y, x, t in ((16, 14, 'lld'), (17, 14, 'lld'), (18, 14, 'wld'), (19, 14, 'lld'), (20, 15, 'ld'), (21, 15, 'ld'),
                (22, 14, 'ddddd'), (22, 8, 'ddd')):
    put(S, y, x, t)
SWORD = [(16, 12), (17, 12), (16, 13)] + [(17 + i, 13 + i) for i in range(6)] + [(17 + i, 14 + i) for i in range(5)]
def no_sword(g):
    h = cp(g)
    for x, y in SWORD: h[y][x] = '.'
    return h
# ---- strike: thrust - the nodachi levelled straight forward from the hands, blade flashing
A = no_sword(S)
put(A, 10, 16, 'y'); put(A, 11, 16, 'y'); put(A, 12, 16, 'y'); put(A, 13, 16, 'y')
put(A, 11, 17, 'wwwwww'); put(A, 12, 17, 'lllll')          # pointed tip at col 22, outline inside the frame
# ---- rear: wind-up - the nodachi raised upright above the shoulder (the v6 pose the user liked)
B = no_sword(S)
put(B, 11, 16, 'r'); put(B, 12, 16, 'k')
put(B, 10, 15, 'yyyy')
for y in range(1, 10): B[y][16] = 'w'; B[y][17] = 'l'
B[1][17] = '.'                                  # pointed tip on row 1, outline on row 0
BIG = [grid([''.join(r) for r in g], 24) for g in (S, A, B)]
# ---- walk 16x16: ancestor walk heads (rows 0-5) + the same dark armour, straight cape, sword lowered forward
OW = [''.join(L[v] for v in r) for r in orig.frames(orig.tiles(7))[0]]
OW2 = [''.join(L[v] for v in r) for r in orig.frames(orig.tiles(7))[1]]
BODY1 = {
6:  ".krkkdlddyk.....",
7:  ".krkllddyyyk....",
8:  ".krkrrrrkdk.....",
9:  ".krkldddkssk....",
10: ".krkrryrkkssy...",
11: ".krkrrbkrrk.yw...",
12: ".kbkrrbkrrkk.lw..",
13: "kbbkrrbkrrklk..w.",
14: "kyykyybkyykldk...",
15: ".kkkkkkkkkkdddk..",
}
BODY2 = dict(BODY1)
BODY2.update({13: "kbbkrrbkrrkk...w.", 14: "kyykyybkyykldk...", 15: ".kkkkkkkkkddk...."})
def walk(head, body, dy=0):
    g = [list('.' * 16) for _ in range(16)]
    for y in range(6):
        for x, c in enumerate(head[y]):
            if c != '.' and y + dy < 16: g[y + dy][x] = c
    for y, r in body.items():
        for x, c in enumerate(r):
            if c != '.': g[y][x] = c
    return [''.join(r) for r in g]
def tip(rows):                                   # the walk blade ends in a tip at (14,13), outline inside the frame
    g = [list(r[:16]) for r in rows]
    for y in range(11, 16):
        if g[y][15] in 'wl': g[y][15] = '.'
    g[13][14] = 'w'
    if g[14][14] in 'wl': g[14][14] = '.'
    return [''.join(r) for r in g]
W1 = walk(OW, BODY1)
W2 = walk(OW, BODY2, 0)
W1, W2 = tip(W1), tip(W2)
SMALL = [grid(W1, 16), grid(W2, 16)]
# ---- projectile: the ancestor's sweeping sword-wave arc, in steel: white core, grey body
_M = {'s': 'l', 'y': 'l', 'w': 'w', 'b': 'd', '.': '.'}
PROJ_ROWS = [''.join(_M.get(c, c) for c in ''.join(L[v] for v in r)) for r in orig.frames(orig.tiles(7))[2]]
PROJ = grid(PROJ_ROWS, 16)
if __name__ == '__main__':
    for g in (A, B): print('\n'.join(''.join(r) for r in g)); print()
    print('\n'.join(W1)); print(); print('\n'.join(W2))
    os.chdir(ROOT)
    Og = orig.frames(orig.tiles(7))
    Z = 8; im = Image.new('RGB', (1300, 2*(24*Z+40) + 90), (74,110,60)); d = ImageDraw.Draw(im)
    for row, (sm, bg, lab) in enumerate(((Og[:3], Og[3:6], 'original 7'), (SMALL + [PROJ], BIG, 'Sword Saint 91 (new)'))):
        y = 10 + row*(24*Z+40); d.text((4, y), lab, fill=(255,255,255)); y += 16
        x = 0
        for f in sm: x += paste(im, f, x, y, Z) + 10
        x += 20
        for f in bg: x += paste(im, f, x, y, Z) + 10
    y = 2*(24*Z+40) + 20; d.text((4, y - 14), 'game scale', fill=(255,255,255)); x = 4
    for f in Og: x += paste(im, f, x, y, 2) + 8
    x += 30
    for f in SMALL + [PROJ] + BIG: x += paste(im, f, x, y, 2) + 8
    im.save(ROOT + '/out/review/hero/saint_sheet.png')
