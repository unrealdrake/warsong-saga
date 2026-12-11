import sys, os; sys.path.insert(0, '.')
from draw import *
from PIL import Image, ImageDraw
# Revenant 104 giant v1: ~48x80 horned dark sorcerer-lord, facing right, for a Chaos-style battle body.
W, H = 48, 80
L = {}            # region id -> (mask image)
order = []
def region(name, poly, kind):
    m = Image.new('1', (W, H)); ImageDraw.Draw(m).polygon(poly, fill=1); L[name] = (m, kind); order.append(name)
# light from the upper left: a horizontal gradient per row (spec / light / mid / shadow), bone lit from above
TONES = {'iron': 'wlld', 'red': 'rrrb', 'cape': 'rrbb', 'gold': 'yyyb', 'robe': 'lddk', 'bone': 'wlld'}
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
                c = spec if not inside(x, y - 1) else (lo if not inside(x, y + 1) else hi)
            else:
                c = hi if u < 0.3 else (mid if u < 0.72 else lo)
                if kind in ('iron', 'gold') and (not inside(x - 1, y) or not inside(x, y - 1)) and u < 0.5: c = spec
            out[x, y] = c
    return out
# cape behind: from shoulders, flowing back-left to a ragged hem
region('cape', [(12, 22), (22, 24), (20, 50), (18, 78), (14, 76), (11, 79), (7, 75), (4, 78), (1, 74), (3, 60), (6, 42), (9, 28)], 'cape')
# robe skirt
region('robe', [(15, 48), (33, 48), (37, 76), (12, 76)], 'robe')
region('tabard', [(22, 49), (29, 49), (30, 76), (21, 76)], 'red')
# boots
region('boot1', [(13, 74), (20, 74), (20, 79), (11, 79)], 'iron')
region('boot2', [(28, 74), (35, 74), (39, 79), (28, 79)], 'iron')
# torso
region('torso', [(15, 26), (32, 26), (33, 47), (15, 47)], 'iron')
region('belt', [(14, 45), (34, 45), (34, 48), (14, 48)], 'gold')
# back pauldron
region('paul2', [(9, 26), (16, 22), (20, 26), (18, 34), (9, 35)], 'iron')
# helm
region('helm', [(17, 9), (27, 8), (31, 12), (31, 24), (26, 27), (17, 26), (15, 18)], 'iron')
# horns: back horn sweeps up-left, front horn up-right
region('horn2', [(17, 13), (11, 9), (7, 3), (5, 0), (9, 2), (13, 6), (19, 10)], 'bone')
region('horn1', [(27, 9), (31, 5), (34, 1), (36, 0), (35, 4), (32, 10), (30, 13)], 'bone')
# front pauldron
region('paul1', [(23, 25), (31, 22), (37, 25), (38, 33), (25, 35)], 'iron')
# arm forward to the staff
region('arm', [(30, 33), (37, 33), (41, 40), (38, 44), (33, 40)], 'iron')
# staff skull
region('skull', [(38, 4), (46, 4), (46, 10), (44, 13), (40, 13), (38, 10)], 'bone')
region('shorn1', [(38, 5), (36, 1), (37, 0), (40, 4)], 'bone')
region('shorn2', [(46, 5), (47, 0), (47, 1), (45, 4)], 'bone')
G = [['.'] * W for _ in range(H)]
OWN = [[None] * W for _ in range(H)]
for name in order:
    m, kind = L[name]
    for (x, y), c in shade(m, kind).items(): G[y][x] = c; OWN[y][x] = name
# 1px black separators: a part drawn later keeps a black edge where it meets an earlier part
for i, name in enumerate(order):
    for y in range(H):
        for x in range(W):
            if OWN[y][x] != name: continue
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                a, b = x + dx, y + dy
                if 0 <= a < W and 0 <= b < H and OWN[b][a] and OWN[b][a] != name and order.index(OWN[b][a]) < i \
                        and name not in ('tabard', 'belt'):
                    G[y][x] = 'k'; break
def put(y, x, t):
    for i, c in enumerate(t):
        if c != ' ' and 0 <= x + i < W and 0 <= y < H: G[y][x + i] = c
# staff shaft
for y in range(13, 80):
    if G[y][42] in '.': G[y][42] = 'd'
    if G[y][43] in '.' and y > 14: G[y][43] = 'k'
# gauntlet over the staff
put(39, 40, 'wllk'); put(40, 39, 'kllldk'); put(41, 39, 'kdddk'); put(42, 40, 'kkk')
# skull face
put(7, 40, 'kr'); put(7, 43, 'kr'); put(10, 41, 'kkkk'); put(11, 41, 'w w ')
# helm visor slit with one red eye, breathing holes, crest ridge
put(16, 18, 'kkkkkkkkkkkkk'); put(17, 18, 'kkkkkkkkrrkkk')
put(17, 26, 'rr')
put(21, 24, 'k k k'); put(23, 25, 'k k')
for y in range(9, 16): G[y][22] = 'w' if y < 12 else 'l'
# collar spikes behind the head (red)
for x, y in ((14, 21), (13, 22), (14, 23), (32, 21), (33, 22), (32, 23), (15, 19), (31, 19)):
    G[y][x] = 'r'
# chest: plate seam, gold trim, a skull buckle on the belt
for y in range(27, 45): G[y][24] = 'k'
put(30, 16, 'y'); put(30, 31, 'y')
put(45, 23, 'kwwk'); put(46, 23, 'wkkw'); put(47, 23, 'kwwk')
# pauldron gold rims
for x in range(25, 38): 
    if G[34][x] != '.': G[34][x] = 'y'
for x in range(10, 18):
    if G[34][x] != '.': G[34][x] = 'y'
# robe folds
for y in range(52, 75, 1):
    if G[y][17] != '.': G[y][17] = 'd'
    if G[y][33] != '.': G[y][33] = 'k'
for y in range(50, 76): G[y][25] = 'b'
# cape folds
for y in range(30, 76):
    x = 8 + (y - 30) // 12
    if G[y][x] in 'rb': G[y][x] = 'b'
# ground shadow
for x in range(4, 44):
    if G[79][x] == '.': G[79][x] = '_'
S = [''.join(r) for r in G]
if __name__ == '__main__':
    os.chdir(ROOT); Z = 6
    f = grid(S, W)
    im = Image.new('RGB', (W * Z + 40 + W * 2, H * Z + 20), (74, 110, 60))
    paste(im, f, 10, 10, Z); paste(im, f, W * Z + 30, 10, 2)
    im.save(ROOT + '/out/review/hero/giant1.png')
    # mock-up on a battle frame
    bg = Image.open('/tmp/claude-0/s/789093405263/scratchpad/sq_0.6.png').resize((320, 224), Image.NEAREST)
    paste(bg, f, 6, 118 - H + 1, 1)
    bg.resize((640, 448), Image.NEAREST).save(ROOT + '/out/review/hero/giant1_battle.png')
