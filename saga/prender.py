"""Portrait renderer, 5th generation (2026-12-17): paint a portrait at 4x resolution as materials + brightness
(a lit height-map face, hair as hundreds of shaded strands, drawn eyes), then reduce it to 48x48 and cel-shade each
material into its own short palette ramp, then ink the borders between materials the way the original anime
portraits are inked. Drawn from scratch; nothing comes from the original portrait pixels. Light: upper left."""
import math, random
import numpy as np

S = 4                     # supersampling
N = 48
H = N * S

# materials
BG, SKIN, HAIR, WHITE, IRIS, INK, LIP, ARM, CLOTH, MET, GLOW = range(11)


class Pic:
    def __init__(self):
        self.mat = np.full((H, H), BG, np.int16)
        self.val = np.zeros((H, H), np.float32)
        yy, xx = np.mgrid[0:H, 0:H]
        self.X = (xx + .5) / S            # pixel centres in 48-space
        self.Y = (yy + .5) / S

    # ------------------------------------------------------------- painting
    def put(self, mask, mat, val):
        self.mat[mask] = mat
        self.val[mask] = val if np.isscalar(val) else val[mask]

    def poly_mask(self, pts):
        from PIL import Image, ImageDraw
        im = Image.new('L', (H, H), 0)
        ImageDraw.Draw(im).polygon([(x * S, y * S) for x, y in pts], fill=1)
        return np.array(im, bool)

    def ellipse_mask(self, cx, cy, rx, ry, ang=0.0):
        dx, dy = self.X - cx, self.Y - cy
        c, s = math.cos(ang), math.sin(ang)
        u, v = dx * c + dy * s, -dx * s + dy * c
        return (u / rx) ** 2 + (v / ry) ** 2 <= 1

    def strand(self, pts, widths, mat, base, light=(-0.6, -0.8), shine=0.0, edge=0.25, under=None, keep=None):
        """a hair strand (or cloth fold): Catmull-Rom centreline + width profile (48-space). Value across the strand:
        rounded (bright at its middle, dark at the edges), brighter on the lit side; edge = how dark its rim gets.
        under: only paint where the current material is in this set; keep: never paint over these materials."""
        C = catmull(pts, 16)
        m = len(C)
        W = np.interp(np.linspace(0, 1, m), np.linspace(0, 1, len(widths)), widths)
        lx, ly = light
        for k in range(m):
            x, y = C[k]
            p0, p1 = C[max(0, k - 1)], C[min(m - 1, k + 1)]
            tx, ty = p1[0] - p0[0], p1[1] - p0[1]
            n = math.hypot(tx, ty) or 1
            nx, ny = -ty / n, tx / n
            if nx * lx + ny * ly < 0: nx, ny = -nx, -ny     # normal points towards the light
            w = max(W[k] / 2, 0.35)
            x0, x1 = int(max(0, (x - w - 1) * S)), int(min(H, (x + w + 1) * S + 1))
            y0, y1 = int(max(0, (y - w - 1) * S)), int(min(H, (y + w + 1) * S + 1))
            if x0 >= x1 or y0 >= y1: continue
            dx = self.X[y0:y1, x0:x1] - x; dy = self.Y[y0:y1, x0:x1] - y
            d = np.hypot(dx, dy)
            msk = d <= w
            if under is not None: msk &= np.isin(self.mat[y0:y1, x0:x1], under)
            if keep is not None: msk &= ~np.isin(self.mat[y0:y1, x0:x1], keep)
            u = (dx * nx + dy * ny) / w                     # +1 lit rim, -1 shadow rim
            t = k / (m - 1)
            v = base + 0.22 * np.sqrt(np.clip(1 - u * u, 0, 1)) + 0.12 * u - edge * (np.abs(u) > 0.78) \
                - 0.18 * t * t
            if shine: v = v + shine
            self.mat[y0:y1, x0:x1][msk] = mat
            self.val[y0:y1, x0:x1][msk] = v[msk]
        return C

    # ------------------------------------------------------------- reduce
    def reduce(self, priority=(INK, IRIS, WHITE, LIP, GLOW), share=0.3):
        """48x48 materials and mean values. A detail material wins a cell if it covers `share` of it."""
        mat = np.zeros((N, N), np.int16); val = np.zeros((N, N), np.float32)
        for y in range(N):
            for x in range(N):
                bm = self.mat[y * S:(y + 1) * S, x * S:(x + 1) * S].ravel()
                bv = self.val[y * S:(y + 1) * S, x * S:(x + 1) * S].ravel()
                cnt = np.bincount(bm, minlength=16)
                win = int(cnt.argmax())
                for p in priority:
                    if cnt[p] >= share * S * S and cnt[p] > 0:
                        win = p; break
                mat[y, x] = win
                val[y, x] = bv[bm == win].mean()
        return mat, val


def catmull(pts, steps=12):
    P = [pts[0]] + list(pts) + [pts[-1]]
    out = []
    for a in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[a - 1], P[a], P[a + 1], P[a + 2]
        for s in range(steps):
            t = s / steps
            out.append(tuple(.5 * (2 * p1[i] + (-p0[i] + p2[i]) * t + (2 * p0[i] - 5 * p1[i] + 4 * p2[i] - p3[i]) * t * t
                                   + (-p0[i] + 3 * p1[i] - 3 * p2[i] + p3[i]) * t ** 3) for i in (0, 1)))
    out.append(tuple(pts[-1]))
    return out


BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16.0 - 0.5


def quantize(mat, val, ramps, dither=None):
    """ramps: {material: [(threshold, slot), ...] ascending}; value >= threshold picks that slot (last match wins).
    dither: {material: amplitude} ordered dither to break bands into the original's checker transitions"""
    g = np.zeros((N, N), np.int16)
    for y in range(N):
        for x in range(N):
            m = int(mat[y, x]); v = float(val[y, x])
            if dither and m in dither: v += dither[m] * BAYER[y % 4, x % 4]
            r = ramps[m]
            slot = r[0][1]
            for th, sl in r:
                if v >= th: slot = sl
            g[y, x] = slot
    return g


def ink(g, mat, a, b, slot, side='a'):
    """put `slot` on the a-side pixels that touch material b (4-neighbour)"""
    add = []
    for y in range(N):
        for x in range(N):
            if mat[y, x] not in a: continue
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                X, Y = x + dx, y + dy
                if 0 <= X < N and 0 <= Y < N and mat[Y, X] in b: add.append((x, y)); break
    for x, y in add: g[y, x] = slot


def face_field(p, cx, ey, hw, chin, feats=None):
    """lit height-map face. hw(y) half width table [(y, w)], chin y. Returns lambert brightness on the face mask"""
    X, Y = p.X, p.Y
    w = np.interp(Y, [a for a, _ in hw], [b for _, b in hw])
    u = (X - cx) / w
    inside = (np.abs(u) < 1) & (Y <= chin) & (Y >= hw[0][0])
    v = (Y - ey) / 14.0
    z = np.sqrt(np.clip(1 - u * u, 0, 1)) * 10.0
    z += 3.0 * np.sqrt(np.clip(1 - ((Y - chin + 6) / 6.5) ** 2, 0, 1)) * (Y > chin - 6)  # rounded chin
    g = lambda cxx, cyy, rx, ry, a: a * np.exp(-(((X - cxx) / rx) ** 2 + ((Y - cyy) / ry) ** 2))
    # nose ridge growing to the tip, with a sharp underside
    t = np.clip((Y - (ey - 1)) / 8.0, 0, 1)
    ridge = 1.8 * t * np.exp(-((X - cx) / (0.9 + 1.2 * t)) ** 2) * (Y < ey + 7.5)
    z += ridge
    z += g(cx, ey + 7.0, 1.6, 1.0, 1.0)
    for s in (-1, 1):
        z += g(cx + s * 5.0, ey + 0.5, 3.0, 2.2, -1.6)       # eye sockets
        z += g(cx + s * 6.5, ey + 5.0, 2.6, 2.4, 0.9)        # cheekbones
    z += g(cx, ey - 4.5, 7, 1.6, 0.8)                        # brow
    z += g(cx, ey + 11.5, 2.6, 1.1, 0.6)                     # lower lip
    z += g(cx, ey + 10.0, 3.0, 0.6, -0.5)                    # mouth line
    if feats: z += feats(X, Y)
    zy, zx = np.gradient(z * S, axis=(0, 1))
    zx /= S; zy /= S
    nrm = np.sqrt(zx * zx + zy * zy + 1)
    L = np.array([-0.55, -0.50, 0.67]); L /= np.linalg.norm(L)
    lam = (-zx * L[0] - zy * L[1] + L[2]) / nrm
    return inside, lam


def to_image(g, pal, Z=8):
    from PIL import Image
    a = np.array([[(r * 36, gg * 36, b * 36) for r, gg, b in pal]], np.uint8)[0]
    im = Image.fromarray(a[np.clip(g, 0, 15)].astype(np.uint8), 'RGB')
    return im.resize((N * Z, N * Z), Image.NEAREST)


def md(g, pal):
    tiles = bytearray()
    for ty in range(6):
        for tx in range(6):
            for y in range(8):
                for x in range(0, 8, 2):
                    tiles.append((int(g[ty * 8 + y, tx * 8 + x]) << 4) | int(g[ty * 8 + y, tx * 8 + x + 1]))
    pb = b''.join(((b << 9) | (gg << 5) | (r << 1)).to_bytes(2, 'big') for r, gg, b in pal)
    return bytes(tiles), pb
