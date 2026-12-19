"""S5 The Imperial Vanguard - Lance's camp on the ridge (2026-12-18, autumn tileset 27 over tileset 3).

Story: the Empire's vanguard under Lance holds the ridge over the Baltian road at harvest time.  The heroes come up the
valley from the south; Lance waits behind the palisade on the crest.  Archers come out of the west orchard (turn 3),
pikemen down the farm lane from the east (turn 6).

Passport:
  1 the camp on the crest (N)     - Lance (16,3) behind a palisade: tents, the Imperial standard, supply wagons, hay
  2 the ridge                     - rock walls east and west of the camp: the only way up is the pass in the middle
  3 the serpentine and the terrace- the road climbs in hairpins; the knights (14,12), (18,12) on the terrace below the gate
  4 the brook                     - from the west edge to the east, a stone bridge on the road, fords east and west;
                                    the pikemen (11,19), (21,19) hold its north bank
  5 the burned farm (SW)          - a stone farmhouse the vanguard put to the torch, its ploughed field
  6 the west orchard on the hill  - where the archers appear (2,30)
  7 the harvest (SE)              - wheat fields with haystacks and a wagon on the lane the pikemen come by (30,30)
  8 the north-west watchpost      - an old Baltian watchtower on a knoll over the brook; the east wood opposite it"""
import copy
from mapgen import Sketch
import autumn_art as A
from structures import watchpost

UNITS = {(14, 29), (18, 29), (12, 30), (20, 30), (16, 30), (16, 3), (14, 12), (18, 12), (11, 19), (21, 19), (2, 30), (30, 30)}


def trail4(m, pts, c='road'):
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        x, y = ax, ay
        m.fill(c, x, y, x, y)
        while (x, y) != (bx, by):
            dx, dy = bx - x, by - y
            if abs(dx) * (1 + .3 * ((x + y) % 2)) >= abs(dy): x += (dx > 0) - (dx < 0)
            else: y += (dy > 0) - (dy < 0)
            m.fill(c, x, y, x, y)


def design(R0):
    R = copy.copy(R0)
    R.tiles = [t for t in R0.tiles if t not in A.BAN]
    W = H = 32
    m = Sketch(R, W, H); m.fill('grass')
    fx = lambda x, y, t, cls='any': (m.fixed.__setitem__((x, y), t), m.cls[y].__setitem__(x, cls))
    # 2 the ridge: rock walls with foothills below, the pass in the middle
    for i, (x, y, r) in enumerate(((3, 8, 4), (8, 9, 3), (1, 3, 3), (24, 9, 3), (28, 8, 4), (30, 3, 3), (11, 10, 2), (21, 10, 2))):
        m.blob('hills', x, y + 1, r + 2, seed=500 + i)
    for i, (x, y, r) in enumerate(((3, 7, 3), (8, 8, 2), (1, 2, 2), (24, 8, 2), (28, 7, 3), (30, 2, 2))):
        m.blob('peak', x, y, r, seed=510 + i)
    m.fill('peak', 0, 7, 10, 8); m.fill('peak', 22, 7, 31, 8)
    # 1 the camp on the crest: a palisade ring with a gate to the south
    m.fill('grass', 6, 0, 26, 6)
    for x in range(7, 26): fx(x, 0, A.PALISADE, 'wall'); fx(x, 6, A.PALISADE, 'wall')
    for y in range(0, 7): fx(7, y, A.PALISADE, 'wall'); fx(25, y, A.PALISADE, 'wall')
    for x in (15, 16, 17): m.fixed.pop((x, 6)); m.cls[6][x] = 'road'
    m.fill('plain', 8, 1, 24, 5)
    for (x, y) in ((9, 2), (11, 4), (13, 1), (19, 1), (21, 4), (23, 2), (9, 5)): fx(x, y, A.TENT, 'plain')
    fx(16, 1, A.BANNER, 'rubble'); fx(14, 3, A.BANNER, 'rubble') if False else None
    for (x, y) in ((24, 5), (8, 1)): fx(x, y, A.HAY, 'plain')
    fx(22, 1, A.HAY, 'plain'); fx(19, 5, A.TENT, 'plain')
    m.fill('road', 15, 2, 17, 5)                                     # the trampled square before Lance's tent
    # 3 the serpentine and the terrace
    m.fill('grass', 11, 9, 21, 16)
    m.fill('plain', 12, 11, 20, 13)                                  # the terrace
    trail4(m, [(16, 6), (16, 7), (13, 8), (13, 10), (19, 10), (19, 14), (15, 14), (15, 17), (17, 19), (16, 22), (16, 31)])
    m.fill('road', 16, 6, 16, 7)
    # 4 the brook, its bridge and two fords
    m.path('water', [(0, 21), (6, 22), (11, 21), (16, 22), (22, 21), (27, 23), (31, 22)], 3, seed=520)
    m.fill('bridge', 16, 20, 16, 24)
    m.fill('shallow', 5, 20, 6, 24); m.fill('shallow', 26, 21, 27, 25)
    trail4(m, [(6, 24), (6, 20), (10, 18), (13, 17)]); trail4(m, [(26, 25), (26, 20), (22, 18), (19, 16)])
    # 5 the burned farm with its ploughed field
    # the farmhouse: a small stone house (fort blocks, as in the originals), its roof burned, rubble round it
    for (x, y, t) in ((2, 24, 40), (3, 24, 46), (4, 24, 46), (5, 24, 40), (2, 25, 45), (3, 25, 43), (4, 25, 43),
                      (5, 25, 45), (2, 26, 41), (3, 26, 43), (4, 26, 46), (5, 26, 41)):
        fx(x, y, t, 'fort' if t != 43 else 'floor')
    fx(4, 24, 38, 'rubble')
    fx(7, 27, A.HAY, 'plain')
    for y in range(29, 32):
        for x in range(1, 10): fx(x, y, A.FURROW, 'plain')
    m.fill('grass', 0, 29, 0, 31)
    for (x, y) in ((1, 29), (2, 29), (3, 29), (1, 30)): m.fixed.pop((x, y), None); m.cls[y][x] = 'hills'
    # 6 the west orchard on the hill (the archers' cover)
    m.blob('trees', 2, 19, 2, seed=530); m.blob('hills', 1, 30, 2, seed=531)
    # 7 the harvest: wheat fields, haystacks, the wagon on the lane
    for y in range(26, 31):
        for x in range(21, 29):
            if (x, y) not in UNITS: fx(x, y, A.WHEAT, 'plain')
    for (x, y) in ((22, 27), (25, 29), (27, 26)): fx(x, y, A.HAY, 'plain')
    trail4(m, [(31, 30), (29, 30), (29, 25), (20, 25), (17, 25)])
    # 8 the watchpost on the west slope, the east wood, autumn copses in the valley
    m.fill('hills', 1, 11, 9, 18)
    watchpost(m, 2, 12, seed=8)
    m.fill('road', 5, 18, 5, 18)
    m.blob('trees', 27, 15, 4, seed=540); m.blob('trees', 23, 13, 2, seed=541)
    m.blob('trees', 10, 26, 2, seed=542); m.blob('trees', 13, 15, 1, seed=543); m.blob('trees', 31, 19, 2, seed=544)
    m.blob('trees', 20, 30, 1, seed=545) if False else None
    m.blob('trees', 9, 12, 1, seed=546); m.blob('trees', 21, 15, 1, seed=547); m.blob('trees', 18, 27, 1, seed=548)
    for c in list(m.fixed):
        assert c not in UNITS or m.fixed[c] in (A.FURROW, A.WHEAT), c
    for (x, y) in UNITS:                                              # every unit stands on open ground
        if m.cls[y][x] in ('peak', 'water', 'wall', 'trees'): m.cls[y][x] = 'plain'

    def post(grid):
        T = lambda x, y: R0.terr[grid[y][x]]
        for y in range(H):
            for x in range(W):
                if (x, y) in m.fixed: continue
                if grid[y][x] in A.BAN: grid[y][x] = 14 if m.cls[y][x] == 'road' else 13
                if m.cls[y][x] == 'road' and T(x, y) not in (3, 11): grid[y][x] = 14
                if m.cls[y][x] in ('grass', 'plain') and T(x, y) == 3: grid[y][x] = 13
    m.post = post
    return 3, m


def river9(grid, wet, W, H, keep=(), deep=(), block=()):
    """lay water by the original 9-patch of tileset 3 (0 1 2 / 5 6 7 / 3 8 9, 4 deep) on the cells of `wet` (a set
    of (x, y)), thickened so that every stretch is at least two cells across; `keep` cells (bridges) count as water
    but keep their tile, `deep` cells inside the water become 4.  Returns the final water set."""
    wet = set(wet) | set(keep)
    for (x, y) in sorted(wet):                     # a stream stepping diagonally: join the step
        for dx in (-1, 1):
            if (x + dx, y + 1) in wet and (x + dx, y) not in wet and (x, y + 1) not in wet:
                q = (x + dx, y) if (x + dx, y) not in block else (x, y + 1)
                if q not in block: wet.add(q)
    changed = True
    while changed:
        changed = False
        for (x, y) in sorted(wet):
            for (dx, dy) in ((0, 1), (1, 0)):
                a, b = (x - dx, y - dy), (x + dx, y + dy)
                if a not in wet and b not in wet:
                    ok = lambda q: 0 <= q[0] < W and 0 <= q[1] < H and q not in block
                    q = b if ok(b) else a if ok(a) else None
                    if q: wet.add(q); changed = True
    land = lambda x, y: 0 <= x < W and 0 <= y < H and (x, y) not in wet
    for (x, y) in wet:
        if (x, y) in keep: continue
        n, s, w, e = land(x, y - 1), land(x, y + 1), land(x - 1, y), land(x + 1, y)
        row = 0 if n else 2 if s else 1
        col = 0 if w else 2 if e else 1
        t = ((0, 1, 2), (5, 6, 7), (3, 8, 9))[row][col]
        if t == 6 and (x, y) in deep: t = 4
        grid[y][x] = t
    return wet


def stream(m, pts, width=1, seed=0, c='water', wobble=1):
    """a meandering west-east stream along the polyline pts: every column gets `width` cells, a random walk of at
    most `wobble` around the line, and the cells in between when it steps, so it never breaks"""
    import random
    rnd = random.Random(seed)
    off, prev = 0, None
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        for x in range(ax, bx + 1):
            if x % 3 == 0: off = max(-wobble, min(wobble, off + rnd.choice((-1, 0, 1))))
            y = int(round(ay + (by - ay) * (x - ax) / max(1, bx - ax))) + off
            lo, hi = y, y + width - 1
            if prev is not None: lo, hi = min(lo, prev[1]), max(hi, prev[0])
            m.fill(c, x, lo, x, hi)
            prev = (y, y + width - 1)


def scrub(grid, m, terr, wet=()):
    """a handmade outdoor map's last check: every built piece (fort, wall, rubble) the design did not place by hand
    is a quilt leftover - grass, or road where a road runs; so is a scrap of hill or rock where none was drawn"""
    for y in range(len(grid)):
        for x in range(len(grid[0])):
            if (x, y) in m.fixed or (x, y) in wet: continue
            k = terr[grid[y][x]]
            if (k in (8, 9, 10, 13) and m.cls[y][x] != 'rubble') or (k in (4, 5) and m.cls[y][x] not in ('hills', 'peak')):
                grid[y][x] = 14 if m.cls[y][x] == 'road' else 13


def massif(m, blobs, seed=0, ring=1):
    """mountains with clean outlines: the peak cells are the union of round blobs (x, y, r), smoothed so that no
    cell sticks out alone (a lone rock tile has no picture), and a ring of hills `ring` cells wide round them.
    Returns the set of peak cells."""
    import random
    rnd = random.Random(seed)
    W, H = m.W, m.H
    pk = set()
    for (cx, cy, r) in blobs:
        for y in range(max(0, cy - r - 1), min(H, cy + r + 2)):
            for x in range(max(0, cx - r - 1), min(W, cx + r + 2)):
                if ((x - cx) ** 2 + (y - cy) ** 2) ** .5 <= r + 0.4 * (rnd.random() - 0.5): pk.add((x, y))
    n8 = lambda p, S: sum((p[0] + dx, p[1] + dy) in S for dx in (-1, 0, 1) for dy in (-1, 0, 1) if dx or dy)
    for _ in range(3):                                   # smooth: drop thin bits, fill notches
        pk = {p for p in pk if n8(p, pk) >= 4 or (n8(p, pk) >= 3 and (p[0] in (0, W - 1) or p[1] in (0, H - 1)))}
        pk |= {(x, y) for y in range(H) for x in range(W) if (x, y) not in pk and n8((x, y), pk) >= 6}
    hl = set(pk)
    for _ in range(ring):
        hl |= {(x + dx, y + dy) for (x, y) in hl for dx in (-1, 0, 1) for dy in (-1, 0, 1)
               if 0 <= x + dx < W and 0 <= y + dy < H}
    for (x, y) in hl:
        if (x, y) not in m.fixed: m.cls[y][x] = 'peak' if (x, y) in pk else 'hills'
    return pk


def settle(R, grid, keep=(), rounds=6, pool=None):
    """the last word on relief: every hill or rock piece still cut off from its picture is swapped for the tile
    (another hill/rock piece, or meadow, or trees) that leaves the fewest broken pieces round it - a local search,
    so a mountain keeps its body and only its ragged edges are redrawn"""
    from mapgen import _broken, _fam
    H, W = len(grid), len(grid[0])
    if pool is None:
        pool = [t for t in R.tiles if _fam(R.terr, t) == 4] + [13, 18]
    near = lambda x, y: [(x + dx, y + dy) for dx in (-1, 0, 1) for dy in (-1, 0, 1)
                         if 0 <= x + dx < W and 0 <= y + dy < H]
    cost = lambda x, y: sum(_broken(R, grid, i, j, ()) for (i, j) in near(x, y))
    for _ in range(rounds):
        bad = [(x, y) for y in range(H) for x in range(W) if (x, y) not in keep and _broken(R, grid, x, y, ())
               and _fam(R.terr, grid[y][x]) == 4]
        if not bad: return
        for (x, y) in bad:
            best, bc = grid[y][x], cost(x, y)
            for t in pool:
                grid[y][x] = t
                c = cost(x, y) + (0.5 if _fam(R.terr, t) != 4 else 0)
                if c < bc: best, bc = t, c
            grid[y][x] = best


def prune(R, grid, keep=(), rounds=8):
    """the last word on relief: a hill or rock piece still cut off from its picture becomes meadow (repeated, since
    taking one away can leave its neighbour alone)"""
    from mapgen import orphan_cells, _fam
    for _ in range(rounds):
        bad = [(x, y) for (x, y) in orphan_cells(R, grid) if (x, y) not in keep and _fam(R.terr, grid[y][x]) == 4]
        if not bad: return
        for (x, y) in bad: grid[y][x] = 13


def mound(fx, x0, y0, w, h):
    """a round hill drawn by hand (the hill 9-patch of the outdoor tileset: 10 11 12 / 15 16 17 / 20 21 22), w, h >= 2:
    barrows, knolls, the mound under a building"""
    for j in range(h):
        row = (10, 11, 12) if j == 0 else (20, 21, 22) if j == h - 1 else (15, 16, 17)
        for i in range(w):
            fx(x0 + i, y0 + j, row[0] if i == 0 else row[2] if i == w - 1 else row[1], 'hills')


def unit_cells(n):
    """every cell a unit of scenario n stands on (deploy, allies, enemies, reinforcements)"""
    import story1c, story2
    sc = [k for k in (story1c.P1 if n <= 20 else story2.SCEN) if k['n'] == n][0]
    pts = set(map(tuple, sc.get('deploy', []))) | {(a[3], a[4]) for a in sc.get('allies', []) + sc.get('enemies', [])}
    for v in sc.get('reinf', {}).values(): pts |= {(a[3], a[4]) for a in v}
    return pts
