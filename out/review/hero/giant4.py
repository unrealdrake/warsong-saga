import sys, os; sys.path.insert(0, '.')
from draw import *
from PIL import Image, ImageDraw
# Revenant 104 giant v4: horned dark sorcerer-lord ~48x80, facing right. Curled horns, high spiked collar,
# layered pauldrons, tapered dark breastplate, long dark robe with a red tabard, wide sleeve, skull staff.
W, H = 48, 80
L = {}; order = []
def new(name, kind):
    m = Image.new('1', (W, H)); L[name] = (m, kind); order.append(name); return ImageDraw.Draw(m)
def poly(name, kind, pts): new(name, kind).polygon(pts, fill=1)
def ell(name, kind, box): new(name, kind).ellipse(box, fill=1)
def horn(name, pts, r0, r1):
    d = new(name, 'bone'); n = len(pts) - 1
    for i in range(n):
        (ax, ay), (bx, by) = pts[i], pts[i + 1]
        for k in range(8):
            t = (i + k / 8) / n; r = r0 + (r1 - r0) * t
            x = ax + (bx - ax) * k / 8; y = ay + (by - ay) * k / 8
            d.ellipse((x - r, y - r, x + r, y + r), fill=1)
TONES = {'flame': 'wmpp', 'iron': 'wlld', 'dark': 'ldd' + 'k', 'red': 'rrrb', 'cape': 'rrbb', 'gold': 'yyyb', 'robe': 'lddk', 'bone': 'wlld'}
def shade(m, kind):
    spec, hi, mid, lo = TONES[kind]
    px = m.load(); out = {}
    inside = lambda a, b: 0 <= a < W and 0 <= b < H and px[a, b]
    for y in range(H):
        xs = [x for x in range(W) if px[x, y]]
        if not xs: continue
        x0, x1 = xs[0], xs[-1]; w = max(1, x1 - x0)
        for x in xs:
            u = (x - x0) / w
            if kind == 'bone':
                c = spec if not inside(x, y - 1) or not inside(x - 1, y) else (lo if not inside(x, y + 1) or not inside(x + 1, y) else hi)
            else:
                c = hi if u < 0.3 else (mid if u < 0.72 else lo)
                if kind in ('iron', 'gold') and (not inside(x - 1, y) or not inside(x, y - 1)) and u < 0.5: c = spec
            out[x, y] = c
    return out
# --- parts, back to front ---
poly('cape', 'cape', [(14, 22), (24, 26), (21, 50), (19, 78), (15, 75), (12, 79), (8, 74), (4, 78), (0, 73), (2, 58), (5, 42), (9, 28)])
poly('collar', 'red', [(11, 12), (15, 19), (16, 9), (20, 17), (24, 11), (28, 17), (32, 9), (33, 19), (37, 12), (36, 29), (12, 29)])
poly('robe', 'robe', [(17, 47), (31, 47), (38, 77), (11, 77)])
poly('tabard', 'red', [(21, 48), (28, 48), (30, 77), (20, 77)])
poly('boot1', 'iron', [(13, 75), (19, 75), (19, 79), (11, 79)])
poly('boot2', 'iron', [(29, 75), (35, 75), (39, 79), (29, 79)])
poly('torso', 'dark', [(16, 27), (33, 27), (31, 46), (18, 46)])
poly('belt', 'gold', [(16, 44), (32, 44), (32, 47), (16, 47)])
poly('fore2', 'dark', [(8, 34), (6, 21), (11, 21), (13, 33)])
ell('paul2', 'iron', (8, 24, 21, 34)); poly('lame2', 'iron', [(9, 33), (20, 33), (19, 37), (10, 37)])
horn('horn2', [(19, 15), (14, 11), (12, 6), (13, 2), (16, 0)], 2.2, 0.4)
poly('helm', 'iron', [(19, 9), (28, 9), (31, 13), (31, 25), (27, 28), (19, 27), (17, 18)])
horn('horn1', [(29, 14), (33, 10), (35, 5), (34, 1), (31, 0)], 2.2, 0.4)
ell('paul1', 'iron', (24, 23, 39, 34)); poly('lame1', 'iron', [(25, 33), (38, 33), (37, 37), (27, 37)])
poly('sleeve', 'robe', [(29, 36), (37, 36), (41, 45), (34, 47), (30, 42)])
poly('skull', 'bone', [(39, 4), (46, 4), (46, 10), (44, 13), (41, 13), (39, 10)])
horn('sh1', [(39, 6), (37, 3), (38, 0)], 1.0, 0.3)
horn('sh2', [(46, 6), (47, 2)], 0.8, 0.3)
G = [['.'] * W for _ in range(H)]; OWN = [[None] * W for _ in range(H)]
for name in order:
    m, kind = L[name]
    for (x, y), c in shade(m, kind).items(): G[y][x] = c; OWN[y][x] = name
NOSEP = {('tabard', 'robe'), ('belt', 'torso'), ('lame2', 'paul2'), ('lame1', 'paul1')}
for i, name in enumerate(order):
    for y in range(H):
        for x in range(W):
            if OWN[y][x] != name: continue
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                a, b = x + dx, y + dy
                if 0 <= a < W and 0 <= b < H and OWN[b][a] and OWN[b][a] != name and order.index(OWN[b][a]) < i:
                    if (name, OWN[b][a]) not in NOSEP: G[y][x] = 'k'; break
def put(y, x, t):
    for i, c in enumerate(t):
        if c != ' ' and 0 <= x + i < W and 0 <= y < H: G[y][x + i] = c
# staff shaft (behind the hand)
for y in range(13, 80):
    if G[y][43] == '.': G[y][43] = 'd'
    if G[y][44] == '.' and y > 13: G[y][44] = 'k'
# gauntlet on the staff
put(42, 40, 'kwlk'); put(43, 40, 'kllk'); put(44, 40, 'kddk'); put(45, 41, 'kk')
# skull face: red sockets, nose hole, teeth
put(7, 40, 'kr'); put(7, 43, 'kr'); put(9, 42, 'k'); put(11, 41, 'kwkw')
# helm: crest ridge, visor slit with a red eye, breathing holes
for y in range(10, 18): G[y][23] = 'w' if y < 14 else 'l'
put(17, 20, 'kkkkkkkkkkk'); put(18, 20, 'kkkkkkkrrkk')
put(21, 26, 'k k'); put(23, 27, 'k k')
# dark-fire core and fingers
FL = ['....p.........',
      '...pp....p....',
      '...pmp..pp....',
      '..pmmp..pmp...',
      '..pmmpppmmp...',
      '.ppmwmmmmmp...',
      '.pmmwwmwmmpp..',
      '.pmwwwwwwmmp..',
      '..pmwwwwwmp...',
      '..pmmwwwmmp...',
      '...pmmmmmp....',
      '....ppppp.....',
      '...k.k.k.k....',
      '...w.l.l.d....',
      '..kwllllllk...',
      '..kllllldk....',
      '...kdddddk....',
      '....klldk.....']
for j, r in enumerate(FL): put(3 + j, 0, r.replace('.', ' '))
# breastplate: red gem, gold neck rim
put(29, 23, 'krk'); put(30, 23, 'rwr'); put(31, 23, 'krk')
# breastplate engraving: ribs
for y in (34, 37, 40):
    put(y, 19, 'lk'); put(y, 27, 'kd')
for y in range(32, 44): G[y][24] = 'k'
# belt skull buckle
put(44, 23, 'kwk'); put(45, 22, 'wkwk'); put(46, 23, 'kwk')
# pauldron spikes
put(22, 29, 'k'); put(21, 30, 'w'); put(22, 30, 'l'); put(20, 31, 'w'); put(21, 31, 'l'); put(22, 31, 'k')
put(23, 13, 'w'); put(22, 13, 'w'); put(23, 14, 'l'); put(21, 12, 'w')
put(22, 35, 'w'); put(23, 35, 'l'); put(21, 36, 'w'); put(22, 36, 'k')
# gold rims on the lames
for x in range(0, W):
    if OWN[37][x] in ('lame1', 'lame2') and G[37][x] != 'k': G[37][x] = 'y'
# tabard gold border and sigil
for y in range(49, 77):
    for x in range(W):
        if OWN[y][x] == 'tabard' and (OWN[y][x - 1] != 'tabard'): G[y][x + 1] = 'y'; break
put(54, 24, 'y'); put(55, 23, 'yky'); put(56, 24, 'y')
# robe folds
for y in range(50, 76):
    for x in (15 - (y - 50) // 8, 34 + (y - 50) // 7):
        if OWN[y][x] == 'robe': G[y][x] = 'k'
# cape fold lines
for y in range(30, 76):
    x = 9 + (y - 30) // 14
    if OWN[y][x] == 'cape': G[y][x] = 'b'
    x2 = 5 + (y - 40) // 10
    if y > 42 and OWN[y][x2] == 'cape': G[y][x2] = 'b'
for x in range(2, 44):
    if G[79][x] == '.': G[79][x] = '_'
S = [''.join(r) for r in G]
if __name__ == '__main__':
    os.chdir(ROOT); Z = 6
    f = grid(S, W)
    im = Image.new('RGB', (W * Z + 40 + W * 2, H * Z + 20), (74, 110, 60))
    paste(im, f, 10, 10, Z); paste(im, f, W * Z + 30, 10, 2)
    im.save(ROOT + '/out/review/hero/giant4.png')
    bg = Image.open('/tmp/claude-0/s/789093405263/scratchpad/sq_0.6.png').resize((320, 224), Image.NEAREST)
    paste(bg, f, 6, 118 - H + 1, 1)
    bg.resize((640, 448), Image.NEAREST).save(ROOT + '/out/review/hero/giant4_battle.png')
