"""Revenant 104 v13, step 3: colour over the part map giant13.PARTS (sprite-sanity skill).
Black armour with a blue rim, 3 tones per part, light from the upper left, a 1px black line between parts
(on the part that is behind) and around the silhouette (inside the frame, no extra outline).
The staff skull and the flame are copied from the approved giant11."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import giant13, giant11
import giant13 as P13
from giant13 import PARTS, ORDER, W, H
from giant_poses import SKULL
from draw import grid, M
G11 = grid(giant11.S, 48)
L11 = {v: k for k, v in M.items() if v > 0}
RANK = {}
for i, (c, _) in enumerate(ORDER): RANK.setdefault(c, i)
# tones per part: (glint, light, mid, shadow); None = no glint
ARM = ('l', 'd', 'd', 'n')                       # black armour: grey light, navy mid, black shadow; blue rims later
TONE = dict(h=ARM, t=ARM, n=(None, 'd', 'n', 'k'), L=ARM, R=ARM, a=ARM, b=ARM, e=ARM, f=ARM, g=ARM, o=('w', 'w', 'w', 'l'), K=(None, 'd', 'd', 'n'),
            r=(None, 'd', 'n', 'n'), T=(None, 'r', 'r', 'b'), B=(None, 'b', 'b', 'b'), l=('l', 'd', 'd', 'n'),
            S=(None, 'l', 'd', 'd'))
def at(x, y): return PARTS[y][x] if 0 <= x < W and 0 <= y < H else '.'
def span(c, y, x):                                # the contiguous run of this part around x (both horns, both
    x0 = x1 = x                                    # cloak halves are shaded each on its own)
    while x0 > 0 and PARTS[y][x0 - 1] == c: x0 -= 1
    while x1 < W - 1 and PARTS[y][x1 + 1] == c: x1 += 1
    return x0, x1
def separator(x, y):
    c = at(x, y)
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        o = at(x + dx, y + dy)
        if o == '.': return True
        if o != c and RANK[o] > RANK[c]: return True
    return False
def build():
    g = [['.'] * W for _ in range(H)]
    for y in range(H):
        for x in range(W):
            c = PARTS[y][x]
            if c == '.': continue
            if separator(x, y): g[y][x] = 'k'; continue
            gl, hi, mid, lo = TONE.get(c, (None, 'd', 'd', 'k'))
            x0, x1 = span(c, y, x); u = (x - x0) / max(1, x1 - x0)
            col = hi if u < 0.3 else (mid if u < 0.72 else lo)
            if gl and at(x, y - 1) != c and u < 0.5: col = gl
            elif c in 'LR' and (at(x, y + 1) != c or separator(x, y + 1)):
                col = 'u'                                   # the blue rim along the lower edge of each plate
            g[y][x] = col
    details(g)
    for y in range(H):                            # the approved flame and staff skull, as they were
        for x in range(W):
            if y <= 11 and x <= 10 and giant11.S[y][x] in 'pmw': g[y][x] = giant11.S[y][x]
    for y in range(H):
        for x in range(W):
            if y <= 11 and x <= 11 and g[y][x] not in 'pmw' and PARTS[y][x] == '.' and any(
                    0 <= y + dy <= 11 and 0 <= x + dx <= 10 and giant11.S[y + dy][x + dx] in 'pmw'
                    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                g[y][x] = 'k'                     # the flame's own outline (its right edge included)
    for y in range(H):                            # a black line between the flame and the gauntlet holding it
        for x in range(13):
            if PARTS[y][x] in 'fa' and g[y][x] not in 'pmwk' and any(
                    0 <= y + dy < H and 0 <= x + dx < W and g[y + dy][x + dx] in 'pmw' for dx, dy in ((1, 0), (-1, 0), (0, -1))):
                g[y][x] = 'k'
    if any('Z' in r for r in PARTS):
        for (x, y) in SKULL:
            if y <= 12 and G11[y][x]: g[y][x] = L11.get(G11[y][x], '.')
    tidy(g)
    return [''.join(r) for r in g]
def put(g, x, y, s):
    for i, ch in enumerate(s):
        if ch != ' ' and 0 <= x + i < W: g[y][x + i] = ch
def details(g):
    # helmet: a gold crown, a black visor slit with two red eyes, a nose guard
    # 2026-12-13 (user: variant B): a gold crown instead of the blue brow band - he is the Pale King
    for x in range(21, 27): g[10][x] = 'y'
    g[10][26] = 'b'                                                    # the shaded end of the band
    for x in (21, 23, 24): g[9][x] = 'y'
    g[9][26] = 'b'
    g[8][23] = g[8][24] = 'y'                                          # the middle prong is taller
    for x in range(20, 28): g[12][x] = 'k'; g[13][x] = 'k' if x in (20, 27) else g[13][x]
    g[12][21] = g[12][22] = 'r'; g[12][25] = g[12][26] = 'r'           # the eyes burn in the visor slit
    for y in range(11, 16): g[y][23] = 'n'; g[y][24] = 'k'             # nose guard
    # breastplate: a lit central ridge, the pectoral line, three abdomen lames
    for y in range(23, 28): g[y][23] = 'l'
    for x in range(18, 30):                                  # pectoral line and one abdomen plate (rimmed)
        if g[29][x] != 'k':
            g[29][x] = 'k'
        if g[36][x] != 'k': g[36][x] = 'k'
    # pauldrons: a blue rim at the bottom, one gold rivet each
    # belt: gold buckle in the middle
    put(g, 21, 44, 'kyyyyk'); put(g, 21, 45, 'kybbyk')
    # tabard: gold edges and a crown-like emblem
    for y in range(48, 75):
        for x in range(W):
            if PARTS[y][x] == 'T' and g[y][x] != 'k' and (at(x - 1, y) != 'T' or at(x + 1, y) != 'T'):
                g[y][x] = 'y'
    for j, r in enumerate(['y  y  y', 'yy y yy', 'yyyyyyy', ' yyyyy ', ' ybbby ', '  yyy  ']):
        put(g, 20, 51 + j, r)
    # cloak: the red lining shows along the inner edges, folds as black lines
    for y in range(28, 79):
        for x in range(W):
            if PARTS[y][x] == 'K' and g[y][x] != 'k':
                inner = at(x + 1, y) in 'rTlB' or at(x - 1, y) in 'rTlB' or at(x + 2, y) in 'rT' or at(x - 2, y) in 'rT'
                if inner: g[y][x] = 'r'
                if inner and (at(x + 1, y) in 'rTlB' or at(x - 1, y) in 'rTlB') and y > 34: g[y][x] = 'b'
    for x0, y0, y1 in ((4, 38, 78), (8, 44, 78), (12, 50, 78), (36, 40, 78)):
        for y in range(y0, y1):
            if at(x0, y) == 'K' and g[y][x0] not in 'rbk':
                g[y][x0] = 'k'
                if at(x0 + 1, y) == 'K' and g[y][x0 + 1] not in 'rbk': g[y][x0 + 1] = 'l'
    # lames: plates of pauldrons, arms and the armoured skirt, each with a blue rim above its seam
    def lame(c, yy):
        for x in range(W):
            if PARTS[yy][x] == c and g[yy][x] != 'k' and not separator(x, yy):
                g[yy][x] = 'k'
                if c in 'LR' and PARTS[yy - 1][x] == c and g[yy - 1][x] not in 'k': g[yy - 1][x] = 'u'
    for j, r in enumerate(['kkkkkkkk', 'kcuuuunk', 'kunununk', 'knnnnnnk']):   # the gauntlet clutching the flame
        for i, ch in enumerate(r): g[12 + j][2 + i] = ch
    for c, ys in (('L', ()), ('R', ()), ('b', ()), ('e', ()), ('a', (17, 21)), ('r', (52, 58, 64, 70)),
                  ('n', ())):
        for yy in ys: lame(c, yy)
    g[21][11] = 'y'; g[21][35] = 'y'
    # cloak: the drape under the pauldrons, more folds
    for x0, y0, y1 in ((6, 31, 40), (34, 33, 44), (43, 60, 78)):
        for y in range(y0, y1):
            if at(x0, y) == 'K' and g[y][x0] not in 'rbk':
                g[y][x0] = 'k'
                if at(x0 + 1, y) == 'K' and g[y][x0 + 1] not in 'rbk': g[y][x0 + 1] = 'l'
    # staff: gold rings under the skull and below the hand
    for yy in (14, 50, 66):
        for x in range(41, 45):
            if g[yy][x] != 'k' and PARTS[yy][x] == 'S': g[yy][x] = 'y'
    # near gauntlet: knuckles over the shaft
    if PARTS[38][40] == 'g':
        for j, r in enumerate(['kcuuunk', 'kununuk', 'knnnnnk']):      # the gauntlet around the shaft
            for i, ch in enumerate(r): g[37 + j][39 + i] = ch
def tidy(g):
    for x in (15, 32):                            # horn tips end in bone, with a 1px black point
        if g[1][x] == 'k' and g[2][x] in 'wld': g[1][x] = g[2][x]
    for a, b in ((16, 15), (31, 32)):            # the black point sits right on top of the tip, not beside it
        if g[0][a] == 'k': g[0][a] = '.'; g[0][b] = 'k'
    for y in (4, 5):                              # the notch between the flame tongues: a 1px line, not a 2x2 black block
        if g[y][6] == 'k' and g[y][7] == 'k': g[y][7] = 'p'
    for (x, y) in ((16, 19), (31, 19)):           # polygon corners poking above the pauldrons
        if g[y][x] == 'k': g[y][x] = '.'
S = build()
def colour(parts, order):
    """the same painting over another part map (the attack poses)"""
    global PARTS, RANK
    keep = PARTS, RANK
    PARTS = parts; RANK = {}
    for i, (c, _) in enumerate(order): RANK.setdefault(c, i)
    try: return build()
    finally: PARTS, RANK = keep
if __name__ == '__main__':
    from PIL import Image
    from draw import paste
    Z = 6
    num = [[M[c] if M[c] > 0 else 0 for c in r] for r in S]
    im = Image.new('RGB', (W * Z + 30 + W * 2 + 20 + W * 2, H * Z), (150, 120, 70))
    paste(im, [r[::-1] for r in num], 0, 0, Z)
    paste(im, [r[::-1] for r in num], W * Z + 30, H * Z - H * 2, 2)
    paste(im, [r[::-1] for r in G11], W * Z + 30 + W * 2 + 20, H * Z - H * 2, 2)
    im.save(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'giant13.png'))
NUM = [[M[c] if M[c] > 0 else 0 for c in r] for r in S]      # as drawn: the outline is already inside, no auto-outline
