import sys, os; sys.path.insert(0, '.'); _H = os.getcwd()
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()):
    import bast6, orig
os.chdir(_H)
from draw import *
from PIL import Image, ImageDraw
L = '.ldsbcuyrgGmpnkw'
O = [''.join(L[v] for v in r) for r in orig.frames(orig.tiles(19))[3]]
S = [list(r) for r in bast6.G]
def cp(g): return [r[:] for r in g]
def put(g, y, x, t):
    assert x + len(t) <= len(g[0]), (y, x, t)
    for i, c in enumerate(t):
        if c != ' ': g[y][x+i] = c
def no_halberd(g):
    h = cp(g)
    for y in range(0, 9):
        for x in range(14, 24): h[y][x] = '.'
    return h
# ---- strike: the halberd is levelled forward, axe blade up, spike at the front
A = no_halberd(S)
put(A, 7, 14, 'kkkkkkkk')
put(A, 8, 14, 'sbsbsbsbwk')
put(A, 9, 15, 'kkkkkkk')
put(A, 3, 19, 'kk'); put(A, 4, 18, 'kwlk'); put(A, 5, 18, 'kwldk'); put(A, 6, 18, 'kwldk')
put(A, 7, 22, 'k')
A[9][15] = 'l'; A[9][20] = 'd'
# ---- rear (guard): the tower shield is raised two rows to cover the body, halberd held upright
B = cp(S)
SH = [r[5:12] for r in bast6.G[10:19]]
for y in range(10, 19):
    for x in range(5, 12): B[y][x] = S[y][x] if False else B[y][x]
for y, r in enumerate(SH):
    for i, c in enumerate(r):
        B[8+y][5+i] = c if c != '.' else B[8+y][5+i]
for y in (17, 18):                     # what was under the shield's old bottom: the beast's flank
    for x in range(5, 12): B[y][x] = O[y][x]
B[17][8] = 's'
BIG = [grid([''.join(r) for r in g], 24) for g in (S, A, B)]
G_S, G_A, G_B = (tuple(''.join(r) for r in g) for g in (S, A, B))
# ---- walk 16x16: the ancestor's walk heads; spear removed from the face, halberd, tower shield, plated beast
OW = [list(''.join(L[v] for v in r)) for r in orig.frames(orig.tiles(19))[0]]
W = [r[:] for r in OW]
for y in range(0, 5):
    for x in (11, 12): W[y][x] = '.'
W[0][10] = '.'; W[1][10] = 'k'; W[2][10] = 'k'
put(W, 0, 12, 'kwk'); put(W, 1, 12, 'kslk'); put(W, 2, 12, 'kbwl'); put(W, 3, 12, 'kslk')
put(W, 4, 12, 'kbk'); put(W, 5, 12, 'ksk'); put(W, 6, 11, 'kllk')
SHW = ["kyyyk", "kuybk", "kyyyk", "kuybk", "knnbk", "kybbk", ".kkk."]
for y, r in enumerate(SHW):
    for i, c in enumerate(r):
        if c != '.': W[6+y][2+i] = c
put(W, 9, 8, 'wwllk'); put(W, 10, 8, 'yyyyk'); W[9][1] = W[10][1] = 'b'
W1 = [''.join(r) for r in W]
W2 = ['.'*16] + W1[0:13] + [W1[14], W1[15]]
for r in W1 + W2: assert len(r) == 16, r
SMALL = [grid(W1, 16), grid(W2, 16)]
PROJ_ROWS = [            # thrown war-axe: wooden haft, heavy steel head
"...........kk...",
"..........kwlk..",
"..........kwldk.",
"kkkkkkkkkkkwldk.",
"ksbsbsbsbskwldk.",
"kkkkkkkkkkkwldk.",
"..........kwldk.",
"...........kkk..",
]
PROJ = grid(PROJ_ROWS, 16)
if __name__ == '__main__':
    for g in (G_A, G_B): print('\n'.join(g)); print()
    print('\n'.join(W1))
    os.chdir(ROOT)
    Og = orig.frames(orig.tiles(19))
    Z = 8; im = Image.new('RGB', (1400, 2*(24*Z+40) + 90), (74,110,60)); d = ImageDraw.Draw(im)
    for row, (sm, bg, lab) in enumerate(((Og[:2], Og[3:6], 'original 19'), (SMALL + [PROJ], BIG, 'Bastion 97 (new)'))):
        y = 10 + row*(24*Z+40); d.text((4, y), lab, fill=(255,255,255)); y += 16
        x = 0
        for f in sm: x += paste(im, f, x, y, Z) + 10
        x += 20
        for f in bg: x += paste(im, f, x, y, Z) + 10
    y = 2*(24*Z+40) + 20; d.text((4, y - 14), 'game scale', fill=(255,255,255)); x = 4
    for f in Og[:2] + Og[3:6]: x += paste(im, f, x, y, 2) + 8
    x += 30
    for f in SMALL + [PROJ] + BIG: x += paste(im, f, x, y, 2) + 8
    im.save(ROOT + '/out/review/hero/bast_sheet.png')
