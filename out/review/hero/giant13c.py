"""Revenant 104 v13, step 3: colour over the part map giant13.PARTS (sprite-sanity skill).
Black armour with a blue rim, 3 tones per part, light from the upper left, a 1px black line between parts
(on the part that is behind) and around the silhouette (inside the frame, no extra outline).
The staff skull and the flame are copied from the approved giant11."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import giant13, giant11
from giant13 import PARTS, ORDER, W, H
from giant_poses import SKULL
from draw import grid, M
G11 = grid(giant11.S, 48)
L11 = {v: k for k, v in M.items() if v > 0}
RANK = {}
for i, (c, _) in enumerate(ORDER): RANK.setdefault(c, i)
# tones per part: (glint, light, mid, shadow); None = no glint
ARM = ('l', 'd', 'd', 'n')                       # black armour: grey light, navy mid, black shadow; blue rims later
TONE = dict(h=ARM, t=ARM, n=(None, 'd', 'n', 'k'), L=ARM, R=ARM, a=ARM, b=ARM, e=ARM, f=ARM, g=ARM, o=('w', 'w', 'l', 'd'), K=(None, 'd', 'd', 'n'),
            r=(None, 'd', 'n', 'n'), T=(None, 'r', 'r', 'b'), B=(None, 'b', 'b', 'b'), l=(None, 'd', 'k', 'k'),
            S=(None, 'l', 'd', 'd'))
def at(x, y): return PARTS[y][x] if 0 <= x < W and 0 <= y < H else '.'
def span(c, y):
    xs = [x for x in range(W) if PARTS[y][x] == c]
    return (xs[0], xs[-1]) if xs else (0, 0)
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
            x0, x1 = span(c, y); u = (x - x0) / max(1, x1 - x0)
            col = hi if u < 0.3 else (mid if u < 0.72 else lo)
            if gl and at(x, y - 1) != c and u < 0.5: col = gl
            elif c in 'hLRtabefgn' and (at(x, y + 1) != c or separator(x, y + 1)):
                col = 'u'                                   # the blue rim along the lower edge of each plate
            g[y][x] = col
    details(g)
    for y in range(H):                            # the approved flame and staff skull, as they were
        for x in range(W):
            if y <= 11 and x <= 10 and giant11.S[y][x] in 'pmw': g[y][x] = giant11.S[y][x]
    for y in range(H):
        for x in range(W):
            if y <= 11 and x <= 12 and g[y][x] not in 'pmw' and PARTS[y][x] == '.' and any(
                    0 <= y + dy < H and 0 <= x + dx <= 12 and giant11.S[y + dy][x + dx] in 'pmw'
                    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))) and G11[y][x] == 14:
                g[y][x] = 'k'
    for y in range(H):                            # a black line between the flame and the gauntlet holding it
        for x in range(13):
            if PARTS[y][x] in 'fa' and g[y][x] not in 'pmwk' and any(
                    0 <= y + dy < H and 0 <= x + dx < W and g[y + dy][x + dx] in 'pmw' for dx, dy in ((1, 0), (-1, 0), (0, -1))):
                g[y][x] = 'k'
    for (x, y) in SKULL:
        if y <= 12 and G11[y][x]: g[y][x] = L11.get(G11[y][x], '.')
    return [''.join(r) for r in g]
def put(g, x, y, s):
    for i, ch in enumerate(s):
        if ch != ' ' and 0 <= x + i < W: g[y][x + i] = ch
def details(g):
    # helmet: a black visor slit with two red eyes, a blue crest ridge down the middle
    for x in range(20, 28): g[10][x] = 'u' if g[10][x] != 'k' else 'k'      # blue brow band
    for x in range(20, 28): g[12][x] = 'k'; g[13][x] = 'k' if x in (20, 27) else g[13][x]
    g[12][21] = g[12][22] = 'r'; g[12][25] = g[12][26] = 'r'           # the eyes burn in the visor slit
    for y in range(11, 16): g[y][23] = 'n'; g[y][24] = 'k'             # nose guard
    # gorget lames
    for x in range(20, 28): g[19][x] = 'k'
    # breastplate: a lit central ridge, the pectoral line, three abdomen lames
    for y in range(23, 28): g[y][23] = 'l'
    for x in range(18, 30):                                  # pectoral line and one abdomen plate (rimmed)
        if g[29][x] != 'k':
            g[29][x] = 'k'
            if at(x - 1, 28) == 't' and at(x + 1, 28) == 't': g[28][x] = 'u'
        if g[36][x] != 'k': g[35][x] = 'u'; g[36][x] = 'k'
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
    for x0, y0, y1 in ((4, 38, 78), (8, 44, 78), (12, 50, 78), (36, 40, 78), (39, 50, 78)):
        for y in range(y0, y1):
            if at(x0, y) == 'K' and g[y][x0] not in 'rbk':
                g[y][x0] = 'k'
                if at(x0 + 1, y) == 'K' and g[y][x0 + 1] not in 'rbk': g[y][x0 + 1] = 'l'
    # lames: plates of pauldrons, arms and the armoured skirt, each with a blue rim above its seam
    def lame(c, yy):
        for x in range(W):
            if PARTS[yy][x] == c and g[yy][x] != 'k' and not separator(x, yy):
                g[yy][x] = 'k'
                if PARTS[yy - 1][x] == c and g[yy - 1][x] not in 'k': g[yy - 1][x] = 'u'
    for j, r in enumerate(['kkkkkkkk', 'kckckckk', 'kunununk', 'knnnnnnk']):   # the gauntlet clutching the flame
        for i, ch in enumerate(r): g[12 + j][2 + i] = ch
    for c, ys in (('L', (25,)), ('R', (25,)), ('b', (33,)), ('e', ()), ('a', (17, 21)), ('r', (52, 58, 64, 70)),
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
            if g[yy][x] != 'k': g[yy][x] = 'y'
    # near gauntlet: knuckles over the shaft
    for j, r in enumerate(['kkkkkkk', 'kluuunk', 'kdkdkdk', 'kdndndk', 'kknnnkk', '.kkkkk.']):
        for i, ch in enumerate(r):
            if ch != '.': g[37 + j][39 + i] = ch
S = build()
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
