import sys, os, math; sys.path.insert(0, '.'); _H = os.getcwd()
sys.path[:0] = ['../spr', '../../../tools', '../../../saga']
import orig
os.chdir(_H)
from draw import *
from PIL import Image, ImageDraw
L = '.ldsbcuyrgGmpnkw'
# Hierophant 101 v4 (ancestor 28 Bishop), big 24x24 - away from the original:
#  head = orig 28 rows 0-5 cols 2-11 pixel for pixel; no staff, no magenta robe:
#  a great gold sun-halo with rays behind the head and shoulders; crimson cardinal robe (r lit, b shade, black folds)
#  with a white-and-gold stole; both hands hold an open holy book in front, light rising from the pages.
O = [''.join(L[v] for v in r) for r in orig.frames(orig.tiles(28))[3]]
W = 24
G = [list('.' * W) for _ in range(W)]
def put(y, x, t):
    for i, c in enumerate(t):
        if c != ' ' and 0 <= x + i < W and 0 <= y < W: G[y][x + i] = c
HX, HY = 6, 4
# sun-halo: gold ring (w glint upper-left, y, s shade lower-right) centred behind the head, rays outside
CX, CY, R = 11.0, 8.0, 7.2
for y in range(W):
    for x in range(W):
        dx, dy = x - CX, y - CY; r = math.hypot(dx, dy)
        if R - 1.0 <= r < R + 0.2:
            G[y][x] = 'w' if (dx < -2 and dy < -2) else ('s' if dx + dy > 4 else 'y')
for a in range(0, 360, 30):
    t = math.radians(a)
    x, y = round(CX + math.cos(t) * (R + 2)), round(CY + math.sin(t) * (R + 2))
    if 0 <= x < W and 0 <= y < W and y < 13: G[y][x] = '*' if a % 60 == 0 else '+'
# cape behind: dark red (b) with a gold hem, flaring left
for y in range(11, 23):
    x0 = 5 - (y - 11) // 3
    put(y, x0, 'k' + 'b' * (8 - x0 - 1) + 'k')
put(22, 1, 'kyyyyyyy')
# crimson robe: r lit left, b shade right, black folds; widens to the hem
for y in range(11, 23):
    x1 = 17 + (y >= 16) + (y >= 20)
    put(y, 7, 'k' + 'r' * (x1 - 10) + 'bb' + 'k')
for y in range(17, 22): put(y, 10, 'b')
for y in range(19, 22): put(y, 15, 'b')
# white-gold stole over both shoulders, hanging down the front
put(10, 8, 'kywwwwwyk')
for y in range(11, 22): put(y, 12 + (y >= 16), 'wy')
put(22, 7, 'kyyyyyyyyyyyk')
# arms forward (red sleeves, gold cuffs) holding a big open book: gold covers, white pages, spine
put(12, 14, 'krrrbyk')
put(13, 14, 'kbbbbys')
put(10, 17, 'kwwwkwwwk'[:7])
put(11, 17, 'kwlwkwlw')
put(12, 17, 'kwwwkwww')
put(13, 18, 'yyyyyyy'[:6])
put(14, 18, 'kssskss'[:6])
# light rising from the pages
put(9, 19, '+'); put(8, 21, '+'); put(7, 19, '*'); put(6, 22, '+'); put(9, 22, '*')
# feet, shadow
put(23, 14, 'kddk')
for x in range(1, 22):
    if G[23][x] == '.': G[23][x] = '_'
# head pixel for pixel, with a 1px black gap cut into the halo around it
HM = set()
for y in range(6):
    for x, c in enumerate(O[y][2:12]):
        if c != '.': G[y + HY][x + HX] = c; HM.add((y + HY, x + HX))
for (y, x) in list(HM):
    for dy, dx in ((0, 1), (0, -1), (-1, 0), (1, 0)):
        q = (y + dy, x + dx)
        if q not in HM and 0 <= q[0] < HY + 6 and 0 <= q[1] < W and G[q[0]][q[1]] in 'wys': G[q[0]][q[1]] = '.'
S = [''.join(r) for r in G]
if __name__ == '__main__':
    print('\n'.join(S))
    os.chdir(ROOT)
    Z = 10
    fr = [(orig.frames(orig.tiles(28))[3], 16, 'orig 28'), (grid(S, 24), 24, 'Hierophant v4')]
    im = Image.new('RGB', (16 * Z + 24 * Z + 40 + 120, 24 * Z + 30), (74, 110, 60)); d = ImageDraw.Draw(im)
    x = 0
    for f, w, t in fr:
        paste(im, f, x, 24 + (24 - len(f)) * Z, Z); d.text((x + 4, 6), t, fill=(255, 255, 255)); x += w * Z + 20
    paste(im, fr[0][0], x, 24 + 16, 2); paste(im, fr[1][0], x + 40, 24, 2)
    im.save(ROOT + '/out/review/hero/hiero4.png')
