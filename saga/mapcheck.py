"""Map analyser for the map-review skill (.claude/skills/map-review): numbers and pictures a designer checks
before showing a new or changed map to the user.

    python saga/mapcheck.py 27            # one scenario (full build pipeline, ~1.5 min: units, goals, class moves)
    python saga/mapcheck.py 21-40 --fast  # terrain only (no units, no build), seconds per map
    python saga/mapcheck.py all           # every scenario + the pairwise similarity table

Writes out/review/maps/sNN.png (the map at 16 px per cell with the findings circled: red = error, orange =
warning, blue = deploy, green = allies, red squares = enemies, orange squares = reinforcements, yellow = goal
rects), out/review/maps/sNN_terrain.png (terrain kinds as flat colours, to judge the composition) and
out/review/maps/report.txt. The checks are listed in the skill; this script only measures, the verdict about
story, beauty and logic is the designer's.
"""
import os, sys, math, struct, collections
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
ROOT = os.path.join(HERE, '..')
OUT = os.path.join(ROOT, 'out', 'review', 'maps')

NAMES = ['pave', 'meadow', 'plain', 'road', 'forest', 'highmnt', 'shallow', 'deep', 'fort', 'wall', 'castle',
         'bridge', 'floor', 'rubble', 'void']
FLAT = [(200, 190, 170), (120, 200, 90), (170, 210, 120), (220, 190, 120), (40, 120, 50), (120, 100, 90),
        (110, 170, 230), (30, 70, 170), (150, 150, 150), (80, 80, 80), (190, 170, 210), (170, 120, 60),
        (210, 200, 180), (130, 110, 90), (0, 0, 0)]
WET, WALLS, DRY_OPEN = {6, 7}, {8, 9}, {0, 1, 2, 3, 12, 13}
PROPS = {6: {21, 22, 23}}      # cave boulders / petrified statues and fire vents: single objects like the originals', not wall stubs
# fast mode (no build): foot soldier (class 1) passability by terrain kind; the full mode reads the real table
FOOT = {0: 1, 1: 1, 2: 1, 3: 1, 4: 2, 5: 0, 6: 3, 7: 0, 8: 0, 9: 0, 10: 1, 11: 1, 12: 1, 13: 2, 14: 0}
MIN_CELLS = 32 * 32          # the smallest original battlefield


def n4(x, y, W, H):
    return [(x + dx, y + dy) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)) if 0 <= x + dx < W and 0 <= y + dy < H]


def components(W, H, pred):
    seen, comps = set(), []
    for y in range(H):
        for x in range(W):
            if (x, y) in seen or not pred(x, y): continue
            comp, st = [], [(x, y)]; seen.add((x, y))
            while st:
                p = st.pop(); comp.append(p)
                for q in n4(*p, W, H):
                    if q not in seen and pred(*q): seen.add(q); st.append(q)
            comps.append(comp)
    return comps


def disjoint_routes(W, H, ok, src, dst, cap=4):
    """how many cell-disjoint routes lead from the cells src to the cells dst (max-flow with unit cell capacity,
    stops at cap): 1 = the whole battle hangs on one chokepoint, 3+ = room to manoeuvre"""
    src, dst = set(src), set(dst)
    if not src or not dst: return 0
    INN, OUTN = 0, 1
    flow = {}
    def cap_of(a, b):
        (pa, sa), (pb, sb) = a, b
        if pa == pb and sa == INN and sb == OUTN: return 1
        if sa == OUTN and sb == INN and pb in n4(*pa, W, H): return 1
        return 0
    def nbrs(node):
        p, s = node
        if s == INN:
            yield (p, OUTN)
            for q in n4(*p, W, H):
                if ok(*q): yield (q, OUTN)        # residual back-edges of OUT(q)->IN(p)
        else:
            yield (p, INN)
            for q in n4(*p, W, H):
                if ok(*q): yield (q, INN)
    total = 0
    while total < cap:
        prev = {}
        frontier = collections.deque()
        for p in src:
            if ok(*p): n = (p, INN); prev[n] = None; frontier.append(n)
        end = None
        while frontier and end is None:
            u = frontier.popleft()
            for v in nbrs(u):
                if v in prev: continue
                r = cap_of(u, v) - flow.get((u, v), 0) + flow.get((v, u), 0)
                if r <= 0: continue
                prev[v] = u
                if v[1] == OUTN and v[0] in dst: end = v; break
                frontier.append(v)
        if end is None: break
        v = end
        while prev[v] is not None:
            u = prev[v]
            if flow.get((v, u), 0) > 0: flow[(v, u)] -= 1
            else: flow[(u, v)] = flow.get((u, v), 0) + 1
            v = u
        total += 1
    return total


def bfs_dist(W, H, ok, starts):
    d = {s: 0 for s in starts if ok(*s)}
    q = collections.deque(d)
    while q:
        p = q.popleft()
        for r in n4(*p, W, H):
            if r not in d and ok(*r): d[r] = d[p] + 1; q.append(r)
    return d


def new_slots(n):
    """slots an own-palette theme draws NEW pictures into (lava and crystal brinks, quays, ships ...): the originals
    never show them side by side with anything, so the seam test cannot judge pairs that hold one"""
    import importlib, terrain_art
    for name in terrain_art.ART:
        mod = importlib.import_module(name + '_art')
        if n in getattr(mod, 'THEME', {}): return set(getattr(mod, 'PXSRC', {}))
    return set()


class MapCase:
    def __init__(self, n, ts, theme, grid, terr, info=None, foot=None, tile_ok=None, rules=None):
        self.rules = rules
        self.n, self.ts, self.theme, self.grid, self.terr = n, ts, theme, grid, terr
        self.H, self.W = len(grid), len(grid[0])
        self.info = info or {}
        self.foot = foot or (lambda x, y: FOOT[self.T(x, y)] > 0)
        self.tile_ok = tile_ok          # (a, b, 'right'|'down') -> the pair exists in an original map
        self.err, self.warn, self.note = [], [], []
        self.marks = []                 # (x, y, colour)
        import mapsP2
        self.handmade = n in mapsP2.HANDMADE    # interiors drawn tile by tile: columns, braziers, idols are furniture, not wall stubs
        self.new = new_slots(n)

    def T(self, x, y):
        return self.terr[self.grid[y][x] & 0x7F]

    def e(self, msg, cells=()):
        self.err.append(msg); self.marks += [(x, y, (255, 40, 40)) for x, y in cells]

    def w(self, msg, cells=()):
        self.warn.append(msg); self.marks += [(x, y, (255, 160, 0)) for x, y in cells]

    # ---------------------------------------------------------------- checks
    def run(self):
        self.size(); self.composition(); self.seams(); self.transitions(); self.playability(); self.structures(); self.orphans(); self.world()
        return self

    def size(self):
        cells = self.W * self.H
        walk = sum(self.foot(x, y) for y in range(self.H) for x in range(self.W))
        self.stats = dict(size=f'{self.W}x{self.H}', cells=cells, walkable=round(walk / cells, 2))
        self.is_sky = sum(1 for y in range(self.H) for x in range(self.W) if self.T(x, y) == 5) >= 0.2 * cells     # sky map: highmnt = open air
        if cells < MIN_CELLS: self.e(f'map {self.W}x{self.H} is smaller than the smallest original (32x32)')
        if walk < 0.45 * cells and not self.is_sky: self.w(f'only {walk * 100 // cells}% of the map is walkable on foot - cramped')
        if walk < 500: self.e(f'only {walk} walkable cells - too small for a battle of 6-8 groups of 9')

    def composition(self):
        cnt = collections.Counter(self.T(x, y) for y in range(self.H) for x in range(self.W))
        tot = self.W * self.H
        share = {NAMES[k]: round(v / tot, 3) for k, v in cnt.most_common()}
        ent = -sum(v / tot * math.log2(v / tot) for v in cnt.values())
        kinds = sum(1 for v in cnt.values() if v / tot >= 0.03)
        self.stats.update(share=share, entropy=round(ent, 2), kinds=kinds)
        self.hist = [cnt.get(k, 0) / tot for k in range(15)]
        top, topv = cnt.most_common(1)[0]
        indoor = self.ts in (6, 7)          # halls and caves: floor is the stage, walls/void the design
        if topv / tot > 0.6 and not indoor and not self.is_sky: self.w(f'{NAMES[top]} covers {topv * 100 // tot}% of the map - monotonous')
        if kinds < 3: self.w(f'only {kinds} terrain kinds above 3% - little to fight over')
        # the largest featureless open field (plain/meadow) - an empty square where nothing happens
        big = max((c for c in components(self.W, self.H, lambda x, y: self.T(x, y) in (1, 2))), key=len, default=[])
        sq = self._largest_square(lambda x, y: self.T(x, y) in (1, 2))
        self.stats['open_square'] = sq
        if sq[0] >= 12: self.w(f'an empty {sq[0]}x{sq[0]} field of grass at {sq[1]},{sq[2]} - add cover, a ruin, a hill', [(sq[1] + sq[0] // 2, sq[2] + sq[0] // 2)])
        # specks: single cells of a kind surrounded by another (noise, not design)
        specks = []
        for y in range(self.H):
            for x in range(self.W):
                t = self.T(x, y)
                if t in (3, 11, 12, 0) or (self.grid[y][x] & 0x7F) in self.new: continue    # new slots are drawn props (statues, graves)
                nb = [self.T(*p) for p in n4(x, y, self.W, self.H)]
                if len(nb) == 4 and all(v != t for v in nb) and len(set(nb)) == 1: specks.append((x, y))
        self.stats['specks'] = len(specks)
        if len(specks) > self.W * self.H // 150:
            self.w(f'{len(specks)} lone single cells of a terrain (noise) e.g. {specks[:4]}', specks[:12])

    def _largest_square(self, pred):
        best = (0, 0, 0)
        dp = [[0] * (self.W + 1) for _ in range(self.H + 1)]
        for y in range(self.H):
            for x in range(self.W):
                if pred(x, y):
                    dp[y + 1][x + 1] = 1 + min(dp[y][x], dp[y + 1][x], dp[y][x + 1])
                    if dp[y + 1][x + 1] > best[0]: best = (dp[y + 1][x + 1], x - dp[y + 1][x + 1] + 1, y - dp[y + 1][x + 1] + 1)
        return best

    def seams(self):
        if not self.tile_ok or self.is_sky: return        # sky maps are composed tile by tile, not quilted from the originals
        if self.handmade: return                         # drawn tile by tile on an own tileset (melody, spire): no original pairs to match
        bad = []
        for y in range(self.H):
            for x in range(self.W):
                a = self.grid[y][x] & 0x7F
                if a in self.new: continue
                if x + 1 < self.W and (self.grid[y][x + 1] & 0x7F) not in self.new and not self.tile_ok(a, self.grid[y][x + 1] & 0x7F, 'right'): bad.append((x, y))
                if y + 1 < self.H and (self.grid[y + 1][x] & 0x7F) not in self.new and not self.tile_ok(a, self.grid[y + 1][x] & 0x7F, 'down'): bad.append((x, y))
        self.stats['seams'] = len(bad)
        lim = self.W * self.H // 60
        (self.e if len(bad) > 2 * lim else self.w if len(bad) > lim else (lambda *a: None))(
            f'{len(bad)} tile pairs never seen side by side in an original map (broken shores/walls/forest edges)', bad[:40])

    def orphans(self):
        """broken pieces: a tile that in every original map has a neighbour of its own family on one side (the inner
        side of a cliff or hill edge, the next piece of a wall, a fort corner's wall, the other half of a building)
        but here has something else there - half a rock with no rock, a wall stub, a lone corner.  Rubble and the
        slots repainted as new props are wildcards."""
        R = self.rules
        if not R or self.is_sky or not getattr(R, 'maps', None): return
        from mapgen import orphan_cells
        bad = orphan_cells(R, self.grid, self.new)
        self.stats['orphans'] = len(bad)
        if bad: self.e(f'{len(bad)} broken pieces: a tile cut off from the rest of its picture (an edge of rock/hill '
                       f'with no rock, a wall or fort stub, half a building) e.g. {bad[:8]}', bad)
        # roads broken by a cell or two: two road ends facing each other across a short gap
        ends = [(x, y) for y in range(self.H) for x in range(self.W) if self.T(x, y) == 3 and
                sum(1 for p in n4(x, y, self.W, self.H) if self.T(*p) in (3, 11)) == 1]
        def between(a, b):
            xs, ys = sorted((a[0], b[0])), sorted((a[1], b[1]))
            return [self.T(x, y) for x in range(xs[0], xs[1] + 1) for y in range(ys[0], ys[1] + 1) if (x, y) not in (a, b)]
        comp = {}
        for i, cc in enumerate(components(self.W, self.H, lambda x, y: self.T(x, y) in (3, 11))):
            for p in cc: comp[p] = i
        gaps = [(a, b) for i, a in enumerate(ends) for b in ends[i + 1:]
                if 1 < abs(a[0] - b[0]) + abs(a[1] - b[1]) <= 3 and comp.get(a) != comp.get(b) and not set(between(a, b)) & (WET | WALLS | {11, 5})]
        if gaps: self.w(f'{len(gaps)} roads broken by a short gap (two ends 2-3 cells apart): {gaps[:6]}',
                        [p for g in gaps for p in g])

    def transitions(self):
        W, H, T = self.W, self.H, self.T
        # deep water straight against dry land with no bank tile: in the originals a deep river is edged by shallows
        # or a shore picture; a wall/fort/bridge may touch it (moats, quays)
        raw = [(x, y) for y in range(H) for x in range(W) if T(x, y) == 7 and
               any(T(*p) in (1, 2, 4, 13) and (self.grid[p[1]][p[0]] & 0x7F) not in self.new for p in n4(x, y, W, H))]
        self.stats['deep_on_land'] = len(raw)
        # bridges: every bridge cell needs water at both sides across, and road/land at the ends
        for comp in components(W, H, lambda x, y: T(x, y) == 11):
            cs = set(comp)
            # water on the left/right of a bridge cell = the bridge runs north-south (ends above/below), and back
            SPAN = WET | ({14} if self.ts in (6, 7) else set())   # caves and halls: a bridge may span a chasm (abyss, lava)
            lr = sum(1 for (x, y) in comp for p in ((x - 1, y), (x + 1, y)) if 0 <= p[0] < W and T(*p) in SPAN)
            ud = sum(1 for (x, y) in comp for p in ((x, y - 1), (x, y + 1)) if 0 <= p[1] < H and T(*p) in SPAN)
            if self.is_sky:
                lr = sum(1 for (x, y) in comp for p in ((x - 1, y), (x + 1, y)) if 0 <= p[0] < W and T(*p) == 5)
                ud = sum(1 for (x, y) in comp for p in ((x, y - 1), (x, y + 1)) if 0 <= p[1] < H and T(*p) == 5)
            if lr == 0 and ud == 0: self.e(f'bridge at {comp[0]} spans no water', comp); continue
            step = ((0, -1), (0, 1)) if lr >= ud else ((-1, 0), (1, 0))
            ends = {(x + dx, y + dy) for (x, y) in comp for dx, dy in step} - cs
            bad = [p for p in ends if 0 <= p[0] < W and 0 <= p[1] < H and T(*p) in WALLS | ({7} if self.is_sky else {5, 7})]
            if bad: self.w(f'bridge at {comp[0]} ends in {NAMES[T(*bad[0])]} at {bad[0]}', bad)
            if not any(not (0 <= p[0] < W and 0 <= p[1] < H) or T(*p) not in SPAN | WALLS | {5} | set() for p in ends) and not self.is_sky:
                self.e(f'bridge at {comp[0]} leads nowhere (no dry land at its ends)', comp)
        # roads: dead ends that are not at the edge, a gate, a bridge, a building or a ford
        dead = []
        for y in range(H):
            for x in range(W):
                if T(x, y) != 3 or (self.grid[y][x] & 0x7F) in self.new: continue      # a grave drawn on a road slot is no road
                nb = [T(*p) for p in n4(x, y, W, H)]
                edge = x in (0, W - 1) or y in (0, H - 1)
                to_prop = any((self.grid[q][p] & 0x7F) in self.new for p, q in n4(x, y, W, H))   # a grave, a cairn, a waystone: a destination
                to_prop = to_prop or any(0 <= x + i < W and 0 <= y + j < H and T(x + i, y + j) in WALLS
                                         for i in (-1, 1) for j in (-1, 1))       # it stops at a gate: walls stand on both sides of it
                if not edge and not to_prop and sum(v in (3, 11, 0, 12, 10) for v in nb) <= 1 and not any(v in WALLS | WET | {10} for v in nb):
                    dead.append((x, y))
        self.stats['road_dead_ends'] = len(dead)
        if len(dead) > 2: self.w(f'{len(dead)} roads end in the open field: {dead[:6]} (a road leads somewhere)', dead)
        # water: puddles of 1-3 cells that are not a well/fountain by design
        for comp in components(W, H, lambda x, y: T(x, y) in WET):
            if len(comp) <= 3: self.w(f'a {len(comp)}-cell puddle at {comp[0]}', comp)
        # mountains: a lone peak cell in a plain is a pimple, real ranges are 3+ cells
        for comp in components(W, H, lambda x, y: T(x, y) == 5):
            if any((self.grid[y][x] & 0x7F) in self.new for x, y in comp): continue    # a brink drawn over a crag slot (lava, abyss)
            if len(comp) <= 2 and not self.is_sky: self.w(f'a {len(comp)}-cell lone peak at {comp[0]}', comp)

    def structures(self):
        """walls and forts: short stubs, enclosed rooms with no door, rooms only reachable through walls"""
        W, H, T = self.W, self.H, self.T
        for comp in components(W, H, lambda x, y: T(x, y) in WALLS):
            if all((self.grid[y][x] & 0x7F) in self.new | PROPS.get(self.ts, set()) for x, y in comp): continue   # a lamp post, a boulder: a prop, not a wall
            if len(comp) <= 3 and not self.is_sky and not self.handmade: self.w(f'a {len(comp)}-cell wall stub at {comp[0]} (a building is a ring, a ruin keeps its outline)', comp)
        # floor/pave/castle pockets that no foot soldier can enter from the outside world
        inside = components(W, H, lambda x, y: T(x, y) in (0, 10, 12))
        reach = getattr(self, 'reach_from_deploy', None)
        if reach is None: return
        for comp in inside:
            if len(comp) >= 4 and not any(p in reach for p in comp):
                self.w(f'a {len(comp)}-cell room at {comp[0]} has no door from where the heroes start', comp[:6])

    def playability(self):
        info, W, H = self.info, self.W, self.H
        dep = info.get('dep') or []
        if not dep:
            self.note.append('no units (fast mode): playability not checked')
            return
        dist = bfs_dist(W, H, self.foot, dep)
        self.reach_from_deploy = set(dist)
        enemies = [(e[4], e[5]) for e in info.get('enemies', [])]
        near = lambda p: min((dist[q] for q in [p] + n4(*p, W, H) if q in dist), default=None)
        far = [p for p in enemies if near(p) is None]
        if far: self.note.append(f'{len(far)} enemy commanders not reachable on foot (fine only for flyers/swimmers): {far}')
        ds = [near(p) for p in enemies if near(p) is not None]
        if ds:
            self.stats['first_contact'] = min(ds); self.stats['farthest_enemy'] = max(ds)
            if min(ds) <= 3: self.w(f'an enemy starts {min(ds)} steps from the heroes - no time to deploy')
            if max(ds) > 3 * (W + H) // 2: self.w(f'an enemy sits {max(ds)} steps away - long empty marches')
        self.sky_check(dist)
        goals = []
        for cond, _ in info.get('spec', {}).get('events', []):
            if cond[0] == 'rect': goals.append(cond[1:5])
            if cond[0] == 'charrect': goals.append(cond[2:6])
        self.goals = goals
        if enemies:     # the boss: the first enemy record is the commander in almost every scenario
            tgt = set(n4(*enemies[0], W, H)) | {enemies[0]}
            routes = disjoint_routes(W, H, self.foot, dep, tgt, cap=4)
            self.stats['routes_to_boss'] = routes
            if routes == 1 and not self.is_sky: self.w('one single cell-wide route to the enemy commander - the battle is a queue')
            elif routes == 1: self.note.append('sky map: one bridge route to the enemy commander (fine if the bridges are the designed chokepoints; flyers go round)')
        for g in goals:
            cells = [(x, y) for x in range(g[0], g[2] + 1) for y in range(g[1], g[3] + 1)]
            if not any(c in dist for c in cells): self.e(f'goal rect {g} cannot be reached on foot from the deploy slots')


    def sky_check(self, dist):
        """sky / chasm maps: foot units cannot cross 'highmnt' (5) or walls (9), flyers can (cost 1, only 'void' 14 blocks all).
        Every ground group must stand on an island the heroes can walk to; flyer-only islets are allowed only for flyers."""
        W, H, T = self.W, self.H, self.T
        sky = sum(1 for y in range(H) for x in range(W) if T(x, y) == 5)
        self.stats['sky_share'] = round(sky / (W * H), 2)
        if sky / (W * H) < 0.2: return
        fly = lambda x, y: T(x, y) != 14
        info = self.info
        fdist = bfs_dist(W, H, fly, info.get('dep') or [])
        self.stats['flyer_only_cells'] = sum(1 for p in fdist if p not in dist)
        flyers = {c for c in range(0, 125) if c in (23, 24, 58, 59, 70, 88, 90, 99, 108, 109, 122, 116, 62)}
        stranded = []
        for e in info.get('enemies', []):
            p = (e[4], e[5])
            if e[1] not in flyers and p not in dist and not any(q in dist for q in n4(*p, W, H)):
                stranded.append((e[0], p))
        if stranded:
            self.e(f'ground enemy groups on islands the heroes cannot walk to (they would never move): {stranded}',
                   [p for _, p in stranded])
        islands = components(W, H, lambda x, y: self.foot(x, y))
        cut = [c for c in islands if len(c) >= 12 and not any(p in dist for p in c)]
        if cut: self.note.append(f'{len(cut)} ground islands (>=12 cells) cut off from the heroes by sky: reachable by flyers only '
                                 f'(intended? loot/secret = fine, a goal or a ground army = error)')
        if not any(T(x, y) == 11 for y in range(H) for x in range(W)):
            self.w('a sky map without a single bridge: the ground army has no route at all')

    # ---------------------------------------------------------------- is it a small world?
    def landmarks(self):
        """places a player would name: buildings, bridges, fords, lakes, woods, ranges, ruins, crossroads, gates"""
        W, H, T = self.W, self.H, self.T
        L = []                                       # (kind, cells)
        def add(kind, comp): L.append((kind, comp))
        for comp in components(W, H, lambda x, y: T(x, y) == 11): add('bridge', comp)
        lab = {}                                     # dry banks: a ford is shallow water joining two of them
        for i, comp in enumerate(components(W, H, lambda x, y: T(x, y) not in WET)):
            for p in comp: lab[p] = i
        for comp in components(W, H, lambda x, y: T(x, y) == 6):
            banks = {lab[q] for p in comp for q in n4(*p, W, H) if q in lab}
            if len(banks) >= 2 and len(comp) <= 60: add('ford', comp)
        for comp in components(W, H, lambda x, y: T(x, y) in WET):
            if len(comp) >= 12:
                edge = any(x in (0, W - 1) or y in (0, H - 1) for x, y in comp)
                add('river' if edge else 'lake', comp)
        for comp in components(W, H, lambda x, y: T(x, y) == 4):
            if len(comp) >= 6: add('wood', comp)
        for comp in components(W, H, lambda x, y: T(x, y) == 5):
            if len(comp) >= 4: add('range', comp)
        for comp in components(W, H, lambda x, y: T(x, y) == 13):
            if len(comp) >= 2: add('ruin', comp)
        for comp in components(W, H, lambda x, y: T(x, y) in (0, 10, 12)):
            walls = {q for p in comp for q in n4(*p, W, H) if T(*q) in WALLS}
            if walls and len(comp) >= 4: add('hall' if len(comp) >= 40 else 'building', comp + list(walls))
            elif len(comp) >= 6: add('square', comp)
        cross = [(x, y) for y in range(H) for x in range(W) if T(x, y) == 3 and
                 sum(T(*q) in (3, 11) for q in n4(x, y, W, H)) >= 3]
        for comp in components(W, H, lambda x, y: (x, y) in set(cross)): add('crossroads', comp)
        for comp in components(W, H, lambda x, y: T(x, y) == 14):
            if len(comp) >= 6 and self.ts in (6, 7): add('chasm', comp)
        return L

    def world(self):
        W, H, T = self.W, self.H, self.T
        info = self.info
        L = self.landmarks()
        self.lm = L
        kinds = collections.Counter(k for k, _ in L)
        self.stats['landmarks'] = dict(kinds)
        # story points on the map: units, reinforcement entries, goal rects
        story = [(x, y) for x, y in info.get('dep', [])] + [(e[4], e[5]) for e in info.get('enemies', [])]
        story += [(a[4], a[5]) for a in info.get('allies', [])]
        for nm, recs, _ in info.get('rgroups', []): story += [(u[4], u[5]) for u in recs[:1]]
        for g in getattr(self, 'goals', []): story.append(((g[0] + g[2]) // 2, (g[1] + g[3]) // 2))
        # zones of 8x8 cells: each must hold something - a landmark, a terrain edge worth a fight, a story point
        Z = 8
        zx, zy = (W + Z - 1) // Z, (H + Z - 1) // Z
        lm_zone = collections.defaultdict(set)
        GRP = {0: 'b', 1: 'o', 2: 'o', 3: 'r', 4: 'f', 5: 'm', 6: 'w', 7: 'w', 8: 'b', 9: 'b', 10: 'b', 11: 'r',
               12: 'b', 13: 'o', 14: 'v'}
        for k, comp in L:
            big = len(comp) > 64          # a big hall/lake/wood counts only where it meets something else
            for x, y in comp:
                if not big or any(GRP[T(*q)] != GRP[T(x, y)] for q in n4(x, y, W, H)):
                    lm_zone[(x // Z, y // Z)].add(k)
        st_zone = collections.Counter((x // Z, y // Z) for x, y in story)
        empty, dead_walls = [], []
        for by in range(zy):
            for bx in range(zx):
                cells = [(x, y) for y in range(by * Z, min(H, by * Z + Z)) for x in range(bx * Z, min(W, bx * Z + Z))]
                c = collections.Counter(GRP[T(x, y)] for x, y in cells)
                rich = sum(1 for v in c.values() if v >= len(cells) * 0.15)
                if not st_zone[(bx, by)] and (len(lm_zone[(bx, by)]) == 0 and rich <= 1 or len(lm_zone[(bx, by)]) == 0 and rich <= 2 and len(cells) >= 48 and c.most_common(1)[0][1] >= len(cells) * 0.75):
                    empty.append((bx, by))
        self.empty_zones = empty
        nz = zx * zy
        self.stats['empty_zones'] = f'{len(empty)}/{nz}'
        if len(empty) > nz // 4:
            self.w(f'{len(empty)} of {nz} zones (8x8) hold nothing - no landmark, no story point, one terrain: '
                   f'{[(bx * Z, by * Z) for bx, by in empty[:8]]}')
        # walls that serve nothing: free-standing wall runs in the open, touching no room, water, road or gate
        for comp in components(W, H, lambda x, y: T(x, y) in WALLS):
            nb = {T(*q) for p in comp for q in n4(*p, W, H)} - WALLS
            if len(comp) >= 4 and not nb & {0, 3, 6, 7, 10, 11, 12, 14}:
                dead_walls.append(comp)
                self.w(f'a {len(comp)}-cell wall at {comp[0]} stands in the open and encloses nothing - what is it for?', comp[:8])
        # landmarks far from anything that happens (only with units): scenery is fine, but name its purpose
        if story:
            idle = [k + str(comp[0]) for k, comp in L if k in ('building', 'hall', 'ruin', 'bridge', 'ford') and
                    min(abs(x - sx) + abs(y - sy) for x, y in comp for sx, sy in story) > max(W, H) // 2]
            if idle: self.note.append(f'landmarks far from every unit and goal (scenery or forgotten?): {idle[:6]}')
        # spread: the action uses the map, not one corner
        if story:
            quads = {(2 * x // W, 2 * y // H) for x, y in story}
            self.stats['story_quadrants'] = len(quads)
            if len(quads) <= 1: self.w('all units and goals sit in one quarter of the map - the rest is backdrop')
        # density balance: too few places = bland, too many tiny ones = clutter
        per = len(L) * 1024 / (W * H)
        self.stats['landmarks_per_32x32'] = round(per, 1)
        if per < 5: self.w(f'{per:.1f} landmarks per 32x32 - a bland map, the player will not remember a single place')
        if per > 22 or self.stats.get('specks', 0) > W * H // 40:
            self.w('very busy map (many tiny landmarks or specks) - keep lanes readable, group details')
        # detail density: share of distinct 3x3 tile patches. Originals: outdoor 0.64-0.89, halls/caves 0.3-0.5.
        # Low = big flat fields of one picture, copy-pasted rows; this is what makes a map look empty at a glance.
        G = self.grid
        P = {tuple(G[y + j][x + i] & 0x7F for j in range(3) for i in range(3)) for y in range(H - 2) for x in range(W - 2)}
        det = len(P) / (W * H)
        self.stats['detail'] = round(det, 2)
        self.stats['tiles_used'] = len({v & 0x7F for r in G for v in r})
        floor = 0.45 if self.ts in (6, 7) else 0.70
        if det < floor:
            self.w(f'detail {det:.2f} (originals: {"0.3-0.5 for halls" if self.ts in (6, 7) else "0.64-0.89 outdoors"}) - '
                   f'big flat areas of one picture; the map looks empty next to the originals')
        # buildings: closed rings with an inside. Originals: S14 village ~9 houses+fences+ponds, castles with towers/keep.
        nb = sum(1 for k, _ in L if k in ('building', 'hall', 'ruin'))
        self.stats['structures'] = nb
        if self.ts not in (6, 7) and nb < 4 and self.n not in getattr(self, 'wild_ok', ()):
            self.w(f'only {nb} built structures - a player finds nothing to explore; originals have 5-12 buildings, '
                   f'fences, wells, gates per outdoor map (if it is wilderness by design say so in the passport)')
    # ---------------------------------------------------------------- pictures
    def pictures(self, rom):
        from PIL import Image, ImageDraw
        from mapgen import render
        os.makedirs(OUT, exist_ok=True)
        info = self.info
        units = [(x, y, (60, 120, 255)) for x, y in info.get('dep', [])]
        units += [(a[4], a[5], (60, 220, 60)) for a in info.get('allies', [])]
        units += [(e[4], e[5], (230, 40, 40)) for e in info.get('enemies', [])]
        for nm, recs, _ in info.get('rgroups', []):
            units += [(u[4], u[5], (255, 160, 0)) for u in recs]
        p = os.path.join(OUT, 's%02d.png' % self.n)
        render(rom, self.ts, self.grid, p, [], self.theme)
        im = Image.open(p).resize((self.W * 16, self.H * 16), Image.NEAREST)
        dr = ImageDraw.Draw(im)
        for (x, y, col) in units:
            dr.rectangle([x * 16 + 3, y * 16 + 3, x * 16 + 12, y * 16 + 12], fill=col, outline=(255, 255, 255))
        for g in getattr(self, 'goals', []):
            dr.rectangle([g[0] * 16, g[1] * 16, g[2] * 16 + 15, g[3] * 16 + 15], outline=(255, 230, 0), width=2)
        for bx, by in getattr(self, 'empty_zones', []):      # empty zones: grey hatch
            for k in range(0, 128, 8):
                dr.line([bx * 128 + k, by * 128, bx * 128, by * 128 + k], fill=(160, 160, 160))
        for k, comp in getattr(self, 'lm', []):
            x, y = comp[len(comp) // 2]
            dr.text((x * 16 + 1, y * 16 + 2), k[:5], fill=(255, 255, 255), stroke_width=1, stroke_fill=(0, 0, 0))
        for (x, y, col) in self.marks[:400]:
            dr.ellipse([x * 16 - 2, y * 16 - 2, x * 16 + 17, y * 16 + 17], outline=col, width=2)
        for i in range(0, self.W, 8): dr.line([i * 16, 0, i * 16, 4], fill=(255, 255, 255))
        for i in range(0, self.H, 8): dr.line([0, i * 16, 4, i * 16], fill=(255, 255, 255))
        im.save(p)
        clean = os.path.join(OUT, 's%02d_clean.png' % self.n)
        render(rom, self.ts, self.grid, clean, [], self.theme)
        cim = Image.open(clean).resize((self.W * 24, self.H * 24), Image.NEAREST)      # like in the game: no marks
        cim.save(clean)
        qw, qh = max(self.W // 2, 16), max(self.H // 2, 16)
        for qi, (qx, qy) in enumerate((x, y) for y in range(0, self.H, qh) for x in range(0, self.W, qw)):
            cim.crop((qx * 24, qy * 24, min(self.W, qx + qw) * 24, min(self.H, qy + qh) * 24)).save(
                os.path.join(OUT, 's%02d_q%d.png' % (self.n, qi + 1)))
        t = Image.new('RGB', (self.W, self.H))
        t.putdata([FLAT[self.T(x, y)] for y in range(self.H) for x in range(self.W)])
        t.resize((self.W * 6, self.H * 6), Image.NEAREST).save(os.path.join(OUT, 's%02d_terrain.png' % self.n))

    def signature(self):
        """coarse layout (4x4 blocks of the dominant terrain group) + terrain histogram, for the similarity table"""
        grp = {0: 'b', 1: 'o', 2: 'o', 3: 'r', 4: 'f', 5: 'm', 6: 'w', 7: 'w', 8: 'k', 9: 'k', 10: 'b', 11: 'r',
               12: 'b', 13: 'o', 14: 'm'}      # walls apart from floors: two caves are not copies just for being caves
        blocks = []
        for by in range(8):
            for bx in range(8):
                c = collections.Counter(grp[self.T(x, y)] for y in range(by * self.H // 8, (by + 1) * self.H // 8)
                                        for x in range(bx * self.W // 8, (bx + 1) * self.W // 8))
                blocks.append(c.most_common(1)[0][0])
        return blocks, self.hist


def similarity(a, b):
    ba, ha = a.signature(); bb, hb = b.signature()
    lay = max(sum(x == y for x, y in zip(ba, v)) for v in (bb, flip_h(bb), flip_v(bb))) / 64
    mix = 1 - sum(abs(x - y) for x, y in zip(ha, hb)) / 2
    return round(0.6 * lay + 0.4 * mix, 2)


def flip_h(b): return [b[r * 8 + 7 - c] for r in range(8) for c in range(8)]
def flip_v(b): return [b[(7 - r) * 8 + c] for r in range(8) for c in range(8)]


def parse(arg):
    if arg == 'all': return list(range(1, 41))
    out = []
    for part in arg.split(','):
        a, _, b = part.partition('-')
        out += list(range(int(a), int(b or a) + 1))
    return out


def main():
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    if args and args[0] == 'orig':          # the benchmark: the 20 original maps as clean pictures + their detail density
        from romlib import Rom
        from campaign import MapInfo
        from mapgen import render
        from PIL import Image
        rom = Rom(open(os.path.join(ROOT, 'rom', 'Warsong (USA).gen'), 'rb').read())
        os.makedirs(os.path.join(OUT, 'orig'), exist_ok=True)
        for k in range(20):
            mi = MapInfo(rom, k)
            g = [[mi.g[y * mi.W + x] & 0x7F for x in range(mi.W)] for y in range(mi.H)]
            pth = os.path.join(OUT, 'orig', 'o%02d.png' % (k + 1))
            render(rom, rom.o16(0x23EE6 + 2 * k), g, pth, [])
            Image.open(pth).resize((mi.W * 24, mi.H * 24), Image.NEAREST).save(pth)
        print('originals: out/review/maps/orig/oNN.png - LOOK at them before designing')
        return
    fast = '--fast' in sys.argv
    ns = parse(args[0] if args else 'all')
    src = os.path.join(ROOT, 'rom', 'Warsong (USA).gen')
    import mapsP1, mapsP2
    from campaign import GridInfo
    cases = []
    if fast:
        from romlib import Rom
        rom = Rom(open(src, 'rb').read())
        for n in ns:
            ts, grid, _ = (mapsP1 if n <= 20 else mapsP2).build(rom, n)
            gi = GridInfo(rom, ts, grid)
            R = mapsP1.rules(rom, ts)
            cases.append(MapCase(n, ts, mapsP2.THEME.get(n), grid, gi.terr, rules=R,
                                 tile_ok=lambda a, b, d, R=R: b in (R.right if d == 'right' else R.down).get(a, ())))
    else:
        from build import Builder
        import campaign
        from campaign import Placer
        bd = Builder(src); bd.patch_code(); campaign.apply(bd)
        rom = bd.rom
        for info in bd.SCEN_INFO:
            n = info['n']
            if n not in ns: continue
            mi = info['mi']
            ts = int.from_bytes(bd.t['tileset'][n - 1], 'big')
            import terrain_art
            theme = ts if ts in terrain_art.THEMES else None          # a painted tileset (10..15): rules/terrain come from its source
            if theme: ts = terrain_art.THEMES[ts][1]
            grid = [[mi.g[y * mi.W + x] & 0x7F for x in range(mi.W)] for y in range(mi.H)]
            R = mapsP1.rules(rom, ts)
            pl = Placer(bd, mi)
            cases.append(MapCase(n, ts, theme, grid, mi.terr, info,
                                 foot=lambda x, y, pl=pl: pl.cost(1, x, y) > 0, rules=R,
                                 tile_ok=lambda a, b, d, R=R: b in (R.right if d == 'right' else R.down).get(a, ())))
    os.makedirs(OUT, exist_ok=True)
    lines = []
    for c in cases:
        c.run(); c.pictures(rom)
        lines.append(f'== S{c.n}  tileset {c.ts}' + (f' (theme {c.theme})' if c.theme else '') + f'  {c.stats}')
        lines.append(f"  detail {c.stats.get('detail')}, structures {c.stats.get('structures')}, empty zones {c.stats.get('empty_zones')}, landmarks {c.stats.get('landmarks')}")
        lines += ['  ERROR ' + m for m in c.err] + ['  warn  ' + m for m in c.warn] + ['  note  ' + m for m in c.note]
    if len(cases) > 1:
        pairs = sorted(((similarity(a, b), a.n, b.n) for i, a in enumerate(cases) for b in cases[i + 1:]), reverse=True)
        lines.append('== most similar pairs (layout+terrain mix, 1.0 = same; >= 0.8 look like copies):')
        lines += [f'  S{a} ~ S{b}: {s}' for s, a, b in pairs[:10]]
    if len(cases) > 1:       # contact sheet: all maps at once - copies and monotony show up before any metric
        from PIL import Image, ImageDraw
        th = []
        for c in cases:
            im = Image.open(os.path.join(OUT, 's%02d_clean.png' % c.n)); k = 200 / max(im.size)
            im = im.resize((max(1, int(im.width * k)), max(1, int(im.height * k)))); ImageDraw.Draw(im).text((3, 2), 'S%d' % c.n, fill=(255, 255, 0))
            th.append(im)
        cols = 6; rows = (len(th) + cols - 1) // cols
        sheet = Image.new('RGB', (cols * 206, rows * 206), (20, 20, 20))
        for i, im in enumerate(th): sheet.paste(im, ((i % cols) * 206, (i // cols) * 206))
        sheet.save(os.path.join(OUT, 'sheet.png'))
    rep = '\n'.join(lines)
    with open(os.path.join(OUT, 'report.txt'), 'w', encoding='utf-8') as f: f.write(rep + '\n')
    print(rep)
    print(f'pictures: {os.path.normpath(OUT)}/sNN.png, sNN_terrain.png')


if __name__ == '__main__':
    main()
