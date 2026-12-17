"""Sky levels (2026-12-16): archipelagos of floating islands.  The sky is terrain 'highmnt' (impassable for foot, cavalry,
swimmers; cost 1 for flyers), islands are ordinary ground, bridges are the only ground route.  No clouds are ever walkable:
clouds are backdrop, the underside of every island is a rock face (also 'highmnt', so a rock wall for the ground army).

Maps are composed directly from tile ids (no wave-function-collapse: the sky tiles are all painted to join each other):
  sky    kind 5 ids  26 27 28 30 31 32 35 36 37 (puffs)      cliff 25 (island underside)
  ledge  kind 4 ids  10 11 12 15 16 17 20 21 22 29 (walkable rock rim)
  turf   13 47 48 49 (plain), 18 42 (trees), 44 boulder, 14 road
  bridge 33 (wood, runs N-S) 34 (wood, runs E-W) 23 / 24 stone;  structures: wall 19, fort 40 41 45 46, floor 43, rubble 38 39
THEME[n] = tileset painted by terrain_art (14 sky, 15 skyash).  build(rom, n) -> (3, grid, 0) like mapsP1/mapsP2.
"""
import random, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)

THEME = {17: 14, 35: 15}
import cinder_art; THEME.update(cinder_art.THEME)        # S35: the Ash Peaks tileset (cinder_art) once approved
SKY = [26, 27, 28, 30, 31, 32, 35, 36, 37]
SKY_PLAIN = [28, 30, 36]            # no puffs
LEDGE = [10, 11, 12, 15, 16, 17, 20, 21, 22, 29]
TURF = [13, 13, 13, 13, 47, 48, 13, 13]
CLIFF = 25


class Sky:
    def __init__(self, W, H, seed):
        self.W, self.H, self.rnd = W, H, random.Random(seed)
        self.role = [['sky'] * W for _ in range(H)]
        self.tile = [[None] * W for _ in range(H)]

    # ---- shapes
    def island(self, cx, cy, rx, ry, jag=0.18):
        for y in range(self.H):
            for x in range(self.W):
                d = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
                if d <= 1 + self.rnd.uniform(-jag, jag) - (0.0 if abs(x - cx) < rx - 1 else 0.3):
                    if self.role[y][x] == 'sky': self.role[y][x] = 'land'

    def put(self, x, y, role, tile=None):
        if 0 <= x < self.W and 0 <= y < self.H:
            self.role[y][x] = role; self.tile[y][x] = tile

    def rect(self, x0, y0, x1, y1, role, tile=None):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1): self.put(x, y, role, tile)

    def span_v(self, x, ya, yb, stone=False):
        """a N-S bridge over every sky cell of column x between ya and yb (islands at both ends keep their ground)"""
        for y in range(min(ya, yb), max(ya, yb) + 1):
            if self.role[y][x] == 'sky': self.put(x, y, 'bridge', 23 if stone else 33)

    def span_h(self, y, xa, xb, stone=False):
        for x in range(min(xa, xb), max(xa, xb) + 1):
            if self.role[y][x] == 'sky': self.put(x, y, 'bridge', 24 if stone else 34)

    def bridge(self, x0, y0, x1, y1, stone=False):
        vertical = x0 == x1
        t = (23 if vertical else 24) if stone else (33 if vertical else 34)
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1): self.put(x, y, 'bridge', t)

    # ---- structures (marble from the fort blocks)
    def hall(self, x0, y0, x1, y1, door=None, ruin=0.0):
        """a walled hall: fort-block walls, a dark floor; door = (x, y) gap; ruin = share of wall blocks knocked out"""
        for x in range(x0, x1 + 1):
            for y in (y0, y1): self.put(x, y, 'struct', self.rnd.choice((40, 41)))
        for y in range(y0, y1 + 1):
            self.put(x0, y, 'struct', 45); self.put(x1, y, 'struct', 46)
        self.put(x0, y0, 'struct', 40); self.put(x1, y0, 'struct', 40); self.put(x0, y1, 'struct', 41); self.put(x1, y1, 'struct', 41)
        for y in range(y0 + 1, y1):
            for x in range(x0 + 1, x1): self.put(x, y, 'struct', 43)
        for dd in ([door] if isinstance(door, tuple) else door or []): self.put(dd[0], dd[1], 'struct', 43)
        if ruin:
            for x in range(x0, x1 + 1):
                for y in range(y0, y1 + 1):
                    if self.role[y][x] == 'struct' and self.tile[y][x] != 43 and self.rnd.random() < ruin:
                        self.put(x, y, 'struct', self.rnd.choice((38, 39, 43)))

    def pillars(self, cells):
        for x, y in cells: self.put(x, y, 'struct', 19)

    def trees(self, x0, y0, x1, y1, p=0.5):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if 0 <= x < self.W and 0 <= y < self.H and self.role[y][x] == 'land' and self.rnd.random() < p:
                    self.put(x, y, 'tree', self.rnd.choice((18, 18, 42)))

    def road(self, pts):
        for (ax, ay), (bx, by) in zip(pts, pts[1:]):
            n = max(abs(bx - ax), abs(by - ay), 1)
            for i in range(n + 1):
                x = round(ax + (bx - ax) * i / n); y = round(ay + (by - ay) * i / n)
                if 0 <= x < self.W and 0 <= y < self.H and self.role[y][x] == 'land': self.put(x, y, 'road', 14)

    # ---- finish: shore ledges and island undersides
    def finish(self):
        W, H, R = self.W, self.H, self.role
        solid = ('land', 'struct', 'road', 'tree', 'ledge')
        sky = lambda x, y: 0 <= x < W and 0 <= y < H and R[y][x] == 'sky'
        for y in range(H):
            for x in range(W):
                if R[y][x] in ('land', 'road', 'tree') and any(sky(x + dx, y + dy) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                    R[y][x] = 'ledge'
        under = []
        for y in range(H - 1):
            for x in range(W):
                if R[y + 1][x] == 'sky' and R[y][x] in solid: under.append((x, y + 1))
        for x, y in under: R[y][x] = 'cliff'
        coarse = {(i, j): self.rnd.random() for i in range(W // 6 + 3) for j in range(H // 6 + 3)}
        def noise(x, y):                                          # smooth value noise, 6-cell lattice
            fx, fy = x / 6, y / 6; i, j = int(fx), int(fy); tx, ty = fx - i, fy - j
            a = coarse[(i, j)] * (1 - tx) + coarse[(i + 1, j)] * tx; b = coarse[(i, j + 1)] * (1 - tx) + coarse[(i + 1, j + 1)] * tx
            return a * (1 - ty) + b * ty
        grid = []
        for y in range(H):
            row = []
            for x in range(W):
                r = R[y][x]
                if self.tile[y][x] is not None and r not in ('ledge', 'cliff'): row.append(self.tile[y][x])
                elif r == 'sky':
                    deepish = y / (H - 1) + 0.5 * (noise(x, y) - 0.5) > 0.5                 # the sky darkens towards the bottom, in soft patches
                    pool = [30, 36, 36, 31, 32] if deepish else [28, 28, 28, 26, 27, 35]
                    row.append(self.rnd.choice(pool))
                elif r == 'cliff': row.append(CLIFF)
                elif r == 'ledge': row.append(self.rnd.choice(LEDGE))
                else: row.append(self.rnd.choice(TURF))
            grid.append(row)
        return grid


def sky17(rnd_seed=3):
    """Wings over Seneferia: the ruined sky-isles of Seneferia, heroes land in the south, Vorn holds the citadel in the north.
    Ground route: landing -> orchard isle -> (west shrine | east watchtower) -> crossroads isle -> gate bridge -> citadel."""
    m = Sky(32, 64, rnd_seed)
    m.island(16, 58, 14, 6)                                     # I0 landing, y 52..63
    m.island(16, 43, 8, 4)                                      # I1 orchard
    m.island(8, 31, 6, 4); m.island(24, 31, 6, 4)               # I2 shrine / watchtower
    m.island(16, 19, 11, 5)                                     # I3 crossroads
    m.island(16, 4, 14, 7)                                      # I4 citadel
    for (cx, cy) in ((2, 15), (29, 15), (2, 36), (29, 36), (2, 49), (29, 49), (2, 26), (29, 26)):    # wyvern roosts
        m.island(cx, cy, 2, 1.6, 0.05)
    m.span_v(16, 46, 53)                                        # landing -> orchard
    m.span_v(11, 34, 40); m.span_v(21, 34, 40)                  # orchard -> shrine / watchtower
    m.span_v(9, 22, 28); m.span_v(23, 22, 28)                   # shrine / watchtower -> crossroads
    m.span_v(16, 8, 16, True)                                   # crossroads -> the citadel gate (stone)
    # --- landing: a camp with a shrine, trees, a track to the bridge
    m.hall(11, 56, 15, 60, door=(13, 56), ruin=0.25)           # ruined chapel
    m.trees(3, 54, 9, 62, 0.35); m.trees(22, 54, 29, 62, 0.35)
    m.road([(16, 52), (16, 55), (19, 58), (24, 60)])
    # --- orchard
    m.trees(10, 40, 22, 46, 0.45); m.road([(16, 47), (16, 42)])
    # --- shrine (ruined temple) and watchtower
    m.hall(5, 29, 11, 33, door=(10, 33), ruin=0.35); m.pillars([(5, 27), (11, 27)])
    m.hall(22, 28, 26, 34, door=[(24, 34), (24, 28)]); m.pillars([(21, 28), (27, 28)])
    m.road([(11, 35), (11, 34)]); m.road([(21, 35), (21, 34)]); m.road([(9, 27), (9, 23)]); m.road([(23, 27), (23, 23)])
    # --- crossroads: a ruined plaza with columns
    m.hall(12, 16, 20, 22, door=[(16, 22), (16, 16)], ruin=0.2)
    m.pillars([(8, 17), (8, 21), (24, 17), (24, 21)]); m.trees(7, 15, 25, 23, 0.12)
    # --- citadel: a walled garden ring, curtain wall with towers and a gatehouse, a courtyard, the keep with a throne room
    m.trees(2, 0, 4, 11, 0.5); m.trees(28, 0, 30, 11, 0.5); m.road([(3, 11), (3, 3)]); m.road([(29, 11), (29, 3)])
    m.hall(5, 1, 27, 11, door=(16, 11))
    m.hall(11, 2, 21, 6, door=[(16, 6)])                          # the keep (throne room)
    for (x0, y0) in ((5, 1), (24, 1), (5, 8), (24, 8)): m.hall(x0, y0, x0 + 3, y0 + 3)
    m.hall(14, 9, 18, 11, door=[(16, 11), (16, 9)])             # gatehouse (open on both sides)
    m.pillars([(12, 8), (14, 8), (18, 8), (20, 8), (12, 10), (20, 10)])
    for yy in range(3, 6): m.put(16, yy, 'struct', 14)         # the carpet-road up to the throne
    return m.finish()


if __name__ == '__main__':
    g = sky17()
    print(len(g), len(g[0]))


def sky35(rnd_seed=4):
    """Wings of Ash: black basalt isles over a lava abyss, a winding causeway of slabs, the wyrms' crater ring in the north.
    Ground route: landing -> west isle -> bridge east -> mid isle -> north -> west isle -> crater rim.  Flyers cut straight."""
    m = Sky(32, 64, rnd_seed)
    m.island(16, 58, 13, 5)                                     # landing, y 53..63
    m.island(7, 44, 5, 4)                                       # west isle
    m.island(22, 40, 6, 4)                                      # mid isle
    m.island(22, 27, 6, 4)                                      # east shrine isle
    m.island(8, 25, 5, 4)                                       # west obelisk isle
    m.island(16, 9, 13, 7)                                      # crater ring (hole cut below)
    for (cx, cy) in ((29, 50), (2, 36), (29, 14), (2, 8), (29, 33), (2, 52), (14, 33), (29, 3)):          # roosts and spires
        m.island(cx, cy, 2, 1.6, 0.05)
    m.span_v(7, 44, 58, True); m.span_h(42, 7, 22, True); m.span_v(22, 27, 40, True)
    m.span_h(26, 8, 22, True); m.span_v(8, 9, 25, True)
    for y in range(6, 12):                                      # the crater: the hole in the ring is open sky
        for x in range(12, 21):
            if ((x - 16) / 4.6) ** 2 + ((y - 8.5) / 2.6) ** 2 <= 1: m.put(x, y, 'sky', 37 if 35 in cinder_art.THEME else None)
    m.trees(3, 54, 9, 62, 0.3); m.trees(23, 54, 29, 62, 0.3)      # dead trees
    m.hall(11, 56, 15, 60, door=(13, 56), ruin=0.45)             # the burned camp chapel
    m.trees(3, 40, 10, 47, 0.3)
    m.hall(19, 37, 25, 42, door=(21, 42), ruin=0.3); m.road([(11, 42), (18, 42)])
    m.hall(19, 24, 25, 29, door=(22, 29), ruin=0.5); m.pillars([(18, 24), (26, 24), (18, 29), (26, 29)])
    m.pillars([(5, 22), (11, 22), (5, 27), (11, 27), (8, 24)])
    m.trees(4, 5, 8, 13, 0.4); m.trees(24, 4, 28, 13, 0.4)
    m.hall(5, 11, 8, 13, ruin=0.5); m.pillars([(14, 3), (18, 3), (10, 14), (22, 14)])
    m.pillars([(25, 55), (28, 55), (26, 59), (20, 52)])           # the camp's ring of old obelisks
    if 35 in cinder_art.THEME:                                  # the Ash Peaks: volcanic bombs and smouldering cracks in the ash
        for y in range(m.H):
            for x in range(m.W):
                if m.role[y][x] == 'land' and m.tile[y][x] is None:
                    r = m.rnd.random()
                    if r < 0.05: m.put(x, y, 'land', 44)
                    elif r < 0.09: m.put(x, y, 'land', 49)
    return m.finish()


BUILD = {17: sky17, 35: sky35}


def build(rom, n):
    return 3, BUILD[n](), 0
