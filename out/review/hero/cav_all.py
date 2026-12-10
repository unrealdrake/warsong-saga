import sys, os; sys.path.insert(0, '.')
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()):
    import cav2, orig, rune_frames
from draw import *
from PIL import Image, ImageDraw
L = '.ldsbcuyrgGmpnkw'
S = [list(r) for r in cav2.G]
def cp(g): return [r[:] for r in g]
def put(g, y, x, t):
    assert x + len(t) <= len(g[0]), (y, x, t)
    for i, c in enumerate(t):
        if c != ' ': g[y][x+i] = c
# ---- strike: rider leans into the charge (head 1px forward), pennant streams back along the shaft
A = cp(S)
for y in range(0, 8):
    row = S[y][0:11]
    A[y][0] = '.'
    for x in range(0, 11): A[y][x+1] = row[x] if row[x] != '.' else A[y][x+1] if x+1 > 10 else '.'
for y in (16, 17, 18):
    for x in range(17, 21): A[y][x] = S[16][x] if False else ('.' if A[y][x] in 'rk' else A[y][x])
# ---- rear: the unicorn rears (forelegs folded high), lance raised upright with the pennant flying at the top
B = cp(S)
for y in (13, 14, 15):
    for x in range(10, 24):
        if B[y][x] in 'sbwl' or (B[y][x] == 'k' and x >= 17): B[y][x] = '.'
put(B, 13, 10, 'kkkkk'); put(B, 15, 10, 'k')
for y in range(0, 13):   # upright lance: 2px wooden shaft, left outline shared with the head/body outline
    B[y][11] = 's' if y > 1 else B[y][11]; B[y][12] = 'b' if y > 1 else B[y][12]; B[y][13] = 'k' if B[y][13] == '.' else B[y][13]
    if y > 1 and B[y][10] == '.': B[y][10] = 'k'
put(B, 0, 11, 'klk'); put(B, 1, 11, 'kwk')
R = rune_frames.G_S
for y in (13, 14, 15, 16):
    for x in range(10, 24): B[y][x] = R[y][x]
for y in range(2, 5):
    for x in range(14, 19): B[y][x] = S[y][x]

put(B, 13, 11, 'ksk')
for y in range(17, 23):
    for x in range(13, 24): B[y][x] = '.'
put(B, 16, 17, 'k')
put(B, 17, 14, 'lllllldk')
put(B, 18, 14, 'kdddddlldk')
put(B, 19, 14, 'k.ldk..lld')
put(B, 20, 15, 'ldk...kkk')
put(B, 21, 15, 'kkk')
BIG = [grid([''.join(r) for r in g], 24) for g in (S, A, B)]
G_A, G_B = (tuple(''.join(r) for r in g) for g in (A, B))
# ---- walk 16x16: the ancestor's walk heads + crown, purple cape, blue cross shield, couched lance with pennant
OW = [''.join(L[v] for v in r) for r in orig.frames(orig.tiles(13))[0]]
W1 = ["kykykykk........",
      "kyyyyyyyck...kkk"] + OW[2:7] + [
"kpkkkkdldklwdkk.",
"ypkyyyykdkwlk...",
"ypkuuynkkkkkkkk.",
"ypkyyyykssssslwk",
"ynkuuynkbbbbbkk.",
"ynkuuyk.kdkdk...",
"ypkkkykwlkldk...",
"kdddddddkdwlk...",
".klwdkkkkdwlk...",
]
W2 = ['.'*16] + W1[0:13] + [
"kddddkkk.kdlk...",
".kwldk...kkk....",
]
for r in W1 + W2: assert len(r) == 16, r
SMALL = [grid(W1, 16), grid(W2, 16)]
PROJ_ROWS = [            # thrown lance of golden light, steel-white head
"................",
"............k...",
"kk.......kkklk..",
"kssbkkkkkyyywlk.",
"ksyyyyyyyyyylwwk",
"kssbkkkkkyyywlk.",
"kk.......kkklk..",
"............k...",
]
PROJ = grid(PROJ_ROWS, 16)
if __name__ == '__main__':
    for g in (G_A, G_B): print('\n'.join(g)); print()
    os.chdir(ROOT)
    O = orig.frames(orig.tiles(13))
    Z = 8; im = Image.new('RGB', (1400, 2*(24*Z+40) + 90), (74,110,60)); d = ImageDraw.Draw(im)
    for row, (sm, bg, lab) in enumerate(((O[:2], O[3:6], 'original 13'), (SMALL + [PROJ], BIG, 'Cavalier Lord 95 (new)'))):
        y = 10 + row*(24*Z+40); d.text((4, y), lab, fill=(255,255,255)); y += 16
        x = 0
        for f in sm: x += paste(im, f, x, y, Z) + 10
        x += 20
        for f in bg: x += paste(im, f, x, y, Z) + 10
    y = 2*(24*Z+40) + 20; d.text((4, y - 14), 'game scale', fill=(255,255,255)); x = 4
    for f in O[:2] + O[3:6]: x += paste(im, f, x, y, 2) + 8
    x += 30
    for f in SMALL + [PROJ] + BIG: x += paste(im, f, x, y, 2) + 8
    im.save(ROOT + '/out/review/hero/cav_sheet.png')
