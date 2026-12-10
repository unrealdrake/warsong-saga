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
LOW = {13: "klddkldddk", 14: "krrrkrrrrk", 15: "kyyykyyyyk"}
for y, r in LOW.items():
    for i, c in enumerate(r): S[y][6 + i] = c
# legs (v1 read as straight pillars): far leg dark, angled back under the skirt; near leg lit, knee forward,
# tapered shin, sabatons pointing ahead. Outline is automatic.
for y in range(16, 24):
    for x in range(6, 19):
        if S[y][x] not in 'wl' or x < 16: S[y][x] = '.'
LEGS = [(16, 8, 'ld'), (17, 8, 'ld'), (18, 8, 'ld'), (19, 7, 'ld'), (20, 7, 'ld'), (21, 7, 'dd'), (22, 7, 'dddd'),
        (16, 12, 'lld'), (17, 12, 'lld'), (18, 13, 'wld'), (19, 13, 'lld'), (20, 13, 'ld'), (21, 13, 'ld'),
        (22, 13, 'ddddd')]
for y, x, t in LEGS: put(S, y, x, t)
for y in range(12, 24):                                # stand: the lowered nodachi ends in a tip at (22,18)
    for x in range(16, 24):
        if S[y][x] in 'wl': S[y][x] = '.'
for i in range(6):
    S[13 + i][17 + i] = 'w'
    if i < 5: S[14 + i][17 + i] = 'l'
def no_sword(g):
    h = cp(g)
    for y in range(9, 24):
        for x in range(16, 24): h[y][x] = '.'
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
11: ".krkldkldk..yw...",
12: ".kbkyykyyyk..lw..",
13: "kbbkldk.kwdk..lw.",
14: "kyykldk.klldk..l.",
15: ".kkkkkk.kkkkk....",
}
BODY2 = dict(BODY1)
BODY2.update({13: "kbbkldkkwdk...lw.", 14: "kyykldklldk....l.", 15: ".kkkkkkkkkk......"})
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
