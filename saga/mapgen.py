"""New maps: a designer sketches terrain *classes* (river, forest, road, ruins...), then a constrained
wave-function-collapse picks concrete tiles whose neighbours were seen next to each other in the original
maps of the same tileset, so shores, walls and forest edges join correctly.

    m = Sketch(W, H, tileset)
    m.fill('plain'); m.blob('forest', 10, 12, 5); m.path('road', [(0, 16), (31, 16)], 1)
    m.stamp(src_scenario, x0, y0, x1, y1, at=(x, y))      # copy a block (castle, houses) from an original map
    grid = m.solve(seed)
"""
import os, sys, random, heapq
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

TER = dict(pave=0, meadow=1, plain=2, road=3, forest=4, highmnt=5, shallow=6, deep=7, fort=8, wall=9,
           castle=10, bridge=11, floor=12, rubble=13, void=14)
CLASS = {
    'plain': {2}, 'meadow': {1}, 'trees': {1}, 'grass': {2}, 'forest': {4}, 'hills': {4}, 'mountain': {9}, 'peak': {5},
    'road': {3}, 'water': {6, 7}, 'deep': {7}, 'shallow': {6}, 'bridge': {11}, 'rubble': {13},
    'floor': {12, 10}, 'pave': {0}, 'fort': {8}, 'wall': {9}, 'void': {14}, 'any': set(range(15)),
}


SOFT = {'grass': {1: 0.25, 13: 0.5, 3: 0.5}, 'trees': {2: 0.5}, 'water': {}, 'peak': {4: 0.4, 9: 0.6},
        'hills': {5: 0.5, 2: 0.6}, 'rubble': {2: 0.4, 12: 0.4}, 'road': {2: 0.7, 1: 0.8}}


class TileRules:
    def __init__(self, rom, tileset, sources):
        from campaign import MapInfo
        self.right, self.down = {}, {}
        self.freq = {}
        self.terr = None
        self.maps = {}
        for s in sources:
            mi = MapInfo(rom, s)
            self.maps[s] = mi
            self.terr = mi.terr
            g = [v & 0x7F for v in mi.g]
            for y in range(mi.H):
                for x in range(mi.W):
                    a = g[y * mi.W + x]
                    self.freq[a] = self.freq.get(a, 0) + 1
                    if x + 1 < mi.W: self.right.setdefault(a, set()).add(g[y * mi.W + x + 1])
                    if y + 1 < mi.H: self.down.setdefault(a, set()).add(g[(y + 1) * mi.W + x])
        self.tiles = sorted(self.freq)
        self.left = {t: {a for a in self.tiles if t in self.right.get(a, ())} for t in self.tiles}
        self.up = {t: {a for a in self.tiles if t in self.down.get(a, ())} for t in self.tiles}

    def of_class(self, cls):
        ts = CLASS[cls]
        return {t for t in self.tiles if self.terr[t] in ts}


class Sketch:
    def __init__(self, rules, W, H):
        self.R, self.W, self.H = rules, W, H
        self.cls = [['plain'] * W for _ in range(H)]
        self.fixed = {}

    # ---- drawing primitives on the class grid ----
    def fill(self, c, x0=0, y0=0, x1=None, y1=None):
        x1 = self.W - 1 if x1 is None else x1; y1 = self.H - 1 if y1 is None else y1
        for y in range(max(0, y0), min(self.H, y1 + 1)):
            for x in range(max(0, x0), min(self.W, x1 + 1)):
                self.cls[y][x] = c

    def blob(self, c, cx, cy, r, seed=0, rough=0.35):
        rnd = random.Random(seed * 7919 + cx * 31 + cy)
        for y in range(cy - r - 2, cy + r + 3):
            for x in range(cx - r - 2, cx + r + 3):
                if 0 <= x < self.W and 0 <= y < self.H:
                    d = ((x - cx) ** 2 + (y - cy) ** 2) ** 0.5
                    if d <= r * (1 - rough / 2) + rnd.random() * r * rough:
                        self.cls[y][x] = c

    def path(self, c, pts, width=1, seed=0, wobble=1):
        rnd = random.Random(seed)
        for (ax, ay), (bx, by) in zip(pts, pts[1:]):
            n = max(abs(bx - ax), abs(by - ay), 1)
            off = 0
            for i in range(n + 1):
                x = ax + (bx - ax) * i / n; y = ay + (by - ay) * i / n
                if wobble and i % 3 == 0: off = max(-wobble, min(wobble, off + rnd.choice((-1, 0, 1))))
                horiz = abs(bx - ax) >= abs(by - ay)
                for k in range(-(width // 2), width - width // 2):
                    xx = int(round(x + (0 if horiz else k + off))); yy = int(round(y + (k + off if horiz else 0)))
                    if 0 <= xx < self.W and 0 <= yy < self.H:
                        self.cls[yy][xx] = c

    def stamp(self, src, x0, y0, x1, y1, at, soft=1):
        mi = self.R.maps[src]
        self.hint = getattr(self, 'hint', {})
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                X, Y = at[0] + x - x0, at[1] + y - y0
                if 0 <= X < self.W and 0 <= Y < self.H:
                    v = mi.g[y * mi.W + x] & 0x7F
                    edge = min(x - x0, x1 - x, y - y0, y1 - y) < soft and not (
                        (x - x0 < soft and X == 0) or (y - y0 < soft and Y == 0))
                    if edge:
                        self.hint[(X, Y)] = v
                        self.cls[Y][X] = 'any'
                    else:
                        self.fixed[(X, Y)] = v
                        self.cls[Y][X] = 'any'

    # ---- solve ----
    def solve(self, seed=0, tries=40):
        last = None
        for t in range(tries):
            g = self._attempt(seed * 1000 + t, strict=t < tries // 2)
            if g: return g
        raise RuntimeError('map could not be solved')

    def _domain(self, x, y, strict):
        if (x, y) in self.fixed:
            return {self.fixed[(x, y)]}
        c = self.cls[y][x]
        d = set(self.R.of_class(c))
        # transitions: also allow the classes of the 4 neighbours (shores, forest edges, wall ends)
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            X, Y = x + dx, y + dy
            if 0 <= X < self.W and 0 <= Y < self.H and self.cls[Y][X] != c:
                d |= self.R.of_class(self.cls[Y][X]) if self.cls[Y][X] != 'any' else set()
        if not strict:
            d |= {t for t in self.R.tiles if self.R.terr[t] in (2, 1)}   # land helpers only
        return d or set(self.R.tiles)

    def _attempt(self, seed, strict):
        R, W, H = self.R, self.W, self.H
        rnd = random.Random(seed)
        dom = [[self._domain(x, y, strict) for x in range(W)] for y in range(H)]
        stack = [(x, y) for y in range(H) for x in range(W)]
        if not self._propagate(dom, stack): return None
        heap = []
        for y in range(H):
            for x in range(W):
                if len(dom[y][x]) > 1: heapq.heappush(heap, (len(dom[y][x]) + rnd.random(), x, y))
        while heap:
            _, x, y = heapq.heappop(heap)
            d = dom[y][x]
            if len(d) <= 1: continue
            ts = sorted(d)
            wts = [R.freq.get(t, 1) for t in ts]
            # prefer the tile of the sketched class itself (not the transition helpers)
            own = R.of_class(self.cls[y][x]) if self.cls[y][x] != 'any' else set()
            wts = [w * (6 if t in own else 1) for w, t in zip(wts, ts)]
            pick = rnd.choices(ts, weights=wts)[0]
            dom[y][x] = {pick}
            if not self._propagate(dom, [(x, y)]): return None
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                X, Y = x + dx, y + dy
                if 0 <= X < W and 0 <= Y < H and len(dom[Y][X]) > 1:
                    heapq.heappush(heap, (len(dom[Y][X]) + rnd.random(), X, Y))
        return [[next(iter(dom[y][x])) for x in range(W)] for y in range(H)]

    def _propagate(self, dom, stack):
        R, W, H = self.R, self.W, self.H
        while stack:
            x, y = stack.pop()
            d = dom[y][x]
            for dx, dy, rel in ((1, 0, R.right), (-1, 0, R.left), (0, 1, R.down), (0, -1, R.up)):
                X, Y = x + dx, y + dy
                if not (0 <= X < W and 0 <= Y < H): continue
                allowed = set()
                for t in d: allowed |= rel.get(t, set())
                nd = dom[Y][X] & allowed
                if not nd: return False
                if nd != dom[Y][X]:
                    dom[Y][X] = nd; stack.append((X, Y))
        return True


def render(rom, tileset, grid, path, units=(), theme=None):
    """grid of tile ids -> PNG (8 px per tile) with optional unit markers [(x, y, colour)]; theme = id of a terrain_art
    tileset (10..15) painted over the source tileset, so pictures show what the game shows"""
    sys.path.insert(0, os.path.join(HERE, '..', 'tools'))
    import gfx
    from PIL import Image, ImageDraw
    d = 0x23F10
    while rom.o16(d) != tileset: d += 18
    g = gfx.decode_res(rom.o16(d + 2)) + gfx.decode_res(rom.o16(d + 4))
    if theme:
        import terrain_art
        art = terrain_art.themed(rom, {**terrain_art.THEMES, **terrain_art.DRAFTS}[theme][0], tileset)
        g = art[(0, 16)] + art[(1, 16)]
    pal = gfx.palette(0x23DF4)
    import mappal, snow_art, desert_art, ember_art, harbour_art, crystal_art, marble_art, chaos_art, stone_art, cinder_art, deadwood_art, crypt_art, autumn_art, summer_art
    for art in (snow_art, desert_art, ember_art, harbour_art, crystal_art, marble_art, chaos_art, stone_art, cinder_art, deadwood_art, crypt_art, autumn_art): mappal.PALETTES.setdefault(art.TID, art.PAL)
    if theme in mappal.PALETTES: pal = [tuple(c) for c in mappal.PALETTES[theme]]   # tilesets with their own palette
    tiles = {}
    H, W = len(grid), len(grid[0])
    im = Image.new('RGB', (W * 16, H * 16))
    px = im.load()
    for y in range(H):
        for x in range(W):
            v = grid[y][x]
            for s in range(4):
                tp = gfx.tile_px(g, v * 4 + s); tx, ty = (s & 1) * 8, (s >> 1) * 8
                for i, c in enumerate(tp):
                    px[x * 16 + tx + i % 8, y * 16 + ty + i // 8] = pal[c]
    im = im.resize((W * 8, H * 8))
    dr = ImageDraw.Draw(im)
    for (x, y, col) in units:
        dr.rectangle([x * 8 + 1, y * 8 + 1, x * 8 + 6, y * 8 + 6], fill=col, outline=(255, 255, 255))
    im.save(path)


REPAIR = 0


def quilt(sketch, seed=0, P=5, S=3, topk=4):
    """Assemble the map from overlapping PxP fragments of the original maps that match the sketch,
    then repair remaining seams with the adjacency rules."""
    import numpy as np
    R, W, H = sketch.R, sketch.W, sketch.H
    rnd = np.random.RandomState(seed)
    terr = np.array(list(R.terr) + [14] * (128 - len(R.terr)))
    names = sorted(CLASS)
    cidx = {n: i for i, n in enumerate(names)}
    member = np.zeros((len(names), 15), bool)
    for n, ts in CLASS.items():
        for t in ts: member[cidx[n], t] = True
    # cost of a terrain inside a class: 0 = wanted, small = tolerated, 1 = wrong (scaled below)
    pen = np.where(member, 0.0, 1.0)
    for n, soft in SOFT.items():
        for t, c in soft.items(): pen[cidx[n], t] = c
    for n in names:
        if n not in ('water', 'deep', 'shallow', 'any', 'bridge'):
            pen[cidx[n], 6] = pen[cidx[n], 7] = 4.0     # never flood dry land
    want = np.array([[cidx[sketch.cls[y][x]] for x in range(W)] for y in range(H)])
    pats = []
    for mi in R.maps.values():
        g = np.array([v & 0x7F for v in mi.g]).reshape(mi.H, mi.W)
        for y in range(mi.H - P + 1):
            for x in range(mi.W - P + 1):
                pats.append(g[y:y + P, x:x + P])
    pats = np.array(pats)
    if getattr(R, 'ban', None):                  # tiles a design keeps for itself (S31: ships, lighthouse)
        pats = pats[~np.isin(pats, list(R.ban)).any(axis=(1, 2))]
    pterr = terr[pats]
    out = -np.ones((H, W), int)
    for (X, Y), t in sketch.fixed.items(): out[Y, X] = t
    hint = -np.ones((H, W), int)
    for (X, Y), t in getattr(sketch, 'hint', {}).items(): hint[Y, X] = t
    ys = list(range(0, H - P + 1, S)); xs = list(range(0, W - P + 1, S))
    if ys[-1] != H - P: ys.append(H - P)
    if xs[-1] != W - P: xs.append(W - P)
    for y0 in ys:
        for x0 in xs:
            region = out[y0:y0 + P, x0:x0 + P]
            wcls = want[y0:y0 + P, x0:x0 + P]
            bad = pen[wcls[None, :, :], pterr]
            wgt = np.where(np.isin(wcls, [cidx[c] for c in ('road', 'water', 'deep', 'shallow', 'bridge', 'peak')]), 9.0, 3.0)
            cost = (bad * wgt[None]).sum(axis=(1, 2))
            placed = region >= 0
            if placed.any():
                cost = cost + ((pats != region[None]) & placed[None]).sum(axis=(1, 2)) * 2.5
            hr = hint[y0:y0 + P, x0:x0 + P]
            if (hr >= 0).any():
                cost = cost + ((pats != hr[None]) & (hr >= 0)[None]).sum(axis=(1, 2)) * 2.0
            cost = cost + rnd.random_sample(len(cost)) * 0.9
            k = np.argsort(cost)[rnd.randint(min(topk, 3))]
            m = region < 0
            region[m] = pats[k][m]
    grid = out.tolist()
    for it in range(REPAIR):
        bad = set()
        for y in range(H):
            for x in range(W):
                a = grid[y][x]
                if x + 1 < W and grid[y][x + 1] not in R.right.get(a, ()): bad |= {(x, y), (x + 1, y)}
                if y + 1 < H and grid[y + 1][x] not in R.down.get(a, ()): bad |= {(x, y), (x, y + 1)}
        bad = {c for c in bad if c not in sketch.fixed}
        if not bad: break
        for _ in range(it):
            bad |= {(x + dx, y + dy) for (x, y) in bad for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))
                    if 0 <= x + dx < W and 0 <= y + dy < H and (x + dx, y + dy) not in sketch.fixed}
        s2 = Sketch(R, W, H)
        s2.cls = sketch.cls
        s2.fixed = {(x, y): grid[y][x] for y in range(H) for x in range(W) if (x, y) not in bad}
        try:
            grid = s2.solve(seed * 10 + it, tries=6)
        except RuntimeError:
            continue
    return grid


def seams(R, grid):
    H, W = len(grid), len(grid[0]); n = 0
    for y in range(H):
        for x in range(W):
            a = grid[y][x]
            if x + 1 < W and grid[y][x + 1] not in R.right.get(a, ()): n += 1
            if y + 1 < H and grid[y + 1][x] not in R.down.get(a, ()): n += 1
    return n


def _interior_tile(R, terr):
    """the tile of terrain `terr` most often seen with the same terrain on all four sides in the sample maps"""
    cnt = {}
    for mi in R.maps.values():
        g = [v & 0x7F for v in mi.g]
        for y in range(1, mi.H - 1):
            for x in range(1, mi.W - 1):
                a = g[y * mi.W + x]
                if R.terr[a] == terr and all(R.terr[g[(y + dy) * mi.W + x + dx]] == terr
                                             for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                    cnt[a] = cnt.get(a, 0) + 1
    return max(cnt, key=cnt.get) if cnt else None


def tidy(R, sketch, grid):
    """UI-17: post-pass over a quilted map: rivers drawn in the sketch are continuous water (no grass gaps, no
    shore scallops inside the stream), no lone water tiles on dry land, no 1-2 tile wall / fence stubs"""
    H, W = len(grid), len(grid[0])
    T = lambda x, y: R.terr[grid[y][x]]
    WET = {'water', 'deep', 'shallow'}
    full = {7: _interior_tile(R, 7), 6: _interior_tile(R, 6)}
    n4 = lambda x, y: [(x + dx, y + dy) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)) if 0 <= x + dx < W and 0 <= y + dy < H]
    n8 = lambda x, y: [(x + dx, y + dy) for dx in (-1, 0, 1) for dy in (-1, 0, 1)
                       if (dx or dy) and 0 <= x + dx < W and 0 <= y + dy < H]
    changed = 0

    def dominant(x, y, bad):
        c = {}
        for X, Y in n8(x, y):
            if R.terr[grid[Y][X]] not in bad: c[grid[Y][X]] = c.get(grid[Y][X], 0) + 1
        return max(c, key=c.get) if c else None
    # 1. the stream: gaps and inner shore tiles become plain water
    for y in range(H):
        for x in range(W):
            k = sketch.cls[y][x]
            if (x, y) in sketch.fixed or k not in WET: continue
            want = 6 if k == 'shallow' else 7
            inner = all(sketch.cls[Y][X] in WET for X, Y in n4(x, y))
            if (T(x, y) not in (6, 7) or inner) and full[want] is not None and grid[y][x] != full[want] \
                    and (T(x, y) not in (6, 7) or T(x, y) == want):
                grid[y][x] = full[want]; changed += 1
    # 2. lone water / 3. short wall stubs on land
    for bad, maxn in (((6, 7), 4), ((8, 9), 4), ((11,), 12)):     # 2026-12-08: wall/fort stubs up to 4 cells, also in water (S1); stray bridge pieces (S9)
        seen = set()
        for y in range(H):
            for x in range(W):
                if (x, y) in seen or T(x, y) not in bad: continue
                comp, st = [], [(x, y)]; seen.add((x, y))
                while st:
                    p = st.pop(); comp.append(p)
                    for q in n4(*p):
                        if q not in seen and R.terr[grid[q[1]][q[0]]] in bad: seen.add(q); st.append(q)
                if len(comp) > maxn: continue
                keep = {'wall', 'fort', 'bridge'} if bad in ((8, 9), (11,)) else WET | {'wall', 'fort', 'bridge'}
                if any(c in sketch.fixed or sketch.cls[c[1]][c[0]] in keep for c in comp): continue
                for X, Y in comp:
                    t = dominant(X, Y, bad)
                    if t is not None: grid[Y][X] = t; changed += 1
    return changed


def bridges(R, sketch, grid):
    """2026-12-09: every bridge drawn in a sketch is a whole bridge. The quilt used to leave water gaps in it (no
    crossing), castle/fort pieces (a lone tower stub at the S1 bridgehead) or plain stone. Per bridge: the travel
    direction is the one whose sides are water; every line across it that touches water (or held a wall/fort piece)
    becomes the straight bridge tile, a dry end line becomes road. Stamped cells are never touched."""
    WET, HARD = (6, 7), (8, 9, 10, 11, 13)
    H, W = len(grid), len(grid[0])
    T = lambda x, y: R.terr[grid[y][x]]
    btiles = [t for t in R.tiles if R.terr[t] == 11]
    vt = max((t for t in btiles if t in R.down.get(t, ())), key=lambda t: R.freq[t], default=None)
    ht = max((t for t in btiles if t in R.right.get(t, ())), key=lambda t: R.freq[t], default=None)
    road = _interior_tile(R, 3)
    seen, changed = set(), 0
    for y in range(H):
        for x in range(W):
            if (x, y) in seen or sketch.cls[y][x] != 'bridge' or (x, y) in sketch.fixed: continue
            comp, st = [], [(x, y)]; seen.add((x, y))
            while st:
                p = st.pop(); comp.append(p)
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    q = (p[0] + dx, p[1] + dy)
                    if 0 <= q[0] < W and 0 <= q[1] < H and q not in seen and sketch.cls[q[1]][q[0]] == 'bridge' \
                            and q not in sketch.fixed:
                        seen.add(q); st.append(q)
            cs = set(comp)
            side = lambda dirs: sum(1 for (X, Y) in comp for dx, dy in dirs
                                    if (X + dx, Y + dy) not in cs and 0 <= X + dx < W and 0 <= Y + dy < H
                                    and T(X + dx, Y + dy) in WET)
            vert = side(((1, 0), (-1, 0))) >= side(((0, 1), (0, -1)))      # water left/right: travel north-south
            # the bridge kind the quilt already began (wooden or stone) if it runs the right way, else the commonest
            ok = [t for t in btiles if t in (R.down if vert else R.right).get(t, ())]
            have = {}
            for X, Y in comp:
                if grid[Y][X] in ok: have[grid[Y][X]] = have.get(grid[Y][X], 0) + 1
            tile = max(have, key=have.get) if have else (vt if vert else ht)
            if tile is None or road is None: continue
            lines = {}
            for (X, Y) in comp: lines.setdefault(Y if vert else X, []).append((X, Y))
            across = ((1, 0), (-1, 0)) if vert else ((0, 1), (0, -1))
            wet = {k: any(T(X, Y) in WET + HARD for X, Y in cells) or any(
                       (X + dx, Y + dy) not in cs and 0 <= X + dx < W and 0 <= Y + dy < H and T(X + dx, Y + dy) in WET
                       for X, Y in cells for dx, dy in across) for k, cells in lines.items()}
            # one span: the longest run of wet lines; a puddle further along the road is not a second bridge
            runs, cur = [], []
            for k in sorted(lines):
                if wet[k] and (not cur or k == cur[-1] + 1): cur.append(k)
                elif wet[k]: runs.append(cur); cur = [k]
                else:
                    if cur: runs.append(cur)
                    cur = []
            if cur: runs.append(cur)
            span = set(max(runs, key=len)) if runs else set()
            for k, cells in lines.items():
                for X, Y in cells:
                    want = tile if k in span else road
                    if grid[Y][X] != want: grid[Y][X] = want; changed += 1
            # stray bridge / wall pieces stuck to its sides (not drawn in the sketch) go back to what is around them
            for X, Y in comp:
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    P, Q = X + dx, Y + dy
                    if not (0 <= P < W and 0 <= Q < H) or (P, Q) in cs or (P, Q) in sketch.fixed: continue
                    if T(P, Q) not in (8, 9, 10, 11) or sketch.cls[Q][P] in ('wall', 'fort', 'floor', 'bridge', 'any'): continue
                    c = {}
                    for ex in (-1, 0, 1):
                        for ey in (-1, 0, 1):
                            A, B = P + ex, Q + ey
                            if (ex or ey) and 0 <= A < W and 0 <= B < H and (A, B) not in cs and T(A, B) not in (8, 9, 10, 11):
                                c[grid[B][A]] = c.get(grid[B][A], 0) + 1
                    if c: grid[Q][P] = max(c, key=c.get); changed += 1
    # bridge pieces the quilt dropped where no bridge was drawn (S29: a 2-tile stub on the lake shore)
    for y in range(H):
        for x in range(W):
            if T(x, y) == 11 and sketch.cls[y][x] not in ('bridge', 'any') and (x, y) not in sketch.fixed:
                c = {}
                for ex in (-1, 0, 1):
                    for ey in (-1, 0, 1):
                        A, B = x + ex, y + ey
                        if (ex or ey) and 0 <= A < W and 0 <= B < H and T(A, B) not in (8, 9, 10, 11):
                            c[grid[B][A]] = c.get(grid[B][A], 0) + 1
                if not c:        # inside a castle: take the courtyard floor
                    for ex in (-1, 0, 1):
                        for ey in (-1, 0, 1):
                            A, B = x + ex, y + ey
                            if (ex or ey) and 0 <= A < W and 0 <= B < H and T(A, B) in (10, 12):
                                c[grid[B][A]] = c.get(grid[B][A], 0) + 1
                if c: grid[y][x] = max(c, key=c.get); changed += 1
    return changed


def repair(rom, tileset, grid, passes=12, groups=((0, 2), (0, 1, 2, 4, 13), (5, 9)), fixed=frozenset()):
    """Seam repair (2026-12-08): the quilt left shore-less rivers, half castle walls and bridge stubs on grass -
    tile pairs that never touch in any original map. Every cell keeps its terrain code (gameplay is unchanged),
    only the picture tile is swapped for the one of the same terrain that fits its neighbours, as learned from all
    20 original maps of this tileset. Single swaps first, then pairs of cells across a bad seam."""
    import math
    from campaign import MapInfo
    Rc, Dc, terr = {}, {}, None
    for s in range(20):
        if rom.o16(0x23EE6 + 2 * s) != tileset: continue
        mi = MapInfo(rom, s); terr = mi.terr; g = [v & 0x7F for v in mi.g]
        for y in range(mi.H):
            for x in range(mi.W):
                a = g[y * mi.W + x]
                if x + 1 < mi.W: Rc[(a, g[y * mi.W + x + 1])] = Rc.get((a, g[y * mi.W + x + 1]), 0) + 1
                if y + 1 < mi.H: Dc[(a, g[(y + 1) * mi.W + x])] = Dc.get((a, g[(y + 1) * mi.W + x]), 0) + 1
    seen = {a for a, _ in Rc} | {b for _, b in Rc} | {a for a, _ in Dc} | {b for _, b in Dc}
    by_terr = {}
    for t in seen: by_terr.setdefault(terr[t], []).append(t)
    H, W = len(grid), len(grid[0])
    strict = by_terr

    cur_xy = [None]
    near = {(x + dx, y + dy) for (x, y) in fixed for dx in range(-2, 3) for dy in range(-2, 3)}

    def cands(t):
        # stage 2 also lets open ground (pavement / plain / road) trade places: same cost to cross for almost every
        # class, and it is what removes the road-into-river and lone shore-corner leftovers
        # stage 3: land (meadow, forest/hills, rubble too) and rock (peak / mountain) - that is what gives a cut-off
        # mountain its foothills; water, walls, forts, bridges and floors never change
        pool = ()
        if cur_xy[0] in fixed: return [t]          # stamped pieces of original maps stay as they are
        if cur_xy[0] in near: return strict.get(terr[t], [t])   # next to them: picture only, the terrain stays
        for grp in groups[:stage]:
            if terr[t] in grp: pool = grp
        if pool: return [u for k in pool for u in strict.get(k, ())]
        return strict.get(terr[t], [t])

    def pair(a, b, horiz):
        c = (Rc if horiz else Dc).get((a, b), 0)
        return (0, -math.log1p(c)) if c else (1, 0.0)

    def local(x, y, t, skip=None):
        bad, sc = 0, 0.0
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            X, Y = x + dx, y + dy
            if not (0 <= X < W and 0 <= Y < H) or (X, Y) == skip: continue
            n = grid[Y][X]
            b, s = pair(t, n, True) if dx == 1 else pair(n, t, True) if dx == -1 else pair(t, n, False) if dy == 1 else pair(n, t, False)
            bad += b; sc += s
        return bad, sc

    def bad_cells():
        out = []
        for y in range(H):
            for x in range(W):
                if x + 1 < W and pair(grid[y][x], grid[y][x + 1], True)[0]: out.append(((x, y), (x + 1, y)))
                if y + 1 < H and pair(grid[y][x], grid[y + 1][x], False)[0]: out.append(((x, y), (x, y + 1)))
        return out
    for it in range((len(groups) + 1) * passes):
        stage = it // passes
        bc = bad_cells()
        if not bc: break
        moved = 0
        for (p, q) in bc:
            for (x, y) in (p, q):
                cur = local(x, y, grid[y][x])
                cur_xy[0] = (x, y); best = min(cands(grid[y][x]), key=lambda t: local(x, y, t))
                if terr[best] != terr[grid[y][x]] and local(x, y, best)[0] >= cur[0]:
                    best = min(strict.get(terr[grid[y][x]], [grid[y][x]]), key=lambda t: local(x, y, t))
                if local(x, y, best) < cur: grid[y][x] = best; moved += 1
            (x1, y1), (x2, y2) = p, q
            horiz = y1 == y2
            if not pair(grid[y1][x1], grid[y2][x2], horiz)[0]: continue
            cur = tuple(map(sum, zip(local(x1, y1, grid[y1][x1], q), local(x2, y2, grid[y2][x2], p), pair(grid[y1][x1], grid[y2][x2], horiz))))
            best = None
            cur_xy[0] = (x1, y1); ca = cands(grid[y1][x1]); cur_xy[0] = (x2, y2); cb = cands(grid[y2][x2])
            for a in ca:
                la = local(x1, y1, a, q)
                if la[0] > cur[0]: continue
                for b in cb:
                    v = tuple(map(sum, zip(la, local(x2, y2, b, p), pair(a, b, horiz))))
                    if best is None or v < best[0]: best = (v, a, b)
            if best and best[0][0] < cur[0]:
                grid[y1][x1], grid[y2][x2] = best[1], best[2]; moved += 1
        if not moved and stage == len(groups): break
    # shores: in the original maps deep water never touches dry land, a strip of shallow shore tiles lies between.
    # A land cell (pave/meadow/plain/road/forest) on a bad seam with deep water may become such a shore tile; the
    # deep water itself is never touched, so rivers stay exactly as hard to cross (fords included)
    LAND = (0, 1, 2, 4)        # never a road: it would cut the road
    shore = strict.get(6, [])
    for _ in range(passes):
        moved = 0
        for (p, q) in bad_cells():
            for (x, y) in (p, q):
                if terr[grid[y][x]] not in LAND or (x, y) in near: continue
                if not any(0 <= x + dx < W and 0 <= y + dy < H and terr[grid[y + dy][x + dx]] == 7
                           for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))): continue
                cur = local(x, y, grid[y][x])
                best = min(shore, key=lambda t: local(x, y, t), default=None)
                if best is not None and local(x, y, best)[0] <= cur[0]: grid[y][x] = best; moved += 1
        if not moved: break
        # neighbours of the new shore strip re-fit to it
        for y in range(H):
            for x in range(W):
                if terr[grid[y][x]] in (6, 7) and (x, y) not in fixed:
                    cur_xy[0] = (x, y); grid[y][x] = min(cands(grid[y][x]), key=lambda t: local(x, y, t))
    # plateau search: random cells next to a bad seam (radius 2) take any tile of their (widest) pool that does not
    # add bad seams; ties are taken at random, so 2-3 tile transitions (foothills, shore bends) can grow
    import random
    rnd = random.Random(tileset * 7919 + W * 31 + H)
    stage = len(groups)
    for rnd_pass in range(6):
        bc = bad_cells()
        if not bc: break
        zone = sorted({(x + dx, y + dy) for p in bc for (x, y) in p for dx in range(-2, 3) for dy in range(-2, 3)
                       if 0 <= x + dx < W and 0 <= y + dy < H})
        for _ in range(len(zone) * 30):
            x, y = zone[rnd.randrange(len(zone))]
            cur = local(x, y, grid[y][x])
            # a terrain change only when it removes a bad seam; the random (plateau) steps keep the terrain,
            # otherwise the walk drifts woods into plain (S4 lost 150 tree cells)
            if (x, y) in fixed: continue
            cur_xy[0] = (x, y); better = [t for t in cands(grid[y][x]) if local(x, y, t)[0] < cur[0]]
            opts = [t for t in strict.get(terr[grid[y][x]], ()) if local(x, y, t)[0] <= cur[0]]
            grid[y][x] = rnd.choice(better or opts or [grid[y][x]])
        # settle: greedy best-score pass (same terrain) so the walk does not leave odd (rare) pairs behind
        for (x, y) in zone:
            if (x, y) in fixed: continue
            grid[y][x] = min(strict.get(terr[grid[y][x]], [grid[y][x]]), key=lambda t: local(x, y, t))
    return len(bad_cells())


# ---------------------------------------------------------------- broken pieces (2026-12-18)
_D = {'right': (1, 0), 'left': (-1, 0), 'down': (0, 1), 'up': (0, -1)}
_AX = {'h': ('left', 'right'), 'v': ('up', 'down')}
_WILD = (11, 13, 14)                   # bridges, rubble and the void (halls, chaos) sit on anything


def _fam(terr, t):
    return {7: 6, 9: 8, 10: 8, 5: 4}.get(terr[t], terr[t])     # water, built works, relief (hills + rock)


def need_rules(R):
    """from the original maps: the sides (and axes) on which a tile ALWAYS has a tile of its own family - the inner
    side of a rock or hill edge, the next piece of a wall, the water side of a shore"""
    if hasattr(R, '_need'): return R._need
    terr = R.terr
    occ, ok = {}, {}
    for mi in R.maps.values():
        g = [v & 0x7F for v in mi.g]
        for y in range(mi.H):
            for x in range(mi.W):
                t = g[y * mi.W + x]
                occ[t] = occ.get(t, 0) + 1
                hit = {}
                for d, (dx, dy) in _D.items():
                    q = (x + dx, y + dy)
                    if not (0 <= q[0] < mi.W and 0 <= q[1] < mi.H): hit[d] = True; continue
                    b = g[q[1] * mi.W + q[0]]
                    hit[d] = _fam(terr, b) == _fam(terr, t) or terr[b] in _WILD
                for k in list(_D) + list(_AX):
                    v = hit[k] if k in _D else (hit[_AX[k][0]] or hit[_AX[k][1]])
                    ok[(t, k)] = ok.get((t, k), 0) + v
    R._need = {t: [k for k in list(_D) + list(_AX) if ok.get((t, k), 0) == n] for t, n in occ.items() if n >= 2}
    return R._need


def _clump(grid, x, y, ok, limit=3):
    """the cells of the 4-connected clump of `ok` around (x, y), at most `limit` of them"""
    H, W = len(grid), len(grid[0])
    seen, todo = {(x, y)}, [(x, y)]
    while todo and len(seen) < limit:
        i, j = todo.pop()
        for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            q = (i + di, j + dj)
            if 0 <= q[0] < W and 0 <= q[1] < H and q not in seen and ok(grid[q[1]][q[0]] & 0x7F):
                seen.add(q); todo.append(q)
    return seen


def lone_relief(R):
    """hill and rock tiles that stand as a clump of one or two in some original map (a lone hillock); any other
    relief tile in so small a clump is a scrap of an edge"""
    if hasattr(R, '_lone'): return R._lone
    terr = R.terr
    rel = lambda t: _fam(terr, t) == 4
    R._lone = set()
    for mi in R.maps.values():
        g = [[v & 0x7F for v in mi.g[y * mi.W:(y + 1) * mi.W]] for y in range(mi.H)]
        for y in range(mi.H):
            for x in range(mi.W):
                if rel(g[y][x]):
                    c = _clump(g, x, y, rel)
                    edge = any(i in (0, mi.W - 1) or j in (0, mi.H - 1) for i, j in c)
                    built = any(0 <= i + di < mi.W and 0 <= j + dj < mi.H and _fam(terr, g[j + dj][i + di]) == 8
                                for i, j in c for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1)))
                    if len(c) <= 2 and not edge and not built: R._lone |= {g[j][i] for i, j in c}
    return R._lone


def _broken(R, grid, x, y, new):
    terr, need = R.terr, need_rules(R)
    H, W = len(grid), len(grid[0])
    t = grid[y][x] & 0x7F
    if t in new or terr[t] in _WILD or terr[t] in (1, 2): return False      # grass and trees stand alone
    if _fam(terr, t) == 4 and t not in lone_relief(R):
        c = _clump(grid, x, y, lambda u: u not in new and _fam(terr, u) == 4)
        if len(c) <= 2 and not any(i in (0, W - 1) or j in (0, H - 1) for i, j in c): return True

    def has(d):
        dx, dy = _D[d]; q = (x + dx, y + dy)
        if not (0 <= q[0] < W and 0 <= q[1] < H): return True
        b = grid[q[1]][q[0]] & 0x7F
        return b in new or terr[b] in _WILD or _fam(terr, b) == _fam(terr, t)
    return any(not (has(k) if k in _D else has(_AX[k][0]) or has(_AX[k][1])) for k in need.get(t, ()))


def orphan_cells(R, grid, new=()):
    """cells whose tile is cut off from the rest of its picture: half a rock with no rock, a wall stub, a lone shore"""
    return [(x, y) for y in range(len(grid)) for x in range(len(grid[0])) if _broken(R, grid, x, y, new)]


def mend(R, grid, fixed=(), new=(), passes=4, soft=()):
    """swap every broken piece that a design did not place by hand for the tile that fits its neighbours best: the
    same terrain first (another rock edge, another shore), else open land (a lone rock edge on a meadow becomes
    meadow).  Water, walls and bridges keep their terrain; `soft` cells (stamped from an original) only swap their
    picture for another of the same terrain.  Returns the cells it could not mend."""
    terr = R.terr
    H, W = len(grid), len(grid[0])
    tiles = [t for t in R.tiles if t not in new]
    land = [t for t in tiles if terr[t] in (1, 2)]

    def cost(x, y):
        bad = sum(_broken(R, grid, i, j, new) for j in range(y - 1, y + 2) for i in range(x - 1, x + 2)
                  if 0 <= i < W and 0 <= j < H)
        uns = 0
        for d, (dx, dy) in _D.items():
            i, j = x + dx, y + dy
            if not (0 <= i < W and 0 <= j < H): continue
            a, b = grid[y][x] & 0x7F, grid[j][i] & 0x7F
            if b in new: continue
            if d == 'right': uns += b not in R.right.get(a, ())
            elif d == 'left': uns += a not in R.right.get(b, ())
            elif d == 'down': uns += b not in R.down.get(a, ())
            else: uns += a not in R.down.get(b, ())
        return (bad, uns)
    left = []
    for _ in range(passes):
        left = [p for p in orphan_cells(R, grid, new) if p not in fixed or p in soft]
        if not left: break
        for (x, y) in left:
            t0 = grid[y][x]
            k = terr[t0 & 0x7F]
            pool = [t for t in tiles if terr[t] == k]
            if k not in (3, 6, 7, 8, 9, 10, 11, 12) and (x, y) not in soft: pool += land
            best, bc = t0, cost(x, y)
            for t in pool:
                grid[y][x] = t
                c = cost(x, y)
                if c < bc: best, bc = t, c
            grid[y][x] = best
    return [p for p in orphan_cells(R, grid, new) if p not in fixed]
