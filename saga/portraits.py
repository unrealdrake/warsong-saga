"""New portraits (48x48, 16 colours) for the Part II characters, painted from scratch (2026-12-08).

They replaced palette shifts of original portraits (content.PORTRAITS), which made new people look like recoloured
old ones. Each portrait is built from shaded volumes: every shape is an ellipsoid or a slab with a surface normal,
lit from the upper left, quantised onto the ramp of its material with ordered dithering, and edged with a dark line
where it overlaps what lies behind it - the way the original 16-colour portraits model faces, hair and armour.
Index 0 stays unused (transparent), 1 is the outline black; the other 14 come from the portrait's own ramps."""
import math

BAYER = [[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]
L = (-0.55, -0.62, 0.56)
_n = math.sqrt(sum(v * v for v in L)); L = tuple(v / _n for v in L)
N = 48


class Portrait:
    def __init__(self, ramps, bg):
        """ramps: name -> list of (r, g, b) 0..7 from dark to light; bg: name of the background ramp"""
        self.ramps = ramps
        self.mat = [[bg] * N for _ in range(N)]
        self.val = [[0.5] * N for _ in range(N)]
        self.lay = [[0] * N for _ in range(N)]
        self.edge = [[False] * N for _ in range(N)]
        self.fixed = [[None] * N for _ in range(N)]
        self.flat = set()
        self.n = 0
        self.bg = bg

    # ---- shading helpers
    @staticmethod
    def lit(nx, ny, nz, amb=0.22, k=0.85):
        return amb + k * max(0.0, nx * L[0] + ny * L[1] + nz * L[2])

    def _begin(self):
        self.n += 1
        self.cur = []

    def _set(self, x, y, m, v):
        if 0 <= x < N and 0 <= y < N:
            self.mat[y][x] = m; self.val[y][x] = v; self.lay[y][x] = self.n; self.fixed[y][x] = None
            self.edge[y][x] = False; self.flat.discard((x, y))
            self.cur.append((x, y))

    def _end(self, outline):
        if not outline: return
        mine = set(self.cur)
        for x, y in self.cur:
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                X, Y = x + dx, y + dy
                if 0 <= X < N and 0 <= Y < N and (X, Y) not in mine and self.lay[Y][X] < self.n:
                    self.edge[y][x] = True
                    break

    # ---- primitives
    def blob(self, cx, cy, rx, ry, m, outline=True, ang=0.0, amb=0.22, flat=0.0, clip=None):
        """an ellipsoid volume; flat 0..1 flattens its relief; clip(x, y) -> bool limits it"""
        self._begin()
        ca, sa = math.cos(ang), math.sin(ang)
        for y in range(N):
            for x in range(N):
                dx, dy = x + 0.5 - cx, y + 0.5 - cy
                u, v = (dx * ca + dy * sa) / rx, (-dx * sa + dy * ca) / ry
                d = u * u + v * v
                if d <= 1.0 and (clip is None or clip(x, y)):
                    nz = math.sqrt(max(0.0, 1 - d))
                    nx = (u * ca - v * sa) * (1 - flat); ny = (u * sa + v * ca) * (1 - flat)
                    l = math.sqrt(nx * nx + ny * ny + nz * nz) or 1
                    self._set(x, y, m, self.lit(nx / l, ny / l, nz / l, amb))
        self._end(outline)

    def poly(self, pts, m, outline=True, grad=None, v=None, amb=0.22):
        """a slab; grad = (nx, ny) tilt of its surface (light falls by it), or v = fixed brightness 0..1"""
        self._begin()
        nx, ny = grad or (0.0, 0.0)
        nz = math.sqrt(max(0.05, 1 - nx * nx - ny * ny))
        val = v if v is not None else self.lit(nx, ny, nz, amb)
        xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
        for y in range(max(0, int(min(ys))), min(N, int(max(ys)) + 1)):
            for x in range(max(0, int(min(xs))), min(N, int(max(xs)) + 1)):
                px, py, inside = x + 0.5, y + 0.5, False
                j = len(pts) - 1
                for i in range(len(pts)):
                    xi, yi = pts[i]; xj, yj = pts[j]
                    if (yi > py) != (yj > py) and px < (xj - xi) * (py - yi) / (yj - yi + 1e-9) + xi:
                        inside = not inside
                    j = i
                if inside: self._set(x, y, m, val); self.flat.add((x, y))
        self._end(outline)

    def tube(self, pts, m, w=2.0, outline=True, amb=0.22, v=None):
        """a rounded strand / limb along points, w pixels wide, shaded across its width"""
        self._begin()
        seen = {}
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            L_ = math.hypot(x1 - x0, y1 - y0) or 1
            tx, ty = (x1 - x0) / L_, (y1 - y0) / L_
            nx_, ny_ = -ty, tx
            steps = int(L_ * 3) + 1
            for k in range(steps + 1):
                cx, cy = x0 + (x1 - x0) * k / steps, y0 + (y1 - y0) * k / steps
                for s in range(-int(w * 2), int(w * 2) + 1):
                    o = s / 4.0
                    if abs(o) > w / 2: continue
                    X, Y = int(cx + nx_ * o), int(cy + ny_ * o)
                    r = o / (w / 2 + 1e-6)
                    nz = math.sqrt(max(0.0, 1 - r * r))
                    val = v if v is not None else self.lit(nx_ * r, ny_ * r, nz, amb)
                    if (X, Y) not in seen or abs(o) < seen[(X, Y)]:
                        seen[(X, Y)] = abs(o)
                        self._set(X, Y, m, val)
        self._end(outline)

    def px(self, pts, m, tone):
        """explicit pixels at a ramp tone (-1 = outline black)"""
        for x, y in pts:
            x, y = int(x), int(y)
            if 0 <= x < N and 0 <= y < N:
                self.mat[y][x] = m; self.fixed[y][x] = tone; self.edge[y][x] = False

    def line(self, pts, m, tone):
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            n = int(max(abs(x1 - x0), abs(y1 - y0))) + 1
            self.px([(round(x0 + (x1 - x0) * k / n), round(y0 + (y1 - y0) * k / n)) for k in range(n + 1)], m, tone)

    def shade(self, clip, d, m=None):
        """darken (d < 0) or lighten the painted pixels where clip(x, y)"""
        for y in range(N):
            for x in range(N):
                if clip(x, y) and (m is None or self.mat[y][x] == m): self.val[y][x] += d

    # ---- composing
    def palette(self):
        cols = [(0, 0, 0)]
        for ramp in self.ramps.values():
            for c in ramp:
                if c not in cols: cols.append(c)
        alias = {c: c for c in cols}
        while len(set(alias.values())) > 15:                 # merge the two closest colours (never the black)
            live = sorted(set(alias.values()), key=cols.index)
            best = None
            for i, a in enumerate(live):
                for b in live[i + 1:]:
                    if a == (0, 0, 0): continue
                    d = sum((p - q) ** 2 for p, q in zip(a, b))
                    if best is None or d < best[0]: best = (d, a, b)
            _, a, b = best
            for k, v in alias.items():
                if v == b: alias[k] = a
        order = sorted(set(alias.values()), key=cols.index)
        index = {name: [order.index(alias[c]) + 1 for c in ramp] for name, ramp in self.ramps.items()}
        return order, index

    def pixels(self):
        order, index = self.palette()
        out = [[0] * N for _ in range(N)]
        for y in range(N):
            for x in range(N):
                m = self.mat[y][x]
                ramp = index[m]
                t = self.fixed[y][x]
                if t is not None:
                    out[y][x] = 1 if t == -1 else ramp[min(t, len(ramp) - 1)]
                    continue
                if self.edge[y][x]:
                    out[y][x] = 1 if self.lay[y][x] and m != self.bg else ramp[0]
                    continue
                v = max(0.0, min(0.999, self.val[y][x]))
                f = v * len(ramp) + (0 if (x, y) in self.flat else (BAYER[y % 4][x % 4] / 16.0 - 0.5) * 0.55)
                out[y][x] = ramp[max(0, min(len(ramp) - 1, int(f)))]
        return out, [(0, 0, 0)] + order

    def md(self):
        """(36 tiles 4bpp row-major, 32-byte palette)"""
        px, pal = self.pixels()
        tiles = bytearray()
        for ty in range(6):
            for tx in range(6):
                for y in range(8):
                    for x in range(0, 8, 2):
                        tiles.append((px[ty * 8 + y][tx * 8 + x] << 4) | px[ty * 8 + y][tx * 8 + x + 1])
        pal = (pal + [(0, 0, 0)] * 16)[:16]
        pb = b''.join(((b << 9) | (g << 5) | (r << 1)).to_bytes(2, 'big') for r, g, b in pal)
        return bytes(tiles), pb


# ------------------------------------------------------------------ parts
def background(p, m, stripes=None):
    """a vertical gradient (dark at the bottom) with optional diagonal stripes, like the original panels"""
    n = len(p.ramps[m])
    for y in range(N):
        for x in range(N):
            t = max(0, n - 2) if y < 20 else 0
            if 18 <= y < 22: t = max(0, n - 2) if (x + y) % 2 else 0
            if stripes and x % stripes == 0: t = max(0, t - 1)
            p.mat[y][x] = m; p.fixed[y][x] = min(t, n - 1)


def face(p, cx, cy, look):
    """a front-facing head: skull/jaw, ears, eyes, brows, nose, mouth. look: skin ramp name, eye ramp name,
    width w (default 9), jaw j, age (0 young .. 2 old), eyes 'open' | 'narrow' | 'glow', mouth 'flat' | 'grim' | 'smile'"""
    s, e = look['skin'], look.get('eye', look['skin'])
    w = look.get('w', 9.0); j = look.get('jaw', 1.0)
    p.blob(cx - w + 0.5, cy + 1, 2.0, 3.0, s)                                               # ears
    p.blob(cx + w - 0.5, cy + 1, 2.0, 3.0, s)
    p.blob(cx, cy - 1, w, 11.0, s, flat=0.25)                                              # cranium + face
    p.poly([(cx - w + 0.8, cy + 1), (cx + w - 0.8, cy + 1), (cx + w * 0.55 * j, cy + 10), (cx + 2.5, cy + 13),
            (cx - 2.5, cy + 13), (cx - w * 0.55 * j, cy + 10)], s, outline=False, grad=(0.0, 0.25))
    # model the whole face as one rounded volume, then carve the planes of a grown face: brow ridge, eye sockets,
    # cheekbones, the hollow under them, the shadow side, the chin
    ey = cy + 1
    for y in range(N):
        for x in range(N):
            if p.mat[y][x] != s or abs(x + 0.5 - cx) > w + 2.5 or not (cy - 13 < y < cy + 15): continue
            u, v = (x + 0.5 - cx) / (w + 0.5), (y + 0.5 - cy - 1) / 13.0
            d = min(0.98, u * u + v * v)
            nz = math.sqrt(1 - d)
            val = p.lit(u * 0.9, v * 0.7, nz, amb=0.18, k=0.95)
            if x > cx + 1: val -= 0.10 + 0.10 * (x - cx) / w                                  # shadow side
            if abs(abs(x - cx) - 4) <= 2 and ey - 2 <= y <= ey + 1: val -= 0.22               # eye sockets
            if ey - 4 <= y <= ey - 3: val += 0.10                                              # brow ridge
            if 3 <= abs(x - cx) <= 6 and ey + 2 <= y <= ey + 3: val += 0.08 if x < cx else 0  # cheekbone
            if 4 <= abs(x - cx) <= 7 and ey + 5 <= y <= ey + 7: val -= 0.14                   # hollow cheek
            if abs(x - cx) <= 2 and y >= cy + 11: val -= 0.10                                  # under the lip / chin
            p.val[y][x] = val; p.flat.discard((x, y))
    kind = look.get('eyes', 'open')
    for side in (-1, 1):
        ex = cx + side * 4
        if kind == 'glow':
            p.px([(ex - 1, ey), (ex, ey), (ex + 1, ey)], s, -1)
            p.px([(ex, ey), (ex - side * 0, ey)], e, 3)
            p.px([(ex - 1, ey - 1), (ex, ey - 1), (ex + 1, ey - 1)], s, 0)
            continue
        p.line([(ex - 2, ey - 1), (ex + 2, ey - 1)], s, -1)                                 # upper lid
        if kind == 'narrow':
            p.px([(ex - 1, ey), (ex, ey), (ex + 1, ey)], e, 1)
            p.px([(ex - 2, ey)], s, 0)
        else:
            p.px([(ex - 1, ey), (ex + 1, ey)], e, 3)                                        # white of the eye
            p.px([(ex, ey), (ex, ey + 1)], e, 1)                                            # iris
            p.px([(ex - side, ey)], e, 2)
            p.px([(ex - 1, ey + 1), (ex + 1, ey + 1)], s, 1)
            p.px([(ex - 2, ey), (ex + 2, ey)], s, -1 if look.get('lashes') else 0)
        by = ey - 3
        inner = by + (1 if look.get('frown') else 0)
        bm = look.get('brows')
        p.line([(ex - side * 2 + side * 0, by if side > 0 else inner), (ex + side * 2, inner if side > 0 else by)],
               bm or s, 0 if bm else -1)
    # nose: shadow down the right side, nostrils
    p.line([(cx + 1, ey + 1), (cx + 1, ey + 5)], s, 0 if look.get('age', 0) else 1)
    p.px([(cx, ey + 6), (cx + 1, ey + 6)], s, 0)
    p.px([(cx - 1, ey + 4), (cx - 1, ey + 5)], s, 3 if len(p.ramps[s]) > 3 else 2)
    my = cy + 9
    mo = look.get('mouth', 'flat')
    if mo == 'smile':
        p.line([(cx - 3, my - 1), (cx - 2, my), (cx + 2, my), (cx + 3, my - 1)], s, 0)
    elif mo == 'grim':
        p.line([(cx - 3, my + 1), (cx - 2, my), (cx + 2, my), (cx + 3, my + 1)], s, 0)
    else:
        p.line([(cx - 2, my), (cx + 2, my)], s, 0)
    p.px([(cx - 1, my + 1), (cx, my + 1)], s, 2)
    if look.get('age', 0) >= 2:                                                              # creases
        p.px([(cx - 4, ey + 6), (cx - 4, ey + 7), (cx + 4, ey + 6), (cx + 5, ey + 7)], s, 0)
        p.px([(cx - 6, ey + 1), (cx + 6, ey + 1)], s, 0)


def shoulders(p, m, cy=40, w=21, collar=None, trim=None):
    """a bust: sloping shoulders, the lit left half and the shaded right half"""
    p.poly([(24, cy - 6), (24 - 7, cy - 6), (24 - w + 3, cy - 1), (24 - w - 1, cy + 4), (24 - w - 2, 48), (24, 48)], m,
           grad=(-0.25, -0.35))
    p.poly([(24, cy - 6), (24 + 7, cy - 6), (24 + w - 3, cy - 1), (24 + w + 1, cy + 4), (24 + w + 2, 48), (24, 48)], m,
           grad=(0.45, -0.2), outline=False)
    for y in range(N):                                    # round the bust as one volume (not two flat slabs)
        for x in range(N):
            if p.lay[y][x] >= p.n - 1 and p.mat[y][x] == m and y >= cy - 7:
                u, v = (x + 0.5 - 24) / (w + 3), (y + 0.5 - cy - 14) / 18.0
                d = min(0.97, u * u + v * v)
                p.val[y][x] = p.lit(u, v, math.sqrt(1 - d), amb=0.15) - 0.25 * max(0, y - cy) / 10
                p.flat.discard((x, y))
    for side in (-1, 1):                                  # pauldron plates: rims, a lit edge, rivets
        x0 = 24 + side * (w - 6)
        p.line([(x0 - 6, cy + 1), (x0 - 2, cy - 3), (x0 + 3, cy - 3), (x0 + 7, cy + 1)], m, 0)
        p.line([(x0 - 6, cy + 5), (x0 - 2, cy + 2), (x0 + 3, cy + 2), (x0 + 7, cy + 5)], m, 0)
        p.line([(x0 - 2, cy - 2), (x0 + 2, cy - 2)], m, len(p.ramps[m]) - 1 if side < 0 else 1)
        p.px([(x0 - 4, cy + 3), (x0 + 5, cy + 3)], m, len(p.ramps[m]) - 1)
    p.line([(24 - w + 2, cy), (24 - w + 7, cy - 3)], m, len(p.ramps[m]) - 1)
    p.line([(24 - w + 1, cy + 6), (24 - w + 5, cy + 13)], m, 0)
    p.line([(24 + w - 1, cy + 6), (24 + w - 5, cy + 13)], m, 0)
    if collar:
        p.poly([(16, cy - 6), (32, cy - 6), (34, cy + 4), (24, cy + 9), (14, cy + 4)], collar, grad=(0, 0.3))
    if trim:
        p.line([(14, cy + 4), (24, cy + 9), (34, cy + 4)], trim, 2)


# ------------------------------------------------------------------ the characters
R = {   # ramps, dark -> light (r, g, b 0..7)
    'skin': [(3, 1, 1), (5, 3, 2), (6, 4, 3), (7, 6, 5)],
    'pale': [(2, 2, 3), (4, 4, 5), (5, 6, 6), (7, 7, 7)],
    'tan': [(2, 1, 0), (4, 2, 1), (6, 4, 2), (7, 5, 4)],
    'gold': [(3, 2, 0), (6, 4, 0), (7, 7, 2)],
    'steel': [(1, 1, 2), (3, 3, 4), (5, 5, 6), (7, 7, 7)],
}


def pale_king():
    p = Portrait(dict(bg=[(1, 0, 2), (2, 1, 3), (3, 1, 4)], cloth=[(2, 0, 3), (4, 1, 5)],
                      armor=[(1, 1, 2), (3, 3, 4), (5, 5, 6)], skin=R['pale'], hair=[(4, 4, 5), (7, 7, 7)],
                      gold=R['gold'], eye=[(0, 3, 5), (2, 6, 7), (5, 7, 7), (7, 7, 7)]), 'bg')
    background(p, 'bg', stripes=6)
    p.blob(24, 24, 15, 20, 'hair', flat=0.2)                                                # long white hair behind
    shoulders(p, 'armor', collar='cloth', trim='gold')
    p.poly([(9, 30), (16, 27), (18, 47), (7, 47)], 'hair', grad=(-0.2, 0.2))
    p.poly([(39, 30), (32, 27), (30, 47), (41, 47)], 'hair', grad=(0.4, 0.2))
    for x in (9, 12, 15, 33, 36, 39): p.line([(x, 28), (x - 1 if x < 24 else x + 1, 46)], 'hair', 0)
    face(p, 24, 20, dict(skin='skin', eye='eye', w=8.5, jaw=0.85, eyes='glow', mouth='grim', age=1))
    p.shade(lambda x, y: 15 < x < 33 and 17 < y < 23, -0.12, 'skin')                          # sunken eyes
    p.poly([(14, 12), (24, 5), (34, 12), (33, 15), (24, 10), (15, 15)], 'hair', grad=(0, -0.4))   # hair over brow
    p.poly([(14, 8), (34, 8), (34, 12), (14, 12)], 'gold', grad=(0, -0.2))                 # crown band
    for x in (15, 20, 24, 28, 33):
        p.poly([(x - 2, 9), (x, 2 if x == 24 else 4), (x + 2, 9)], 'gold', grad=(-0.3, -0.5))
    p.px([(24, 10)], 'eye', 2)
    return p


def masked_herald():
    p = Portrait(dict(bg=[(0, 0, 1), (1, 0, 2), (2, 1, 3)], hood=[(1, 0, 2), (3, 0, 4), (5, 1, 5)],
                      mask=[(3, 3, 4), (5, 5, 6), (7, 7, 7)], gold=R['gold'], eye=[(3, 0, 0), (6, 1, 0), (7, 4, 2)]), 'bg')
    background(p, 'bg')
    shoulders(p, 'hood', trim='gold')
    p.blob(24, 22, 15, 19, 'hood', flat=0.1)                                                  # hood
    p.blob(24, 25, 9.5, 12, 'bg', flat=1.0, amb=0.0)                                          # the dark inside
    p.shade(lambda x, y: p.mat[y][x] == 'bg' and 12 < y < 40 and 12 < x < 36, -0.5)
    p.blob(24, 24, 8, 10.5, 'mask', flat=0.2)                                                 # the white mask
    p.poly([(16, 21), (22, 22), (21, 24), (16, 23)], 'mask', v=0.1, outline=False)            # eye holes
    p.poly([(32, 21), (26, 22), (27, 24), (32, 23)], 'mask', v=0.1, outline=False)
    p.px([(18, 22), (19, 22), (29, 22), (30, 22)], 'eye', 2)
    p.px([(18, 23), (30, 23)], 'eye', 1)
    p.line([(24, 15), (24, 31)], 'mask', 0)                                                   # seam
    p.line([(19, 29), (22, 30), (26, 30), (29, 29)], 'mask', 0)
    for y in range(14, 35, 4): p.px([(10 + y // 6, y), (38 - y // 6, y)], 'gold', 2)          # gold stitching
    p.line([(16, 8), (24, 4), (32, 8)], 'gold', 1)
    p.px([(24, 5)], 'eye', 2)
    return p


def lich():
    p = Portrait(dict(bg=[(0, 1, 0), (0, 2, 1), (1, 3, 1)], hood=[(1, 0, 1), (2, 1, 2), (3, 2, 3)],
                      bone=[(2, 2, 1), (4, 4, 3), (6, 6, 5), (7, 7, 6)], eye=[(0, 3, 0), (2, 6, 1), (6, 7, 4)],
                      gold=[(3, 3, 0), (6, 5, 1)]), 'bg')
    background(p, 'bg', stripes=7)
    shoulders(p, 'hood', trim='gold')
    p.blob(24, 22, 16, 20, 'hood', flat=0.1)
    p.blob(24, 25, 10.5, 13, 'bg', flat=1.0, amb=0.0)
    p.blob(24, 22, 8.5, 9.5, 'bone', flat=0.15)                                               # skull
    p.poly([(18, 27), (30, 27), (28, 35), (20, 35)], 'bone', grad=(0, 0.3))                  # jaw
    for sx in (19, 29):                                                                       # sockets
        p.blob(sx, 22, 2.8, 2.6, 'hood', flat=1.0, amb=0.0, outline=False)
        p.px([(sx, 22), (sx - 1, 22)], 'eye', 2); p.px([(sx, 23)], 'eye', 1)
    p.poly([(23, 26), (25, 26), (24.5, 29), (23.5, 29)], 'hood', v=0.0, outline=False)        # nose hole
    for x in range(20, 29, 2): p.line([(x, 30), (x, 34)], 'bone', 0)                          # teeth
    p.line([(19, 32), (29, 32)], 'bone', 0)
    p.line([(16, 14), (20, 17), (24, 15)], 'bone', 0)                                         # crack
    p.line([(13, 38), (24, 44), (35, 38)], 'gold', 1)
    p.px([(24, 44), (23, 44), (25, 44)], 'eye', 2)
    return p


def abbot():
    p = Portrait(dict(bg=[(1, 0, 0), (2, 1, 0), (3, 2, 1)], hood=[(1, 0, 0), (3, 0, 0), (5, 1, 1)],
                      skin=R['skin'], beard=[(3, 3, 3), (5, 5, 5), (7, 7, 7)], eye=[(0, 0, 0), (1, 1, 2), (3, 3, 3), (7, 7, 7)],
                      gold=R['gold']), 'bg')
    background(p, 'bg', stripes=5)
    shoulders(p, 'hood', trim='gold')
    p.blob(24, 21, 15, 19, 'hood', flat=0.1)
    p.blob(24, 24, 10, 12, 'bg', flat=1.0, amb=0.0)
    p.shade(lambda x, y: p.mat[y][x] == 'bg' and 10 < y < 40 and 12 < x < 36, -0.4)
    face(p, 24, 22, dict(skin='skin', eye='eye', w=8, jaw=0.9, eyes='narrow', mouth='grim', age=2, frown=1))
    p.shade(lambda x, y: y < 20, -0.3, 'skin')                                               # hood shadow on brow
    p.blob(24, 34, 8, 7, 'beard', flat=0.2)                                                   # white beard
    p.poly([(17, 29), (31, 29), (27, 42), (24, 45), (21, 42)], 'beard', grad=(-0.1, 0.3))
    for x in (20, 23, 26, 28): p.line([(x, 33), (x + (x - 24) // 4, 41)], 'beard', 0)
    p.line([(20, 30), (23, 29), (25, 29), (28, 30)], 'beard', 2)                              # moustache
    p.line([(24, 31), (24, 32)], 'beard', 0)
    p.line([(18, 41), (24, 47)], 'gold', 2); p.line([(30, 41), (24, 47)], 'gold', 2)
    return p


def hadrian():
    p = Portrait(dict(bg=[(2, 1, 0), (4, 2, 0), (5, 3, 1)], armor=R['steel'], skin=R['tan'],
                      hair=[(1, 0, 0), (3, 1, 0), (4, 2, 1)], eye=[(0, 0, 0), (1, 2, 4), (3, 4, 6), (7, 7, 7)],
                      cloth=[(3, 0, 0), (6, 1, 0)]), 'bg')
    background(p, 'bg', stripes=8)
    shoulders(p, 'armor', collar='cloth')
    p.blob(24, 16, 10, 9, 'hair', flat=0.2)
    face(p, 24, 21, dict(skin='skin', eye='eye', w=9, jaw=1.15, eyes='narrow', mouth='grim', age=1, frown=1))
    p.poly([(14, 15), (19, 9), (27, 8), (34, 13), (33, 16), (26, 12), (18, 14), (15, 18)], 'hair', grad=(0, -0.3))
    p.line([(26, 16), (29, 20), (30, 25), (31, 28)], 'skin', 0)                               # the scar
    p.px([(27, 18), (29, 23), (30, 26)], 'skin', 3)
    p.line([(17, 30), (21, 33), (27, 33), (31, 30)], 'hair', 1)                               # stubble line
    return p


def kord():
    p = Portrait(dict(bg=[(0, 1, 1), (1, 2, 2), (2, 3, 3)], fur=[(1, 1, 0), (2, 1, 0), (3, 2, 1)], skin=R['skin'],
                      beard=[(3, 0, 0), (5, 1, 0), (6, 3, 1)], eye=[(0, 0, 0), (2, 3, 1), (4, 5, 2), (7, 7, 7)],
                      band=[(1, 1, 1), (3, 2, 2)]), 'bg')
    background(p, 'bg', stripes=6)
    p.blob(24, 44, 23, 9, 'fur', flat=0.1)
    for x in range(3, 46, 4): p.tube([(x, 37), (x + 1, 41)], 'fur', 2, outline=False)
    face(p, 24, 19, dict(skin='skin', eye='eye', w=10, jaw=1.25, eyes='narrow', mouth='grim', age=1, frown=1))
    p.poly([(14, 11), (34, 11), (34, 14), (14, 14)], 'band', grad=(0, -0.2))                  # headband
    p.blob(24, 33, 11, 9, 'beard', flat=0.15)
    p.poly([(14, 24), (34, 24), (32, 38), (24, 44), (16, 38)], 'beard', outline=False, grad=(0, 0.3))
    for x in (17, 20, 23, 26, 29, 31): p.line([(x, 31), (x + (x - 24) // 5, 40)], 'beard', 0)
    p.poly([(20, 28), (28, 28), (27, 30), (21, 30)], 'skin', v=0.25, outline=False)          # mouth in the beard
    p.line([(21, 29), (27, 29)], 'beard', 0)
    p.line([(17, 26), (21, 27), (27, 27), (31, 26)], 'beard', 2)
    p.line([(18, 8), (21, 12), (22, 17)], 'skin', 0)                                          # old scar over the eye
    return p


def kestrel():
    p = Portrait(dict(bg=[(1, 1, 0), (2, 2, 1), (3, 3, 1)], leather=[(2, 1, 0), (4, 2, 1), (5, 3, 2)], skin=R['skin'],
                      hair=[(2, 2, 2), (4, 4, 4), (6, 6, 6)], eye=[(0, 0, 0), (2, 3, 1), (4, 5, 2), (7, 7, 7)]), 'bg')
    background(p, 'bg', stripes=7)
    shoulders(p, 'leather', collar='leather')
    p.blob(24, 18, 12, 12, 'hair', flat=0.2)
    face(p, 24, 21, dict(skin='skin', eye='eye', w=9, jaw=1.0, eyes='narrow', mouth='flat', age=2))
    p.poly([(13, 15), (17, 8), (24, 6), (32, 8), (35, 15), (32, 13), (24, 11), (16, 13)], 'hair', grad=(0, -0.4))
    for x in (17, 21, 25, 29): p.line([(x, 8), (x - 1, 13)], 'hair', 0)
    p.poly([(26, 19), (31, 19), (31, 24), (26, 24)], 'leather', v=0.15)                       # eyepatch
    p.line([(15, 15), (26, 20)], 'leather', 0); p.line([(31, 20), (34, 17)], 'leather', 0)
    p.blob(24, 31, 7, 3, 'hair', flat=0.3)                                                    # grey moustache
    p.line([(19, 30), (24, 29), (29, 30)], 'hair', 2)
    return p


def vorn():
    p = Portrait(dict(bg=[(1, 0, 0), (3, 0, 0), (4, 1, 0)], armor=[(1, 1, 1), (2, 2, 2), (4, 4, 4), (6, 6, 6)],
                      skin=R['tan'], beard=[(1, 1, 1), (2, 2, 2), (3, 3, 3)], horn=[(2, 2, 1), (4, 3, 2), (5, 5, 3)],
                      eye=[(2, 0, 0), (5, 1, 0), (7, 4, 1)]), 'bg')
    background(p, 'bg', stripes=5)
    shoulders(p, 'armor', w=22)
    for side in (-1, 1):                                                                      # horns
        p.tube([(24 + side * 9, 12), (24 + side * 13, 9), (24 + side * 15, 5), (24 + side * 14, 2)], 'horn', 3.5)
    face(p, 24, 22, dict(skin='skin', eye='eye', w=8.5, jaw=1.2, eyes='glow', mouth='grim', age=1))
    p.blob(24, 14, 11, 10, 'armor', clip=lambda x, y: y < 20)                                 # helm
    p.poly([(23, 14), (25, 14), (25.5, 26), (22.5, 26)], 'armor', grad=(0.1, 0))              # nasal
    p.poly([(13, 18), (17, 18), (16, 30), (13, 28)], 'armor', grad=(-0.5, 0))                 # cheek guards
    p.poly([(35, 18), (31, 18), (32, 30), (35, 28)], 'armor', grad=(0.5, 0))
    p.blob(24, 33, 9, 8, 'beard', flat=0.2)
    p.poly([(16, 28), (32, 28), (28, 40), (24, 44), (20, 40)], 'beard', outline=False)
    p.line([(21, 31), (27, 31)], 'skin', 0)
    for x in range(13, 36, 3): p.px([(x, 15)], 'armor', 3)
    return p


def vesna():
    p = Portrait(dict(bg=[(0, 1, 3), (1, 2, 4), (2, 3, 5)], armor=[(0, 1, 3), (2, 3, 5), (4, 5, 7)], skin=R['skin'],
                      hair=[(4, 2, 0), (6, 4, 1), (7, 6, 2)], eye=[(0, 0, 0), (0, 3, 1), (2, 5, 2), (7, 7, 7)],
                      gold=[(7, 7, 3)]), 'bg')
    background(p, 'bg', stripes=6)
    p.blob(24, 26, 15, 21, 'hair', flat=0.2)
    shoulders(p, 'armor', trim='gold')
    p.poly([(9, 26), (15, 22), (17, 46), (6, 46)], 'hair', grad=(-0.3, 0.1))
    p.poly([(39, 26), (33, 22), (31, 46), (42, 46)], 'hair', grad=(0.3, 0.1))
    face(p, 24, 22, dict(skin='skin', eye='eye', w=8, jaw=0.8, eyes='open', mouth='flat', lashes=1))
    p.poly([(15, 19), (17, 10), (24, 7), (31, 10), (34, 19), (30, 13), (26, 15), (22, 12), (18, 16)], 'hair',
           grad=(-0.1, -0.4))
    for x in (19, 23, 27, 31): p.line([(x, 10), (x - 2, 15)], 'hair', 0)
    p.line([(16, 12), (24, 9), (32, 12)], 'gold', 0)
    p.px([(24, 9)], 'eye', 2)
    return p


def seraphine():
    p = Portrait(dict(bg=[(3, 3, 4), (4, 4, 5), (5, 5, 6)], veil=[(4, 4, 5), (6, 6, 6), (7, 7, 7)], skin=R['skin'],
                      hair=[(4, 4, 5), (6, 6, 7)], eye=[(0, 0, 0), (0, 1, 4), (2, 4, 7), (7, 7, 7)],
                      gold=R['gold']), 'bg')
    background(p, 'bg', stripes=8)
    p.blob(24, 22, 16, 20, 'veil', flat=0.15)                                                 # veil
    shoulders(p, 'veil', trim='gold')
    p.blob(24, 24, 10.5, 13, 'hair', flat=0.25)
    face(p, 24, 23, dict(skin='skin', eye='eye', w=7.5, jaw=0.78, eyes='open', mouth='smile', lashes=1))
    p.poly([(15, 20), (17, 13), (24, 11), (31, 13), (33, 20), (29, 15), (24, 14), (19, 15)], 'hair',
           grad=(0, -0.4))
    p.poly([(13, 11), (35, 11), (34, 14), (14, 14)], 'gold', grad=(0, -0.3))                  # circlet
    p.blob(24, 12, 2, 2, 'eye', outline=True)
    for x in range(17, 33, 3): p.px([(x, 41)], 'gold', 2)
    return p


def relight(p, m, cx, cy, rx, ry, layers, amb=0.15):
    """give the flat pieces of a head one rounded relief"""
    for y in range(N):
        for x in range(N):
            if p.mat[y][x] == m and p.lay[y][x] in layers and p.fixed[y][x] is None:
                u, v = (x + 0.5 - cx) / rx, (y + 0.5 - cy) / ry
                d = min(0.97, u * u + v * v)
                p.val[y][x] = p.lit(u * 0.8, v * 0.8, math.sqrt(1 - d), amb=amb)
                p.flat.discard((x, y))


def dragon_head(p, sc, hn, glow, mouth, fin=None):
    """a reptile head in profile, looking right: neck, wedge skull, brow ridge, slit eye, open jaws with fangs,
    horns swept back (or a fin crest)"""
    p.tube([(4, 48), (10, 38), (18, 28)], sc, 15)                                              # neck
    relight(p, sc, 18, 28, 20, 26, (p.n,), amb=0.08)
    for k in range(6):                                                                        # neck scales
        y = 46 - k * 3
        p.line([(4 + k * 2, y), (8 + k * 2, y - 1), (13 + k * 2, y)], sc, 0)
    if fin:
        p.poly([(10, 26), (4, 8), (12, 14), (14, 4), (20, 14), (24, 6), (26, 14)], fin, grad=(-0.3, -0.5))
        for x0, y0 in ((4, 8), (14, 4), (24, 6)): p.line([(x0, y0), (x0 + 6, y0 + 16)], fin, 0)
    else:
        p.tube([(20, 15), (12, 9), (6, 7)], hn, 4); p.tube([(6, 7), (1, 7)], hn, 2)          # horns
        p.tube([(24, 12), (19, 4), (15, 1)], hn, 3.5); p.tube([(15, 1), (12, 0)], hn, 2)
    a = p.n + 1
    p.poly([(13, 16), (24, 11), (34, 13), (45, 20), (47, 25), (40, 27), (26, 28), (14, 27)], sc)   # skull + snout
    p.poly([(16, 29), (28, 31), (42, 33), (45, 36), (36, 39), (24, 39), (15, 35)], sc)            # lower jaw
    relight(p, sc, 24, 18, 22, 14, range(a, p.n + 1))
    p.poly([(26, 28), (44, 27.5), (43, 32.5), (28, 31)], mouth, v=0.4)                         # the open mouth
    for x in range(28, 44, 3):                                                                  # fangs
        p.px([(x, 28), (x, 29)], hn, 2); p.px([(x + 1, 32), (x + 1, 31)], hn, 2)
    p.poly([(23, 13), (35, 15), (33, 18), (24, 17)], sc, grad=(-0.4, -0.6))                    # brow ridge
    p.line([(24, 17), (33, 18)], sc, -1)
    p.line([(28, 19), (33, 19.5)], glow, 2); p.px([(29, 20), (32, 20)], glow, 1)             # slit eye
    p.px([(30, 19)], sc, -1)
    p.px([(44, 22), (45, 22)], sc, -1)                                                          # nostril
    for x, y in ((18, 21), (21, 24), (25, 22), (17, 33), (22, 35), (36, 23), (40, 24)):          # plates
        p.px([(x, y), (x + 1, y)], sc, 0); p.px([(x, y - 1)], sc, len(p.ramps[sc]) - 1)


def ash_wyrm():
    p = Portrait(dict(bg=[(1, 0, 0), (2, 0, 0), (3, 1, 0)], scale=[(1, 1, 1), (2, 2, 2), (3, 3, 3), (5, 4, 4)],
                      horn=[(2, 2, 1), (4, 4, 3), (6, 6, 5)], ember=[(4, 0, 0), (7, 2, 0), (7, 5, 1)],
                      mouth=[(2, 0, 0), (5, 1, 0)]), 'bg')
    background(p, 'bg')
    for y in range(N):
        for x in range(N):
            if (x * 7 + y * 13) % 31 == 0 and y > 16: p.px([(x, y)], 'ember', 1)              # drifting sparks
    dragon_head(p, 'scale', 'horn', 'ember', 'mouth')
    for x, y in ((12, 40), (9, 44), (20, 30), (31, 36)): p.px([(x, y), (x + 1, y + 1)], 'ember', 1)   # burning cracks
    p.px([(46, 30), (47, 29), (47, 31)], 'ember', 2)                                           # smoke-fire at the jaw
    return p


def leviathan():
    p = Portrait(dict(bg=[(0, 0, 1), (0, 1, 2), (0, 1, 3)], scale=[(0, 1, 1), (0, 2, 2), (1, 3, 3), (2, 5, 4)],
                      horn=[(3, 4, 4), (5, 6, 5), (7, 7, 6)], fin=[(0, 1, 3), (1, 3, 5)], glow=[(5, 5, 0), (7, 7, 2), (7, 7, 6)],
                      mouth=[(1, 0, 1), (3, 0, 2)], foam=[(3, 5, 6), (6, 7, 7)]), 'bg')
    background(p, 'bg', stripes=5)
    dragon_head(p, 'scale', 'horn', 'glow', 'mouth', fin='fin')
    p.tube([(36, 37), (38, 42), (35, 46)], 'scale', 1.5); p.tube([(40, 37), (43, 43), (41, 47)], 'scale', 1.5)  # barbels
    for x in range(0, 48, 4): p.px([(x, 47), (x + 1, 46), (x + 2, 47)], 'foam', 1)
    for x, y in ((3, 40), (8, 44), (44, 42)): p.px([(x, y), (x + 1, y - 1)], 'foam', 0)
    return p


CHARS = {23: pale_king, 24: vesna, 28: masked_herald, 29: vorn, 33: hadrian, 34: abbot, 35: kord, 36: seraphine,
         60: lich, 46: ash_wyrm, 49: leviathan, 59: kestrel}


def sheet(path, Z=4):
    from PIL import Image
    im = Image.new('RGB', (len(CHARS) * 50 * Z, 50 * Z), (40, 40, 40))
    for i, (c, f) in enumerate(CHARS.items()):
        px, pal = f().pixels()
        for y in range(N):
            for x in range(N):
                r, g, b = pal[px[y][x]]
                im.paste((r * 36, g * 36, b * 36), ((i * 50 + x) * Z, y * Z, (i * 50 + x + 1) * Z, (y + 1) * Z))
    im.save(path)


if __name__ == '__main__':
    import os, sys
    sheet(sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'out',
                                                             'review', 'portraits_new.png'))
