import sys, os; sys.path.insert(0, '.'); _H = os.getcwd()
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()):
    import drag6, orig
os.chdir(_H)
from draw import *
from PIL import Image, ImageDraw
L = '.ldsbcuyrgGmpnkw'
def frm(cid, n): return [list(''.join(L[v] for v in r)) for r in orig.frames(orig.tiles(cid))[n]]
def blacken(G, is_wyv):
    """variant C: white -> dark grey (grey rim where it meets the outline above/left), grey -> purple, dark -> navy"""
    S = [r[:] for r in G]
    for y in range(len(G)):
        for x in range(len(G[0])):
            if not is_wyv(y, x): continue
            c = S[y][x]
            if c == 'w':
                lit = (y > 0 and S[y-1][x] == 'k') or (x > 0 and S[y][x-1] == 'k')
                G[y][x] = 'l' if lit else 'd'
            elif c == 'l': G[y][x] = 'p'
            elif c == 'd': G[y][x] = 'n'
def put(g, y, x, t):
    assert x + len(t) <= len(g[0]), (y, x, t)
    for i, c in enumerate(t):
        if c != ' ': g[y][x+i] = c
def lance(g, y, w):
    """very long lance on row y (outlines y-1, y+1), full width w"""
    put(g, y-1, 0, 'k' * (w-1)); g[y-1][w-1] = '.'
    body = 'yk' + 'sb' * ((w - 9) // 2) + ('s' if (w - 9) % 2 else '') + 'yyllwwk'
    put(g, y, 0, body[:w])
    put(g, y+1, 0, 'k' * (w-1)); g[y+1][w-1] = '.'
S = [list(r) for r in drag6.G]
S[9][13] = 'n'; S[9][14] = 'p'; S[8][13] = 'n'   # hand cleanup: one separator line
# ---- strike: the wing beats down (the original's frame 4 is frame 3 one row lower) and the lance point flashes
A = [['.'] * 24] + [r[:] for r in S[:23]]
put(A, 11, 21, 'ww')
# ---- rear: the original's frame 5 - the great wing raised over the rider - made black, with the long lance
B = frm(23, 5)
blacken(B, lambda y, x: not (12 <= y <= 14) and B[y][x] in 'wld')
lance(B, 13, 24)
B[11][6] = B[11][7] = B[11][12] = 'n'; B[15][11] = B[15][14] = 'n'
BIG = [grid([''.join(r) for r in g], 24) for g in (S, A, B)]
G_S, G_A, G_B = (tuple(''.join(r) for r in g) for g in (S, A, B))
# ---- walk 16x16: the original's walk frames made black; long lance; red cape tip behind the rider
def walk(n):
    W = frm(23, n)
    rider = lambda y, x: (n == 0 and y <= 6 and x <= 9) or (n == 1 and 11 <= y <= 12 and 5 <= x <= 8)
    blacken(W, lambda y, x: not rider(y, x) and W[y][x] in 'wld')
    return W
W1 = walk(0); lance(W1, 8, 16); put(W1, 3, 0, 'k'); put(W1, 4, 0, 'r'); put(W1, 5, 0, 'kr'); put(W1, 6, 3, 'rrrrrr'); W1[10][8] = 'p'
W2 = [['.'] * 16] + [r[:] for r in W1[:15]]
W1 = [''.join(r) for r in W1]; W2 = [''.join(r) for r in W2]
SMALL = [grid(W1, 16), grid(W2, 16)]
PROJ_ROWS = [            # black dragon's purple fire: dark purple outside, magenta, a small gold core
"......kkkk......",
"...kkkppppkk....",
".kkpppmmmmppk...",
"kppmmmmyymmpk...",
"kppmmmyyymmpk...",
".kkpppmmmmppk...",
"...kkkppppkk....",
"......kkkk......",
]
PROJ = grid(PROJ_ROWS, 16)
if __name__ == '__main__':
    for g in (G_B,): print('\n'.join(g)); print()
    print('\n'.join(W1))
    os.chdir(ROOT)
    Og = orig.frames(orig.tiles(23))
    Z = 8; im = Image.new('RGB', (1400, 2*(24*Z+40) + 90), (74,110,60)); d = ImageDraw.Draw(im)
    for row, (sm, bg, lab) in enumerate(((Og[:2], Og[3:6], 'original 23'), (SMALL + [PROJ], BIG, 'Dragon Lord 99 (new)'))):
        y = 10 + row*(24*Z+40); d.text((4, y), lab, fill=(255,255,255)); y += 16
        x = 0
        for f in sm: x += paste(im, f, x, y, Z) + 10
        x += 20
        for f in bg: x += paste(im, f, x, y, Z) + 10
    y = 2*(24*Z+40) + 20; d.text((4, y - 14), 'game scale', fill=(255,255,255)); x = 4
    for f in Og[:2] + Og[3:6]: x += paste(im, f, x, y, 2) + 8
    x += 30
    for f in SMALL + [PROJ] + BIG: x += paste(im, f, x, y, 2) + 8
    im.save(ROOT + '/out/review/hero/drag_sheet.png')
