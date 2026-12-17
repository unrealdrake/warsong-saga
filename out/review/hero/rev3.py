import sys, os, io, contextlib; sys.path.insert(0, '.'); _H = os.getcwd()
sys.path[:0] = ['../spr', '../../../tools', '../../../saga']
import orig
os.chdir(_H)
from draw import *
from PIL import Image, ImageDraw
with contextlib.redirect_stdout(io.StringIO()): import rev2
L = '.ldsbcuyrgGmpnkw'
# Revenant 104 v3, from A and B ("3,4 точно нет; на основе 1 или 2"):
#  A2 Pale King: the King's head (class 8) kept in shape, only drained: skin white-grey (w lit / l shade), hair grey,
#     ice-blue eye; high purple collar behind the head; black plate, tattered cape, greatsword point-down
#  B2 skeleton king: a horned gold crown on the skull, jaw and teeth, ice eye, a high purple collar; same body
#  B3 skeleton sorcerer-king: the skull and crown in a black hood and long black-purple robe, a staff with a
#     cold-blue orb in a gold claw (an original dark-sorcerer look)
W = 24
put, body, sword_down, wisps, new = rev2.put, rev2.body, rev2.sword_down, rev2.wisps, rev2.new
O = [''.join(L[v] for v in r) for r in orig.frames(orig.tiles(8))[3]]
def collar(G):
    put(G, 3, 4, 'kp'); put(G, 4, 4, 'kmp'); put(G, 5, 4, 'kmp'); put(G, 6, 5, 'kmp')
    put(G, 3, 17, 'pk'); put(G, 4, 16, 'ppk'); put(G, 5, 16, 'pnk'); put(G, 6, 15, 'pnk')
# A2
A = new(); body(A); sword_down(A); collar(A)
GH = {'s': 'w', 'b': 'l', 'r': 'd'}
for y in range(7):
    for x, c in enumerate(O[y][:13]):
        if c != '.': A[y][x + 4] = GH.get(c, c)
wisps(A, ((21, 21), (22, 18), (20, 15), (1, 23), (12, 23)))
# B2 skull with a horned crown
SK = ["y.......y",
      "yy.y.y.yy",
      "kyyyryyyk",
      "kwwwwwwwk",
      "klwwwkkwk",
      "klwwwkcwk",
      "kllwwwwwwk",
      ".kllkwkwk",
      "..kwkwkwk",
      "...kkkk.."]
def skull(G, x0=7, y0=0):
    for y, r in enumerate(SK):
        for x, c in enumerate(r):
            if c != '.': G[y + y0][x + x0] = c
B = new(); body(B, y0=8); sword_down(B); collar(B); skull(B)
wisps(B, ((21, 21), (22, 18), (20, 15), (1, 23), (12, 23), (3, 2), (19, 3)))
# B3 sorcerer-king: hood, long robe, staff with an orb
C = new()
for y in range(8, 23):
    t = (y - 8) / 14
    xl = round(5 - 3 * t); xr = round(15 + 2 * t)
    put(C, y, xl, 'k' + 'p' + 'd' * (xr - xl - 4) + 'kk' + 'k')
    G = C
for y in range(8, 23): put(C, y, 10 + (y > 15), 'yk')                 # gold seam
put(C, 22, 1, 'k' + 'y' * 17 + 'k')
put(C, 11, 6, 'kyyyyyk')                                                # belt? no: chain
# hood around the skull
put(C, 1, 6, 'kddddk'); put(C, 2, 5, 'kdd'); put(C, 3, 5, 'kd'); put(C, 4, 5, 'kd'); put(C, 5, 5, 'kd'); put(C, 6, 5, 'kdd'); put(C, 7, 5, 'kdddk')
skull(C, 7, 0)
# arm forward to the staff
put(C, 10, 13, 'kddds'); put(C, 11, 13, 'kdddk')
for y in range(6, 24): put(C, y, 18, 'bk'[:1])
for y in range(6, 23): C[y][18] = 'b'
put(C, 10, 17, 'kssk')
put(C, 2, 17, 'kyk'); put(C, 3, 16, 'y'); put(C, 3, 20, 'y')
put(C, 3, 17, 'cuc'); put(C, 4, 16, 'kcwck'); put(C, 5, 17, 'kuk'); put(C, 6, 17, 'kyk')
wisps(C, ((21, 2), (15, 1), (21, 6), (2, 23), (20, 20)))
VARS = [(A, 'A2 Pale King'), (B, 'B2 skeleton king'), (C, 'B3 skeleton sorcerer')]
if __name__ == '__main__':
    os.chdir(ROOT)
    Z = 9
    im = Image.new('RGB', (3 * (24 * Z + 30) + 20, 24 * Z + 110), (74, 110, 60)); d = ImageDraw.Draw(im)
    for i, (g, t) in enumerate(VARS):
        S = [''.join(r) for r in g]
        x = 10 + i * (24 * Z + 30)
        d.text((x, 6), t, fill=(255, 255, 255))
        paste(im, grid(S, 24), x, 24, Z)
        paste(im, grid(S, 24), x + 80, 24 * Z + 36, 2)
    im.save(ROOT + '/out/review/hero/rev3.png')
