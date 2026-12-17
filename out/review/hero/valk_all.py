import sys, os; sys.path.insert(0, '.'); _H = os.getcwd()
sys.path[:0] = ['../spr', '../../../tools', '../../../saga']
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()):
    import valk6, orig, drag_all
os.chdir(_H)
from draw import *
from PIL import Image, ImageDraw
L = '.ldsbcuyrgGmpnkw'
# Valkyrie 109 (Vesna) - all frames. Main = valk6 variant M (approved): Tiberon's helm (orig 22) with a small
# wing, blonde braid, blue shoulders, long lance across the dark boss dragon (orig 59, 2 greys + black).
W1 = valk6.G
def ed(rows): return [list(r) for r in rows]
def st(G): return [''.join(r) for r in G]
def dark(F):
    """same recolour as the main frame: white -> white on the lit edge else grey, grey -> dark grey"""
    S = [''.join(L[v] for v in r) for r in F]; G = ed(S)
    for y in range(len(S)):
        for x in range(len(S[0])):
            c = S[y][x]; lit = (y > 0 and S[y-1][x] == 'k') or (x > 0 and S[y][x-1] == 'k')
            if c == 'w': G[y][x] = 'w' if lit else 'l'
            elif c == 'l': G[y][x] = 'd'
            elif c == 'd': G[y][x] = 'd'
    return G
O59 = orig.frames(orig.tiles(59))
# walk2: rider, head and lance as walk1; the dragon's body and legs from the original walk2 (the other step)
G = ed(W1); D2 = dark(O59[1])
for y in range(10, 16): G[y] = D2[y][:]
W2 = st(G)
# battle stand = main frame
STAND = W1
# attack: the lance thrusts - point white-hot with sparks above and below it, the dragon's claws raised one row
G = ed(W1)
G[8][12:16] = list('wwww'); G[7][14] = '*'; G[9][14] = '*'; G[7][12] = '+'; G[9][12] = '+'
for y in range(11, 16):
    G[y-1][9:15] = G[y][9:15]
G[15][9:15] = list('......')
ATK = st(G)
# fallen: the dragon lies on its belly, its head (walk1 rows 1-6, cols 8-15: crest, red eye, snout) low at the
# right; body a low dark hump with the folded wing; Vesna slumped forward on its back (Tiberon's helm, braid, blue
# shoulder) - low, part of the pile; her lance dropped on the ground in front, across the frame
G = [list('.' * 16) for _ in range(16)]
for y in range(1, 7):
    for x in range(8, 16): G[y + 6][x] = W1[y][x]
BODY = {
7:  "...........",
8:  "....kkkkk..",
9:  "..kkdddddk.",
10: ".kdwwddddk.",
11: "kdwddlddddk",
12: "kddddllddd.",
}
for y, r in BODY.items():
    for x, c in enumerate(r):
        if c != '.' and (G[y][x] == '.' or x < 9): G[y][x] = c
T = [''.join(L[v] for v in r) for r in orig.frames(orig.tiles(22))[0]]
for y in range(0, 5):                                 # her helm and face on the dragon's back
    for x in range(0, 9):
        if T[y][x] != '.': G[y + 5][x] = T[y][x]
G[5][1] = 'l'; G[5][7] = 'l'; G[5][8] = 'w'
G[9][1] = 'y'; G[10][1] = 'y'; G[10][2] = 'c'; G[10][3] = 'u'; G[10][4] = 'c'; G[11][1] = 'b'
for x in range(16):                                   # black line between the pile and the lance on the ground
    G[13][x] = 'k' if G[12][x] != '.' else G[13][x]
drag_all.lance(G, 14, 16)
for x in range(16):
    if G[13][x] == 'k' and G[12][x] == '.': G[13][x] = '.'
G[15] = list('.' * 16)
for x in range(16):
    G[15][x] = 'k' if G[14][x] != '.' else '.'
FALL = st(G)
# projectile: a blue lightning bolt from the boss dragon (its crest's colours) - white core, light blue glow,
# blue edge, zigzag, no outline (like the original projectiles)
PROJ_R = [
    "..........c.....",
    "....c....cwc....",
    "...cwc..cwuwc...",
    "ucwwuwccwu.uwc..",
    ".u.c..uwwc...cww",
    "......cwu.....c.",
    ".......c........",
    "................",
]
M2 = dict(zip(L, range(16)))
PROJ = [[M2[c] for c in r] for r in PROJ_R]
SMALL = [grid(W1, 16), grid(W2, 16)]
BATTLE = [grid(STAND, 16), grid(ATK, 16), grid(FALL, 16)]
if __name__ == '__main__':
    for n, g in (('W2', W2), ('ATK', ATK), ('FALL', FALL)): print(n); print('\n'.join(g))
    os.chdir(ROOT)
    of = O59
    Z = 10
    rows = [[(of[0], 'orig 59 walk1'), (of[1], 'walk2'), (of[2], 'proj')],
            [(SMALL[0], 'walk1'), (SMALL[1], 'walk2'), (BATTLE[0], 'battle stand'), (BATTLE[1], 'attack'), (BATTLE[2], 'fallen'), (PROJ, 'proj')]]
    im = Image.new('RGB', (6*(16*Z+12) + 6*40, 2*(16*Z+24)), (74,110,60)); d = ImageDraw.Draw(im)
    for j, row in enumerate(rows):
        for i, (f, t) in enumerate(row):
            y = j*(16*Z+24) + 16
            paste(im, f, i*(16*Z+12), y, Z); d.text((i*(16*Z+12)+2, y-14), t, fill=(255,255,255)); paste(im, f, 6*(16*Z+12) + i*40, y, 2)
    im.save(ROOT + '/out/review/hero/valk_sheet.png')
