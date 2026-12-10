import sys, os; sys.path.insert(0, '.')
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()):
    import arch6
from draw import *
# Archsage 100 - battle frames 24x24 [stand, strike, rear]. S = v6 (no staff: lightning gathering between the palms).
def cp(g): return [list(r) for r in g]
def put(g, y, x, t):
    for i, c in enumerate(t):
        if c != ' ': g[y][x + i] = c
def clear(g, x0, y0, x1, y1):
    for y in range(y0, y1):
        for x in range(x0, x1): g[y][x] = '.'
S = cp(arch6.S)
# ---- strike: both arms flung straight out, palms open, the bolt tearing out of them to the frame's edge
A = cp(S)
clear(A, 18, 4, 24, 14)
put(A, 8, 14, 'kuuuuuyss')                 # far arm, longer
put(A, 9, 14, 'knnnnnkk')
put(A, 10, 14, 'kuuunnnyss')               # near arm, longer
put(A, 11, 14, 'knnnnnnkk'); put(A, 12, 15, 'knnk')
put(A, 9, 22, 'ww'); put(A, 8, 23, 'c'); put(A, 10, 23, 'c')   # the bolt leaving the palms
for x, y in ((21, 6), (23, 12), (20, 13)): A[y][x] = '+'
A[5][22] = '*'
# ---- rear: the arms drawn back to the chest, the lightning swelling into a crackling knot, arcs licking up
B = cp(S)
clear(B, 14, 3, 24, 14)
for y in range(8, 13): put(B, y, 14, 'n')
put(B, 8, 14, 'kuuyss'); put(B, 9, 14, 'knnkk')
put(B, 10, 14, 'kuuuyss'); put(B, 11, 14, 'knnnkk'); put(B, 12, 15, 'knk')
put(B, 4, 20, 'c'); put(B, 5, 19, 'cw'); put(B, 6, 20, 'wc'); put(B, 7, 19, 'cww'); put(B, 8, 20, 'wwc')
put(B, 9, 19, 'cwwc'); put(B, 10, 21, 'wc'); put(B, 11, 20, 'c')
for x, y in ((22, 3), (23, 6), (18, 4), (23, 10), (22, 12)): B[y][x] = '+'
for x, y in ((21, 2), (17, 6)): B[y][x] = '*'
BIG = [grid([''.join(r) for r in g], 24) for g in (S, A, B)]
if __name__ == '__main__':
    from PIL import Image, ImageDraw
    Z = 8
    im = Image.new('RGB', (3 * (24 * Z + 16), 24 * Z + 24), (74, 110, 60)); d = ImageDraw.Draw(im)
    for i, (f, t) in enumerate(zip(BIG, ('stand', 'strike', 'rear'))):
        paste(im, f, i * (24 * Z + 16), 20, Z); d.text((i * (24 * Z + 16) + 4, 4), t, fill=(255, 255, 255))
    im.save(ROOT + '/out/review/hero/arch_frames.png')
