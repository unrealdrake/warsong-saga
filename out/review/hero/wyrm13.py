"""Ash Wyrm 108 v13 - user on v12: "like a dog". Rebuilt as a rearing wyvern (not a quadruped): body diagonal and
upright on two crouched heavy legs, long S-neck, wedge head with swept-back horns, huge membrane wings spread above
the back with finger bones, heavy tail curled on the ground. Parts are drawn back to front as shapes; each part gets
a 1 px black edge where it lies over another part, and 3 tones by its own edges (light from the top-left)."""
import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from draw import grid
W = 24
def seg_d(px, py, a, b):
    ax, ay = a; bx, by = b; dx, dy = bx - ax, by - ay
    t = 0 if dx == dy == 0 else max(0, min(1, ((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy)))
    return math.hypot(px - ax - t * dx, py - ay - t * dy), t
def capsule(pts, r0, r1):
    n = len(pts) - 1; m = set()
    for y in range(W):
        for x in range(W):
            for i in range(n):
                d, t = seg_d(x + .5, y + .5, pts[i], pts[i + 1])
                r = r0 + (r1 - r0) * (i + t) / n
                if d <= r: m.add((x, y)); break
    return m
def poly(pts):
    m = set()
    for y in range(W):
        for x in range(W):
            px, py = x + .5, y + .5; c = False
            for i in range(len(pts)):
                (x1, y1), (x2, y2) = pts[i], pts[i - 1]
                if (y1 > py) != (y2 > py) and px < (x2 - x1) * (py - y1) / (y2 - y1) + x1: c = not c
            if c: m.add((x, y))
    return m
def line(a, b):
    (x0, y0), (x1, y1) = a, b; n = int(max(abs(x1 - x0), abs(y1 - y0))) + 1
    return {(int(x0 + (x1 - x0) * i / n), int(y0 + (y1 - y0) * i / n)) for i in range(n + 1)}
# materials: light, mid, shade
MAT = {'hide': 'ldn', 'belly': 'yrb', 'mem': 'rbb', 'far': 'nnn', 'bone': 'lll', 'horn': 'wll', 'dark': 'dnn'}
def build(P):
    """P: list of (name, mask, material, edge) back to front. Tone: top edge light, bottom edge shade."""
    G = [['.'] * W for _ in range(W)]; owner = [[None] * W for _ in range(W)]
    for name, mask, mat, edge in P:
        L, M, D = MAT[mat]
        for (x, y) in mask:
            if not (0 <= x < W and 0 <= y < W): continue
            c = M
            if (x, y - 1) not in mask: c = L
            elif (x, y + 1) not in mask and (x, y - 2) in mask: c = D
            G[y][x] = c; owner[y][x] = name
        if edge:
            for (x, y) in mask:
                if not (0 <= x < W and 0 <= y < W): continue
                for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                    if 0 <= nx < W and 0 <= ny < W and (nx, ny) not in mask and owner[ny][nx] not in (None, name) \
                            and owner[ny][nx] not in edge_skip.get(name, ()):
                        G[y][x] = 'k'; break
    return G, owner
edge_skip = {'belly': ('body',), 'neck': ('belly', 'body'), 'head': ('neck',), 'bones': ('wing',),
             'horn': ('head',)}
def pose(hx=0, hy=0, wing_up=True, mouth=False):
    P = []
    P.append(('farleg', capsule([(13, 17), (14.6, 18.6), (14.6, 20.8)], 1.2, 1.0), 'dark', True))
    P.append(('farleg2', capsule([(6, 17.5), (7.4, 19), (7.4, 20.8)], 1.2, 1.0), 'dark', True))
    if wing_up:
        P.append(('farwing', poly([(12, 12), (13.6, 1.5), (15.6, 4), (14.6, 9)]), 'far', True))
    P.append(('tail', capsule([(7, 16.5), (3.5, 18.6), (1, 18), (0.6, 15), (1.8, 13.2)], 2.4, 0.6), 'hide', True))
    P.append(('body', capsule([(6.5, 16.2), (13.5, 15)], 3.0, 3.0), 'hide', True))
    P.append(('belly', capsule([(5, 18.8), (14.5, 17.6)], 1.3, 1.3) & capsule([(6.5, 16.2), (13.5, 15)], 3.0, 3.0), 'belly', True))
    P.append(('neck', capsule([(14, 14.5), (16.6, 11.5), (16.2, 8), (17.4 + hx, 5.6 + hy)], 2.4, 1.6), 'hide', True))
    head = poly([(16 + hx, 4 + hy), (18 + hx, 2.8 + hy), (21 + hx, 3.4 + hy), (23.8 + hx, 4.8 + hy), (23.8 + hx, 6.6 + hy),
                 (20 + hx, 7.4 + hy), (17.4 + hx, 7.6 + hy), (16 + hx, 6.4 + hy)])
    P.append(('head', head, 'hide', True))
    P.append(('horn', capsule([(17.4 + hx, 3.6 + hy), (14.6 + hx, 0.8 + hy)], 1, .4), 'horn', True))
    if wing_up:
        wing = poly([(10, 14), (11.6, 7), (10.6, 0.2), (8, 3.6), (4, 0.6), (4.4, 4.4), (0.4, 4.6), (2.6, 7.6), (1.2, 10.8), (5.4, 10), (7, 13.5)])
        bones = line((11, 13), (11, 6)) | line((11, 6), (10, 0)) | line((11, 6), (4, 1)) | line((11, 6), (1, 5)) | line((11, 6), (2, 10))
    else:
        wing = poly([(10, 14), (11.5, 11.5), (2, 9), (0.3, 12.6), (2.4, 13.4), (1, 16.6), (5, 15)])
        bones = line((11, 12), (6, 11)) | line((6, 11), (0, 12)) | line((6, 11), (1, 16)) | line((6, 11), (2, 9))
    P.append(('wing', wing, 'mem', True))
    P.append(('bones', bones & wing, 'bone', False))
    P.append(('leg2', capsule([(8, 17.4), (9.6, 18.8), (9.6, 21)], 1.5, 1.1), 'hide', True))
    P.append(('leg', capsule([(15, 16.6), (16.8, 18.4), (16.8, 21)], 1.5, 1.1), 'hide', True))
    G, owner = build(P)
    def s(x, y, c):
        if 0 <= x < W and 0 <= y < W: G[y][x] = c
    s(19 + hx, 4 + hy, 'r'); s(18 + hx, 4 + hy, 'k')
    for x in range(20, 24): s(x + hx, 6 + hy, 'y' if mouth and x > 20 else 'k')
    if mouth: s(23 + hx, 7 + hy, 'k')
    for x in (10, 11, 17, 18): s(x, 21, 'w')
    for x in range(1, 19):
        if G[22][x] == '.': G[22][x] = '_'
    return [''.join(r) for r in G], owner
S, OWN = pose()
A, _ = pose(mouth=True)
B, _ = pose(wing_up=False)
NUM = grid(S, W)
BIG = [grid(S, W), grid(A, W), grid(B, W)]
FRAMES = BIG
if __name__ == '__main__':
    for i, r in enumerate(S): print('%2d %s' % (i, r))
