import sys, os, math; sys.path.insert(0, '.'); _H = os.getcwd()
sys.path[:0] = ['../spr', '../../../tools', '../../../saga']
import orig
os.chdir(_H)
from draw import *
from PIL import Image, ImageDraw
L = '.ldsbcuyrgGmpnkw'
# Hierophant 101 (ancestor 28 Bishop), big 24x24 battle frames, from v16 (approved direction, "чуть доработай"):
#  45-degree view, narrow purple cloak open in front with gold lapels, dark-grey robe, gold belt;
#  the orb now has a clean 1px black ring all round, the hands cup it from the lower sides under gold cuffs.
#  S stand (orb calm, a few discharges), B charge (orb swelling with glow, sparks drawn in), A shot (orb blazing,
#  the beam leaving it to the right - the long beam across the field is drawn by the effect, not the frame).
O = [''.join(L[v] for v in r) for r in orig.frames(orig.tiles(28))[3]]
W = 24
def body():
    G = [list('.' * W) for _ in range(W)]
    def put(y, x, t):
        for i, c in enumerate(t):
            if c != ' ' and 0 <= x + i < W and 0 <= y < W: G[y][x + i] = c
    for y in range(6, 23):
        xl = 3 - (y >= 15) - (y >= 20); xr = 15 + (y >= 15) + (y >= 20)
        lap_l, lap_r = 6 - (y >= 17), 12 + (y >= 17)
        row = ''
        for x in range(xl, xr + 1):
            if x in (xl, xr): c = 'k'
            elif x == xl + 1: c = 'm'
            elif x < lap_l: c = 'p'
            elif x == lap_l or x == lap_r: c = 'y'
            elif x < lap_r:
                c = 'l' if x == lap_l + 1 else ('k' if (x == lap_r - 1 or (x == 9 and y >= 18)) else 'd')
            else: c = 'n'
            row += c
        put(y, xl, row)
        if y >= 19: G[y][xl + 3] = 'k'
    put(6, 3, '.k'); put(6, 14, 'k.')
    put(7, 6, 'y'); put(7, 12, 'y')
    put(6, 7, 'kyyyyk')
    put(15, 7, 'yyywy')
    put(22, 1, 'k' + 'y' * 17 + 'k')
    put(7, 3, 'kpk'); put(8, 3, 'kpk'); put(7, 15, 'k'); put(8, 15, 'nk')
    return G, put
def orb(G, R, core='c', ring=True):
    CX, CY = 9.5, 10.5
    for y in range(W):
        for x in range(W):
            dx, dy = x - CX, y - CY; r = math.hypot(dx, dy)
            if r <= R: G[y][x] = 'l' if (core == 'c' and r > R - 1.2 and dx + dy > 1.6) else 'w'
            elif ring and r <= R + 0.8 and G[y][x] != '.': G[y][x] = 'k'
    if core == 'c':
        for y, x in ((8, 9), (9, 10), (10, 9), (11, 10), (11, 8), (12, 9)): G[y][x] = 'c'
def hands(put):
    put(10, 4, 'yk'); put(11, 4, 'ssk'); put(12, 4, 'ssk'); put(13, 4, 'kk')         # left cuff, hand on the orb's side
    put(10, 14, 'ky'); put(11, 13, 'kss'); put(12, 13, 'kss'); put(13, 14, 'kk')
def head(G):
    for y in range(6):
        for x, c in enumerate(O[y][2:12]):
            if c != '.': G[y][x + 4] = c
def shadow(G):
    for x in range(1, 20):
        if G[23][x] == '.': G[23][x] = '_'
def arcs(G, sets):
    for pts in sets:
        for i, (y, x) in enumerate(pts):
            if G[y][x] == '.': G[y][x] = '*' if i == len(pts) - 1 else '+'
# S: stand
G, put = body(); orb(G, 3.4); hands(put)
arcs(G, (((6, 13), (5, 14), (4, 15), (3, 15), (2, 16)),
         ((9, 17), (8, 18), (8, 19), (7, 20)),
         ((13, 17), (14, 18), (13, 19), (14, 20))))
head(G); shadow(G); S = [''.join(r) for r in G]
# B: charging - the orb swells white-hot, a glow ring, sparks drawn in from around
G, put = body(); orb(G, 3.4, core='w'); hands(put)
for x, y in ((6, 6), (13, 6), (16, 10), (16, 13), (13, 15), (6, 15)): 
    if G[y][x] in '.k': pass
for y, x in ((5, 16), (10, 19), (15, 17), (4, 12), (8, 21), (13, 22)): G[y][x] = '*'
for y, x in ((6, 15), (10, 18), (14, 16), (5, 12), (9, 20), (12, 21)): G[y][x] = '+'
head(G); shadow(G); B = [''.join(r) for r in G]
# A: shot - the orb blazing (no inner veins), the beam leaving to the right: white core rows 10-11, light-blue edge
G, put = body(); orb(G, 3.4, core='w'); hands(put)
for x in range(13, W):
    G[9][x] = '+'; G[10][x] = '*'; G[11][x] = '*'; G[12][x] = '+'
for y, x in ((7, 14), (14, 14), (6, 16), (15, 16)): G[y][x] = '+'
head(G); shadow(G); A = [''.join(r) for r in G]
BIG = [grid(S, 24), grid(A, 24), grid(B, 24)]
if __name__ == '__main__':
    print('\n'.join(S)); print(); print('\n'.join(A))
    os.chdir(ROOT)
    Z = 8
    im = Image.new('RGB', (16 * Z + 3 * 24 * Z + 80 + 200, 24 * Z + 30), (74, 110, 60)); d = ImageDraw.Draw(im)
    x = 0
    for f, w, t in [(orig.frames(orig.tiles(28))[3], 16, 'orig 28')] + list(zip(BIG, (24, 24, 24), ('stand', 'shot', 'charge'))):
        paste(im, f, x, 24 + (24 - len(f)) * Z, Z); d.text((x + 4, 6), t, fill=(255, 255, 255)); x += w * Z + 20
    for f in BIG: paste(im, f, x, 24, 2); x += 54
    im.save(ROOT + '/out/review/hero/hiero_frames.png')
