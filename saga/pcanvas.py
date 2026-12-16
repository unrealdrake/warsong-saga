"""A small painter for 48x48 anime-style portraits (16 colours), drawn from scratch - nothing is copied from the
original portraits. It follows how they are made: a black contour round every part, 3-4 flat tones per material
(light, base, shadow, deep shadow) in hard bands, hair as separate strands with a highlight line and a dark gap, small
precise eyes with a catch-light. Light comes from the upper left."""
import math, random
N = 48
K = 1                                    # slot 1 is always the contour black; slot 0 is never used (transparent)


class Canvas:
    def __init__(self, pal):
        self.pal = [tuple(c) for c in pal] + [(0, 0, 0)] * (16 - len(pal))
        self.g = [[-1] * N for _ in range(N)]
        self.layer = [[0] * N for _ in range(N)]
        self.n = 0

    # ------------------------------------------------------------- primitives
    def px(self, x, y, i, force=True):
        x, y = int(round(x)), int(round(y))
        if 0 <= x < N and 0 <= y < N and (force or self.g[y][x] < 0):
            self.g[y][x] = i; self.layer[y][x] = self.n

    def part(self): self.n += 1

    def poly(self, pts, i, over=None):
        """even-odd scanline fill; over: only paint pixels whose current slot is in this set"""
        ys = [p[1] for p in pts]
        for y in range(max(0, int(math.floor(min(ys)))), min(N, int(math.ceil(max(ys))) + 1)):
            xs = []
            for a in range(len(pts)):
                (x0, y0), (x1, y1) = pts[a], pts[(a + 1) % len(pts)]
                if y0 == y1: continue
                if min(y0, y1) <= y + 0.5 < max(y0, y1):
                    xs.append(x0 + (y + 0.5 - y0) * (x1 - x0) / (y1 - y0))
            xs.sort()
            for k in range(0, len(xs) - 1, 2):
                for x in range(int(math.floor(xs[k] + 0.5)), int(math.floor(xs[k + 1] + 0.5))):
                    if 0 <= x < N and (over is None or self.g[y][x] in over): self.px(x, y, i)

    def ell(self, cx, cy, rx, ry, i, over=None):
        for y in range(int(cy - ry) - 1, int(cy + ry) + 2):
            for x in range(int(cx - rx) - 1, int(cx + rx) + 2):
                if ((x + .5 - cx) / rx) ** 2 + ((y + .5 - cy) / ry) ** 2 <= 1 and 0 <= x < N and 0 <= y < N:
                    if over is None or self.g[y][x] in over: self.px(x, y, i)

    def line(self, x0, y0, x1, y1, i, over=None):
        n = int(max(abs(x1 - x0), abs(y1 - y0))) * 2 + 1
        for k in range(n + 1):
            x = round(x0 + (x1 - x0) * k / n); y = round(y0 + (y1 - y0) * k / n)
            if 0 <= x < N and 0 <= y < N and (over is None or self.g[y][x] in over): self.px(x, y, i)

    def curve(self, pts, i, over=None, steps=24):
        """Catmull-Rom through pts, 1 px"""
        P = [pts[0]] + list(pts) + [pts[-1]]
        last = None
        for a in range(1, len(P) - 2):
            p0, p1, p2, p3 = P[a - 1], P[a], P[a + 1], P[a + 2]
            for s in range(steps):
                t = s / steps
                x = .5 * (2 * p1[0] + (-p0[0] + p2[0]) * t + (2 * p0[0] - 5 * p1[0] + 4 * p2[0] - p3[0]) * t * t + (-p0[0] + 3 * p1[0] - 3 * p2[0] + p3[0]) * t ** 3)
                y = .5 * (2 * p1[1] + (-p0[1] + p2[1]) * t + (2 * p0[1] - 5 * p1[1] + 4 * p2[1] - p3[1]) * t * t + (-p0[1] + 3 * p1[1] - 3 * p2[1] + p3[1]) * t ** 3)
                xi, yi = int(round(x)), int(round(y))
                if (xi, yi) != last:
                    if 0 <= xi < N and 0 <= yi < N and (over is None or self.g[yi][xi] in over): self.px(xi, yi, i)
                    last = (xi, yi)

    def samples(self, pts, steps=12):
        P = [pts[0]] + list(pts) + [pts[-1]]
        out = []
        for a in range(1, len(P) - 2):
            p0, p1, p2, p3 = P[a - 1], P[a], P[a + 1], P[a + 2]
            for s in range(steps):
                t = s / steps
                out.append((.5 * (2 * p1[0] + (-p0[0] + p2[0]) * t + (2 * p0[0] - 5 * p1[0] + 4 * p2[0] - p3[0]) * t * t + (-p0[0] + 3 * p1[0] - 3 * p2[0] + p3[0]) * t ** 3),
                            .5 * (2 * p1[1] + (-p0[1] + p2[1]) * t + (2 * p0[1] - 5 * p1[1] + 4 * p2[1] - p3[1]) * t * t + (-p0[1] + 3 * p1[1] - 3 * p2[1] + p3[1]) * t ** 3)))
        out.append(pts[-1])
        return out

    def lock(self, left, right, base, edge=K, light=None, shade=None, over=None):
        """a lock of hair (or a fold of cloth): a ribbon between two curves. base fill, a black line down the right
        edge, a light line just inside the left edge (light), a shade line inside the right edge (shade)."""
        L, R = self.samples(left), self.samples(right)
        self.poly(L + R[::-1], base, over)
        if light is not None:
            self.curve([(x + 1.2, y) for x, y in L[::4]] + [(L[-1][0] + 1.2, L[-1][1])], light, over=(base,))
        if shade is not None:
            self.curve([(x - 1.2, y) for x, y in R[::4]] + [(R[-1][0] - 1.2, R[-1][1])], shade, over=(base,))
        if edge is not None:
            self.curve(list(right), edge, over)

    def dither(self, pts, a, b, over=None, phase=0):
        """checkerboard of a and b inside a polygon (the original blends tones this way)"""
        ys = [p[1] for p in pts]; xs = [p[0] for p in pts]
        tmp = Canvas(self.pal)
        tmp.poly(pts, 1)
        for y in range(max(0, int(min(ys))), min(N, int(max(ys)) + 1)):
            for x in range(max(0, int(min(xs))), min(N, int(max(xs)) + 1)):
                if tmp.g[y][x] == 1 and (over is None or self.g[y][x] in over):
                    self.px(x, y, a if (x + y + phase) % 2 == 0 else b)

    def ribbon(self, center, widths, base, light=None, dark=None, edge=K, hi=None, over=None, ticks=0, seed=0, edge_l=None):
        """a tapering lock: centreline (Catmull points) + width at each point. The light side is the left one (light comes from
        the upper left): a light band inside the left edge, a dark band inside the right edge, a black line on the right
        edge, a few short strand ticks along the middle."""
        C = self.samples(center, 14)
        m = len(C); W = []
        for k in range(m):
            t = k / max(1, m - 1) * (len(widths) - 1); a = min(int(t), len(widths) - 2); f = t - a
            W.append(widths[a] + (widths[a + 1] - widths[a]) * f)
        Lf, Rt, Ld, Rd = [], [], [], []
        for k in range(m):
            p0, p1 = C[max(0, k - 1)], C[min(m - 1, k + 1)]
            tx, ty = p1[0] - p0[0], p1[1] - p0[1]; n = math.hypot(tx, ty) or 1
            nx, ny = -ty / n, tx / n                      # normal (points to the left of the travel direction)
            if nx > 0 or (nx == 0 and ny > 0): nx, ny = -nx, -ny      # always make "L" the screen-left side
            x, y = C[k]; w = W[k] / 2
            Lf.append((x + nx * w, y + ny * w)); Rt.append((x - nx * w, y - ny * w))
            Ld.append((x + nx * w * .45, y + ny * w * .45)); Rd.append((x - nx * w * .45, y - ny * w * .45))
        self.poly(Lf + Rt[::-1], base, over)
        if dark is not None:
            self.poly(Ld[::1] + Rt[::-1], dark, over=(base,)) if False else self.poly(Rd + Rt[::-1], dark, over=(base,))
        if light is not None: self.poly(Lf + Ld[::-1], light, over=(base,))
        if hi is not None:
            for k in range(m // 4, m * 3 // 4):
                x, y = Lf[k][0] * .5 + C[k][0] * .5, Lf[k][1] * .5 + C[k][1] * .5
                if k % 3 != 2: self.px(x, y, hi, ) if True else None
        if edge is not None:
            for k in range(m): self.px(Rt[k][0], Rt[k][1], edge)
        if edge_l is not None:
            for k in range(m): self.px(Lf[k][0], Lf[k][1], edge_l)
        if ticks:
            for k in range(2, m - 2, 3):
                x, y = C[k]
                self.px(x + (k % 5 - 2) * W[k] / 6, y, dark if (k // 3) % 2 else (light or base), ) if True else None
        return C, W

    def stamp(self, rows, x0, y0, legend):
        """rows of characters ('.' = untouched) painted through legend"""
        for j, r in enumerate(rows):
            for k, ch in enumerate(r):
                if ch != '.' and ch != ' ': self.px(x0 + k, y0 + j, legend[ch])

    # ------------------------------------------------------------- passes
    def outline(self, slots=None, i=K, only_over=None):
        """black contour: every painted pixel that touches an unpainted one (or another part) on its lower-right is
        left alone; the touching neighbour on the OUTSIDE gets the line (so the shape keeps its size)"""
        add = []
        for y in range(N):
            for x in range(N):
                if self.g[y][x] < 0: continue
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    X, Y = x + dx, y + dy
                    if 0 <= X < N and 0 <= Y < N and self.g[Y][X] < 0: add.append((X, Y))
        for x, y in add: self.g[y][x] = i

    def edge(self, i=K, parts=None):
        """a contour between a part and what lies behind it: pixels of the part that touch a different part get i"""
        add = []
        for y in range(N):
            for x in range(N):
                if parts is not None and self.layer[y][x] not in parts: continue
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    X, Y = x + dx, y + dy
                    if 0 <= X < N and 0 <= Y < N and self.layer[Y][X] != self.layer[y][x] and self.layer[Y][X] < self.layer[y][x]:
                        add.append((x, y)); break
        for x, y in add: self.g[y][x] = i

    def fill_unset(self, i):
        for y in range(N):
            for x in range(N):
                if self.g[y][x] < 0: self.g[y][x] = i

    # ------------------------------------------------------------- output
    def md(self):
        g = [[max(0, v) for v in r] for r in self.g]
        tiles = bytearray()
        for ty in range(6):
            for tx in range(6):
                for y in range(8):
                    for x in range(0, 8, 2):
                        tiles.append((g[ty * 8 + y][tx * 8 + x] << 4) | g[ty * 8 + y][tx * 8 + x + 1])
        pb = b''.join(((b << 9) | (gg << 5) | (r << 1)).to_bytes(2, 'big') for r, gg, b in self.pal)
        return bytes(tiles), pb

    def image(self, Z=1):
        from PIL import Image
        im = Image.new('RGB', (N * Z, N * Z))
        for y in range(N):
            for x in range(N):
                r, g, b = self.pal[max(0, self.g[y][x])]
                im.paste((r * 36, g * 36, b * 36), (x * Z, y * Z, (x + 1) * Z, (y + 1) * Z))
        return im
