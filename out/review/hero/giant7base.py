import sys, os, math; sys.path.insert(0, '.')
from draw import *
from PIL import Image, ImageDraw
# Revenant 104 giant v7 base: v5 parts with the body turned 3/4 like the Hierophant (tabard and front leg moved right,
# far side of the robe in shadow). Overlays in giant7.py.
#  - no black slabs: cloth shadows are d/k pleats, folds are thin black lines;
#  - rounded pauldrons lit as spheres from the upper left, a ridge, gold-rimmed lames and bone spikes;
#  - cape mostly red with brown fold shadows and a ragged hem; dark lining at the hem;
#  - raised back hand: iron vambrace, gauntlet with fingers, purple flame with a white core;
#  - wide sleeve with a gold cuff, gauntlet gripping a lit iron staff with gold rings, horned skull with a jaw;
#  - helm with a ridge, double visor slit, glowing red eye, cheek plate; ringed horns; pointed sabatons.
W, H = 48, 80
L = {}; order = []; BOX = {}
def new(name, kind):
    m = Image.new('1', (W, H)); L[name] = (m, kind); order.append(name); return ImageDraw.Draw(m)
def poly(name, kind, pts): new(name, kind).polygon(pts, fill=1)
def ell(name, kind, box): new(name, kind).ellipse(box, fill=1); BOX[name] = box
def horn(name, pts, r0, r1, kind='bone'):
    d = new(name, kind); n = len(pts) - 1
    for i in range(n):
        (ax, ay), (bx, by) = pts[i], pts[i + 1]
        for k in range(8):
            t = (i + k / 8) / n; r = r0 + (r1 - r0) * t
            x = ax + (bx - ax) * k / 8; y = ay + (by - ay) * k / 8
            d.ellipse((x - r, y - r, x + r, y + r), fill=1)
TONES = {'iron': 'wlld', 'dark': 'ldDD', 'red': 'rrrr', 'cape': 'rrrb', 'gold': 'yyyb', 'robe': 'lddD', 'bone': 'wlld',
         'round': 'wld'}
def shade(name, m, kind):
    px = m.load(); out = {}
    inside = lambda a, b: 0 <= a < W and 0 <= b < H and px[a, b]
    if kind == 'round':
        x0, y0, x1, y1 = BOX[name]; cx, cy = (x0 + x1) / 2, (y0 + y1) / 2; rx, ry = (x1 - x0) / 2, (y1 - y0) / 2
        for y in range(H):
            for x in range(W):
                if not px[x, y]: continue
                nx, ny = (x - cx) / rx, (y - cy) / ry; nz = math.sqrt(max(0, 1 - nx * nx - ny * ny))
                lum = 0.55 * nz - 0.5 * nx - 0.65 * ny
                out[x, y] = 'w' if lum > 0.62 else ('l' if lum > 0.05 else 'd')
        return out
    spec, hi, mid, lo = TONES[kind]
    for y in range(H):
        xs = [x for x in range(W) if px[x, y]]
        if not xs: continue
        x0, x1 = xs[0], xs[-1]; w = max(1, x1 - x0)
        for x in xs:
            u = (x - x0) / w
            if kind == 'bone':
                c = spec if not inside(x, y - 1) or not inside(x - 1, y) else (lo if not inside(x, y + 1) or not inside(x + 1, y) else hi)
            elif kind in ('cape', 'red'):
                c = hi if u < 0.62 else lo
            else:
                c = hi if u < 0.3 else (mid if u < 0.74 else lo)
                if kind in ('iron', 'gold') and (not inside(x - 1, y) or not inside(x, y - 1)) and u < 0.5: c = spec
            if c == 'D': c = 'k' if x % 2 else 'd'
            out[x, y] = c
    return out
# --- parts, back to front ---
poly('cape', 'cape', [(14, 22), (24, 26), (22, 50), (21, 78), (18, 75), (15, 79), (12, 74), (9, 79), (6, 74), (3, 78), (0, 72),
                      (2, 58), (5, 42), (9, 28)])
poly('collar', 'red', [(11, 11), (15, 19), (16, 8), (20, 17), (24, 10), (28, 17), (32, 8), (33, 19), (37, 11), (36, 29), (12, 29)])
poly('robe', 'robe', [(17, 47), (31, 47), (37, 76), (12, 76)])
poly('tabard', 'red', [(24, 48), (30, 48), (33, 76), (23, 76)])
poly('boot1', 'iron', [(14, 75), (19, 75), (19, 79), (12, 79), (13, 77)])
poly('boot2', 'iron', [(29, 75), (35, 75), (38, 77), (41, 79), (29, 79)])
poly('torso', 'dark', [(16, 27), (33, 27), (31, 46), (18, 46)])
poly('belt', 'gold', [(16, 44), (32, 44), (32, 47), (16, 47)])
poly('fore2', 'iron', [(6, 20), (11, 20), (13, 31), (7, 31)])
ell('paul2', 'round', (8, 24, 21, 34)); poly('lame2', 'iron', [(9, 33), (20, 33), (19, 37), (10, 37)])
horn('horn2', [(19, 15), (14, 11), (12, 6), (13, 2), (16, 0)], 2.3, 0.4)
poly('helm', 'iron', [(19, 9), (28, 9), (31, 13), (31, 25), (27, 28), (19, 27), (17, 18)])
horn('horn1', [(29, 14), (33, 10), (35, 5), (34, 1), (31, 0)], 2.3, 0.4)
ell('paul1', 'round', (24, 23, 39, 34)); poly('lame1', 'iron', [(25, 33), (38, 33), (37, 37), (27, 37)])
poly('sleeve', 'robe', [(29, 36), (37, 36), (42, 44), (40, 46), (34, 47), (30, 43)])
poly('skull', 'bone', [(39, 3), (46, 3), (47, 6), (46, 10), (45, 12), (40, 12), (38, 9), (38, 5)])
horn('sh1', [(39, 5), (37, 2), (37, 0)], 1.1, 0.3)
horn('sh2', [(46, 5), (47, 1)], 0.9, 0.3)
G = [['.'] * W for _ in range(H)]; OWN = [[None] * W for _ in range(H)]
for name in order:
    m, kind = L[name]
    for (x, y), c in shade(name, m, kind).items(): G[y][x] = c; OWN[y][x] = name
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
def setp(x, y, c, only=None):
    if 0 <= x < W and 0 <= y < H and (only is None or OWN[y][x] in only): G[y][x] = c
# ---- staff: lit iron shaft, gold rings, a spike at the foot ----
for y in range(12, 79):
    if G[y][42] == '.': G[y][42] = 'l' if y < 40 else 'd'
    if G[y][43] == '.': G[y][43] = 'd'
for y in (13, 14, 48, 49, 64):
    put(y, 41, 'kyyk' if y != 14 and y != 49 else 'kybk')
put(78, 42, 'l'); put(79, 42, 'd')
# ---- skull: brow, glowing sockets, nose, jaw with teeth ----
put(6, 39, 'kkk kkk'); put(7, 39, 'krwkrwk'); put(8, 40, 'kk kk')
put(9, 42, 'kk'); put(10, 40, 'kwkwkw'); put(11, 40, 'kkkkkk')
for x, y in ((38, 2), (36, 1), (47, 3)): setp(x, y, 'w')
# ---- helm: ridge, double visor slit with a glowing eye, breathing holes, cheek plate, brow band ----
for y in range(9, 17): G[y][23] = 'w' if y < 13 else 'l'
for y in range(10, 16): G[y][24] = 'd'
put(16, 19, 'yyyyyyyyyyyy')
put(17, 19, 'kkkkkkkkkkkk'); put(18, 20, 'kkkkkkrrwkk'); put(19, 20, 'kkkkkkkrkk')
put(20, 27, 'k'); put(22, 26, 'k k'); put(24, 27, 'k k')
for y in range(20, 27): setp(22, y, 'k', ('helm',))
for y in range(21, 27): setp(21, y, 'd', ('helm',))
# horn rings
for x, y in ((13, 9), (12, 7), (12, 4), (32, 11), (34, 8), (35, 5)):
    setp(x, y, 'd', ('horn1', 'horn2')); setp(x + 1, y, 'd', ('horn1', 'horn2'))
# ---- collar: dark lining next to the head, red spikes ----
for y in range(12, 29):
    for x in range(W):
        if OWN[y][x] == 'collar' and G[y][x] != 'k':
            if (x in (17, 18, 30, 31) and y > 18): G[y][x] = 'b'
# ---- raised back hand with the dark flame ----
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
      '....pmmmp.....']
for j, r in enumerate(FL): put(2 + j, 0, r.replace('.', ' '))
HAND = ['..k.k.k.k.....',
        '..w.l.l.d.k...',
        '..wklklkdkd...',
        '.kwllllllldk..',
        '.kllllllldk...',
        '..kdddddddk...',
        '...kyyyyyk....']
for j, r in enumerate(HAND): put(14 + j, 0, r.replace('.', ' '))
# ---- pauldrons: ridge, bone spikes, gold-rimmed lames ----
for x in range(W):
    for (nm, yr) in (('paul1', 28), ('paul2', 29)):
        if OWN[yr][x] == nm and G[yr][x] != 'k': G[yr][x] = 'k'; setp(x, yr + 1, 'l', (nm,))
for x in range(W):
    if OWN[35][x] in ('lame1', 'lame2') and G[35][x] != 'k': G[35][x] = 'k'
    if OWN[37][x] in ('lame1', 'lame2') and G[37][x] != 'k': G[37][x] = 'y'
    if OWN[36][x] in ('lame1', 'lame2') and G[36][x] != 'k': G[36][x] = 'd' if x > 33 or 16 < x < 21 else 'l'
SP = [(30, 22, ['..w', '.wl', 'wld', 'kld']), (35, 23, ['w..', 'lw.', 'dlw', 'dlk']),
      (13, 23, ['.w', 'wl', 'ld'])]
for x, y, rows in SP:
    for j, r in enumerate(rows):
        for i, c in enumerate(r):
            if c != '.': setp(x + i, y - len(rows) + 1 + j, c)
# ---- breastplate: gold neck rim, red gem, rib engraving ----
put(28, 19, 'yyyyyyyyy')
put(29, 23, 'krk'); put(30, 22, 'krwrk'); put(31, 23, 'krk')
for y in (34, 37, 40):
    put(y, 19, 'lk'); put(y, 27, 'kd')
for y in range(32, 44): G[y][24] = 'k'
# ---- belt: shaded gold, skull buckle, studs ----
for x in range(16, 33):
    if OWN[46][x] == 'belt' and G[46][x] != 'k': G[46][x] = 'b'
put(44, 23, 'kwk'); put(45, 22, 'wkwk'); put(46, 23, 'kwk')
put(45, 18, 'w'); put(45, 28, 'w'); put(45, 31, 'w')
# ---- sleeve: folds, gold cuff, gauntlet on the staff ----
for y in range(38, 46): setp(34 + (y - 38) // 3, y, 'k', ('sleeve',))
put(44, 36, 'yyyy'); put(45, 35, 'byyy')
put(40, 40, 'kwlk'); put(41, 39, 'kwllk'); put(42, 39, 'klldk'); put(43, 40, 'kddk'); put(44, 40, 'kk')
# ---- tabard: gold border both sides, sigil of horns, darker hem ----
for y in range(49, 76):
    xs = [x for x in range(W) if OWN[y][x] == 'tabard']
    if xs: G[y][xs[0]] = 'y'; G[y][xs[-1]] = 'b'
put(53, 25, 'y   y'); put(54, 25, 'yy yy'); put(55, 26, 'yyy'); put(56, 26, 'yry'); put(57, 27, 'y')
put(75, 24, 'yyyyyyyy')
# ---- robe: thin folds, a lit edge on the left ----
for y in range(50, 75):
    for x in (15 - (y - 50) // 9, 35 + (y - 50) // 9, 20):
        if OWN[y][x] == 'robe': G[y][x] = 'k'
for y in range(48, 76):
    for x in range(W):
        if OWN[y][x] == 'robe' and x < 20 and G[y][x] != 'k' and x > 13: G[y][x] = 'k' if x % 2 else 'd'
# ---- cape: brown fold shadows, dark lining showing at the hem ----
for y in range(30, 76):
    for x in (9 + (y - 30) // 14, 5 + (y - 40) // 10, 15 + (y - 45) // 12):
        if y > 34 and OWN[y][x] == 'cape' and G[y][x] != 'k': G[y][x] = 'b'
for y in range(70, 80):
    for x in range(W):
        if OWN[y][x] == 'cape' and G[y][x] != 'k' and (y >= 76 or (y > 72 and x % 6 in (2, 3))): G[y][x] = 'b'
# ---- sabatons: lit plates, pointed toes ----
put(77, 12, 'k'); put(77, 30, 'k'); put(77, 33, 'k')
for x in range(2, 45):
    if G[79][x] == '.': G[79][x] = '_'
S = [''.join(r) for r in G]
if __name__ == '__main__':
    os.chdir(ROOT); Z = 6
    f = grid(S, W)
    im = Image.new('RGB', (W * Z + 40 + W * 2, H * Z + 20), (74, 110, 60))
    paste(im, f, 10, 10, Z); paste(im, f, W * Z + 30, 10, 2)
    pass
    bg = Image.open('/tmp/claude-0/s/789093405263/scratchpad/sq_0.6.png').resize((320, 224), Image.NEAREST)
    paste(bg, f, 6, 118 - H + 1, 1)
    pass
