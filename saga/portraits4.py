"""Part II portraits, 4th generation (2026-12-16): drawn from scratch (saga/pcanvas.py), built the way the original
anime portraits are built - hair mostly one base tone cut by many dark and light strands, a highlight ring on the
crown, pointed bangs, a face lit in hard bands with a near-black brown contour (black only where hair meets skin),
small precise eyes with shaded whites. Light from the upper left. No original pixels are used."""
import random
from pcanvas import Canvas, N, K
from portraits3 import face_poly, lerp_tab

CX = 24


def stripes(c, dark, light):
    for y in range(N):
        for x in range(N):
            c.g[y][x] = light if (x + y) % 7 in (0, 1) else dark
            c.layer[y][x] = 0


def flow_strands(c, base, tones, n, seed, region=None, flow=None, lmin=4, lmax=11):
    """streaks along the hair flow. tones: [(slot, weight, side)] side: 'L' only left of CX, 'R', or None"""
    rnd = random.Random(seed)
    for _ in range(n):
        x = rnd.uniform(0, 47); y = rnd.uniform(0, 47)
        if c.g[int(y)][int(x)] != base or (region and not region(x, y)): continue
        tot = sum(w for _, w, _ in tones); r = rnd.uniform(0, tot)
        for slot, w, side in tones:
            r -= w
            if r <= 0: break
        if side == 'L' and x > CX + 2: slot = tones[0][0]
        L = rnd.randint(lmin, lmax)
        for k in range(L):
            dx, dy = flow(x, y)
            xi, yi = int(x), int(y)
            if not (0 <= xi < N and 0 <= yi < N) or c.g[yi][xi] != base: break
            c.g[yi][xi] = slot
            x += dx; y += dy


def contour_between(c, a_slots, b_slots, ink):
    """ink every a-pixel that touches a b-pixel (4-neighbour)"""
    add = []
    for y in range(N):
        for x in range(N):
            if c.g[y][x] not in a_slots: continue
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                X, Y = x + dx, y + dy
                if 0 <= X < N and 0 <= Y < N and c.g[Y][X] in b_slots: add.append((x, y)); break
    for x, y in add: c.g[y][x] = ink


def vesna():
    pal = [(0, 0, 0), (1, 0, 0),
           (3, 2, 0), (6, 4, 1), (7, 6, 2), (7, 7, 5),          # 2-5 hair: dark, base, light, shine
           (3, 2, 1), (6, 4, 3), (7, 6, 4), (7, 7, 6),          # 6-9 skin: deep, shade, base, light (+eye white)
           (3, 3, 4), (0, 2, 5), (2, 5, 7),                     # 10 grey, 11-12 iris
           (1, 2, 5), (0, 0, 2), (2, 3, 6)]                     # 13 armour blue, 14 bg dark, 15 bg light / armour light
    HD, HB, HL, HS = 2, 3, 4, 5
    SD, SS, SB, SL = 6, 7, 8, 9
    c = Canvas(pal)
    stripes(c, 14, 13)
    hair = (HD, HB, HL, HS)

    # back hair mass
    c.poly([(24, 1), (16, 2), (10, 6), (6, 13), (4, 24), (3, 36), (2, 47), (46, 47), (45, 36), (44, 24), (42, 13), (38, 6), (32, 2)], HB)
    # shoulders: gorget and blue pauldrons
    c.poly([(16, 47), (17, 42), (24, 45), (31, 42), (32, 47)], 10)
    c.line(17, 43, 23, 46, 15); c.line(18, 45, 22, 47, 15)
    # neck
    c.poly([(19, 34), (29, 34), (29, 42), (24, 45), (19, 42)], SB)
    c.poly([(24, 38), (29, 35), (29, 42), (24, 45)], SS)
    c.poly([(19, 39), (24, 42), (29, 39), (29, 41), (24, 44), (19, 41)], SS)
    # face
    fh = [(9, 8), (16, 10), (27, 10), (30, 9.5), (34, 8), (37, 6), (39.5, 3.5), (41, 1)]
    c.poly(face_poly(fh, 9, 41), SB)
    c.poly([(30, 9), (35, 12), (34.5, 26), (33.5, 33), (30, 37), (26, 40), (25, 41), (29, 35), (31, 30), (32, 20)], SS, over=(SB,))
    c.poly([(34, 24), (34.5, 26), (33.5, 32), (30, 37), (26, 40.5), (25, 41), (29, 36.5), (32.5, 31.5)], SD, over=(SB, SS))
    c.poly([(16, 30), (19, 30), (17, 33)], SL, over=(SB,))      # lit cheek
    contour_between(c, (SB, SS, SD, SL), (14, 13), SD)                               # face edge: deep skin, not black

    # eyes (7x3), brows
    E = ['kkkkkkk.', 'kwghdgw.', '.wglldw.', '..ssss..']
    leg = {'k': K, 'w': SL, 'g': 10, 'h': SL, 'd': 11, 'l': 12, 's': SS}
    c.stamp(E, 15, 25, leg)
    c.stamp([r[::-1] for r in E], 26, 25, leg)
    c.px(14, 24, K); c.px(34, 24, K)
    c.line(15, 22, 21, 21, HD); c.line(16, 21, 20, 20, HD)
    c.line(27, 21, 33, 22, HD); c.line(28, 20, 32, 21, HD)
    # nose: lit bridge, shade under, nostril
    c.line(24, 27, 24, 32, SL); c.px(25, 33, SS); c.px(26, 33, SD); c.px(25, 34, SS); c.px(23, 34, SS)
    # mouth
    c.line(22, 37, 26, 37, SD); c.px(21, 36, SS); c.px(27, 36, SS)
    c.line(23, 38, 25, 38, SS); c.px(23, 39, SL)

    # crown and bangs over the forehead (pointed locks)
    c.poly([(24, 1), (16, 2), (11, 6), (9, 12), (14, 11), (20, 9), (28, 9), (34, 11), (39, 12), (37, 6), (32, 2)], HB)
    tips = [(13.5, 22), (19, 24), (24.5, 21), (29.5, 23), (34.5, 22)]
    notch = [(16.5, 16), (22, 17), (27, 16), (32, 16)]
    saw = [(12, 10)] + [p for pair in zip(tips, notch + [None]) for p in pair if p] + [(36, 10)]
    c.poly(saw + [(30, 7), (18, 7)], HB)
    # side locks framing the face, braid on the right
    c.poly([(10, 10), (14, 12), (15, 20), (14, 30), (14, 38), (12, 44), (10, 47), (6, 47), (8, 36), (8, 22)], HB)
    c.poly([(38, 10), (34, 12), (34, 20), (35, 28), (36, 34), (38, 30), (40, 22)], HB)

    for sx in (7, 41):                                       # domed shoulder plates
        lit = sx < CX
        c.ell(sx, 46, 10, 8.5, 13)
        c.ell(sx - 2.5, 43, 5.5, 3, 15, over=(13,))
        c.ell(sx - 3.5, 42, 2, 1, 5, over=(15,))
        c.ell(sx + 1, 48.5, 10, 4, 14, over=(13,))
        c.curve([(sx - 9, 45), (sx - 3, 40), (sx + 4, 40), (sx + 9.5, 44)], K)
        c.curve([(sx - 9, 47), (sx - 2, 43.5), (sx + 6, 43.5), (sx + 10, 47)], 10, over=(13, 15))
    for k, (bx, by) in enumerate([(38, 32), (39, 35.5), (40, 39), (40.5, 42.5), (41, 46)]):
        c.ell(bx, by, 3.2, 2.2, HB)
        c.ell(bx - 1, by - .6, 1.6, 1, HL, over=(HB,))
        c.line(bx - 3, by + 1.7, bx + 2.5, by - .5, K)
    # strands: flow outward-down from the parting
    def flow(x, y):
        if y < 10: return ((x - CX) * 0.08, 0.7)
        if y < 24 and 12 < x < 36: return ((x - CX) * 0.04, 1.0)
        return ((x - CX) * 0.015, 1.0)
    flow_strands(c, HB, [(HD, 6, None), (HL, 3, 'L'), (HD, 0, None)], 220, 11, flow=flow, lmin=7, lmax=16,
                region=lambda x, y: not (9 <= y <= 26 and 13 <= x <= 36))
    # strand gaps: long black lines that separate the locks
    gaps = [[(18, 3), (12, 9), (9, 18), (8, 30), (7, 40)], [(21, 3), (16, 9), (13, 16)],
            [(30, 3), (36, 9), (39, 18), (40, 26)], [(27, 3), (32, 8), (35, 13)],
            [(12, 26), (11, 36), (9, 45)], [(42, 16), (43, 28), (44, 38)], [(5, 26), (4, 38)]]
    for g in gaps: c.curve(g, K, over=(HB, HL, HD))
    for k, (nx, ny) in enumerate(notch):                     # gap lines from each notch up to the parting
        c.curve([(nx, ny), (nx + (24 - nx) * .35, ny - 5), (24 + (nx - 24) * .3, 6)], K, over=(HB, HL, HD))
    for (tx, ty), side in zip(tips, (-1, -1, 0, 1, 1)):      # light streak down the lit side of each lock
        c.curve([(tx - 1.5, ty - 3), (tx - 1 + (24 - tx) * .2, ty - 8), (tx + (24 - tx) * .4 - 1, 9)], HL, over=(HB, HD))
    # highlight ring on the crown
    for x in range(10, 38):
        y = 5 + ((x - CX + 3) / 13.0) ** 2 * 4
        for d in (0, 1, 2):
            yy = int(y + d)
            if c.g[yy][x] in (HB, HL, HD) and (x * 3 + d) % 7 not in (0,):
                c.g[yy][x] = HS if (x < CX + 2 and d < 2) else HL
    # ink where hair meets skin and between hair and background
    contour_between(c, (HB, HL, HS, HD), (SB, SS, SD, SL, 10, 11, 12), K)
    contour_between(c, (HB, HL, HS, HD), (14, 13), K)
    contour_between(c, (13, 15, 10), (14, SB, SS, SD, HB, HL, HD, HS), K)
    return c


BUILD = {24: vesna}

if __name__ == '__main__':
    import sys
    vesna().image(10).save(sys.argv[1] if len(sys.argv) > 1 else 'vesna4.png')
