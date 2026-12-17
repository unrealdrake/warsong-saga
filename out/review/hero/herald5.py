"""Herald 107 v5 - BIG class (24x24 battle frames, user 2026-12-13). Head = the ancestor 52's hood pixel for pixel,
the face under it turned into a silver mask (s->l, eyes -> black slit). New: silver mantle, dark navy coat lit blue,
crimson tabard with gold trim and a gold horn emblem, long ringed golden herald's horn held upright with a crimson
pennant, boots. Light from the upper left, 1px black between parts."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, '..', 'spr')]
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()):
    import orig
os.chdir(HERE)
from draw import grid
L = '.ldsbcuyrgGmpnkw'
O52 = [''.join(L[v] for v in r) for r in orig.frames(orig.tiles(52))[3]]
def blank(): return [['.'] * 24 for _ in range(24)]
def put(g, y, x, t):
    for i, c in enumerate(t):
        if c != ' ': g[y][x + i] = c
def head(g, ox, oy):
    for y in range(6):
        for x in range(2, 12):
            c = O52[y][x]
            if c == '.': continue
            if 1 <= y <= 3 and 5 <= x <= 9:                     # the face becomes a silver mask
                c = {'s': 'l', 'y': 'k', 'w': 'w', 'k': 'k'}.get(c, c)
            g[oy + y][ox + x - 2] = c
def body(g):
    rows = {
        6:  (4, 'kdllllkkkklllk'),
        7:  (3, 'kdlwlllkrrklllldk'),
        8:  (3, 'kuldllkrryrkldlnk'),
        9:  (3, 'kunkkkkryyykkkunk'),
        10: (3, 'kunnk.kryyrk.kunwk'),
        11: (3, 'kunnk.krryrk.kuldk'),
        12: (3, 'kunnk.krrrbk.kundk'),
        13: (3, 'kunnk.krrrbk.kunnk'),
        14: (2, 'kuunnk.krkrbk.kunnk'),
        15: (2, 'kunnnk.krkrbk.kunnk'),
        16: (2, 'kunknk.krkrbk.knunk'),
        17: (2, 'kunknk.krkrbk.knunk'),
        18: (1, 'kuunknk.krkrbk.knunnk'),
        19: (1, 'kunnknk.kyyyyk.knnunk'),
        20: (1, 'kunnknkkkkkkkkkknnunk'),
        21: (1, 'kkkkkkkbbk..kbbkkkkkk'),
        22: (6, 'kbbbk..kbbbk'),
    }
    for y, (x, t) in rows.items(): put(g, y, x - 1, t)
    # the tabard sits between the coat panels: fill the gaps with coat shadow
    for y in range(10, 20):
        for x in range(24):
            if g[y][x] == '.' and 0 < x < 23 and g[y][x - 1] != '.' and g[y][x + 1] != '.': g[y][x] = 'n'
def horn(g, x0=20, top=0, bot=20):
    put(g, top, x0 - 2, 'kkkkk'); put(g, top + 1, x0 - 2, 'kywyk'); put(g, top + 2, x0 - 1, 'kyk')
    for y in range(top + 3, bot + 1):
        put(g, y, x0 - 1, 'k' + ('b' if (y - top) % 4 == 0 else 'y') + 'k')
    put(g, bot + 1, x0 - 1, 'kkk')
def pennant(g, x0=21, y0=4):
    rows = ['krr', 'krr', 'kry', 'krb', 'kyy', '.kk']
    for i, t in enumerate(rows): put(g, y0 + i, x0, t)
def stand():
    g = blank(); head(g, 5, 0); body(g); horn(g, 20); pennant(g, 21)
    put(g, 9, 16, 'klwk'); put(g, 10, 16, 'kdlk')                    # gauntlet gripping the horn
    return [''.join(r) for r in g]
def finish(rows):
    g = [list(r) for r in rows]
    def put2(y, x, t):
        for i, c in enumerate(t):
            if c != ' ': g[y][x + i] = c
    # silver mask over the face in the hood: forehead, eye slit, cheek, chin
    put2(1, 11, 'll'); put2(2, 9, 'lwlll'); put2(3, 9, 'lkkkl'); put2(4, 9, 'llllk'); put2(5, 10, 'lld')
    # coat panels: light band at the left edge, mid, one fold line, shadow at the back - no stripes
    for y in range(10, 21):
        for x in range(0, 8):
            if g[y][x] in 'unk' and g[y][x] != '.' and x > 0 and g[y][x - 1] != '.':
                g[y][x] = 'u' if g[y][x - 1] == 'k' and x <= 2 else ('k' if x == 5 and y >= 13 else 'n')
        for x in range(14, 19):
            if g[y][x] in 'unk' and g[y][x - 1] != '.' and g[y][x + 1] != '.' :
                g[y][x] = 'u' if x == 15 else ('k' if x == 17 and y >= 14 else 'n')
    # tabard: two tones, one fold, small gold emblem, gold hem
    for y in range(8, 19):
        put2(y, 8, 'krrrbk' if not (13 <= y) else 'krkrbk')
    put2(9, 10, 'yy'); put2(10, 10, 'yy'); put2(19, 8, 'kyyyyk')
    return [''.join(r) for r in g]
def dense(rows):
    H = [r[19:] for r in rows]
    L = {
        6:  ('...kdllw', 'kkkkll', 'lldk.'),
        7:  ('..kdlwll', 'lkrrkl', 'llldk'),
        8:  ('..kcllld', 'krrrbk', 'ldlnk'),
        9:  ('..kcunkk', 'kryybk', 'kklwk'),
        10: ('..kcuunk', 'kryybk', 'nkdlk'),
        11: ('..kcuunk', 'krrrbk', 'unkdk'),
        12: ('..kcunkn', 'krrrbk', 'unnnk'),
        13: ('..kcunku', 'krkrbk', 'unknk'),
        14: ('.kcuunku', 'krkrbk', 'unknk'),
        15: ('.kcunnku', 'krkrbk', 'cnknk'),
        16: ('.kcunkun', 'krkrbk', 'unknk'),
        17: ('.kcunkun', 'krkrbk', 'unknk'),
        18: ('kcuunkun', 'krkrbk', 'unnnk'),
        19: ('kcunnkun', 'kyyyyk', 'unknk'),
        20: ('kuunnkun', 'kkkkkk', 'nnknk'),
        21: ('kkkkkkkb', 'bk..kb', 'bkkkk'),
        22: ('.....kbb', 'bk..kb', 'bbk..'),
    }
    out = list(rows)
    for y, (a, b, c) in L.items():
        out[y] = a + b + c + (H[y] if y < 22 else '.....')
        assert len(out[y]) == 24, (y, out[y])
    return out
S = dense(finish(stand()))
NUM = grid(S, 24)
if __name__ == '__main__':
    for i, r in enumerate(S): print('%2d %s' % (i, r))
def cp(g): return [list(r) for r in g]
def puts(g, y, x, t):
    for i, c in enumerate(t):
        if c != ' ' and 0 <= x + i < 24: g[y][x + i] = c
# ---- cast: the horn is lifted from the mask to the upper right and blown; pale sound rings
C = cp(S)
for y in range(0, 23):
    for x in range(19, 24): C[y][x] = '.'
puts(C, 9, 15, '..kk'); puts(C, 10, 15, 'kdlk')
puts(C, 9, 16, 'kk'); C[9][17] = 'k'; C[9][18] = '.'; C[10][18] = '.' if C[10][18] == 'k' and False else C[10][18]
for (x, y) in ((15, 4), (16, 4), (17, 3), (18, 3), (19, 2), (20, 2)):
    C[y][x] = 'y' if (x % 3) else 'b'
    if C[y + 1][x] == '.': C[y + 1][x] = 'k'
    if C[y - 1][x] == '.': C[y - 1][x] = 'k'
puts(C, 0, 20, 'kkkk'); puts(C, 1, 20, 'kyww'); puts(C, 2, 21, 'yyy'); puts(C, 3, 20, 'kkkk')
puts(C, 5, 14, 'klwk'); puts(C, 6, 15, 'kdk')                          # gauntlet raising the horn
for x, y in ((23, 4), (22, 5), (22, 6), (23, 7), (21, 7), (20, 8), (20, 9), (21, 10)):
    C[y][x] = '+'
CAST = [''.join(r) for r in C]
# ---- fallen: the coat in a heap on the ground, the mask apart, the horn lying beside
FALL = ['.' * 24] * 13 + [
'........................',
'........................',
'........................',
'.............kkk........',
'....kkkkkkk.klwlk.......',
'...kcuunnkrk.kkk........',
'..kcuunnkrrbkkkkkkkkkkk.',
'.kcuunnnkrrbknkyyyyybyyk',
'.kuunnnnkrybnnkkkkkkkkk.',
'kkkkkkkkkkkkkkk.........',
'........................',
]
for r in FALL: assert len(r) == 24, r
BIG = [grid(S, 24), grid(CAST, 24), grid(FALL, 24)]
# ---- walk 16x16: the ancestor 52's walk-frame hood, silver mask, navy coat, crimson tabard, upright horn
L16 = '.ldsbcuyrgGmpnkw'
O52W = [''.join(L16[v] for v in r) for r in orig.frames(orig.tiles(52))[0]]
def walk(legs):
    g = [['.'] * 16 for _ in range(16)]
    for y in range(6):
        for x in range(0, 11):
            c = O52W[y][x]
            if c == '.' or (y >= 4 and x < 4): continue
            if 1 <= y <= 5 and 4 <= x <= 9: c = {'s': 'l', 'y': 'k'}.get(c, c)
            g[y][x] = c
    g[4][2:4] = list('kk'); g[5][1:4] = list('kkk')
    rows = {
        6: 'kdllwkkklldkkyk.',
        7: 'kcllkrrkldlkkyk.',
        8: 'kcunkryykklwkyk.',
        9: 'kcunkrrbkndlkyk.',
        10: 'kcunkrkbkunkkbk.',
        11: 'kcunkrkbkunk.yk.',
        12: 'kuunkyyykunk.yk.',
    }
    for y, t in rows.items(): g[y] = list(t)
    for y, t in enumerate(legs): g[13 + y] = list(t)
    # the bell of the horn above the hand
    for y, t in ((2, 'kyk'), (3, 'kyk'), (4, 'kyk'), (5, 'kbk')):
        for i, c in enumerate(t): g[y][12 + i] = c
    g[1][12:16] = list('kywk')
    return [''.join(r) for r in g]
W1 = walk(['kkkbbkkbbkk.kbk.', '.kbbk..kbbk.kk..', '.kkk....kkk.....'])
W2 = walk(['kkkkbbkbbkk.kbk.', '...kbbkbbk..kk..', '...kkk.kkk......'])
for r in W1 + W2: assert len(r) == 16, r
SMALL = [grid(W1, 16), grid(W2, 16)]
PROJ = grid([
'................',
'..+....+....+...',
'...+....+....+..',
'....+....+....+.',
'....+....+....+.',
'...+....+....+..',
'..+....+....+...',
'................',
], 16)
FRAMES = BIG + SMALL + [PROJ]
NUM_C = BIG[1]
