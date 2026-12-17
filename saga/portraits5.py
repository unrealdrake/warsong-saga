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
    p.put(m & (p.Y < ey - h * 0.15), WHITE, 0.5)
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


def vesna():
    pal = [(0, 0, 0), (1, 0, 0),
           (4, 2, 1), (6, 4, 3), (7, 5, 4), (7, 7, 6),          # 2-5 skin: deep, shade, base, light
           (3, 2, 0), (5, 3, 0), (7, 5, 1), (7, 7, 4),          # 6-9 hair: dark, base, light, shine
           (0, 1, 3), (1, 3, 6), (3, 5, 7),                     # 10-12 blue: dark, mid, light (bg, iris, armour)
           (7, 7, 7), (4, 4, 5), (5, 1, 2)]                     # 13 white, 14 grey, 15 lip
    p = Pic()
    rnd = random.Random(5)
    p.val[:] = ((p.X + p.Y) % 9 < 1.6) * 1.0

    # ---- hair behind the head: big masses falling to the shoulders
    for i in range(34):
        t = i / 33.0
        s = -1 if t < .5 else 1
        f = abs(t - .5) * 2
        x0 = 25 + s * (2 + 10 * f)
        pts = [(x0, -6), (25 + s * (10 + 12 * f), 6), (25 + s * (15 + 9 * f), 20), (25 + s * (16 + 9 * f + rnd.uniform(-1, 1)), 34),
               (25 + s * (15 + 11 * f + rnd.uniform(-2, 1)), 50)]
        p.strand(pts, [5, 6.5, 6, 5, 4], HAIR, 0.5 + rnd.uniform(-.1, .1) - 0.1 * (s > 0), edge=0.45)

    # ---- neck and armour (mostly out of frame)
    shape(p, [(17, 38), (31, 38), (33, 48), (15, 48)], SKIN, 0.3, closed=False)
    for s, sx in ((-1, 6), (1, 44)):
        m = p.ellipse_mask(sx, 52, 13, 9)
        p.put(m, ARM, np.clip(0.55 - 0.03 * s * (p.X - sx) - 0.05 * (p.Y - 46), 0, 1))
        p.put(m & ~p.ellipse_mask(sx, 52.6, 11.6, 7.8), MET, 0.7 - 0.2 * (s > 0))

    # ---- face, 3/4 turned to the right. Near (lit) side is the left.
    face = [(11, 14), (24, 11), (38, 15), (38.2, 27), (36.4, 35), (32.5, 41.5), (27, 46.4), (23.5, 46.2), (17, 41.5),
            (12.3, 35.5), (10.2, 27)]
    fm = shape(p, face, SKIN, 0.6)
    # far-side shade band (follows the far contour), deep rim
    shape(p, [(33.5, 14), (39, 14), (39, 28), (37, 36), (33, 42), (27.5, 47), (25.5, 47), (30.5, 40.5), (33.2, 33), (34.2, 25)],
          SKIN, 0.32, under=(SKIN,))
    shape(p, [(36.6, 14), (39, 14), (39, 28), (37, 36), (33, 42), (27.5, 47), (26.5, 47), (32, 40.8), (35.4, 34), (36.6, 26)],
          SKIN, 0.08, under=(SKIN,))
    # nose: lit bridge, shadow wedge on the far side, under-tip shadow, nostril
    shape(p, [(28.6, 27.5), (30.6, 33), (31.4, 36.2), (29.4, 36.6), (29.6, 33.5)], SKIN, 0.3, under=(SKIN,))
    shape(p, [(27.2, 26.5), (28, 27), (29.2, 33), (28.2, 33)], SKIN, 0.92, under=(SKIN,), closed=False)
    shape(p, [(26, 36.4), (29.5, 36), (31.2, 36.5), (29.5, 37.6), (26.6, 37.4)], SKIN, 0.32, under=(SKIN,))
    p.put(p.ellipse_mask(28.4, 36.6, 0.7, 0.45) & fm, SKIN, 0.05)
    # eye sockets: shade above each eye under the brow
    shape(p, [(15, 23.6), (23.5, 23.5), (24.5, 25.5), (15, 26)], SKIN, 0.32, under=(SKIN,))
    shape(p, [(29.5, 23.6), (36, 23.4), (36.5, 26), (30, 26)], SKIN, 0.32, under=(SKIN,))
    # cheek light on the near side, chin light
    shape(p, [(14, 31.5), (18.5, 32), (20, 34), (17.5, 36), (14.5, 34.5)], SKIN, 0.92, under=(SKIN,))
    shape(p, [(22.5, 43.5), (25.5, 43.3), (25, 45.2), (23, 45)], SKIN, 0.85, under=(SKIN,))
    # mouth: small, a touch of smile; lower lip with shadow under it
    p.strand([(24.2, 40.6), (27, 40.8), (30, 40.2), (31, 39.6)], [0.7, 0.9, 0.8, 0.4], LIP, 0.1, edge=0)
    shape(p, [(25, 41.4), (29.5, 41.2), (28.8, 42.3), (25.6, 42.4)], LIP, 0.7)
    shape(p, [(25, 43), (29.5, 42.8), (28.8, 43.8), (25.6, 43.9)], SKIN, 0.3, under=(SKIN,))
    # eyes, brows
    eye34(p, 19.0, 28.4, 8.4, 3.6)
    eye34(p, 32.4, 28.4, 6.4, 3.3, s_far=True)
    p.strand([(13.5, 24.8), (17, 23.3), (21, 23.2), (24, 24.1)], [0.6, 1.2, 1.0, 0.6], HAIR, 0.05, edge=0)
    p.strand([(29.5, 24.0), (32.5, 23.2), (35.5, 23.6), (37, 24.4)], [0.6, 1.0, 0.9, 0.5], HAIR, 0.05, edge=0)

    # ---- bangs: chunky pointed locks from a parting on the left, sweeping to the right
    locks = [  # root, mid, tip, width
        ((19, -4), (14, 10), (10.5, 27), 6.5), ((21, -4), (17.5, 10), (15.5, 23.5), 6.5), ((23, -4), (21.5, 11), (21.5, 24.5), 6.5),
        ((25, -4), (26, 11), (26.8, 22.5), 6.0), ((27, -4), (31, 10), (32.5, 23.5), 6.5), ((29, -4), (35.5, 10), (38.5, 26), 6.5),
        ((31, -4), (39.5, 9), (42.5, 30), 6.0)]
    for k, (r, m_, tp, w) in enumerate(locks):
        mid2 = (m_[0] * .45 + tp[0] * .55 + (1.2 if k > 3 else -1.2) * 0.5, m_[1] * .4 + tp[1] * .6)
        bend = 1.6 if k > 3 else -1.6
        mid2 = (mid2[0] + bend, mid2[1])
        p.strand([r, m_, mid2, tp], [w, w, w * 0.75, 0.5], HAIR, 0.5 + rnd.uniform(-.08, .08) - 0.05 * (k > 3), edge=0.5)
        # a thin light streak down the lit side of the lock
        q = [(r[0] - 1.2, r[1]), (m_[0] - 1.4, m_[1]), (mid2[0] - 1.1, mid2[1]), (tp[0] - 0.4, tp[1] - 3)]
        p.strand(q, [1.0, 1.1, 0.8, 0.3], HAIR, 0.72 - 0.12 * (k > 3), edge=0, under=(HAIR,))
    # side locks over the near cheek and the far cheek
    p.strand([(12, 6), (8.5, 18), (9.5, 30), (11.5, 40), (10, 48)], [5, 6, 5, 4, 2], HAIR, 0.5, edge=0.5)
    p.strand([(37, 6), (40.5, 18), (39.8, 30), (38, 40), (40, 49)], [5, 6, 5, 4, 3], HAIR, 0.38, edge=0.5)
    # shine: a broken arc of light across the bangs, strongest at the upper left
    ring = 11.5 + ((p.X - 22) / 14.0) ** 2 * 4.0
    band = (np.abs(p.Y - ring) < 1.3) & (p.mat == HAIR)
    p.val += band * 0.32 * np.clip(1.1 - (p.X - 10) / 30.0, 0.2, 1)

    mat, val = p.reduce()
    ramps = {
        BG: [(0, 10), (0.5, 11)],
        SKIN: [(-9, 2), (0.2, 3), (0.45, 4), (0.8, 5)],
        HAIR: [(-9, 1), (0.22, 6), (0.42, 7), (0.62, 8), (0.8, 9)],
        WHITE: [(0, 14), (0.75, 13)],
        IRIS: [(-9, 1), (0.3, 10), (0.62, 11)],
        INK: [(-9, 1)],
        LIP: [(0, 15), (0.5, 3)],
        ARM: [(-9, 10), (0.35, 11), (0.6, 12)],
        MET: [(-9, 14), (0.6, 13)],
    }
    g = quantize(mat, val, ramps, dither={HAIR: 0.08})
    ink(g, mat, (HAIR,), (SKIN, WHITE, IRIS, LIP, MET, BG, ARM), 1)
    ink(g, mat, (SKIN,), (BG,), 2)
    ink(g, mat, (ARM, MET), (BG, SKIN), 1)
    return Portrait(g, pal)


BUILD = {24: vesna}

if __name__ == '__main__':
    import sys
    vesna().image(10).save(sys.argv[1] if len(sys.argv) > 1 else 'v5.png')
