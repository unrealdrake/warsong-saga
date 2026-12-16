"""Part II portraits, third generation (2026-12-16): drawn from scratch with saga/pcanvas.py in the manner of the
original anime portraits (contour, hard tone bands, strand hair, small eyes with a catch-light). Nothing is taken
from the original portrait pixels."""
import math
from pcanvas import Canvas, N, K

CX = 24


def lerp_tab(tab, y):
    """piecewise-linear value of a table [(y, v), ...] at y"""
    if y <= tab[0][0]: return tab[0][1]
    for (y0, v0), (y1, v1) in zip(tab, tab[1:]):
        if y <= y1: return v0 + (v1 - v0) * (y - y0) / (y1 - y0)
    return tab[-1][1]


def background(c, dark, light, step=5):
    for y in range(N):
        for x in range(N):
            c.g[y][x] = light if ((x + y) // 2) % step == 0 and (x < 10 or x > 37) else dark


def _h(*v):
    n = 0
    for k in v: n = (n * 2654435761 + int(k) * 40503 + 12345) & 0xFFFFFFFF
    return (n >> 8) / 16777216.0


def _h(*v):
    n = 0
    for k in v: n = (n * 2654435761 + int(k) * 40503 + 12345) & 0xFFFFFFFF
    return (n >> 8) / 16777216.0


def mix(p, q, t): return [(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t) for a, b in zip(p, q)]


def mirror(pts, cx=CX): return [(2 * cx - x, y) for x, y in pts]


def side_locks(c, inner, outer, n, tones, lit, seed=0, first_light=True):
    """n locks of hair between the path `inner` (towards the face) and `outer` (the silhouette), same point count.
    tones: (dark, base, light). lit: 0..1 how many of the locks catch the light."""
    dk, ba, li = tones
    cuts = [0.0] + sorted(max(0.04, min(0.96, (i + (_h(seed, i) - .5) * .5) / n)) for i in range(1, n)) + [1.0]
    for i in range(n):
        l = mix(inner, outer, cuts[i]); r = mix(inner, outer, cuts[i + 1])
        r0 = _h(seed, i, 7)
        base = ba if r0 > 0.3 else dk
        c.lock(l, r, base, edge=(K if i % 2 == 0 else dk), light=(li if r0 < lit else None), shade=(dk if base == ba else None))


def face_poly(face_hw, y0, y1, cx=CX):
    left = [(cx - lerp_tab(face_hw, y), y) for y in range(y0, y1 + 1)]
    right = [(cx + lerp_tab(face_hw, y), y) for y in reversed(range(y0, y1 + 1))]
    return left + right


def eye(c, x0, y0, left, pal):
    """an 8x4 eye: lid line, white, dark iris with a catch-light, light lower iris. pal: (lid, white, iris dark, iris light, skin shade, hi)"""
    lid, wh, d, l, sk, hi = pal
    rows = ['.kkkkkk.', 'kwdhddwk', '.wdlldw.', '..SSSS..']
    leg = {'k': lid, 'w': wh, 'd': d, 'l': l, 'S': sk, 'h': hi}
    if not left: rows = [r[::-1] for r in rows]
    c.stamp([r.replace(' ', '') for r in rows], x0, y0, leg)


# ---------------------------------------------------------------------------------------------------- Vesna
def face_features(c, S, hair_dark, eyes, lip, cx=CX, ey=26, gap=4):
    """eyes, brows, nose, mouth in the original's scale (eyes 9 wide). S: skin slots (deep, shadow, base, light, hi);
    eyes: (white, iris dark, iris light, lid); lip: (dark, light)"""
    S1, S2, S3, S4, S5 = S
    wh, idk, ilt, lid = eyes
    L = ['.kkkkkkk.', 'kkwddhdwk', '.kwdlldwk', '..kSSSSk.']
    leg = {'k': lid, 'w': wh, 'd': idk, 'l': ilt, 'h': wh, 'S': S3}
    for sgn in (-1, 1):
        rows = L if sgn < 0 else [r[::-1] for r in L]
        x0 = cx - gap // 2 - 9 if sgn < 0 else cx + gap // 2
        c.stamp(rows, x0, ey, leg)
        c.line(x0 + 1, ey - 1, x0 + 7, ey - 1, S3)                                   # lid shadow
    c.curve([(cx - 11, ey - 2), (cx - 8, ey - 4), (cx - 3, ey - 4)], hair_dark)
    c.curve([(cx + 3, ey - 4), (cx + 8, ey - 4), (cx + 11, ey - 2)], hair_dark)
    c.px(cx, ey + 2, S3); c.px(cx, ey + 3, S3); c.px(cx + 1, ey + 4, S2); c.px(cx, ey + 5, S2); c.px(cx + 1, ey + 5, S2)
    c.px(cx - 1, ey + 6, S3); c.px(cx, ey + 4, S5)
    c.line(cx - 3, ey + 11, cx + 3, ey + 11, K); c.line(cx - 2, ey + 12, cx + 2, ey + 12, lip[0]); c.px(cx - 1, ey + 12, lip[1]); c.px(cx, ey + 12, lip[1])
    c.px(cx - 4, ey + 10, S2); c.px(cx + 4, ey + 10, S2)


def vesna():
    pal = [(0, 0, 0), (0, 0, 0),
           (3, 2, 1), (5, 3, 2), (6, 5, 3), (7, 6, 5),          # 2-5 skin: deep, shadow, base, light
           (2, 1, 0), (5, 4, 0), (7, 7, 3),                      # 6-8 hair: dark, base, light
           (7, 7, 7), (0, 2, 4), (3, 5, 7),                      # 9 white, 10-11 iris dark/light
           (6, 2, 2), (0, 1, 4), (1, 3, 6), (5, 5, 6)]           # 12 lip, 13-14 panel, 15 silver
    c = Canvas(pal)
    background(c, 13, 14)
    S1, S2, S3, S4, S5 = 2, 3, 4, 5, 5
    HD, HB, HL = 6, 7, 8
    # ---- back hair: a dark mass and the big outer locks
    c.part()
    c.poly([(24, 2), (15, 4), (8, 10), (4, 20), (3, 33), (4, 47), (44, 47), (45, 33), (44, 20), (40, 10), (33, 4)], HD)
    c.ribbon([(15, 5), (9, 12), (6, 22), (5, 34), (7, 46)], [4, 8, 9, 8, 3], HB, light=HL, dark=HD, ticks=1)
    c.ribbon(mirror([(15, 5), (9, 12), (6, 22), (5, 34), (7, 46)]), [4, 8, 9, 8, 3], HB, light=None, dark=HD, ticks=1)
    # ---- shoulders, neck
    c.part()
    c.poly([(0, 47), (3, 44), (12, 42), (20, 43), (28, 43), (36, 42), (45, 44), (47, 47)], 15)
    c.poly([(13, 47), (17, 43), (24, 46), (31, 43), (35, 47)], 9)
    c.line(3, 44, 12, 42, 8); c.line(45, 44, 36, 42, 8)
    c.poly([(19, 36), (29, 36), (29, 44), (24, 46), (19, 44)], S4)
    c.poly([(19, 40), (29, 40), (29, 44), (24, 46), (19, 44)], S3)
    # ---- face
    fh = [(13, 7.5), (18, 10), (26, 11), (32, 9.5), (37, 6.5), (41, 3), (43, 1)]
    c.part()
    c.poly(face_poly(fh, 13, 43), S4)
    c.poly([(CX + 6, 15), (CX + 10, 17), (CX + 11, 30), (CX + 8, 38), (CX + 3, 42), (CX + 5, 33), (CX + 7, 24)], S3, over=(S4, S3))
    c.poly([(CX + 9, 24), (CX + 11, 28), (CX + 9, 37), (CX + 7, 36), (CX + 8, 30)], S2, over=(S3,))
    c.ell(19, 20, 6, 4, S5, over=(S4,)); c.ell(17.5, 33, 3.5, 3, S5, over=(S4,))
    c.poly([(14, 13), (34, 13), (34, 17), (24, 15), (14, 17)], S3, over=(S4, S3))        # forehead shadow under bangs
    c.poly([(14, 30), (18, 34), (22, 40), (19, 41), (14, 37)], S3, over=(S4,))           # left cheek shade
    c.poly([(21, 42), (27, 42), (24, 45), (21, 44)], S2, over=(S3, S4))                  # under chin
    face_features(c, (S1, S2, S3, S4, S5), HD, (9, 10, 11, K), (12, 5), ey=26)
    c.line(19, 24, 22, 23, HD); c.line(26, 23, 29, 24, HD)                              # heavier brows
    c.px(24, 32, S5); c.px(23, 32, S5); c.px(20, 30, S5); c.px(28, 30, S3)
    # ---- front locks: hanging beside the face, bangs
    c.part()
    c.ribbon([(22, 4), (17, 9), (14, 17), (13, 27), (13, 41)], [4, 8, 9, 8, 3], HB, light=HL, dark=HD, edge_l=K, ticks=1)
    c.ribbon([(25, 4), (30, 9), (34, 17), (35, 27), (35, 41)], [4, 8, 9, 8, 3], HB, light=None, dark=HD, edge_l=K, ticks=1)
    c.ribbon([(24, 4), (20, 10), (17, 17), (16, 24)], [3, 6, 5, 1], HB, light=HL, dark=HD, edge_l=K)
    c.ribbon([(25, 4), (28, 10), (31, 16), (32, 22)], [3, 6, 5, 1], HB, light=None, dark=HD, edge_l=K)
    strands(c, HB, HD, HL, 7)
    c.outline()
    return c


def strands(c, base, dark, light, seed):
    import random
    rnd = random.Random(seed)
    for _ in range(260):
        x = rnd.randint(4, 43); y = rnd.randint(3, 44)
        if c.g[y][x] != base: continue
        sgn = -1 if x < 24 else 1
        n = rnd.randint(5, 12); dx = sgn * 0.35 * (1 if y < 30 else 0.5)
        col = dark if rnd.random() < 0.55 else (light if x < 26 else dark)
        for k in range(n):
            xx = int(round(x + dx * k)); yy = y + k
            if 0 <= xx < 48 and yy < 48 and c.g[yy][xx] == base: c.g[yy][xx] = col
            else: break


if __name__ == '__main__':
    import sys
    vesna().image(8).save(sys.argv[1])
