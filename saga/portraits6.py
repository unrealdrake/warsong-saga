"""Part II portraits (2026-12-17): the rest of the cast, built the same way as Vesna (saga/portraits5.py): painted at
4x as materials and tones by saga/prender.py, reduced to 48x48, cel-shaded per material, nose and mouth placed by
hand. Drawn from scratch. Light from the upper left, heads turned 3/4 to the right like Vesna."""
import math, random
import numpy as np
from prender import Pic, quantize, ink, BG, SKIN, HAIR, WHITE, IRIS, INK, LIP, ARM, CLOTH, MET, GLOW
from portraits5 import Portrait, shape, smooth, dome, eye34, stamp, decrumb, vesna

BEARD = 11                      # a material of its own (same ramp as the hair unless given)
MASK = 12
BONE = 13
SCALE = 14


# ---------------------------------------------------------------------------------------------------- parts
def stripes(p, step=9, w=1.6):
    p.val[:] = ((p.X + p.Y) % step < w) * 1.0


def back_hair_long(p, rnd, base=0.42, n=22, spread=1.0):
    p.put(p.ellipse_mask(25, 10, 21, 20), HAIR, 0.3)
    for i in range(n):
        t = i / (n - 1.0)
        s = -1 if t < .5 else 1
        f = abs(t - .5) * 2
        x0 = 25 + s * (2 + 10 * f)
        ph = rnd.uniform(0, 6.28)
        pts = [(x0, -6), (25 + s * (10 + 12 * f) * spread, 6), (25 + s * (15 + 9 * f) * spread + 1.5 * math.sin(ph), 20),
               (25 + s * (16 + 9 * f) * spread + 2 * math.sin(ph + 2), 34), (25 + s * (15 + 11 * f) * spread + 2.5 * math.sin(ph + 4), 50)]
        p.strand(pts, [7, 8.5, 8, 7, 5], HAIR, base + rnd.uniform(-.1, .1) - 0.1 * (s > 0), edge=0.4)
        if i % 2 == 0:
            p.strand([(x + s * 1.2, y) for x, y in pts[1:4]], [0.7, 0.8, 0.3], HAIR, 0.12, edge=0, under=(HAIR,))
    for j in range(7):
        y0 = -8 + j * 2.2
        p.strand([(16, y0), (8, y0 + 4), (1, y0 + 10), (-4, y0 + 18)], [6, 7, 6, 5], HAIR, base + rnd.uniform(-.08, .06), edge=0.4)
        if j % 2 == 0:
            p.strand([(30, y0), (40, y0 + 6), (45, y0 + 17), (48, y0 + 32)], [6, 7, 7, 6], HAIR, base - .06 + rnd.uniform(-.05, .05), edge=0.35)
    for s in (-1, 1):
        for j in range(4):
            x0 = 24 + s * (6 + j * 2.2)
            p.strand([(x0, 18), (x0 + s * 0.8, 30), (x0 + s * (1.5 + j * .4), 40), (x0 + s * (2 + j * .5), 49)],
                     [4, 4.5, 4.5, 4], HAIR, 0.3 + 0.04 * j - 0.06 * (s > 0), edge=0.45)


def back_hair_short(p, rnd, base=0.42, nape=33):
    """a man's head of hair: crown mass, short locks over the ears and the nape"""
    p.put(p.ellipse_mask(25, 14, 17, 17), HAIR, 0.3)
    for i in range(16):
        t = i / 15.0
        s = -1 if t < .5 else 1
        f = abs(t - .5) * 2
        x0 = 25 + s * (1 + 8 * f)
        pts = [(x0, -5), (25 + s * (8 + 7 * f), 4), (25 + s * (13 + 3 * f), 14), (25 + s * (13.5 + 2 * f), nape - 6 + 4 * f)]
        p.strand(pts, [6, 7, 6.5, 3], HAIR, base + rnd.uniform(-.1, .1) - 0.1 * (s > 0), edge=0.45)


def bangs_sweep(p, rnd, base=0.44, tips=None, lines=True):
    tips = tips or [(10.5, 27, 6.5), (15.5, 23.5, 6.5), (21.5, 24.5, 6.5), (26.8, 22.5, 6.0), (32.5, 23.5, 6.5), (38.5, 26, 6.5),
                    (43.5, 31, 8.0)]
    for k, (tx, ty, w) in enumerate(tips):
        r = (14 + k * 1.2, -5)
        m_ = (r[0] + (tx - r[0]) * 0.55 + 2.5 + 0.4 * k, 7 + 0.4 * k)
        mid2 = (m_[0] * .45 + tx * .55 + (2.2 if k > 2 else -2.2), m_[1] * .4 + ty * .6)
        hook = (tx + (1.8 if k > 3 else -1.8), ty + 1.2)
        p.strand([r, m_, mid2, (tx, ty), hook], [w, w, w * 0.8, 2.0, 0.4], HAIR, base + rnd.uniform(-.08, .08) - 0.05 * (k > 3), edge=0.5)
        q = [(r[0] - 1.2, r[1]), (m_[0] - 1.4, m_[1]), (mid2[0] - 1.1, mid2[1]), (tx - 0.4, ty - 3)]
        p.strand(q, [0.9, 1.0, 0.7, 0.3], HAIR, base + 0.18 - 0.12 * (k > 3), edge=0, under=(HAIR,))
        if lines:
            d = [(m_[0] + 1.6, m_[1] + 2), (mid2[0] + 1.3, mid2[1]), (tx + 0.6, ty - 2.5)]
            p.strand(d, [0.7, 0.8, 0.3], HAIR, 0.12, edge=0, under=(HAIR,))


def bangs_short(p, rnd, base=0.44, low=19.5):
    """short spiky locks of a man's fringe, combed to the right"""
    tips = [(13, low + 3), (17, low), (21.5, low + 1.5), (26, low - 1), (30.5, low + 0.5), (35, low - 0.5), (38.5, low + 4)]
    for k, (tx, ty) in enumerate(tips):
        r = (17 + k * 1.3, -3)
        m_ = (r[0] + (tx - r[0]) * 0.5 + 1.5, 6 + 0.3 * k)
        p.strand([r, m_, (tx + 0.8, ty - 4), (tx, ty)], [6, 6.5, 4.5, 0.5], HAIR, base + rnd.uniform(-.08, .08) - 0.05 * (k > 3), edge=0.5)
        p.strand([(r[0] - 1.2, r[1]), (m_[0] - 1.3, m_[1]), (tx - 0.3, ty - 4)], [0.9, 1.0, 0.4], HAIR, base + 0.18 - 0.1 * (k > 3),
                 edge=0, under=(HAIR,))
    # side locks over the temples
    p.strand([(13, 6), (10.5, 15), (10.8, 24)], [5, 5, 2], HAIR, base, edge=0.5)
    p.strand([(36, 6), (39, 15), (38.6, 25)], [5, 5, 2], HAIR, base - 0.08, edge=0.4)


def bangs_back(p, rnd, base=0.44):
    """hair combed back off a high forehead, a couple of loose locks falling over it"""
    for k in range(9):
        x0 = 11 + k * 3.4
        p.strand([(x0 + 2, 16 - abs(x0 - 25) * 0.15), (x0 + 3.5, 8), (x0 + 5, 0), (x0 + 6, -6)], [4.5, 5, 5, 4], HAIR,
                 base + rnd.uniform(-.08, .08) - 0.012 * (x0 - 15), edge=0.5)
    for tx, ty in ((22, 21), (25.5, 19.5)):
        p.strand([(tx + 3, 12), (tx + 1.5, 16), (tx, ty)], [2.6, 2.0, 0.4], HAIR, base + 0.05, edge=0.5)
    p.strand([(12.5, 12), (10.5, 18), (10.8, 25)], [4, 4, 1.5], HAIR, base, edge=0.5)
    p.strand([(37, 12), (39, 18), (38.6, 26)], [4, 4, 1.5], HAIR, base - 0.08, edge=0.4)


def shine(p, y=10.5, amt=0.5, xc=21, span=13.0, width=1.3):
    ring = y + ((p.X - xc) / span) ** 2 * 4.0
    dash = np.sin(p.X * 1.9 + 0.6 * np.sin(p.X * 0.7)) > -0.2
    band = (np.abs(p.Y - ring) < width) & dash & (p.mat == HAIR) & (p.val > 0.3)
    p.val += band * amt * np.clip(1.25 - (p.X - 10) / 26.0, 0.3, 1)
    halo = (np.abs(p.Y - ring) < width + 0.9) & ~band & (p.mat == HAIR) & (p.val > 0.3)
    p.val += halo * 0.12 * np.clip(1.2 - (p.X - 10) / 26.0, 0, 1)


FACE_F = [(11, 14), (24, 11), (38, 15), (38.2, 27), (36.4, 35), (32.5, 41.2), (28.8, 45.0), (26.2, 46.4), (23.6, 46.2), (21, 44.8),
          (17, 41.2), (12.3, 35.5), (10.2, 27)]
FACE_M = [(11, 14), (24, 11), (38, 15), (38.6, 27), (37.4, 35), (34.4, 41), (30.5, 45.4), (27.5, 46.8), (23, 46.6), (19.5, 45.0),
          (15.5, 40.6), (12, 35), (10.2, 27)]


FACE_M2 = [(11, 14), (24, 11), (38, 15), (38.8, 27), (38, 34), (35.5, 40), (31, 45), (27.5, 46.8), (22.5, 46.6), (18.5, 44.5),
           (14.5, 39.5), (11.6, 34), (10.2, 27)]


def face_male(p, gaunt=0.0, age=0, neck=True):
    """a grown man's face, lit hard from the upper left like the original male portraits: the far half of the face
    in shade from the nose ridge, a lit cheekbone with a hollow under it, deep eye sockets, a defined jaw"""
    if neck:
        shape(p, [(17, 36), (31, 36), (34, 48), (14, 48)], SKIN, 0.3, closed=False)
    fm = shape(p, FACE_M2, SKIN, 0.62)
    # far half in shade, from the nose ridge; deep rim on the far contour
    shape(p, [(29.5, 14), (40, 14), (40, 28), (39, 35), (36, 41), (31, 46), (27.5, 47.6), (27.2, 44), (29.6, 41), (30.6, 36),
              (29.6, 30), (29.2, 26), (30.2, 20)], SKIN, 0.3, under=(SKIN,))
    shape(p, [(37.2, 14), (40, 14), (40, 28), (39, 35), (36, 41), (31, 46), (28, 47.8), (27.5, 46.8), (32.5, 42.5), (36.2, 36), (37.6, 27)],
          SKIN, 0.06, under=(SKIN,))
    # shadow under the hairline, deep sockets under the brows
    shape(p, [(11, 17), (38, 17), (38, 23.6), (30, 23.6), (25, 22.5), (20, 23.2), (12, 24.5)], SKIN, 0.3, under=(SKIN,), closed=False)
    shape(p, [(14, 25.2), (23.5, 25.6), (24.2, 28.5), (15, 28)], SKIN, 0.3, under=(SKIN,))
    shape(p, [(27.8, 25.6), (35.5, 25.2), (35.6, 28), (28.2, 28.5)], SKIN, 0.08, under=(SKIN,))
    # near side: lit cheekbone, the hollow under it running down to the jaw, a darker jaw line
    shape(p, [(13.5, 31.2), (20.5, 31.6), (22, 33.2), (17, 34.4), (13.2, 33.6)], SKIN, 0.92 - 0.25 * gaunt, under=(SKIN,))
    p.strand([(12.6, 34.6), (16.5, 36.8), (20.5, 39.4), (22.6, 41.6)], [1.2 + gaunt, 1.6 + gaunt, 1.4 + gaunt, 0.6], SKIN, 0.3,
             edge=0, under=(SKIN,))
    p.strand([(12.2, 36), (14.8, 40.4), (18.6, 44.6), (22.6, 46.6)], [1.2, 1.4, 1.4, 1.0], SKIN, 0.3, edge=0, under=(SKIN,))
    # temple light, chin: lit front with a shade under the lower lip
    shape(p, [(12, 19), (16, 18.5), (15.5, 23.5), (12, 24)], SKIN, 0.9, under=(SKIN,))
    shape(p, [(22.6, 43.2), (26.6, 43.0), (26.4, 45.8), (23.6, 46.0)], SKIN, 0.9, under=(SKIN,))
    if neck:
        nk = p.poly_mask([(12, 40), (25, 49), (37, 40), (37, 48), (12, 48)]) & (p.mat == SKIN) & ~fm
        p.put(nk, SKIN, 0.06)
    if gaunt:
        p.strand([(14, 35), (18, 38), (21, 42)], [0.8, 1.0, 0.6], SKIN, 0.12, edge=0, under=(SKIN,))
        for ex in (18.6, 31.4):
            p.put(p.ellipse_mask(ex, 28.4, 5.0, 3.2) & fm & (p.mat == SKIN), SKIN, 0.06 if ex > 25 else 0.22)
    if age or gaunt:                            # weathered skin: a fine speckle like the original old men
        scale_texture(p, SKIN, 0.1 + 0.05 * age, 1.0, 7)
    if age:                                     # creases: forehead, crow's feet, under the eyes, nose-to-mouth folds
        for y in (17.4, 19.4, 21.4):
            p.strand([(15, y + 0.4), (20, y - 0.2), (26, y), (31, y + 0.4)], [0.5, 0.6, 0.6, 0.4], SKIN, 0.22, edge=0, under=(SKIN,))
        for ex in (18.6,):
            p.strand([(ex - 3.4, 31.2), (ex, 32.2), (ex + 3.2, 31.6)], [0.5, 0.6, 0.4], SKIN, 0.22, edge=0, under=(SKIN,))
            p.strand([(ex - 3.0, 32.8), (ex, 33.8), (ex + 2.6, 33.2)], [0.4, 0.5, 0.3], SKIN, 0.3, edge=0, under=(SKIN,))
            p.strand([(ex - 4.8, 27.8), (ex - 6, 29.6)], [0.5, 0.4], SKIN, 0.22, edge=0, under=(SKIN,))
            p.strand([(ex - 4.6, 29.6), (ex - 6.2, 31.6)], [0.5, 0.4], SKIN, 0.22, edge=0, under=(SKIN,))
        p.strand([(14, 36.5), (16, 39.5), (17.5, 42.5)], [0.5, 0.6, 0.4], SKIN, 0.25, edge=0, under=(SKIN,))
        p.strand([(24.6, 22.4), (24.8, 24.6)], [0.5, 0.4], SKIN, 0.2, edge=0, under=(SKIN,))      # frown line between the brows
        p.strand([(22, 35.6), (20.6, 38.4), (20.8, 41.2)], [0.6, 0.7, 0.4], SKIN, 0.2, edge=0, under=(SKIN,))
        p.strand([(30.6, 36.2), (31.6, 39), (31.4, 41.4)], [0.6, 0.7, 0.4], SKIN, 0.05, edge=0, under=(SKIN,))
    return fm


def face(p, male=False, gaunt=0.0, age=0, neck=True):
    """the face shape and its painted shading (3/4 to the right, lit from the upper left). Returns the face mask."""
    if male: return face_male(p, gaunt, age, neck)
    if neck:
        shape(p, [(17, 36), (31, 36), (33, 48), (15, 48)], SKIN, 0.32, closed=False)
    fm = shape(p, FACE_M if male else FACE_F, SKIN, 0.6)
    shape(p, [(35, 14), (39.5, 14), (39.5, 28), (38, 36), (34, 42), (28, 47.5), (26.5, 47.5), (32, 41), (34.8, 33), (35.6, 25)],
          SKIN, 0.32, under=(SKIN,))
    shape(p, [(36.8, 14), (39.5, 14), (39.5, 28), (38, 36), (34, 42), (28, 47.5), (27, 47.5), (32.6, 41), (35.8, 34), (36.8, 26)],
          SKIN, 0.08, under=(SKIN,))
    shape(p, [(11, 17), (38, 17), (38, 24.5), (33, 23.5), (30, 25.5), (27, 23.5), (23, 26), (20, 24.5), (16, 26), (12, 25)],
          SKIN, 0.3, under=(SKIN,), closed=False)
    shape(p, [(11.5, 33), (14, 36.5), (18, 39), (20, 40.2), (17.5, 40.6), (14, 38.8), (11.8, 36)], SKIN, 0.32, under=(SKIN,))
    if neck:
        nk = p.poly_mask([(13, 40), (25, 48.5), (36, 40), (36, 48), (13, 48)]) & (p.mat == SKIN) & ~fm
        p.put(nk, SKIN, 0.06)
    shape(p, [(15, 23.6), (23.5, 23.5), (24.5, 25.5), (15, 26)], SKIN, 0.32, under=(SKIN,))
    shape(p, [(27.5, 23.6), (35, 23.4), (35.5, 26), (28, 26)], SKIN, 0.32, under=(SKIN,))
    if gaunt:                                   # hollow cheeks and dark sockets
        shape(p, [(13, 33), (19, 35.5), (21, 39), (16, 39.5), (12.5, 36.5)], SKIN, 0.3, under=(SKIN,))
        shape(p, [(30.5, 34), (35, 32), (34.5, 38), (31, 39)], SKIN, 0.1, under=(SKIN,))
        for ex in (18.6, 31.4):
            p.put(p.ellipse_mask(ex, 28.2, 5.2, 3.4) & fm & (p.mat == SKIN), SKIN, 0.12 if ex > 25 else 0.28)
    shape(p, [(14, 31.5), (18.5, 32), (20, 34), (17.5, 36), (14.5, 34.5)], SKIN, 0.92 - 0.2 * gaunt, under=(SKIN,))
    shape(p, [(23.2, 42.8), (26.2, 42.6), (26.0, 45.4), (24.2, 45.6), (23.0, 44.6)], SKIN, 0.9, under=(SKIN,))
    if not male:
        shape(p, [(21.5, 39.0), (23.5, 41.6), (22.0, 42.5), (20.5, 41)], SKIN, 0.85, under=(SKIN,))
    if age:                                     # creases: under the eyes, nose-to-mouth folds
        for s, ex in ((-1, 18.6), (1, 31.4)):
            p.strand([(ex - 3, 31.0), (ex, 31.8), (ex + 3, 31.2)], [0.5, 0.6, 0.4], SKIN, 0.22, edge=0, under=(SKIN,))
        p.strand([(21.5, 35.5), (20.5, 38), (20.8, 40.5)], [0.5, 0.6, 0.4], SKIN, 0.22, edge=0, under=(SKIN,))
        p.strand([(30.5, 35.5), (31.5, 38), (31.2, 40.5)], [0.5, 0.6, 0.4], SKIN, 0.12, edge=0, under=(SKIN,))
    return fm


def eyes_brows(p, male=False, brow=HAIR, brow_v=0.05, glow=False, far_patch=False, h=None, bushy=False):
    if male:
        eye34(p, 18.6, 28.8, 7.0, h or 2.6)
        if not far_patch: eye34(p, 31.4, 28.8, 6.6, (h or 2.6) - 0.1, s_far=True)
        p.strand([(13.2, 25.6), (16.5, 24.8), (20.5, 25.0), (23.2, 26.2)], [1.2, 2.0, 1.8, 1.0], brow, brow_v, edge=0)
        if not far_patch:
            p.strand([(27.2, 26.2), (30.5, 24.9), (34.5, 24.8), (36.4, 25.6)], [1.0, 1.8, 1.6, 0.8], brow, brow_v, edge=0)
        if bushy:
            p.strand([(12.6, 25.0), (16.5, 23.6), (20.5, 23.8), (23.6, 25.4)], [1.4, 2.6, 2.4, 1.2], brow, brow_v, edge=0.3)
            p.strand([(13.4, 24.4), (17, 23.2), (21, 23.6)], [0.5, 0.7, 0.4], brow, brow_v + 0.3, edge=0, under=(brow,))
            if not far_patch:
                p.strand([(27, 25.4), (30.5, 23.8), (34.5, 23.7), (37, 24.8)], [1.2, 2.4, 2.2, 1.0], brow, brow_v - 0.1, edge=0.3)
    else:
        eye34(p, 18.6, 28.4, 7.8, h or 3.6)
        if not far_patch: eye34(p, 31.4, 28.4, 7.2, (h or 3.6) - 0.1, s_far=True)
        p.strand([(13.5, 24.8), (16.5, 23.3), (20.5, 23.2), (23, 24.1)], [0.6, 1.2, 1.0, 0.6], brow, brow_v, edge=0)
        p.strand([(27.5, 24.1), (31, 23.2), (34.5, 23.5), (36, 24.4)], [0.6, 1.0, 0.9, 0.5], brow, brow_v, edge=0)
    if glow:                                    # glowing eyes: the iris becomes light
        p.val[p.mat == IRIS] += 0.6


def pauldrons(p, rim=MET):
    for s, sx in ((-1, 5.5), (1, 44.5)):
        dome(p, sx - s * 1.5, 51, 12.5, 9.5, ARM, amb=-0.05 * (s > 0))
        r1 = p.ellipse_mask(sx - s * 1.5, 51, 12.5, 9.5) & ~p.ellipse_mask(sx - s * 1.5, 51.5, 11.3, 8.3)
        p.put(r1, rim, np.clip(0.75 - 0.035 * (p.X - 4) - 0.25 * (s > 0) - 0.06 * (p.Y - 43), 0, 1))
        dome(p, sx + s * 1.5, 46.5, 7.5, 4.5, ARM, amb=0.05 - 0.08 * (s > 0))
        r2 = p.ellipse_mask(sx + s * 1.5, 46.5, 7.5, 4.5) & ~p.ellipse_mask(sx + s * 1.5, 47.0, 6.4, 3.4)
        p.put(r2, rim, np.clip(0.85 - 0.3 * (s > 0) - 0.1 * (p.Y - 43), 0, 1))
        p.put(p.ellipse_mask(sx + s * 1.5, 44.6, 0.7, 0.6), rim, 1.0)


def gorget(p, mat=MET):
    gm = p.poly_mask(smooth([(16, 43.5), (24, 46), (32, 43.5), (33.5, 48), (24, 49.5), (14.5, 48)], closed=False))
    p.put(gm, mat, np.clip(0.95 - 0.04 * (p.X - 16), 0.2, 1))
    p.put(gm & (np.abs(p.Y - (45.8 + 0.02 * (p.X - 24) ** 2)) < 0.5), INK, 0)


def robe(p, mat=CLOTH, trim=None):
    """shoulders in cloth: two folds falling from the neck, a V collar"""
    for s in (-1, 1):
        shp = [(24 + s * 6, 40), (24 + s * 16, 41.5), (24 + s * 25, 46), (24 + s * 25, 49), (24 + s * 3, 49)]
        m = p.poly_mask(smooth(shp, closed=False))
        p.put(m, mat, np.clip(0.62 - 0.03 * s * (p.X - 24) - 0.04 * (p.Y - 42), 0, 1))
        for k in range(3):
            fx = 24 + s * (10 + k * 4.5)
            p.strand([(fx, 42), (fx + s * 1.2, 46), (fx + s * 1.5, 50)], [0.8, 1.0, 1.2], mat, 0.15, edge=0, under=(mat,))
    if trim is not None:
        for s in (-1, 1):
            p.strand([(24 + s * 6, 40), (24 + s * 3.5, 45), (24 + s * 1.5, 49)], [1.6, 1.8, 1.8], trim, 0.75 - 0.25 * (s > 0), edge=0.2)


def hood(p, mat=CLOTH, top=-2, wide=19.5, inner=True):
    """a deep hood round the head: the outer cloth, a fold over the brow, the dark inside"""
    out = [(25, top), (25 + wide, 10), (25 + wide + 2, 30), (25 + wide + 4, 49), (25 - wide - 4, 49), (25 - wide - 2, 30), (25 - wide, 10)]
    m = p.poly_mask(smooth(out))
    lam = 0.62 - 0.025 * (p.X - 14) - 0.012 * np.abs(p.Y - 18)
    p.put(m, mat, np.clip(lam, 0, 1))
    for s in (-1, 1):                           # folds down the sides
        for k in range(2):
            fx = 25 + s * (wide - 2 - k * 3)
            p.strand([(fx, 8), (fx + s * 1.5, 24), (fx + s * 2.5, 40), (fx + s * 3, 50)], [1.0, 1.2, 1.2, 1.0], mat, 0.15, edge=0, under=(mat,))
    if inner:
        opening = [(25, 9), (37, 15), (39.5, 30), (36, 44), (25, 49), (13, 44), (10.5, 30), (13, 15)]
        p.put(p.poly_mask(smooth(opening)), BG, 0.0)
        return opening


def beard(p, rnd, base=0.5, full=True, moustache=True, mat=BEARD):
    if full:
        p.strand([(12.5, 33), (14, 41), (19, 48), (24, 51)], [3, 5, 7, 8], mat, base, edge=0.4)
        p.strand([(37.8, 33), (36.5, 41), (31, 48), (26, 51)], [3, 5, 7, 8], mat, base - 0.15, edge=0.4)
        p.put(p.poly_mask(smooth([(17, 40), (24, 42.5), (32, 40), (31, 48), (24, 50), (17, 48)], closed=False)), mat, base)
        for k in range(9):
            x0 = 15 + k * 2.2
            p.strand([(x0, 40 + rnd.uniform(0, 1.5)), (x0 + (x0 - 25) * 0.08, 45), (x0 + (x0 - 25) * 0.15, 49.5)], [2.2, 2.6, 1.2], mat,
                     base + rnd.uniform(-.08, .1) - 0.1 * (x0 > 26), edge=0.45, under=(mat,))
    if moustache:
        for s in (-1, 1):
            p.strand([(25.5 + s * 0.4, 37.8), (25.5 + s * 3.2, 38.3), (25.5 + s * 5.4, 39.4), (25.5 + s * 6.4, 40.2)],
                     [2.6, 3.0, 2.2, 0.6], mat, base + 0.08 - 0.15 * (s > 0), edge=0.4)


def stubble(p, fm, amount=0.18):
    m = fm & (p.mat == SKIN) & (p.Y > 36) & (((p.X * 4).astype(int) + (p.Y * 4).astype(int)) % 3 == 0)
    jaw = p.poly_mask([(13, 34), (37, 34), (34, 42), (27, 47), (22, 47), (15, 41)])
    p.val -= (m & jaw) * amount


def turn_map(c_src=25.0, c_out=28.0):
    """forward map of x for a stronger 3/4 turn: the near side widens, the far side narrows"""
    return lambda x: x * c_out / c_src if x < c_src else c_out + (x - c_src) * (48 - c_out) / (48 - c_src)


def turn(p, c_src=25.0, c_out=28.0, tilt=0.0, piv=(25.0, 30.0)):
    """turn the whole painted head (resample mat and val): x is remapped so the face swings towards the far side,
    then the picture is tilted by `tilt` radians about piv"""
    X, Y = p.X, p.Y
    if tilt:
        c, s = math.cos(tilt), math.sin(tilt)
        dx, dy = X - piv[0], Y - piv[1]
        X, Y = piv[0] + dx * c + dy * s, piv[1] - dx * s + dy * c
    xs = np.where(X < c_out, X * c_src / c_out, c_src + (X - c_out) * (48 - c_src) / (48 - c_out))
    ix = np.clip((xs * 4).astype(int), 0, 191); iy = np.clip((Y * 4).astype(int), 0, 191)
    p.mat = p.mat[iy, ix]; p.val = p.val[iy, ix]


def soften(p, mats, r=6):
    """blur the tone inside each material (normalised box blur at 4x, radius r hi-res px): painted shadow edges turn
    into gradients, which the dithered reduction then renders as the original's smooth checker transitions"""
    for m in mats:
        msk = (p.mat == m).astype(np.float64)
        if not msk.any(): continue
        v = p.val * msk
        def box(a):
            c = np.cumsum(np.cumsum(np.pad(a, ((r + 1, r), (r + 1, r))), 0), 1)
            return c[2 * r + 1:, 2 * r + 1:] - c[:-2 * r - 1, 2 * r + 1:] - c[2 * r + 1:, :-2 * r - 1] + c[:-2 * r - 1, :-2 * r - 1]
        s = box(v) / np.maximum(box(msk), 1e-6)
        p.val = np.where(msk > 0, s, p.val).astype(np.float32)


def finish(p, pal, ramps, nose, mouth, inks=None, dither=None, mouth_at=(21, 38), nose_at=(24, 27), hair_mats=(HAIR, BEARD),
           turned=True, tilt=0.06):
    if turned:
        turn(p, tilt=tilt)
        f = turn_map()
        if nose: nose_at = (int(round(f(nose_at[0] + 2) - 2)), nose_at[1])
        if mouth: mouth_at = (int(round(f(mouth_at[0] + len(mouth[0]) / 2) - len(mouth[0]) / 2)), mouth_at[1])
    soften(p, [m for m in (SKIN, MASK, BONE, SCALE, CLOTH, ARM) if m in ramps])
    mat, val = p.reduce(priority=(INK, IRIS, WHITE, LIP, GLOW))
    g = quantize(mat, val, ramps, dither=dither or {HAIR: 0.03, BEARD: 0.03, SKIN: 0.16, MASK: 0.16, BONE: 0.14, SCALE: 0.1,
                                                     CLOTH: 0.12, ARM: 0.12})
    for m in hair_mats:
        if m in ramps: decrumb(g, mat, m)
    if nose: stamp(g, mat, nose, *nose_at)
    if mouth: stamp(g, mat, mouth, *mouth_at)
    others = tuple(m for m in (SKIN, WHITE, IRIS, LIP, MET, BG, ARM, CLOTH, MASK, BONE, SCALE, GLOW) if m in ramps)
    for m in hair_mats:
        if m in ramps: ink(g, mat, (m,), tuple(o for o in others if o != m) + tuple(h for h in hair_mats if h != m and h in ramps), 1)
    ink(g, mat, (SKIN,), (BG,), 2)
    for a, b, s in (inks or [((ARM, MET), (BG, SKIN), 1)]):
        ink(g, mat, a, b, s)
    return Portrait(g, pal)


NOSE_F = ['..53..', '..53..', '..533.', '..533.', '..5433', '..5433', '..5443', '..5543', '.35543', '.2..2.', '..333.']
NOSE_M = ['.53..', '.53..', '.53..', '.543.', '.543.', '.5443', '.5443', '.5543', '355432', '2.3222', '.3332.']
MOUTH_M = ['........3', '.3222222.', '..2...2..', '...333...']           # closed, a half smile
MOUTH_GRIM = ['.2222222.', '2.......2', '...333...']        # corners down, set jaw


# ---------------------------------------------------------------------------------------------------- the cast
def hadrian():
    """captain of Pythion's guard: short dark hair, a scar across the face, stubble, steel and a red cloak"""
    pal = [(0, 0, 0), (1, 0, 0),
           (3, 1, 0), (5, 3, 1), (7, 5, 2), (7, 6, 4),
           (1, 0, 0), (2, 1, 0), (3, 2, 1), (5, 3, 2),          # hair: dark brown
           (1, 0, 0), (4, 1, 1), (6, 2, 2),                     # red: bg, cloak
           (7, 7, 7), (4, 4, 5), (2, 2, 3)]                     # white, steel, dark steel
    p = Pic(); rnd = random.Random(33)
    stripes(p)
    back_hair_short(p, rnd, 0.42)
    robe(p, CLOTH)
    pauldrons(p)
    gorget(p)
    fm = face(p, male=True)
    stubble(p, fm, 0.1)
    eyes_brows(p, male=True)
    # the scar: from the far brow across the nose to the near cheek
    p.strand([(13.4, 30.6), (16.4, 33.6), (19.6, 37.2)], [0.8, 0.9, 0.5], SKIN, 0.12, edge=0, under=(SKIN,))      # scar on the near cheek
    p.strand([(13.0, 31.2), (16.0, 34.2), (19.2, 37.8)], [0.5, 0.6, 0.3], SKIN, 0.98, edge=0, under=(SKIN,))
    bangs_sweep(p, rnd, 0.42, tips=[(10.5, 26, 6.0), (15.5, 21.5, 6.0), (21, 24.5, 5.5), (26, 20.5, 5.0), (31.5, 22, 6.0),
                                   (37.5, 25, 6.0), (42.5, 30, 7.5)])
    shine(p, y=10, amt=0.4, width=1.1)
    ramps = {BG: [(0, 10), (0.5, 11)], SKIN: [(-9, 2), (0.2, 3), (0.45, 4), (0.8, 5)],
             HAIR: [(-9, 1), (0.22, 6), (0.42, 7), (0.62, 8), (0.8, 9)], WHITE: [(0, 14), (0.75, 13)],
             IRIS: [(-9, 1), (0.3, 15), (0.62, 14)], INK: [(-9, 1)], LIP: [(-9, 2)],
             ARM: [(-9, 15), (0.38, 14), (0.72, 13)], MET: [(-9, 15), (0.35, 14), (0.85, 13)], CLOTH: [(-9, 10), (0.35, 11), (0.7, 12)]}
    return finish(p, pal, ramps, NOSE_M, MOUTH_M, mouth_at=(21, 39), inks=[((ARM, MET), (BG, SKIN, CLOTH), 1), ((CLOTH,), (BG, SKIN), 1)])


def kord():
    """barbarian: wild red-brown hair, a red headband, a thick beard, an old scar over the eye, fur on the shoulders"""
    pal = [(0, 0, 0), (1, 0, 0),
           (3, 1, 0), (5, 3, 1), (6, 4, 2), (7, 6, 4),
           (2, 1, 0), (4, 1, 0), (6, 3, 1), (7, 5, 2),          # hair and beard: rust
           (1, 1, 2), (6, 1, 1), (7, 3, 2),                     # bg dark, headband red
           (7, 7, 6), (4, 3, 2), (6, 5, 4)]                     # white, fur dark, fur light
    p = Pic(); rnd = random.Random(35)
    stripes(p)
    back_hair_long(p, rnd, 0.42, n=18, spread=1.05)
    # fur collar: shaggy strands round the shoulders
    for k in range(26):
        x0 = rnd.uniform(-2, 50)
        y0 = 42 + rnd.uniform(-1.5, 2) + 0.004 * (x0 - 24) ** 2 * -1
        p.strand([(x0, y0), (x0 + rnd.uniform(-2, 2), y0 + 4), (x0 + rnd.uniform(-3, 3), y0 + 8)], [3, 3.5, 2], CLOTH,
                 0.5 + rnd.uniform(-.15, .15) - 0.012 * (x0 - 20), edge=0.4)
    fm = face(p, male=True)
    eyes_brows(p, male=True, brow=BEARD, brow_v=0.3)
    p.strand([(17.5, 22.5), (18.6, 27), (19.5, 32.5)], [0.9, 1.0, 0.6], SKIN, 0.95, edge=0, under=(SKIN, WHITE, IRIS, INK))   # scar
    p.strand([(17.0, 22.5), (18.1, 27), (19.0, 32.5)], [0.4, 0.5, 0.3], SKIN, 0.05, edge=0, under=(SKIN,))
    beard(p, rnd, 0.48)
    bangs_short(p, rnd, 0.46, low=17.5)
    # headband across the brow, knot trailing on the far side
    hb = p.poly_mask(smooth([(9, 15.5), (25, 13), (40, 15), (40, 18.5), (25, 16.5), (9, 19)], closed=False))
    p.put(hb, MET, np.clip(0.7 - 0.012 * (p.X - 10) - 0.08 * (p.Y - 15), 0, 1))
    p.strand([(40, 16.5), (43.5, 20), (45, 26)], [2.2, 2, 1.2], MET, 0.45, edge=0.4)
    shine(p, y=6.5, amt=0.35, width=1.0)
    ramps = {BG: [(0, 10), (0.5, 6)], SKIN: [(-9, 2), (0.2, 3), (0.45, 4), (0.8, 5)],
             HAIR: [(-9, 1), (0.22, 6), (0.42, 7), (0.62, 8), (0.8, 9)], BEARD: [(-9, 1), (0.22, 6), (0.42, 7), (0.62, 8), (0.8, 9)],
             WHITE: [(0, 14), (0.75, 13)], IRIS: [(-9, 1), (0.3, 6), (0.62, 7)], INK: [(-9, 1)],
             CLOTH: [(-9, 1), (0.3, 14), (0.62, 15)], MET: [(-9, 1), (0.3, 11), (0.68, 12)]}
    return finish(p, pal, ramps, NOSE_M, None, inks=[((MET,), (BG, SKIN, HAIR, BEARD), 1), ((CLOTH,), (BG, SKIN, BEARD, HAIR), 1)])


def kestrel():
    """old soldier, Momus' comrade: short grey hair, black eyepatch over the far eye, grey moustache, leather"""
    pal = [(0, 0, 0), (1, 0, 0),
           (3, 1, 0), (5, 3, 1), (6, 4, 2), (7, 6, 4),
           (2, 2, 2), (4, 4, 4), (5, 5, 5), (7, 7, 6),          # grey hair
           (1, 2, 1), (3, 2, 1), (5, 3, 2),                     # bg dark green, leather
           (7, 7, 7), (3, 3, 3), (2, 4, 2)]                     # white, grey, bg green
    p = Pic(); rnd = random.Random(59)
    stripes(p)
    back_hair_short(p, rnd, 0.45)
    robe(p, CLOTH)
    fm = face(p, male=True, age=1)
    eyes_brows(p, male=True, far_patch=True, brow=BEARD, brow_v=0.45, bushy=True, h=2.3)
    # eyepatch and its strap
    p.put(p.ellipse_mask(31.6, 28.6, 3.8, 3.0), INK, 0)
    p.put(p.ellipse_mask(31.0, 27.8, 1.2, 0.8), WHITE, 0.4)
    p.strand([(28, 26.5), (22, 22), (14, 18.5), (9, 17)], [0.9, 0.9, 0.9, 0.9], INK, 0, edge=0)
    p.strand([(35, 27.5), (39, 26.5), (41, 26)], [0.9, 0.9, 0.9], INK, 0, edge=0)
    p.strand([(27.2, 25.4), (30.5, 24.2), (34.5, 24.0)], [0.9, 1.4, 0.8], HAIR, 0.55, edge=0)
    beard(p, rnd, 0.55, full=False)
    kmouth = True
    bangs_sweep(p, rnd, 0.48, tips=[(11, 24, 6.0), (16, 20, 6.0), (21.5, 21.5, 5.5), (26.5, 19, 5.0), (31.5, 20.5, 6.0),
                                   (37.5, 23, 6.0), (42.5, 28, 7.5)])
    shine(p, y=7.5, amt=0.3, width=1.0)
    ramps = {BG: [(0, 10), (0.5, 15)], SKIN: [(-9, 2), (0.2, 3), (0.45, 4), (0.8, 5)],
             HAIR: [(-9, 1), (0.22, 6), (0.42, 7), (0.62, 8), (0.8, 9)], BEARD: [(-9, 1), (0.22, 6), (0.42, 7), (0.62, 8), (0.8, 9)],
             WHITE: [(0, 14), (0.75, 13)], IRIS: [(-9, 1), (0.3, 11), (0.62, 12)], INK: [(-9, 1)],
             CLOTH: [(-9, 1), (0.3, 11), (0.62, 12)]}
    return finish(p, pal, ramps, NOSE_M, ['...222...', '...333...'], mouth_at=(21, 41), inks=[((CLOTH,), (BG, SKIN), 1)])


def abbot():
    """Abbot Crane: an old monk in a deep dark-blue hood, white beard and brows, a deep-set calm gaze"""
    pal = [(0, 0, 0), (1, 0, 0),
           (3, 1, 0), (5, 3, 1), (6, 4, 2), (7, 6, 4),
           (3, 3, 3), (5, 5, 5), (6, 6, 6), (7, 7, 7),          # white beard
           (0, 0, 1), (1, 1, 3), (2, 2, 5),                     # hood: dark blue
           (7, 7, 7), (4, 4, 4), (3, 3, 6)]                     # white, grey, hood light
    p = Pic(); rnd = random.Random(34)
    stripes(p)
    hood(p, CLOTH, inner=True)
    fm = face(p, male=True, age=1, neck=False)
    p.put(fm & (p.Y < 22) & (p.mat == SKIN), SKIN, 0.3)      # hood shadow over the brow
    p.put(fm & (p.Y < 18.5) & (p.mat == SKIN), SKIN, 0.08)
    # the hood's front edge comes down over the forehead
    p.strand([(10, 20), (17, 15.2), (25, 13.6), (33, 15.0), (40, 19.5)], [3.2, 3.6, 3.6, 3.4, 3.0], CLOTH, 0.55, edge=0.4)
    eyes_brows(p, male=True, brow=BEARD, brow_v=0.62, h=2.2, bushy=True)
    beard(p, rnd, 0.62)
    ramps = {BG: [(0, 10), (0.5, 11)], SKIN: [(-9, 2), (0.2, 3), (0.45, 4), (0.8, 5)],
             BEARD: [(-9, 14), (0.3, 6), (0.45, 7), (0.62, 8), (0.8, 9)], WHITE: [(0, 14), (0.75, 13)],
             IRIS: [(-9, 1), (0.3, 6), (0.62, 7)], INK: [(-9, 1)], CLOTH: [(-9, 10), (0.3, 11), (0.55, 12), (0.75, 15)]}
    return finish(p, pal, ramps, NOSE_M, None, inks=[((CLOTH,), (BG, SKIN, BEARD), 1)], hair_mats=(BEARD,))


def pale_king():
    """the Pale King: drained grey skin, long white hair, a gold crown, cold glowing eyes, black armour with blue trim"""
    pal = [(0, 0, 0), (1, 0, 0),
           (1, 1, 2), (3, 3, 4), (4, 4, 5), (6, 6, 6),          # dead skin
           (2, 2, 3), (4, 4, 5), (6, 6, 6), (7, 7, 7),          # white hair
           (0, 0, 1), (1, 2, 4), (4, 6, 7),                     # dark blue, trim, glow
           (5, 4, 0), (7, 6, 2), (1, 1, 2)]                     # gold dark, gold light, black armour
    p = Pic(); rnd = random.Random(23)
    stripes(p)
    back_hair_long(p, rnd, 0.42, n=22)
    pauldrons(p, rim=CLOTH)                         # black plates with blue trim
    gorget(p, CLOTH)
    fm = face(p, male=True, gaunt=1.0)
    p.put(fm & (p.Y < 17), SKIN, 0.3)
    eyes_brows(p, male=True, glow=True, h=2.4, brow_v=0.3)
    # long hair parted in the middle, hanging straight past the face
    for s in (-1, 1):
        for k in range(3):
            x0 = 25 + s * (3 + k * 3)
            p.strand([(25 + s * 1, 8), (x0, 14), (x0 + s * 4, 24), (x0 + s * 5.5, 38), (x0 + s * 6, 50)], [4, 5, 5.5, 5, 4], HAIR,
                     0.5 - 0.06 * k - 0.12 * (s > 0), edge=0.5, keep=(SKIN, WHITE, IRIS, INK) if k == 0 else None)
    # crown: a band over the hair with three points and a blue stone
    for cx, ht in ((12, 5), (18.5, 7), (25, 9.5), (31.5, 7), (38, 5)):
        pk = p.poly_mask([(cx - 3, 13), (cx, 13 - 0.8 * ht), (cx + 3, 13)])
        p.put(pk, MET, np.clip(0.85 - 0.015 * (p.X - 10) - 0.35 * (p.X > cx), 0, 1))
    band = p.poly_mask(smooth([(9, 12.5), (25, 11), (41, 12.5), (41, 16.5), (25, 15), (9, 16.5)], closed=False))
    p.put(band, MET, np.clip(0.75 - 0.015 * (p.X - 10) - 0.1 * (p.Y - 11), 0, 1))
    p.put(band & (np.abs(p.Y - (14 + 0.004 * (p.X - 25) ** 2)) < 0.4), INK, 0)
    p.put(p.ellipse_mask(25, 13.7, 1.6, 1.4), GLOW, 0.75)
    
    ramps = {BG: [(0, 10), (0.5, 15)], SKIN: [(-9, 2), (0.2, 3), (0.45, 4), (0.8, 5)],
             HAIR: [(-9, 1), (0.22, 6), (0.42, 7), (0.62, 8), (0.8, 9)], WHITE: [(0, 3), (0.75, 4)],
             IRIS: [(-9, 1), (0.3, 11), (0.8, 12)], INK: [(-9, 1)], MET: [(-9, 1), (0.3, 13), (0.66, 14)],
             ARM: [(-9, 1), (0.45, 15), (0.8, 10)], CLOTH: [(-9, 10), (0.4, 11), (0.8, 12)], GLOW: [(-9, 11), (0.5, 12)]}
    return finish(p, pal, ramps, NOSE_M, MOUTH_GRIM, mouth_at=(21, 39),
                  inks=[((ARM, CLOTH, MET), (BG, SKIN), 1), ((MET,), (HAIR,), 1)])


def seraphine():
    """Seraphine: long silver-white hair, a gold circlet with a white stone, a gentle smile, white robe with gold trim"""
    pal = [(0, 0, 0), (1, 0, 0),
           (4, 2, 2), (6, 4, 3), (7, 5, 4), (7, 6, 5),
           (3, 3, 4), (5, 5, 6), (6, 6, 7), (7, 7, 7),          # silver hair
           (1, 1, 3), (3, 2, 5), (5, 4, 7),                     # violet: bg, eyes
           (7, 7, 7), (5, 5, 5), (6, 5, 1)]                     # white, grey, gold
    p = Pic(); rnd = random.Random(36)
    stripes(p)
    back_hair_long(p, rnd, 0.46, n=22, spread=0.95)
    robe(p, CLOTH, trim=MET)
    fm = face(p)
    eyes_brows(p, brow=HAIR, brow_v=0.25)
    bangs_sweep(p, rnd, 0.48, tips=[(11, 28, 6.5), (16, 22.5, 6.5), (21, 24, 6), (26.5, 21.5, 5.5), (32.5, 23.5, 6.5), (38.5, 27, 6.5),
                                   (43.5, 32, 8.0)], lines=False)
    circ = p.poly_mask(smooth([(9, 14.8), (25, 12.6), (40, 14.8), (40, 17.4), (25, 15.2), (9, 17.6)], closed=False))
    p.put(circ, MET, np.clip(0.85 - 0.012 * (p.X - 10), 0, 1))
    p.put(p.poly_mask([(24.6, 11.2), (26.4, 13.9), (24.6, 16.6), (22.8, 13.9)]), MET, 0.95)
    p.put(p.ellipse_mask(24.6, 13.9, 0.9, 1.1), WHITE, 1.0)
    shine(p, y=8.5, amt=0.45, width=1.2)
    ramps = {BG: [(0, 10), (0.5, 11)], SKIN: [(-9, 2), (0.2, 3), (0.45, 4), (0.8, 5)],
             HAIR: [(-9, 1), (0.22, 6), (0.42, 7), (0.62, 8), (0.8, 9)], WHITE: [(0, 14), (0.75, 13)],
             IRIS: [(-9, 1), (0.3, 11), (0.62, 12)], INK: [(-9, 1)], CLOTH: [(-9, 14), (0.4, 8), (0.62, 9)],
             MET: [(-9, 6), (0.3, 15), (0.92, 13)]}
    from portraits5 import NOSE, MOUTH
    return finish(p, pal, ramps, NOSE, MOUTH, nose_at=(23, 27), inks=[((CLOTH,), (BG, SKIN), 1), ((MET,), (BG,), 1)], hair_mats=(HAIR,))


# ---------------------------------------------------------------------------------------------------- not human
def herald():
    """the Masked Herald: a purple hood, a smooth white mask with two slits and purple sparks in them"""
    pal = [(0, 0, 0), (1, 0, 0),
           (3, 3, 4), (5, 5, 6), (6, 6, 7), (7, 7, 7),          # mask
           (1, 0, 2), (3, 1, 4), (5, 2, 6), (6, 4, 7),          # hood purple
           (0, 0, 1), (2, 0, 3), (7, 4, 7),                     # bg, bg stripes, eye spark
           (7, 7, 7), (4, 4, 5), (6, 6, 7)]                     # white, silver, silver light
    p = Pic(); rnd = random.Random(28)
    stripes(p)
    hood(p, CLOTH, top=-4, wide=20, inner=True)
    # the mask: a smooth oval face, the far side in shade, a ridge for the nose, two slits
    mk = shape(p, [(13, 13), (25, 10), (37, 13.5), (38, 27), (35.5, 38), (29, 46), (24, 47), (18, 43), (13, 35), (11.5, 25)], MASK, 0.75)
    shape(p, [(33.5, 13), (39, 13), (39, 28), (36, 39), (29, 47), (27, 47), (32, 39), (34.5, 28)], MASK, 0.35, under=(MASK,))
    shape(p, [(36.6, 14), (39, 14), (39, 28), (36.5, 39), (29, 47), (28, 47), (34, 39), (36.4, 28)], MASK, 0.12, under=(MASK,))
    shape(p, [(14, 30), (19, 31), (21, 35), (17, 37), (14, 34)], MASK, 0.95, under=(MASK,))
    shape(p, [(26.5, 26), (28.4, 27), (29.8, 35), (28.0, 36.5)], MASK, 0.4, under=(MASK,))           # nose ridge shade
    shape(p, [(25.2, 25.5), (26.2, 26), (27.2, 35), (26.0, 35)], MASK, 0.95, under=(MASK,))
    for ex, w, s in ((18.4, 8.4, -1), (31.8, 7.0, 1)):
        p.strand([(ex - s * w / 2, 25.2), (ex, 23.8), (ex + s * w / 2, 24.6)], [0.6, 0.9, 0.5], MASK, 0.3, edge=0, under=(MASK,))
        sl = p.ellipse_mask(ex, 28.2, w / 2, 1.35, -s * 0.28)
        p.put(sl & mk, INK, 0)
        p.put(p.ellipse_mask(ex + 0.3, 28.3, 1.0, 0.9) & mk, GLOW, 0.95)
        p.put(p.ellipse_mask(ex + 0.3, 28.3, 1.9, 1.0) & mk & (p.mat == INK), GLOW, 0.45)
        p.strand([(ex - 1, 30.5), (ex - 1.5, 33.5), (ex - 1.2, 36)], [0.6, 0.5, 0.2], MASK, 0.3, edge=0, under=(MASK,))  # a painted tear
    # painted violet ornament: a diamond on the brow, swirls from the slits to the temples
    p.put(p.poly_mask([(25.2, 15), (27.2, 18.5), (25.2, 22), (23.2, 18.5)]) & mk, CLOTH, 0.75)
    p.put(p.ellipse_mask(25.2, 18.5, 0.8, 1.2) & mk, GLOW, 0.95)
    p.strand([(14.4, 27.6), (13.4, 24.5), (15, 21.5), (18.5, 21)], [0.7, 0.8, 0.7, 0.3], CLOTH, 0.7, edge=0, under=(MASK,))
    p.strand([(35.4, 27.4), (36.2, 24.5), (34.8, 21.8), (31.8, 21.2)], [0.6, 0.7, 0.6, 0.3], CLOTH, 0.45, edge=0, under=(MASK,))
    p.strand([(20, 41.6), (25.5, 42.6), (30.5, 41.6)], [0.4, 0.5, 0.4], CLOTH, 0.6, edge=0, under=(MASK,))
    p.strand([(22, 40.5), (25.5, 41.2), (29.5, 40.5)], [0.4, 0.6, 0.4], MASK, 0.35, edge=0, under=(MASK,))   # carved mouth line
    # silver trim on the hood's edge and a clasp
    p.strand([(13, 15), (11, 30), (13, 44), (21, 49)], [1.3, 1.4, 1.4, 1.2], MET, 0.8, edge=0.2)
    p.strand([(37, 15), (39.5, 30), (37, 44), (29, 49)], [1.3, 1.4, 1.4, 1.2], MET, 0.45, edge=0.2)
    ramps = {BG: [(0, 10), (0.5, 11)], MASK: [(-9, 2), (0.25, 3), (0.55, 4), (0.85, 5)], CLOTH: [(-9, 6), (0.3, 7), (0.55, 8), (0.78, 9)],
             INK: [(-9, 1)], GLOW: [(-9, 9), (0.6, 12)], MET: [(-9, 14), (0.6, 15), (0.85, 13)]}
    return finish(p, pal, ramps, None, None, hair_mats=(), inks=[((CLOTH,), (BG, MASK), 1), ((MASK,), (BG,), 1)])


def lich():
    """the Lich: a skull in a green hood, cracked bone, green soul-fire in the sockets"""
    pal = [(0, 0, 0), (1, 0, 0),
           (2, 2, 1), (3, 3, 2), (5, 5, 3), (6, 6, 5),          # bone
           (0, 1, 0), (1, 3, 1), (2, 4, 2), (3, 5, 3),          # hood green
           (0, 0, 0), (0, 2, 1), (3, 7, 4),                     # bg, bg stripes, fire
           (7, 7, 7), (1, 6, 3), (5, 7, 5)]                     # white, fire mid, fire light
    p = Pic(); rnd = random.Random(60)
    stripes(p)
    hood(p, CLOTH, top=-4, wide=20, inner=True)
    # skull: cranium, cheekbones, upper jaw with teeth, no lower jaw in shadow
    sk = shape(p, [(13, 14), (25, 9.5), (37, 14), (38, 26), (35.5, 34), (31, 38), (30, 44), (21, 44.5), (19.5, 38), (14, 34), (11.5, 25)],
               BONE, 0.58)
    shape(p, [(33.5, 12), (39, 12), (39, 27), (36, 35), (31, 39), (30.5, 45), (29, 45), (29.5, 38), (33.5, 33), (34.5, 26)], BONE, 0.35, under=(BONE,))
    shape(p, [(36.5, 14), (39, 14), (39, 27), (36.5, 35), (32, 39), (31, 38), (34.5, 33), (36.2, 26)], BONE, 0.12, under=(BONE,))
    shape(p, [(14, 16), (22, 13), (20, 18), (15, 21)], BONE, 0.95, under=(BONE,))
    for ex, rx, s in ((19, 4.4, -1), (31, 3.8, 1)):                                    # sockets with fire, slanted
        p.put(p.ellipse_mask(ex, 27.6, rx, 3.6, s * 0.35) & sk, INK, 0)
        p.put(p.ellipse_mask(ex, 27.6, rx + 1.2, 4.6, s * 0.35) & sk & (p.mat == BONE), BONE, 0.2)
        p.put(p.ellipse_mask(ex + 0.3, 27.8, rx * 0.45, 1.3) & sk, GLOW, 0.95)
        p.put(p.ellipse_mask(ex + 0.3, 27.8, rx * 0.8, 2.0) & sk & (p.mat != GLOW), GLOW, 0.35)
    p.put(p.poly_mask([(25.4, 31.0), (27.4, 35.6), (23.6, 35.6)]) & sk, INK, 0)          # nose hole
    shape(p, [(13.5, 30), (19, 31.5), (20.5, 34), (16, 34.5)], BONE, 0.35, under=(BONE,))             # under the cheekbone
    for k in range(7):                                                                   # teeth
        x = 20.6 + k * 1.35
        p.put(p.poly_mask([(x, 38.2), (x + 1.1, 38.2), (x + 1.0, 42.5), (x + 0.1, 42.5)]) & sk, BONE, 0.9 - 0.08 * k)
        p.put(p.poly_mask([(x + 1.1, 38.2), (x + 1.35, 38.2), (x + 1.35, 42.5), (x + 1.1, 42.5)]) & sk, INK, 0)
    p.put(p.poly_mask([(20, 42.5), (30.5, 42.5), (30, 44.6), (21, 44.6)]), INK, 0)
    p.strand([(22, 10.5), (20.5, 14), (22.5, 17), (21, 20.5)], [0.6, 0.6, 0.5, 0.3], INK, 0, edge=0)  # cracks
    p.strand([(31, 12), (32.5, 15), (31.5, 17.5)], [0.5, 0.5, 0.3], INK, 0, edge=0)
    p.strand([(14.5, 23.5), (17, 22.8), (22, 23.2), (23.6, 24.6)], [0.8, 1.2, 1.0, 0.5], BONE, 0.2, edge=0, under=(BONE,))   # brow ridge shade
    p.strand([(27.5, 24.4), (30.5, 23.2), (34, 23.4)], [0.8, 1.1, 0.6], BONE, 0.1, edge=0, under=(BONE,))
    scale_texture(p, BONE, 0.2, 1.0, 60)
    # soul-fire wisps rising out of the hood
    for k in range(5):
        x0 = 12 + k * 6 + rnd.uniform(-1, 1)
        p.strand([(x0, 47), (x0 + rnd.uniform(-2, 2), 44), (x0 + rnd.uniform(-2, 2), 41.5)], [2.2, 1.6, 0.4], GLOW, 0.7, edge=0.2,
                 keep=(BONE,))
    ramps = {BG: [(0, 10), (0.5, 11)], BONE: [(-9, 2), (0.25, 3), (0.55, 4), (0.85, 5)], CLOTH: [(-9, 6), (0.3, 7), (0.55, 8), (0.78, 9)],
             INK: [(-9, 1)], GLOW: [(-9, 11), (0.3, 14), (0.6, 12), (0.85, 15)]}
    return finish(p, pal, ramps, None, None, hair_mats=(), inks=[((CLOTH,), (BG, BONE), 1), ((BONE,), (BG,), 1)])


def scale_texture(p, mat, amt=0.16, cell=1.0, seed=0):
    """speckled scales: a random tone offset per cell (48-space), the original's dithered hide"""
    rng = np.random.default_rng(seed)
    n = int(48 / cell) + 2
    noise = rng.uniform(-1, 1, (n, n))
    ix = np.clip((p.X / cell).astype(int), 0, n - 1); iy = np.clip((p.Y / cell).astype(int), 0, n - 1)
    p.val += (p.mat == mat) * noise[iy, ix] * amt


def dragon(kind):
    """dragon heads facing left, filling the frame like the original dragon portraits: open jaws with fangs, a
    burning eye under a horned brow, a crown of spines with glowing tips, speckled scales"""
    ash = kind == 'ash'
    pal = ([(0, 0, 0), (1, 0, 0),
            (1, 1, 1), (2, 2, 2), (3, 3, 3), (5, 4, 4),          # ash scales
            (2, 1, 1), (4, 3, 2), (6, 5, 4), (7, 7, 6),          # horn / bone / teeth
            (1, 0, 0), (3, 0, 0), (7, 3, 0),                     # bg dark red, bg stripe, ember
            (7, 7, 3), (5, 1, 0), (7, 5, 1)] if ash else
           [(0, 0, 0), (1, 0, 0),
            (0, 1, 1), (1, 2, 3), (2, 4, 4), (3, 6, 6),          # sea scales
            (1, 1, 2), (3, 4, 5), (5, 6, 7), (7, 7, 7),          # fins / teeth
            (0, 0, 2), (0, 1, 3), (2, 7, 7),                     # bg deep sea, stripe, glow
            (7, 7, 5), (1, 4, 6), (5, 7, 7)])                    # eye, glow dark, glow light
    p = Pic(); rnd = random.Random(46 if ash else 49)
    stripes(p)
    # crown of spines behind the head, sweeping up and to the right, lit at the tips
    # base (x, y), tip (x, y), base width: big horns first, then a fan of smaller spines down the neck, all curved back
    spines = [((30, 14), (37, 0.5), 5.0), ((35, 15), (46, 3), 4.6), ((38.5, 19), (48, 12), 3.8),
              ((40.5, 23.5), (48, 20.5), 3.0), ((42, 28), (48, 28.5), 2.4), ((25, 14), (27, 4.5), 3.0)]
    for k, ((bx, by), (tx, ty), w) in enumerate(spines):
        mx, my = (bx + tx) / 2 + 0.18 * (ty - by), (by + ty) / 2 - 0.18 * (tx - bx)      # bend backward
        p.strand([(bx, by), (mx, my), (tx, ty)], [w, w * 0.55, 0.3], BONE, 0.62 - 0.05 * k, edge=0.55)
        p.strand([((bx + 2 * mx) / 3, (by + 2 * my) / 3), (mx, my), (tx, ty)], [w * 0.22, w * 0.18, 0.2], GLOW, 0.8, edge=0)
    # neck from the lower right
    p.strand([(46, 52), (43, 40), (37, 30), (31, 24)], [20, 19, 16, 13], SCALE, 0.42, edge=0.3)
    for k in range(7):                                    # ridges across the neck
        y = 30 + k * 3
        p.strand([(31 + k * 1.6, y), (38 + k * 1.2, y + 1.6), (46, y + 1)], [0.7, 0.8, 0.6], SCALE, 0.1, edge=0, under=(SCALE,))
    # head
    head = [(1.5, 27.5), (5, 23), (12, 19.5), (20, 15.5), (28, 12), (35, 12.5), (40, 17), (41, 25), (37, 30), (31, 31.5), (20, 31),
            (10, 30.5), (3, 30)]
    hm = shape(p, head, SCALE, 0.6)
    shape(p, [(4, 23.5), (12, 19.8), (20, 15.8), (26, 13.5), (22, 18), (13, 22), (6, 25)], SCALE, 0.88, under=(SCALE,))   # lit snout
    shape(p, [(30, 22), (40, 18), (41, 25), (37, 30), (31, 31.5), (24, 31), (29, 27)], SCALE, 0.3, under=(SCALE,))       # shaded cheek
    # lower jaw, open
    jaw = [(4, 33.5), (12, 34.5), (22, 36), (31, 35.5), (36, 32), (37, 36), (32, 41), (22, 42), (12, 39.5), (5, 36.5)]
    shape(p, jaw, SCALE, 0.38)
    shape(p, [(5, 36.6), (12, 39.6), (22, 42), (31, 41), (24, 43), (12, 41.5)], SCALE, 0.1, under=(SCALE,))
    # mouth: dark gap with the fire (or the cold glow) inside, fangs top and bottom
    mouth = p.poly_mask(smooth([(3.5, 30.4), (16, 31.2), (30, 31.8), (35, 32.2), (30, 34.2), (16, 34.4), (4.5, 33.4)]))
    p.put(mouth, INK, 0)
    p.put(mouth & p.ellipse_mask(24, 33, 9, 1.0), GLOW, 0.6 if ash else 0.3)
    for k, x in enumerate((5.5, 12, 19.5, 26.5)):                 # big fangs down from the upper jaw
        p.put(p.poly_mask([(x - 0.6, 30.0), (x + 2.6, 30.4), (x + 0.9, 34.6 - 0.3 * k)]), BONE, 0.95 - 0.08 * k)
    for k, x in enumerate((9, 16, 23)):                            # and up from the lower jaw
        p.put(p.poly_mask([(x - 0.4, 34.8), (x + 2.6, 34.8), (x + 1.4, 31.2 + 0.2 * k)]), BONE, 0.75 - 0.08 * k)
    # nostril, horned brow, eye
    p.put(p.ellipse_mask(5.5, 25.6, 1.1, 0.7, -0.4), INK, 0)
    p.strand([(14, 21), (20, 17.2), (26, 16.2), (31, 17)], [1.4, 2.6, 2.2, 1.0], SCALE, 0.12, edge=0, under=(SCALE,))
    p.strand([(24, 16), (29, 11.5), (33, 6)], [3.0, 2.0, 0.4], BONE, 0.7, edge=0.5)           # brow horn
    eye = p.poly_mask([(18.0, 21.4), (26.0, 18.6), (27.8, 21.2), (20.8, 23.6)])
    p.put(eye, GLOW, 0.95)
    p.put(eye & p.ellipse_mask(23.6, 21.0, 0.45, 1.3), INK, 0)
    p.put(p.poly_mask([(18.5, 21.2), (25.5, 19.0), (25.6, 19.7), (19.4, 21.6)]), INK, 0)
    # cheek spikes and scale texture
    for k in range(3):
        bx, by = 33 + k * 2.5, 28 + k * 2
        p.strand([(bx, by), (bx + 4.5, by + 2.5 + k)], [2.0, 0.3], BONE, 0.5, edge=0.4)
    scale_texture(p, SCALE, 0.16, 1.0, 46 if ash else 49)
    for k in range(18):                                   # scale edges
        cx, cy = rnd.uniform(8, 44), rnd.uniform(14, 46)
        p.strand([(cx - 1.5, cy), (cx, cy + 0.9), (cx + 1.5, cy)], [0.5, 0.6, 0.5], SCALE, 0.12, edge=0, under=(SCALE,))
    if ash:
        for k in range(7):                                # ember cracks
            x0, y0 = 28 + rnd.uniform(0, 14), 24 + rnd.uniform(0, 20)
            p.strand([(x0, y0), (x0 + rnd.uniform(-2, 2), y0 + 2), (x0 + rnd.uniform(-2, 2), y0 + 3.5)], [0.6, 0.6, 0.3], GLOW, 0.55,
                     edge=0, under=(SCALE,))
        for k in range(5):                                # smoke and sparks out of the jaw
            x0 = rnd.uniform(0, 10)
            p.put(p.ellipse_mask(x0, 32 + rnd.uniform(-1, 2), 1.4, 1.0) & (p.mat == BG), GLOW, 0.35)
    else:
        # fins: webbed spines along the throat, lit at the edges
        for k in range(4):
            bx, by = 28 + k * 3.2, 38 + k * 0.6
            p.strand([(bx, by), (bx + 3 + k, by + 5), (bx + 4 + k * 1.5, by + 9)], [2.8, 2.0, 0.4], BONE, 0.5, edge=0.5)
    if ash:
        ramps = {BG: [(0, 10), (0.5, 11)], SCALE: [(-9, 2), (0.3, 3), (0.55, 4), (0.85, 5)], BONE: [(-9, 6), (0.35, 7), (0.6, 8), (0.85, 9)],
                 INK: [(-9, 1)], GLOW: [(-9, 14), (0.45, 12), (0.68, 15), (0.9, 13)]}
    else:
        ramps = {BG: [(0, 10), (0.5, 11)], SCALE: [(-9, 2), (0.3, 3), (0.55, 4), (0.85, 5)], BONE: [(-9, 6), (0.35, 7), (0.6, 8), (0.85, 9)],
                 INK: [(-9, 1)], GLOW: [(-9, 14), (0.45, 12), (0.68, 15), (0.9, 13)], CLOTH: [(-9, 6), (0.3, 7), (0.6, 8)]}
    return finish(p, pal, ramps, None, None, hair_mats=(), turned=False,
                  inks=[((SCALE, BONE, CLOTH), (BG,), 1), ((BONE,), (SCALE,), 1), ((CLOTH,), (SCALE,), 1), ((SCALE,), (INK,), 1)])


def ash_wyrm(): return dragon('ash')


def leviathan(): return dragon('sea')


BUILD = {23: pale_king, 24: vesna, 28: herald, 33: hadrian, 34: abbot, 35: kord, 36: seraphine, 59: kestrel, 60: lich,
         46: ash_wyrm, 49: leviathan}
NAMES = {23: 'Pale King', 24: 'Vesna', 28: 'Masked Herald', 33: 'Hadrian', 34: 'Abbot Crane', 35: 'Kord', 36: 'Seraphine',
         59: 'Kestrel', 60: 'Lich', 46: 'Ash Wyrm', 49: 'Leviathan'}
