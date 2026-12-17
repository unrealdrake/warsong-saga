import sys, os; sys.path.insert(0, '.')
from draw import *
from PIL import Image, ImageDraw
import giant8, giant9, giant7base
# Revenant 104 giant v10: blacker, less red. From v8 (grey):
#  armour/robe/staff: white glint -> blue rim (u), lit grey next to a glint -> navy sheen (n), other lit grey -> dark grey,
#  shade -> black; cloth pleats dark grey / black. Cape and collar black (dark grey lit side, black folds) with the red
#  lining showing only along the inner edge and at the ragged hem; the tabard stays red as the one accent.
W, H = 48, 80
SRC = giant8.S
OWN = [[('over' if (x, y) in giant8.OVER else giant7base.OWN[y][x]) for x in range(W)] for y in range(H)]
SPIKES = {(x, y) for (x, y) in giant9.KEEP if (x, y) in giant8.OVER and SRC[y][x] in 'wld'
          and not (17 <= x <= 33 and 8 <= y <= 25)}
KEEP = {(x, y) for (x, y) in giant9.KEEP if (x, y) not in giant8.OVER} | SPIKES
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
for y in range(36, 77):
    for x in range(W):
        if OWN[y][x] in ('robe', 'sleeve') and (x, y) not in giant8.OVER:
            if SRC[y][x] == 'l': G[y][x] = 'n'
            elif SRC[y][x] == 'd': G[y][x] = 'd'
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
# far pauldron (turned away): a navy sheen on the upper-left of its dome and on the first lame, a blue rim on top
for y in range(24, 35):
    for x in range(7, 22):
        if (x, y) in giant8.OVER and SRC[y][x] == 'l':
            if y == 25 and x < 15: G[y][x] = 'u'
            elif (y <= 27 and x < 16) or (y == 30 and x < 14): G[y][x] = 'n'
# hot white spots: both eyes' near pupil, the chest gem, the skull buckle on the belt
for y in range(H):
    for x in range(W):
        if SRC[y][x] == 'w' and ((19 <= y <= 19 and 28 <= x <= 33) or (38 <= y <= 40 and 20 <= x <= 28)
                                 or (44 <= y <= 46 and 21 <= x <= 26)):
            G[y][x] = 'w'
# tabard: the gold hem on its last row, red above it
for x in range(W):
    if OWN[76][x] == 'tabard': G[76][x] = 'y'
    if OWN[75][x] == 'tabard' and G[75][x] == 'y' and OWN[75][x - 1] == 'tabard' and OWN[75][x + 1] == 'tabard': G[75][x] = 'r'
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
