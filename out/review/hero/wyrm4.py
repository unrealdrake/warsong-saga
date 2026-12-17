"""Ash Wyrm 108 v4 - built from geometry (bones as lines, body as shapes), then textured like the original
drakes 57/58: small head with a long snout, long thin spined neck, oval body, long tapering tail, thin jointed
legs, a raised bat wing (arm bone + 3 finger bones, membrane between). Ash hide d/l/n, smouldering belly b/r."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from draw import grid
W = H = 24
def line(p, q):
    (x0, y0), (x1, y1) = p, q
    n = max(abs(x1 - x0), abs(y1 - y0)) or 1
    return [(round(x0 + (x1 - x0) * i / n), round(y0 + (y1 - y0) * i / n)) for i in range(n + 1)]
def thick(pts, r):
    out = set()
    for (x, y), w in pts:
        for dx in range(-w // 2 + (w % 2 == 0), w // 2 + 1):
            for dy in range(-w // 2 + (w % 2 == 0), w // 2 + 1):
                if dx * dx + dy * dy <= (w / 2) ** 2 + .3: out.add((x + dx, y + dy))
    return out
def poly(pts):
    """filled polygon (even-odd on pixel centres)"""
    out = set()
    for y in range(H):
        for x in range(W):
            c = False
            for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]):
                if (y0 > y + .5) != (y1 > y + .5) and x + .5 < x0 + (y + .5 - y0) * (x1 - x0) / (y1 - y0): c = not c
            if c: out.add((x, y))
    return out
P = {}
# wing (behind everything): membrane polygon, then bones on top
WR, WT, F1, F2, F3, SH = (8, 3), (3, 0), (0, 5), (1, 9), (5, 11), (12, 11)
P['M'] = poly([SH, WR, WT, (2, 2), F1, (2, 6), F2, (3, 9), F3, (8, 12)])
P['A'] = set(line(SH, WR)) | set(line(WR, WT)) | set(line(WR, F1)) | set(line(WR, F2)) | set(line(WR, F3))
# tail, body, neck, head
P['T'] = thick([((x, y), w) for (x, y), w in zip(line((6, 16), (0, 21)), (3, 3, 2, 2, 1, 1, 1))], 0)
P['B'] = poly([(13, 11), (15, 13), (15, 15), (12, 17), (6, 17), (4, 15), (7, 13), (10, 12)])
P['N'] = thick([((x, y), 3) for x, y in line((17, 7), (14, 11))], 0)
P['Hd'] = poly([(16, 4), (19, 4), (23, 6), (23, 7), (18, 8), (16, 8)])
P['h'] = set(line((17, 4), (14, 2)))
# legs: hind (thigh, shin back-down, foot forward) and fore leg
P['Lh'] = thick([(p, 2) for p in line((8, 16), (6, 19))], 0) | set(line((6, 19), (7, 21))) | {(8, 21), (9, 21)}
P['Lf'] = thick([(p, 2) for p in line((13, 15), (15, 18))], 0) | {(15, 19), (16, 19), (17, 19)}
ORDER = ['M', 'A', 'T', 'Lh', 'B', 'N', 'Hd', 'h', 'Lf']
def build():
    own = {}
    for k in ORDER:
        for p in P[k]:
            if 0 <= p[0] < W and 0 <= p[1] < H: own[p] = k
    g = [['.'] * W for _ in range(H)]
    rank = {k: i for i, k in enumerate(ORDER)}
    for (x, y), k in own.items():
        nb = [own.get((x + dx, y + dy)) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))]
        if any(q and q != k and rank[q] > rank[k] and not (k == 'M' and q == 'A') for q in nb) and k not in 'h':
            g[y][x] = 'k'; continue                                     # separator on the back part
        up, dn, lf = own.get((x, y - 1)), own.get((x, y + 1)), own.get((x - 1, y))
        if k == 'M': c = 'd' if (x + 2 * y) % 5 == 0 else 'n'          # membrane, faint veins
        elif k == 'A': c = 'l'
        elif k == 'h': c = 'l'
        elif k in ('Lh', 'Lf'): c = 'l' if lf != k else ('n' if dn != k else 'd')
        else:
            if up != k: c = 'l'                                           # lit top edge
            elif dn != k and k in ('B', 'N'): c = 'r' if (x % 2) else 'b' # smouldering belly plates
            elif dn != k: c = 'n'
            elif (x + y) % 3 == 0: c = 'n'                                # scale texture
            elif (x * 2 + y) % 5 == 0: c = 'l'
            else: c = 'd'
        g[y][x] = c
    # head details: eye, jaw line, teeth, nostril
    for x in range(18, 23): g[7][x] = 'k'
    g[5][19] = 'r'; g[8][20] = 'w'; g[6][22] = 'k'
    return [''.join(r) for r in g]
S = build()
NUM = grid(S, 24)
if __name__ == '__main__':
    for i, r in enumerate(S): print('%2d %s' % (i, r))
