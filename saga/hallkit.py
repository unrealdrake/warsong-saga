"""Helpers for interiors drawn tile by tile on castle tileset 7 (original look): floors, props, walls built round
every floor and resolved into the original wall pieces (0 corner, 43 horizontal, 33 vertical, 38 end cap)."""

VOID, FLOOR, DARK, BLUE, RUG, STAIRS, STEP, CARPET_TOP, CARPET = 3, 13, 23, 29, 18, 11, 34, 36, 41
COLUMN, BRAZIER, NICHE_W, NICHE_E, STATUE, SHELF, CHEST, TABLE, BANNER_W, BANNER, THRONE = 49, 37, 1, 6, 4, 9, 8, 24, 16, 26, 48
CORNER, H_WALL, V_WALL, CAP, GRATE, BLUE_V, BLUE_H, RUBBLE, RUBBLE2, WELL, CHAIRS = 0, 43, 33, 38, 14, 7, 17, 27, 32, 31, 19
WALLS = (0, 33, 43, 38, 49, 5, 15, 10, 7, 17, 12, 2, 14, 16, 28)


class Hall:
    def __init__(self, W, H):
        self.W, self.H = W, H
        self.g = [[VOID] * W for _ in range(H)]
        self.kind = [['v'] * W for _ in range(H)]      # v void, f floor, x prop, w wall, s stamped/fixed tile

    def room(self, t, x0, y0, x1, y1):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1): self.g[y][x] = t; self.kind[y][x] = 'f'

    def wall(self, x0, y0, x1, y1):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1): self.kind[y][x] = 'w'

    def put(self, t, *cells):
        for (x, y) in cells: self.g[y][x] = t; self.kind[y][x] = 'x'

    def tile(self, t, *cells):
        """a fixed wall-like tile (a banner or a grate in a wall line): kept as it is, counted as wall"""
        for (x, y) in cells: self.g[y][x] = t; self.kind[y][x] = 's'

    def finish(self, outer=True):
        W, H, g, kind = self.W, self.H, self.g, self.kind
        if outer:
            for y in range(H):
                for x in range(W):
                    if kind[y][x] != 'v': continue
                    if any(0 <= x + dx < W and 0 <= y + dy < H and kind[y + dy][x + dx] in ('f', 'x')
                           for dx in (-1, 0, 1) for dy in (-1, 0, 1)):
                        kind[y][x] = 'w'

        def isw(x, y):
            return 0 <= x < W and 0 <= y < H and (kind[y][x] == 'w' or (kind[y][x] == 's' and g[y][x] in WALLS))
        for y in range(H):
            for x in range(W):
                if kind[y][x] != 'w': continue
                l, r, u, d = isw(x - 1, y), isw(x + 1, y), isw(x, y - 1), isw(x, y + 1)
                if (l or r) and (u or d): t = CORNER
                elif l and r: t = H_WALL
                elif u and d: t = V_WALL
                elif l or r: t = CAP
                elif u or d: t = CORNER
                else: t = COLUMN
                g[y][x] = t
        return g


def sketch(R, g):
    """a Sketch whose post() puts the drawn tiles back after quilting"""
    from mapgen import Sketch
    H, W = len(g), len(g[0])
    m = Sketch(R, W, H)
    cls = {9: 'wall', 8: 'fort', 14: 'void'}
    for y in range(H):
        for x in range(W):
            m.cls[y][x] = cls.get(R.terr[g[y][x]], 'floor')
            m.fixed[(x, y)] = g[y][x]

    def post(grid):
        for y in range(H):
            grid[y][:] = g[y]
    m.post = post
    return m
