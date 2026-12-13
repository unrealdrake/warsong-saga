"""Revenant 104 v13: the giant rebuilt from a part map (sprite-sanity skill), not patched from giant11.
Step 1 (this file): PARTS - one letter per part, painted back to front from polygons; proportions checked before
any colour. Kept from the approved art: the staff skull and the flame (copied from giant11 later).
Frontal sorcerer-lord, 48x80: the near arm (right) holds the staff at his side, the far arm (left) is raised with
the flame. Light from the upper left."""
import sys, os
from PIL import Image, ImageDraw
W, H = 48, 80
ORDER = []          # (letter, polygon) painted in order, later ones in front
def part(c, *polys):
    for p in polys: ORDER.append((c, p))
# back to front
part('K', [(6, 25), (16, 29), (17, 47), (17, 77), (12, 79), (2, 79), (0, 72), (2, 52), (3, 36)],        # cloak, far side
          [(31, 29), (40, 28), (42, 38), (42, 52), (44, 70), (47, 79), (31, 79), (30, 77), (30, 47)])    # cloak, near side
part('r', [(16, 46), (31, 46), (33, 77), (14, 77)])                          # armoured skirt
part('l', [(15, 75), (21, 75), (21, 79), (14, 79)], [(26, 75), (32, 75), (33, 79), (26, 79)])   # boots
part('T', [(19, 47), (28, 47), (29, 75), (18, 75)])                          # red tabard
part('t', [(16, 21), (31, 21), (31, 31), (29, 44), (18, 44), (16, 31)])      # breastplate + abdomen
part('B', [(17, 43), (30, 43), (30, 46), (17, 46)])                          # belt
part('n', [(20, 17), (27, 17), (28, 21), (19, 21)])                          # gorget (neck)
part('a', [(3, 16), (8, 16), (11, 24), (6, 24)])                             # far forearm, raised
part('f', [(2, 12), (9, 12), (9, 16), (2, 16)])                              # far hand (holds the flame)
part('L', [(8, 20), (16, 19), (18, 22), (18, 28), (14, 31), (8, 30), (5, 26), (5, 22)])     # far pauldron
part('h', [(20, 6), (27, 6), (28, 8), (28, 15), (26, 17), (21, 17), (19, 15), (19, 8)])    # helmet
part('o', [(19, 8), (19, 11), (16, 9), (14, 5), (14, 1), (16, 0), (16, 4), (18, 6)],        # horns
          [(28, 8), (28, 11), (31, 9), (33, 5), (33, 1), (31, 0), (31, 4), (29, 6)])
part('b', [(33, 29), (39, 29), (39, 37), (33, 37)])                          # near upper arm
part('e', [(33, 36), (39, 35), (41, 37), (41, 42), (35, 42), (33, 40)])      # near forearm
part('R', [(31, 19), (39, 20), (41, 22), (41, 26), (39, 30), (33, 31), (29, 28), (29, 22)])  # near pauldron
part('S', [(41, 13), (44, 13), (44, 79), (41, 79)])                          # staff shaft
part('g', [(39, 37), (45, 37), (45, 40), (39, 40)])                          # near hand on the staff
part('Z', [(37, 0), (47, 0), (47, 12), (37, 12)])                            # skull on the staff
part('F', [(0, 0), (11, 0), (11, 8), (0, 8)])                                # flame
def build(order=None):
    order = order or ORDER
    im = Image.new('L', (W, H), 0); d = ImageDraw.Draw(im)
    for i, (c, p) in enumerate(order): d.polygon(p, fill=i + 1)
    px = im.load()
    rows = [[order[px[x, y] - 1][0] if px[x, y] else '.' for x in range(W)] for y in range(H)]
    import giant11
    from giant_poses import SKULL
    for y in range(13):                           # flame and skull: their real pixels, not the placeholder boxes
        for x in range(W):
            if x <= 10 and y <= 11 and giant11.S[y][x] in 'pmw': rows[y][x] = 'F'
            elif rows[y][x] == 'F': rows[y][x] = '.'
            if rows[y][x] == 'Z': rows[y][x] = 'Z' if ((x, y) in SKULL and giant11.S[y][x] != '.') else '.'
    for y in range(13):                           # the black outline around them belongs to them too
        for x in range(W):
            if rows[y][x] == '.':
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    u, v = x + dx, y + dy
                    if 0 <= u < W and 0 <= v < 13 and rows[v][u] in 'FZ' and not (giant11.S[v][u] == '.'):
                        rows[y][x] = '.'
    return [''.join(r) for r in rows]
PARTS = build()
# the finale pose: the near arm goes up out of the pauldron, the staff (a separate sprite) is thrown up into the fist
ORDER_RAISED = []
for c, p in ORDER:
    if c in 'begSZ': continue
    if c == 'R': ORDER_RAISED.append(('e', [(35, 8), (40, 8), (40, 22), (35, 22)]))
    ORDER_RAISED.append((c, p))
PARTS_RAISED = build(ORDER_RAISED)
NAMES = dict(K='плащ', r='юбка доспеха', l='сапоги', T='табард', t='торс', B='пояс', n='горжет', a='дальнее предплечье',
             f='дальняя кисть', L='дальний наплечник', h='шлем', o='рога', b='ближнее плечо', e='ближнее предплечье',
             R='ближний наплечник', S='посох', g='кисть на посохе', Z='череп', F='пламя')
FLAT = dict(K=(70, 70, 80), r=(95, 95, 105), l=(40, 40, 40), T=(200, 30, 30), t=(120, 120, 135), B=(200, 160, 40),
            n=(60, 80, 160), a=(80, 110, 200), f=(150, 170, 230), L=(40, 70, 190), h=(30, 50, 140), o=(220, 220, 220),
            b=(110, 140, 220), e=(80, 110, 200), R=(40, 70, 190), S=(150, 110, 60), g=(150, 170, 230), Z=(240, 240, 240),
            F=(230, 60, 230))
if __name__ == '__main__':
    Z = 8
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'giant13_parts.png')
    im = Image.new('RGB', (W * Z * 2 + 40 + 220, H * Z), (150, 120, 70))
    for y, r in enumerate(PARTS):
        for x, c in enumerate(r):
            if c != '.':
                xx = W - 1 - x                           # as in the game (mirrored, faces left)
                im.paste(FLAT[c], (xx * Z, y * Z, xx * Z + Z, y * Z + Z))
                im.paste(FLAT[c], (W * Z + 40 + xx * 2, H * Z - 160 + y * 2, W * Z + 40 + xx * 2 + 2, H * Z - 160 + y * 2 + 2))
    rank = {}
    for i, (c, _) in enumerate(ORDER): rank.setdefault(c, i)
    def black(x, y):                                   # the back part gets the 1px line; the outside gets the outline
        c = PARTS[y][x]
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            u, v = x + dx, y + dy
            if not (0 <= u < W and 0 <= v < H): continue
            o = PARTS[v][u]
            if c == '.' and o != '.': return True
            if c != '.' and o != '.' and o != c and rank[o] > rank[c]: return True
        return False
    for y in range(H):
        for x in range(W):
            if black(x, y):
                xx = W - 1 - x
                im.paste((0, 0, 0), (xx * Z, y * Z, xx * Z + Z, y * Z + Z))
                im.paste((0, 0, 0), (W * Z + 40 + xx * 2, H * Z - 160 + y * 2, W * Z + 40 + xx * 2 + 2, H * Z - 160 + y * 2 + 2))
    im.save(out); print(out)
    widths = {}
    for c in NAMES:
        rows = [r.count(c) for r in PARTS if c in r]
        ys = [y for y, r in enumerate(PARTS) if c in r]
        if rows: widths[c] = (max(rows), ys[0], ys[-1])
    for c, (w, y0, y1) in widths.items(): print(f'{c} {NAMES[c]:20s} ширина {w:2d}  строки {y0}-{y1}')
