import sys, os; sys.path.insert(0, '.'); _H = os.getcwd()
sys.path[:0] = ['../spr', '../../../tools', '../../../saga']
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()):
    import orig, valk4, drag_all
os.chdir(_H)
from draw import *
from PIL import Image, ImageDraw
L = '.ldsbcuyrgGmpnkw'
# Valkyrie 109 - user: "pegasus came out weak, maybe a dragon instead, black for example".
# Variants for comparison: pegasus v5 (weak spots fixed) and the ancestor 23 wyvern (body pixel for pixel,
# only recoloured) in black / white (ancestor's own) / blue. Rider = valk4 head (orig 23 head recoloured:
# blonde, winged helm), blue cape behind her, spear with a white-gold point.
def put(g, y, x, t):
    for i, c in enumerate(t):
        if c != ' ': g[y][x+i] = c
# ---- pegasus v5: hind leg bent under the belly instead of a post, cleaner helm wings, spear along the neck
P = [list(r) for r in valk4.G]
for y, r in ((12, "cwwcuk.kdllldk.."), (13, "wwcuk.kdlk..kdlk"), (14, "wcuk.kdk.....kdk"), (15, "cuk..kdd.....kdd")):
    P[y] = list(r)                            # belly; hind leg folded back under the wing, front leg reaching down
put(P, 1, 2, 'l'); put(P, 0, 1, 'w'); put(P, 1, 7, 'l'); put(P, 0, 6, 'w'); put(P, 0, 7, 'k')   # helm wings: white top, grey under
P = [''.join(r) for r in P]
# ---- wyvern variants: orig 23 walk1, rider area (rows 0-6, cols 0-9) = valk4 head, wyvern recoloured
O = [list(''.join(L[v] for v in r)) for r in orig.frames(orig.tiles(23))[0]]
RIDER = lambda y, x: y <= 6 and x <= 9
def wyv(colmap, lit_map=None):
    G = [r[:] for r in O]
    for y in range(7):
        for x in range(10): G[y][x] = valk4.G[y][x]
    S = [r[:] for r in G]
    for y in range(16):
        for x in range(16):
            if RIDER(y, x): continue
            c = S[y][x]
            if c in colmap:
                lit = (y > 0 and S[y-1][x] == 'k') or (x > 0 and S[y][x-1] == 'k')
                G[y][x] = (lit_map or colmap)[c] if lit else colmap[c]
    put(G, 3, 0, 'k'); put(G, 4, 0, 'u'); put(G, 5, 0, 'ku'); put(G, 6, 3, 'uuuuuu')   # blue cape behind her
    put(G, 7, 9, 'kkkkkk'); put(G, 8, 9, 'sbsyww'); put(G, 9, 9, 'kkkkkk')            # spear: shaft + white-gold point
    return [''.join(r) for r in G]
BLACK = wyv({'w': 'd', 'l': 'p', 'd': 'n'}, {'w': 'l', 'l': 'p', 'd': 'n'})
WHITE = wyv({})
BLUE = wyv({'w': 'c', 'l': 'u', 'd': 'n'}, {'w': 'w', 'l': 'u', 'd': 'n'})
VARS = [(P, 'A pegasus v5'), (BLACK, 'B black dragon'), (WHITE, 'C white (ancestor)'), (BLUE, 'D blue dragon')]
if __name__ == '__main__':
    for g, t in VARS: print(t); print('\n'.join(g))
    os.chdir(ROOT)
    fr = [(drag_all.SMALL[0], 'Dragon Lord 99')] + [(grid(g, 16), t) for g, t in VARS]
    Z = 10; n = len(fr)
    im = Image.new('RGB', (n*(16*Z+16), 16*Z+30 + 50), (74,110,60)); d = ImageDraw.Draw(im)
    for i, (f, t) in enumerate(fr):
        paste(im, f, i*(16*Z+16), 24, Z); d.text((i*(16*Z+16)+2, 6), t, fill=(255,255,255))
        paste(im, f, i*(16*Z+16) + 60, 16*Z+36, 2)
    im.save(ROOT + '/out/review/hero/valk5.png')
