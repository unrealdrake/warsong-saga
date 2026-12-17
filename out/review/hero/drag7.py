"""Dragon Lord 99 v7 - the black wyvern re-toned by the sprite-sanity skill (2026-12-13 audit: v6 mapped the white
body to dark grey (72) and the grey feather lines to purple (72) - the same value, so the wing read as diagonal
noise).  Now the tones keep the original's order: body dark grey, rim grey on the lit edge, feather lines and
shadow navy (darker than the body); the lance shaft is solid wood with two gold bands (v6: an s/b ladder)."""
import os, sys, io, contextlib
HERE = os.path.dirname(os.path.abspath(__file__)); _cwd = os.getcwd()
sys.path[:0] = [HERE, HERE + '/../spr', HERE + '/../../../tools', HERE + '/../../../saga']
with contextlib.redirect_stdout(io.StringIO()):
    import drag2, drag_all, orig
os.chdir(_cwd)
from draw import grid
L = '.ldsbcuyrgGmpnkw'
SHADE = os.environ.get('DRAG7_SHADE', 'n')       # feather lines / shadow: 'n' navy (chosen) or 'p' purple

def tone(G, is_wyv):
    S = [r[:] for r in G]
    for y in range(len(G)):
        for x in range(len(G[0])):
            if not is_wyv(y, x): continue
            c = S[y][x]
            if c == 'w':
                lit = (y > 0 and S[y-1][x] == 'k') or (x > 0 and S[y][x-1] == 'k')
                G[y][x] = 'l' if lit else 'd'
            elif c == 'l': G[y][x] = SHADE
            elif c == 'd': G[y][x] = 'n'

def lance_row(w):
    shaft = ['b'] * (w - 9)
    for i in (len(shaft) // 3, 2 * len(shaft) // 3): shaft[i] = 'y'
    return 'yk' + ''.join(shaft) + 'yyllwwk'

def put(g, y, x, t):
    for i, c in enumerate(t):
        if c != ' ': g[y][x + i] = c

# stand: drag2 (the white wyvern, approved shapes) re-toned, the long lance as in drag6
S = [list(r) for r in drag2.G]
tone(S, lambda y, x: not (10 <= y <= 12 and (x <= 5 or x >= 16)) and (y >= 11 or (x >= 14 and y <= 10)))
put(S, 10, 0, 'k' * 24); put(S, 11, 0, lance_row(24)); put(S, 12, 0, 'k' * 23); S[12][23] = '.'
S[10][23] = '.'; put(S, 10, 18, 'kkk'); put(S, 12, 18, 'kkk'); S[9][19] = 'k'; S[13][19] = 'k'
S[9][13] = 'n'; S[9][14] = SHADE; S[8][13] = 'n'
A = [['.'] * 24] + [r[:] for r in S[:23]]
put(A, 11, 21, 'ww')
B = drag_all.frm(23, 5)
tone(B, lambda y, x: not (12 <= y <= 14) and B[y][x] in 'wld')
put(B, 12, 0, 'k' * 23); put(B, 13, 0, lance_row(24)); put(B, 14, 0, 'k' * 23)
B[11][6] = B[11][7] = B[11][12] = 'n'; B[15][11] = B[15][14] = 'n'
BIG = [grid([''.join(r) for r in g], 24) for g in (S, A, B)]

def walk(n):
    W = drag_all.frm(23, n)
    rider = lambda y, x: (n == 0 and y <= 6 and x <= 9) or (n == 1 and 11 <= y <= 12 and 5 <= x <= 8)
    tone(W, lambda y, x: not rider(y, x) and W[y][x] in 'wld')
    return W
W1 = walk(0)
put(W1, 7, 0, 'k' * 15); put(W1, 8, 0, lance_row(16)); put(W1, 9, 0, 'k' * 15)
put(W1, 3, 0, 'k'); put(W1, 4, 0, 'r'); put(W1, 5, 0, 'kr'); put(W1, 6, 3, 'rrrrrr'); W1[10][8] = SHADE
W2 = [['.'] * 16] + [r[:] for r in W1[:15]]
SMALL = [grid([''.join(r) for r in g], 16) for g in (W1, W2)]
PROJ = drag_all.PROJ
