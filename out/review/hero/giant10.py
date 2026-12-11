import sys, os; sys.path.insert(0, '.')
from draw import *
from PIL import Image, ImageDraw
import giant8, giant9, giant7base
# Revenant 104 giant v10: blacker, less red. From v8 (grey):
#  armour/robe/staff: white glint -> blue rim (u), lit grey next to a glint -> navy sheen (n), other lit grey -> dark grey,
#  shade -> black; cloth pleats dark grey / black. Cape and collar black (dark grey lit side, black folds) with the red
#  lining showing only along the inner edge and at the ragged hem; the tabard stays red as the one accent.
W, H = 48, 80
SRC = giant8.S; OWN = giant7base.OWN; KEEP = giant9.KEEP
G = [list(r) for r in SRC]
def near_w(x, y):
    return any(0 <= x - a < W and 0 <= y - b < H and SRC[y - b][x - a] == 'w' and (x - a, y - b) not in KEEP
               for a in range(0, 3) for b in range(0, 3) if a + b)
for y in range(H):
    for x in range(W):
        o = OWN[y][x]; c = SRC[y][x]
        if (x, y) in KEEP: continue
        if o in ('cape', 'collar') and c in 'rb':
            G[y][x] = 'd' if c == 'r' else 'k'
            continue
        if c not in 'wld': continue
        if c == 'w': G[y][x] = 'u'
        elif c == 'l': G[y][x] = 'n' if near_w(x, y) else 'd'
        else: G[y][x] = 'k'
# robe pleats: dark grey / black, with a navy step on the lit side so they read as cloth
for y in range(47, 77):
    for x in range(W):
        if OWN[y][x] == 'robe' and SRC[y][x] == 'l': G[y][x] = 'n'
# red lining: the inner (right) edge of the cape and the hem tips, the inside of the collar
for y in range(36, H):
    xs = [x for x in range(W) if OWN[y][x] == 'cape' and SRC[y][x] != 'k']
    if xs:
        edge = [x for x in xs if x + 1 < W and OWN[y][x + 1] not in ('cape', None)]
        r = edge[-1] if edge else xs[-1]
        for x in (r, r - 1):
            if OWN[y][x] == 'cape' and SRC[y][x] != 'k': G[y][x] = 'r'
        G[y][r - 2] = 'b' if OWN[y][r - 2] == 'cape' and SRC[y][r - 2] != 'k' else G[y][r - 2]
    for x in xs:
        if y >= 76: G[y][x] = 'r'
for y in range(12, 29):
    for x in range(W):
        if OWN[y][x] == 'collar' and SRC[y][x] == 'b': G[y][x] = 'r'
# blue sparks on the top-left corners of the plates
for y in range(1, H):
    for x in range(1, W):
        if (x, y) not in KEEP and SRC[y][x] == 'w' and SRC[y - 1][x] in '.k' and SRC[y][x - 1] in '.k': G[y][x] = 'c'
S = [''.join(r) for r in G]
if __name__ == '__main__':
    os.chdir(ROOT); Z = 6
    f = grid(S, W)
    im = Image.new('RGB', (W * Z + 40 + W * 2, H * Z + 20), (74, 110, 60))
    paste(im, f, 10, 10, Z); paste(im, f, W * Z + 30, 10, 2)
    im.save(ROOT + '/out/review/hero/giant10.png')
    bg = Image.open('/tmp/claude-0/s/789093405263/scratchpad/sq_0.6.png').resize((320, 224), Image.NEAREST)
    paste(bg, f, 6, 118 - H + 1, 1)
    bg.resize((640, 448), Image.NEAREST).save(ROOT + '/out/review/hero/giant10_battle.png')
