"""Part II portraits, 5th generation: rendered with saga/prender.py (see there). Drawn from scratch."""
import math, random
import numpy as np
from prender import Pic, quantize, ink, face_field, to_image, md, catmull, \
    BG, SKIN, HAIR, WHITE, IRIS, INK, LIP, ARM, CLOTH, MET, GLOW


class Portrait:
    def __init__(self, g, pal):
        self.g, self.pal = g, pal

    def image(self, Z=8): return to_image(self.g, self.pal, Z)

    def md(self): return md(self.g, self.pal)


def eyes(p, cx, ey, gap, iris_v=0.5, w=3.4, tilt=0.0):
    """anime eyes at 4x: almond white, thick upper lid with a flick, tall iris, pupil, catch-light"""
    for s in (-1, 1):
        ex = cx + s * (gap / 2 + w)
        # eye white: almond
        m = p.ellipse_mask(ex, ey + 0.3, w, 1.55, -s * tilt)
        p.put(m, WHITE, 0.9)
        p.put(m & (p.Y < ey - 0.2), WHITE, 0.55)                     # lid shadow on the white
        # iris (towards the nose a little), pupil, catch-light
        ix = ex - s * 0.5
        im = p.ellipse_mask(ix, ey + 0.2, 1.45, 1.75) & m
        p.put(im, IRIS, np.clip(0.25 + (p.Y - ey + 1.5) / 3.5, 0, 1))
        p.put(p.ellipse_mask(ix, ey - 0.2, 0.6, 0.8) & m, IRIS, 0.0)
        p.put(p.ellipse_mask(ix - 0.6, ey - 0.6, 0.45, 0.45), WHITE, 1.0)
        # upper lid: thick ink line over the top of the almond, flick at the outer corner
        lid = [(ex - s * w - s * 0.4, ey + 0.4), (ex - s * w * 0.4, ey - 1.5), (ex + s * w * 0.4, ey - 1.6),
               (ex + s * w + s * 0.6, ey - 0.6), (ex + s * w + s * 1.6, ey - 1.4)]
        p.strand(lid, [0.9, 1.3, 1.4, 1.2, 0.6], INK, 0.0, edge=0)
        # lower lid: a short faint line under the outer half
        p.strand([(ex, ey + 1.9), (ex + s * w * 0.9, ey + 1.4)], [0.5, 0.5], SKIN, 0.2, edge=0)


def smooth(pts, steps=10, closed=True):
    P = list(pts) + ([pts[0], pts[1], pts[2]] if closed else [])
    out = catmull(P, steps)
    return out


def shape(p, pts, mat, val, under=None, closed=True):
    m = p.poly_mask(smooth(pts) if closed else pts)
    if under is not None: m &= np.isin(p.mat, under)
    p.put(m, mat, val)
    return m


def eye34(p, ex, ey, w, h, s_far=False):
    """anime eye seen 3/4: almond white, thick upper lid ending in a flick at the outer (left for the near eye)
    corner, a tall two-tone iris with pupil and catch-light, lid shadow on the white"""
    al = [(ex - w / 2, ey + 0.3), (ex - w * 0.2, ey - h * 0.55), (ex + w * 0.25, ey - h * 0.6), (ex + w / 2, ey - 0.1),
          (ex + w * 0.2, ey + h * 0.5), (ex - w * 0.25, ey + h * 0.5)]
    m = shape(p, al, WHITE, 0.9)
    p.put(m & (p.Y < (ey + 0.25 if h > 3 else ey - 0.6)), WHITE, 0.5)
    ix = ex + (0.4 if s_far else 0.3)
    im = p.ellipse_mask(ix, ey + 0.1, w * 0.2 + 0.3, h * 0.62) & m & (p.Y < ey + h * 0.3)
    p.put(im, IRIS, np.clip(0.15 + (p.Y - ey + h * 0.6) / (h * 1.2), 0, 1))
    p.put(p.ellipse_mask(ix, ey - h * 0.1, 0.55, h * 0.3) & m, IRIS, 0.0)
    p.put(p.ellipse_mask(ix - 0.55, ey - h * 0.25, 0.42, 0.42) & m, WHITE, 1.0)
    # upper lid: thick, heavier at the outer corner
    oc = ex - w / 2 if not s_far else ex + w / 2              # outer corner
    sgn = -1 if not s_far else 1
    lid = [(ex - sgn * w * 0.5, ey - 0.2), (ex - sgn * w * 0.15, ey - h * 0.62), (ex + sgn * w * 0.25, ey - h * 0.62),
           (oc, ey - 0.2), (oc + sgn * 1.2, ey - 1.1)]
    p.strand(lid, [0.7, 1.1, 1.3, 1.4, 0.6], INK, 0.0, edge=0)
    # crease above the lid
    p.strand([(ex - sgn * w * 0.2, ey - h * 0.62 - 1.3), (ex + sgn * w * 0.35, ey - h * 0.62 - 1.1), (oc + sgn * .3, ey - 1.3)],
             [0.45, 0.45, 0.3], SKIN, 0.1, edge=0)


def dome(p, cx, cy, rx, ry, mat, mask=None, light=(-0.55, -0.6, 0.6), amb=0.0):
    """an ellipsoid plate lit from the upper left; returns its mask"""
    u = (p.X - cx) / rx; v = (p.Y - cy) / ry
    m = u * u + v * v <= 1
    if mask is not None: m &= mask
    z = np.sqrt(np.clip(1 - u * u - v * v, 0, 1))
    L = np.array(light); L = L / np.linalg.norm(L)
    lam = u * L[0] + v * L[1] + z * L[2] + amb
    p.put(m, mat, lam)
    return m


# hand-placed features at 48x48 (slots: 2 deep, 3 shade, 4 base, 5 light skin, 13 white, 14 grey, 15 lip; '.' keep)
NOSE = ['..53..',        # y27  bridge light, far-side shade
        '..53..',
        '..533.',
        '..533.',
        '..5433',
        '..5433',
        '..5443',
        '..5543',
        '.35543',        # tip catches the light
        '.2..2.',        # nostrils
        '..333.']        # shadow under the nose
MOUTH = ['3.......3',     # y38 smile corners
         '.2ewwwe2.',     # upper teeth framed by a deep-skin U
         '..2eee2..',     # lower teeth in shade
         '...3f3...']     # a touch of lower lip


def decrumb(g, mat, m, passes=2):
    """a single pixel of material m whose four neighbours all share one other tone takes that tone"""
    for _ in range(passes):
        for y in range(1, 47):
            for x in range(1, 47):
                if mat[y, x] != m: continue
                nb = [g[y - 1, x], g[y + 1, x], g[y, x - 1], g[y, x + 1]]
                if nb.count(nb[0]) == 4 and nb[0] != g[y, x] and all(mat[yy, xx] == m for yy, xx in ((y - 1, x), (y + 1, x), (y, x - 1), (y, x + 1))):
                    g[y, x] = nb[0]


def stamp(g, mat, rows, x0, y0):
    leg = {'2': 2, '3': 3, '4': 4, '5': 5, 'w': 13, 'e': 14, 'f': 15, 'k': 1}
    for j, r in enumerate(rows):
        for i, ch in enumerate(r):
            if ch != '.' and mat[y0 + j, x0 + i] == SKIN: g[y0 + j, x0 + i] = leg[ch]


def vesna():
    pal = [(0, 0, 0), (1, 0, 0),
           (4, 2, 1), (6, 4, 3), (7, 5, 4), (7, 6, 5),          # 2-5 skin: deep, shade, base, light
           (3, 2, 0), (5, 3, 0), (7, 5, 1), (7, 7, 4),          # 6-9 hair: dark, base, light, shine
           (0, 1, 3), (1, 3, 6), (3, 5, 7),                     # 10-12 blue: dark, mid, light (bg, iris, armour)
           (7, 7, 7), (5, 5, 5), (6, 3, 3)]                     # 13 white, 14 grey, 15 lip
    p = Pic()
    rnd = random.Random(5)
    p.val[:] = ((p.X + p.Y) % 9 < 1.6) * 1.0

    # ---- hair behind the head: a dark base so nothing shows through, then big masses falling to the shoulders
    p.put(p.ellipse_mask(25, 10, 21, 20), HAIR, 0.3)
    for i in range(22):
        t = i / 21.0
        s = -1 if t < .5 else 1
        f = abs(t - .5) * 2
        x0 = 25 + s * (2 + 10 * f)
        ph = rnd.uniform(0, 6.28)
        pts = [(x0, -6), (25 + s * (10 + 12 * f), 6), (25 + s * (15 + 9 * f) + 1.5 * math.sin(ph), 20),
               (25 + s * (16 + 9 * f) + 2 * math.sin(ph + 2), 34), (25 + s * (15 + 11 * f) + 2.5 * math.sin(ph + 4), 50)]
        p.strand(pts, [7, 8.5, 8, 7, 5], HAIR, 0.42 + rnd.uniform(-.1, .1) - 0.1 * (s > 0), edge=0.4)
        if i % 2 == 0:
            p.strand([(x + s * 1.2, y) for x, y in pts[1:4]], [0.7, 0.8, 0.3], HAIR, 0.12, edge=0, under=(HAIR,))

    # top corners: locks from the crown curving out of the frame
    for j in range(7):
        y0 = -8 + j * 2.2
        p.strand([(16, y0), (8, y0 + 4), (1, y0 + 10), (-4, y0 + 18)], [6, 7, 6, 5], HAIR, 0.42 + rnd.uniform(-.08, .06), edge=0.4)
        if j % 2 == 0:
            p.strand([(30, y0), (40, y0 + 6), (45, y0 + 17), (48, y0 + 32)], [6, 7, 7, 6], HAIR, 0.36 + rnd.uniform(-.05, .05), edge=0.35)
    # hair falling behind the neck (in shadow)
    for s in (-1, 1):
        for j in range(4):
            x0 = 24 + s * (6 + j * 2.2)
            p.strand([(x0, 18), (x0 + s * 0.8, 30), (x0 + s * (1.5 + j * .4), 40), (x0 + s * (2 + j * .5), 49)],
                     [4, 4.5, 4.5, 4], HAIR, 0.3 + 0.04 * j - 0.06 * (s > 0), edge=0.45)
    # ---- neck, collar and armour
    shape(p, [(17, 36), (31, 36), (33, 48), (15, 48)], SKIN, 0.32, closed=False)
    for s, sx in ((-1, 5.5), (1, 44.5)):
        # pauldron: two overlapping domed plates, silver rim, a rivet
        dome(p, sx - s * 1.5, 51, 12.5, 9.5, ARM, amb=-0.05 * (s > 0))
        rim = p.ellipse_mask(sx - s * 1.5, 51, 12.5, 9.5) & ~p.ellipse_mask(sx - s * 1.5, 51.5, 11.3, 8.3)
        p.put(rim, MET, np.clip(0.75 - 0.035 * (p.X - 4) - 0.25 * (s > 0) - 0.06 * (p.Y - 43), 0, 1))
        dome(p, sx + s * 1.5, 46.5, 7.5, 4.5, ARM, amb=0.05 - 0.08 * (s > 0))
        rim2 = p.ellipse_mask(sx + s * 1.5, 46.5, 7.5, 4.5) & ~p.ellipse_mask(sx + s * 1.5, 47.0, 6.4, 3.4)
        p.put(rim2, MET, np.clip(0.85 - 0.3 * (s > 0) - 0.1 * (p.Y - 43), 0, 1))
        p.put(p.ellipse_mask(sx + s * 1.5, 44.6, 0.7, 0.6), MET, 1.0)
    # gorget: silver band round the neck, shaded on the far side
    gm = p.poly_mask(smooth([(16, 43.5), (24, 46), (32, 43.5), (33.5, 48), (24, 49.5), (14.5, 48)], closed=False))
    p.put(gm, MET, np.clip(0.95 - 0.04 * (p.X - 16), 0.2, 1))
    p.put(gm & (np.abs(p.Y - (45.8 + 0.02 * (p.X - 24) ** 2)) < 0.5), INK, 0)

    # ---- face, 3/4 turned to the right. Near (lit) side is the left.
    face = [(11, 14), (24, 11), (38, 15), (38.2, 27), (36.4, 35), (32.5, 41.2), (28.8, 45.0), (26.2, 46.4), (23.6, 46.2), (21, 44.8), (17, 41.2),
            (12.3, 35.5), (10.2, 27)]
    fm = shape(p, face, SKIN, 0.6)
    # far-side shade band (follows the far contour), deep rim
    shape(p, [(35, 14), (39, 14), (39, 28), (37, 36), (33, 42), (27.5, 47), (26.5, 47), (31.5, 40.8), (34.6, 33), (35.6, 25)],
          SKIN, 0.32, under=(SKIN,))
    shape(p, [(36.6, 14), (39, 14), (39, 28), (37, 36), (33, 42), (27.5, 47), (26.5, 47), (32, 40.8), (35.4, 34), (36.6, 26)],
          SKIN, 0.08, under=(SKIN,))
    # nose and mouth are placed by hand after the reduction (see FACE_STAMP)
    # shadow cast by the bangs on the forehead, under-cheekbone shade on the near side, jaw shade on the neck
    shape(p, [(11, 17), (38, 17), (38, 24.5), (33, 23.5), (30, 25.5), (27, 23.5), (23, 26), (20, 24.5), (16, 26), (12, 25)],
          SKIN, 0.3, under=(SKIN,), closed=False)
    shape(p, [(11.5, 33), (14, 36.5), (18, 39), (20, 40.2), (17.5, 40.6), (14, 38.8), (11.8, 36)], SKIN, 0.32, under=(SKIN,))
    nk = p.poly_mask([(13, 40), (25, 48.5), (36, 40), (36, 48), (13, 48)]) & (p.mat == SKIN) & ~fm
    p.put(nk, SKIN, 0.06)
    # eye sockets: shade above each eye under the brow
    shape(p, [(15, 23.6), (23.5, 23.5), (24.5, 25.5), (15, 26)], SKIN, 0.32, under=(SKIN,))
    shape(p, [(27.5, 23.6), (35, 23.4), (35.5, 26), (28, 26)], SKIN, 0.32, under=(SKIN,))
    # cheek light on the near side, chin light
    shape(p, [(14, 31.5), (18.5, 32), (20, 34), (17.5, 36), (14.5, 34.5)], SKIN, 0.92, under=(SKIN,))
    shape(p, [(23.2, 42.8), (26.2, 42.6), (26.0, 45.4), (24.2, 45.6), (23.0, 44.6)], SKIN, 0.9, under=(SKIN,))
    shape(p, [(21.5, 39.0), (23.5, 41.6), (22.0, 42.5), (20.5, 41)], SKIN, 0.85, under=(SKIN,))
    # mouth: small, a touch of smile; lower lip with shadow under it
    # eyes, brows
    eye34(p, 18.6, 28.4, 7.8, 3.6)
    eye34(p, 31.4, 28.4, 7.2, 3.5, s_far=True)
    p.strand([(13.5, 24.8), (16.5, 23.3), (20.5, 23.2), (23, 24.1)], [0.6, 1.2, 1.0, 0.6], HAIR, 0.05, edge=0)
    p.strand([(27.5, 24.1), (31, 23.2), (34.5, 23.5), (36, 24.4)], [0.6, 1.0, 0.9, 0.5], HAIR, 0.05, edge=0)

    # ---- bangs: chunky pointed locks from a parting on the left, sweeping to the right
    tipsB = [(10.5, 27, 6.5), (15.5, 23.5, 6.5), (21.5, 24.5, 6.5), (26.8, 22.5, 6.0), (32.5, 23.5, 6.5), (38.5, 26, 6.5),
             (43.5, 31, 8.0)]
    locks = []
    for k, (tx, ty, w) in enumerate(tipsB):           # side parting on the left: everything sweeps right
        r = (14 + k * 1.2, -5)
        m_ = (r[0] + (tx - r[0]) * 0.55 + 2.5 + 0.4 * k, 7 + 0.4 * k)
        locks.append((r, m_, (tx, ty), w))
    for k, (r, m_, tp, w) in enumerate(locks):
        mid2 = (m_[0] * .45 + tp[0] * .55, m_[1] * .4 + tp[1] * .6)
        bend = 2.2 if k > 2 else -2.2
        mid2 = (mid2[0] + bend, mid2[1])
        hook = (tp[0] + (1.8 if k > 3 else -1.8), tp[1] + 1.2)
        p.strand([r, m_, mid2, tp, hook], [w, w, w * 0.8, 2.0, 0.4], HAIR, 0.44 + rnd.uniform(-.08, .08) - 0.05 * (k > 3), edge=0.5)
        # a thin light streak down the lit side of the lock
        q = [(r[0] - 1.2, r[1]), (m_[0] - 1.4, m_[1]), (mid2[0] - 1.1, mid2[1]), (tp[0] - 0.4, tp[1] - 3)]
        p.strand(q, [0.9, 1.0, 0.7, 0.3], HAIR, 0.62 - 0.12 * (k > 3), edge=0, under=(HAIR,))
        # an inner strand line on the shadow side, from the middle of the lock towards the tip
        d = [(m_[0] + 1.6, m_[1] + 2), (mid2[0] + 1.3, mid2[1]), (tp[0] + 0.6, tp[1] - 2.5)]
        p.strand(d, [0.7, 0.8, 0.3], HAIR, 0.12, edge=0, under=(HAIR,))
    # thin strands crossing the locks (dark cuts and stray light hairs)
    for j in range(4):
        x0 = rnd.uniform(12, 38); y0 = rnd.uniform(-2, 6)
        dx = (x0 - 24) * 0.45 + rnd.uniform(-3, 3)
        q = [(x0, y0), (x0 + dx * 0.4 + rnd.uniform(-2, 2), y0 + 7), (x0 + dx, y0 + 14 + rnd.uniform(0, 5))]
        dark = j % 3 == 0
        p.strand(q, [1.0, 1.2, 0.3], HAIR, 0.12 if dark else 0.7, edge=0, under=(HAIR,))
    # side locks over the near cheek and the far cheek
    p.strand([(12, 6), (8.5, 18), (9.5, 30), (11.5, 40), (10, 48)], [5, 6, 5, 4, 2], HAIR, 0.5, edge=0.5)
    p.strand([(37, 6), (40.5, 18), (39.8, 30), (38, 40), (40, 49)], [6, 7, 6, 5, 3], HAIR, 0.42, edge=0.3)
    # shine: a broken arc of light across the bangs, strongest at the upper left
    lit = np.exp(-(((p.X - 15) / 9.0) ** 2 + ((p.Y - 9) / 7.0) ** 2)) * 0.08 - np.exp(-(((p.X - 44) / 8.0) ** 2 + ((p.Y - 30) / 14.0) ** 2)) * 0.12
    p.val += lit * (p.mat == HAIR)
    # shine: short horizontal dashes along an arc over the bangs (the original's highlight ring)
    ring = 10.5 + ((p.X - 21) / 13.0) ** 2 * 4.0
    dash = np.sin(p.X * 1.9 + 0.6 * np.sin(p.X * 0.7)) > -0.2
    band = (np.abs(p.Y - ring) < 1.3) & dash & (p.mat == HAIR) & (p.val > 0.3)
    p.val += band * 0.5 * np.clip(1.25 - (p.X - 10) / 26.0, 0.3, 1)
    halo = (np.abs(p.Y - ring) < 2.2) & ~band & (p.mat == HAIR) & (p.val > 0.3)
    p.val += halo * 0.12 * np.clip(1.2 - (p.X - 10) / 26.0, 0, 1)
    ring2 = 2.5 + ((p.X - 18) / 9.0) ** 2 * 2.0
    band2 = (np.abs(p.Y - ring2) < 0.7) & dash & (p.mat == HAIR) & (p.val > 0.3) & (p.X < 28)
    p.val += band2 * 0.3

    mat, val = p.reduce()
    ramps = {
        BG: [(0, 10), (0.5, 11)],
        SKIN: [(-9, 2), (0.2, 3), (0.45, 4), (0.8, 5)],
        HAIR: [(-9, 1), (0.22, 6), (0.42, 7), (0.62, 8), (0.8, 9)],
        WHITE: [(0, 14), (0.75, 13)],
        IRIS: [(-9, 1), (0.3, 10), (0.62, 11)],
        INK: [(-9, 1)],
        LIP: [(-9, 2), (0.3, 15), (0.62, 3), (0.9, 4)],
        ARM: [(-9, 10), (0.38, 11), (0.72, 12), (1.02, 13)],
        MET: [(-9, 10), (0.35, 14), (0.85, 13)],
    }
    g = quantize(mat, val, ramps, dither={HAIR: 0.03})
    decrumb(g, mat, HAIR)
    stamp(g, mat, NOSE, 23, 27)
    stamp(g, mat, MOUTH, 21, 38)
    ink(g, mat, (HAIR,), (SKIN, WHITE, IRIS, LIP, MET, BG, ARM), 1)
    ink(g, mat, (SKIN,), (BG,), 2)
    ink(g, mat, (ARM, MET), (BG, SKIN), 1)
    return Portrait(g, pal)


BUILD = {24: vesna}

if __name__ == '__main__':
    import sys
    vesna().image(10).save(sys.argv[1] if len(sys.argv) > 1 else 'v5.png')
