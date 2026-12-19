"""Town tileset (2) kit for hand-drawn map drafts (2026-12-19), from saga/night.py (S3, approved).

The whole map is drawn tile by tile into a grid (no quilt): houses (roof corners 25/35, walls 40, sides 30), the
church (26/41/31, door posts 36), floors 45 stone / 46 dark / 47 carpet, furniture, fences (44 along, 39 down,
post 34), low stone walls 19, paving 43, roads 14, trees 18, statues 38 (S13), burned houses 27/28.  Water cells
are collected in `wet` and laid by vanguard.river9 with the 9-patch; bridges 23 (N-S) / 24 (E-W) are kept.
    t = Town(W, H); t.house(...); ...; return 2, t.finish(R, units)"""
import random

GRASS, PALE, ROAD, TREE, STONE = 13, 43, 14, 18, 19
FENCE_H, FENCE_V, POST = 44, 39, 34
FLOOR, CARPET, DARK = 45, 47, 46
TABLE, BED, BENCH, PEWS, SHELF, CRATE, PART = 48, 29, 33, 49, 37, 42, 32
STATUE, BURNT1, BURNT2 = 38, 27, 28
BRIDGE_NS, BRIDGE_EW = 23, 24


class Town:
    def __init__(self, W, H, ground=GRASS, seed=0):
        self.W, self.H = W, H
        self.g = [[ground] * W for _ in range(H)]
        self.fixed, self.wet, self.bridges = set(), set(), {}
        self.rnd = random.Random(seed)
        self.relief = {}                                # (x, y) -> 'hills' | 'peak': left to the quilt solver

    def put(self, x, y, t):
        if 0 <= x < self.W and 0 <= y < self.H:
            self.g[y][x] = t; self.fixed.add((x, y))

    def rect(self, x0, y0, x1, y1, t):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1): self.put(x, y, t)

    def house(self, x0, y0, x1, y1, floor=FLOOR, door=None, church=False):
        """roof corners, walls, its floor; door = (x, width) in the bottom wall, or ('e'|'w', y)"""
        put = self.put
        c_top, c_bot = (26, 26) if church else (25, 35)
        side = 31 if church else 30
        self.rect(x0 + 1, y0 + 1, x1 - 1, y1 - 1, floor)
        for x in range(x0 + 1, x1): put(x, y0, 41 if church else 40); put(x, y1, 41 if church else 40)
        for y in range(y0 + 1, y1): put(x0, y, side); put(x1, y, side)
        put(x0, y0, c_top); put(x1, y0, c_top); put(x0, y1, c_bot); put(x1, y1, c_bot)
        if door and door[0] in ('e', 'w'):
            put(x1 if door[0] == 'e' else x0, door[1], floor)
        elif door:
            dx, wd = door
            for x in range(dx, dx + wd): put(x, y1, floor)
            put(dx - 1, y1, 36); put(dx + wd, y1, 36)

    def burned(self, x0, y0, x1, y1):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1): self.put(x, y, BURNT1 if (x + y) % 3 else BURNT2)

    def fence_h(self, x0, x1, y, gaps=()):
        for x in range(x0, x1 + 1):
            if x not in gaps: self.put(x, y, FENCE_H)

    def fence_v(self, x, y0, y1, gaps=()):
        for y in range(y0, y1 + 1):
            if y not in gaps: self.put(x, y, FENCE_V)

    def stone(self, cells):
        for (x, y) in cells: self.put(x, y, STONE)

    def water(self, cells):
        for c in cells: self.wet.add(c)

    def bridge(self, cells, t):
        for c in cells: self.bridges[c] = t; self.wet.add(c)

    def sprinkle(self, n, units=(), tree=0.6):
        """gardens and the green between: trees and paving on the free grass"""
        for _ in range(n):
            x, y = self.rnd.randrange(self.W), self.rnd.randrange(self.H)
            if (x, y) not in self.fixed and (x, y) not in self.wet and (x, y) not in units and self.g[y][x] == GRASS:
                self.g[y][x] = TREE if self.rnd.random() < tree else PALE

    def finish(self, R, units=(), deep=()):
        from hallkit import sketch
        from vanguard import river9
        river9(self.g, self.wet - set(self.bridges), self.W, self.H, keep=set(self.bridges), deep=deep,
               block=self.fixed - set(self.bridges))
        for (x, y), t in self.bridges.items(): self.g[y][x] = t
        bad = [(x, y) for (x, y) in units if R.terr[self.g[y][x]] in (6, 7, 8, 9) and (x, y) not in self.relief]
        assert not bad, bad
        m = sketch(R, self.g)
        self.relief = {p: c for p, c in self.relief.items() if p not in self.fixed and p not in self.wet}
        if self.relief:
            from vanguard import settle
            for (x, y), c in self.relief.items():
                m.fixed.pop((x, y), None); m.cls[y][x] = c
            g, rel = self.g, self.relief

            def post(grid):
                for y in range(self.H):
                    for x in range(self.W):
                        if (x, y) not in rel: grid[y][x] = g[y][x]
                        elif R.terr[grid[y][x]] not in (4, 5): grid[y][x] = GRASS
                settle(R, grid, keep={(x, y) for y in range(self.H) for x in range(self.W) if (x, y) not in rel})
            m.post = post
        return m

    def hills(self, cx, cy, r, ring=1, seed=0):
        """a rocky knoll: rock in the middle, hills round it (cells left to the quilt, settled afterwards)"""
        rnd = random.Random(seed)
        for y in range(self.H):
            for x in range(self.W):
                d = ((x - cx) ** 2 + (y - cy) ** 2) ** .5 + 0.4 * (rnd.random() - .5)
                if (x, y) in self.fixed: continue
                if d <= r: self.relief[(x, y)] = 'peak'
                elif d <= r + ring: self.relief[(x, y)] = 'hills'
