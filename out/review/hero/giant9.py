import sys, os; sys.path.insert(0, '.')
from draw import *
from PIL import Image
import giant8, giant7base
# Revenant 104 giant v9: v8 with the armour, robe and staff in blue-black: steel w/l/d -> u lit (c sparks) / n mid / k shade,
# black lines stay. Bone (horns, skull, pauldron spikes), the flame, the red eyes, red cape/tabard and gold are kept.
W, H = 48, 80
G = [list(r) for r in giant8.S]
KEEP = set()
for y in range(H):
    for x in range(W):
        if giant7base.OWN[y][x] in ('horn1', 'horn2', 'skull', 'sh1', 'sh2'): KEEP.add((x, y))
for y in range(0, 14):
    for x in range(0, 14): KEEP.add((x, y))                       # the flame
for x, y, rows in ((10, 21, [' l', 'ld', 'ldk']), (35, 17, ['  w ', ' wl ', ' wld', 'kwld', 'kwldk'])):
    for j, r in enumerate(rows):
        for i, c in enumerate(r):
            if c != ' ': KEEP.add((x + i, y + j))                 # bone spikes
for y in range(0, 13):
    for x in range(36, 48): KEEP.add((x, y))                      # skull top incl. its horns
# armour: white glint -> blue, lit grey -> navy, shade -> black (a navy step kept next to the light);
# robe and sleeve cloth: lit -> blue, mid -> navy so the pleats are navy/black, not a black slab
SRC = [r[:] for r in G]
CLOTH = ('robe', 'sleeve')
for y in range(H):
    for x in range(W):
        if (x, y) in KEEP or SRC[y][x] not in 'wld': continue
        c = SRC[y][x]
        if giant7base.OWN[y][x] in CLOTH and y > 35: G[y][x] = {'w': 'u', 'l': 'u', 'd': 'n'}[c]
        elif c == 'w': G[y][x] = 'u'
        elif c == 'l': G[y][x] = 'n'
        else: G[y][x] = 'n' if x > 0 and SRC[y][x - 1] == 'l' else 'k'
# volume: lit grey next to a white glint (within 2 px left/up) becomes blue, so plates keep 3 tones u/n/k
for y in range(H):
    for x in range(W):
        if (x, y) in KEEP or SRC[y][x] != 'l' or giant7base.OWN[y][x] in CLOTH and y > 35: continue
        near = any(0 <= x - a < W and 0 <= y - b < H and SRC[y - b][x - a] == 'w' and (x - a, y - b) not in KEEP
                   for a in range(0, 3) for b in range(0, 3) if a + b)
        if near: G[y][x] = 'u'
# keep a few light-blue sparks on the brightest edges (top-left glints)
for y in range(H):
    for x in range(W):
        if (x, y) not in KEEP and SRC[y][x] == 'w' and y > 0 and SRC[y - 1][x] in '.k' and x > 0 and SRC[y][x - 1] in '.k':
            G[y][x] = 'c'
S = [''.join(r) for r in G]
if __name__ == '__main__':
    os.chdir(ROOT); Z = 6
    f = grid(S, W)
    im = Image.new('RGB', (W * Z + 40 + W * 2, H * Z + 20), (74, 110, 60))
    paste(im, f, 10, 10, Z); paste(im, f, W * Z + 30, 10, 2)
    im.save(ROOT + '/out/review/hero/giant9.png')
    bg = Image.open('/tmp/claude-0/s/789093405263/scratchpad/sq_0.6.png').resize((320, 224), Image.NEAREST)
    paste(bg, f, 6, 118 - H + 1, 1)
    bg.resize((640, 448), Image.NEAREST).save(ROOT + '/out/review/hero/giant9_battle.png')
