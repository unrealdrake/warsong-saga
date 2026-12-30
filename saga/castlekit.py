"""Castle tileset (1) building kit for the hand-drawn map drafts (2026-12-19).

Every piece follows the tile grammar of the original castle maps (pairs checked against TileRules of tileset 1):
  curtain  - an outer wall: beam 40 along, side 30 down, post 42 every 4th cell and at gates, round towers 47 at
             the corners; gates are 1-3 cells of yard 39 between posts
  house    - a roofed building of the keep blocks: top 28 43..43 28, sides 33, bottom 38 49 (29) 49 38 with the door
             in the middle; floor 29 inside
  hall     - a great hall: a house with a throne 48 between banners 26 at the top, a carpet 41 down to the door,
             braziers 37 and pillars 49 along the sides
  stone    - a low stone wall ring 19 (yards, gardens, breastworks), with gaps
Usage: k = Kit(m) on a mapgen.Sketch; k.curtain(...), k.house(...), k.hall(...), k.yard(...); the pieces go into
m.fixed.  Floors and yards count as walkable for units."""

YARD, HALL, CARPET, THRONE, BANNER, TORCH, WELL, PILLAR, RUB1, RUB2, STONE = 39, 29, 41, 48, 26, 37, 31, 49, 27, 32, 19
BEAM, SIDE, POST, TOWER = 40, 30, 42, 47
CAP, KSIDE, KTOP, KBOT, STAIR, RSTAIR = 43, 33, 28, 38, 44, 36
BR_NS, BR_EW = 23, 24
WALK = {YARD, HALL, CARPET, STAIR, RSTAIR, 14, 13, 18, BR_NS, BR_EW, 34}


class Kit:
    def __init__(self, m):
        self.m = m

    def put(self, x, y, t):
        m = self.m
        if 0 <= x < m.W and 0 <= y < m.H:
            m.fixed[(x, y)] = t; m.cls[y][x] = 'any'

    def rect(self, x0, y0, x1, y1, t):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1): self.put(x, y, t)

    def curtain(self, x0, y0, x1, y1, gates=(), fill=YARD, towers=True):
        """gates: list of (side, at, width) with side in 'nsew'; at = first cell along the side"""
        if fill is not None: self.rect(x0 + 1, y0 + 1, x1 - 1, y1 - 1, fill)
        for x in range(x0 + 1, x1):
            for y in (y0, y1): self.put(x, y, POST if (x - x0) % 4 == 0 else BEAM)
        for y in range(y0 + 1, y1):
            for x in (x0, x1): self.put(x, y, POST if (y - y0) % 4 == 0 else SIDE)
        for (x, y) in ((x0, y0), (x1, y0), (x0, y1), (x1, y1)): self.put(x, y, TOWER if towers else POST)
        for (side, at, w) in gates:
            for i in range(w):
                x, y = {'n': (at + i, y0), 's': (at + i, y1), 'w': (x0, at + i), 'e': (x1, at + i)}[side]
                self.put(x, y, YARD if fill is not None else 14)
            a, b = {'n': ((at - 1, y0), (at + w, y0)), 's': ((at - 1, y1), (at + w, y1)),
                    'w': ((x0, at - 1), (x0, at + w)), 'e': ((x1, at - 1), (x1, at + w))}[side]
            self.put(*a, POST); self.put(*b, POST)

    def house(self, x0, y0, x1, y1, floor=HALL):
        """a roofed building, x1 - x0 >= 4; its door is the row of steps 34 in the middle of the bottom wall
        (as the originals: 38 49 34 .. 34 49 38).  Returns the cell before the door."""
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if y == y0: t = KTOP if x in (x0, x1) else CAP
                elif y == y1: t = KBOT if x in (x0, x1) else PILLAR if x in (x0 + 1, x1 - 1) else 34
                elif x in (x0, x1): t = KSIDE
                else: t = floor
                self.put(x, y, t)
        return ((x0 + x1) // 2, y1 + 1)

    def block(self, rects, doors=(), floor=HALL):
        """a building of any outline (L, U, T): the union of rects; corners, walls and doors as in house()"""
        cells = {(x, y) for (x0, y0, x1, y1) in rects for y in range(y0, y1 + 1) for x in range(x0, x1 + 1)}
        wall = {(x, y) for (x, y) in cells
                if any((x + dx, y + dy) not in cells for dx in (-1, 0, 1) for dy in (-1, 0, 1))}
        for (x, y) in cells - wall: self.put(x, y, floor)
        for (x, y) in wall:
            h, v = ((x - 1, y) in wall) + ((x + 1, y) in wall), ((x, y - 1) in wall) + ((x, y + 1) in wall)
            self.put(x, y, KTOP if h and v else CAP if h else KSIDE)
        for (x, y) in doors:
            self.put(x, y, 34 if (x - 1, y) in wall or (x + 1, y) in wall else floor)

    def hall(self, x0, y0, x1, y1):
        door = self.house(x0, y0, x1, y1)
        cx = (x0 + x1) // 2
        self.put(cx - 1, y0 + 1, BANNER); self.put(cx, y0 + 1, THRONE); self.put(cx + 1, y0 + 1, BANNER)
        for y in range(y0 + 2, y1): self.put(cx - 1, y, CARPET); self.put(cx, y, CARPET); self.put(cx + 1, y, CARPET)
        for y in range(y0 + 2, y1 - 1, 3):
            if cx - 3 > x0: self.put(cx - 3, y, TORCH if (y - y0) % 2 else PILLAR)
            if cx + 3 < x1: self.put(cx + 3, y, TORCH if (y - y0) % 2 else PILLAR)
        return door

    def yard(self, x0, y0, x1, y1, inside=None, gaps=()):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if (x, y) in gaps:
                    self.m.fixed.pop((x, y), None); self.m.cls[y][x] = 'road'; continue
                if x in (x0, x1) or y in (y0, y1): self.put(x, y, STONE)
                elif inside is not None: self.put(x, y, inside[(x * 3 + y * 5) % len(inside)] if isinstance(inside, tuple) else inside)


def post_ts1(R, m, grid, wet, bridges, units=(), deep=()):
    """the castle maps' last word: the 9-patch water, bridges, roads and meadows cleaned, relief settled"""
    from vanguard import river9, settle
    W, H = m.W, m.H
    T = lambda x, y: R.terr[grid[y][x]]
    wet2 = river9(grid, wet, W, H, keep=set(bridges), deep=deep, block=set(m.fixed) | set(units))
    for p, t in bridges.items(): grid[p[1]][p[0]] = t
    for y in range(H):
        for x in range(W):
            if (x, y) in wet2 or (x, y) in m.fixed or (x, y) in bridges: continue
            if T(x, y) in (6, 7, 8, 9, 10, 11, 13): grid[y][x] = 14 if m.cls[y][x] == 'road' else 13
            elif m.cls[y][x] == 'road' and T(x, y) != 3: grid[y][x] = 14
            elif m.cls[y][x] != 'road' and T(x, y) == 3: grid[y][x] = 13
            elif m.cls[y][x] == 'grass' and T(x, y) in (1, 4, 5): grid[y][x] = 13
    settle(R, grid, keep=set(m.fixed) | wet2 | set(bridges))
    return wet2
