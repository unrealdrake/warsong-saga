"""Roads that broke off in a field (2026-12-30): each loose end is led on to the nearest other road, bridge, door or map
edge; a loose end with nothing near is taken back to its junction.  Only open ground (meadow, plain, trees) turns into
road and the other way round, so no wall, water or hill changes.  Draft: SAGA_DRAFT=14,22,... until the user's word."""
import os
from collections import deque

ROAD, OPEN, JOIN = 3, (1, 2, 4), (0, 11, 12, 10)
MAPS = (14, 22, 26, 28, 29)
# roads drawn by hand first: S28 - the west road passes between the two lakes to the fort's road
LAID = {28: [[(14, 19), (24, 19), (24, 15)]]}
TREE = 18                                                     # the other tiles of terrain 4 are hills
N4 = ((1, 0), (-1, 0), (0, 1), (0, -1))


def on(n):
    return n in MAPS and str(n) in os.environ.get('SAGA_DRAFT', '').split(',')


def mend(R, grid, n=0, fixed=(), keep=(), road=14, plain=13, reach=10):
    H, W = len(grid), len(grid[0])
    T = lambda p: R.terr[grid[p[1]][p[0]] & 0x7F]
    near = lambda p: [(p[0] + a, p[1] + b) for a, b in N4 if 0 <= p[0] + a < W and 0 <= p[1] + b < H]
    edge = lambda p: p[0] in (0, W - 1) or p[1] in (0, H - 1)
    log = []
    if n == 14: fixed = ()                                    # S14 is drawn tile by tile, its woods count as open
    tile = lambda p: grid[p[1]][p[0]] & 0x7F
    hill = lambda p: T(p) == 5 or (T(p) == 4 and tile(p) != TREE)
    free = lambda p: T(p) in OPEN and p not in fixed and not hill(p) and not any(hill(q) for q in near(p))
    for pts in LAID.get(n, ()):
        for (ax, ay), (bx, by) in zip(pts, pts[1:]):
            for y in range(min(ay, by), max(ay, by) + 1):
                for x in range(min(ax, bx), max(ax, bx) + 1):
                    if T((x, y)) in OPEN: grid[y][x] = road

    def ends():
        return [(x, y) for y in range(H) for x in range(W) if T((x, y)) == ROAD and not edge((x, y))
                and sum(T(q) == ROAD or T(q) in JOIN for q in near((x, y))) <= 1
                and not any(T(q) in (6, 7, 8, 9) for q in near((x, y)))]

    def along(p, far):                                        # road cells within `far` steps of p on the same road
        seen, todo = {p: 0}, deque([p])
        while todo:
            c = todo.popleft()
            if seen[c] >= far: continue
            for q in near(c):
                if q not in seen and T(q) in (ROAD, 11): seen[q] = seen[c] + 1; todo.append(q)
        return seen

    for p in ends():
        if T(p) != ROAD or p not in ends(): continue
        own, prev, todo, goal = along(p, 14), {p: None}, deque([p]), None
        while todo and goal is None:
            c = todo.popleft(); d = 0; q = c
            while prev[q] is not None: q = prev[q]; d += 1
            if d >= reach: continue
            step = (c[0] - prev[c][0], c[1] - prev[c][1]) if prev[c] else None
            order = near(c)
            if step: order.sort(key=lambda q: (q[0] - c[0], q[1] - c[1]) != step)      # straight on first
            for q in order:
                if q in prev: continue
                t = T(q)
                if (t == ROAD or t in JOIN) and q not in own: prev[q] = c; goal = q; break
                if free(q):
                    prev[q] = c; todo.append(q)
                    if edge(q): goal = q; break
        if goal is not None:
            q, k = goal, 0
            while q is not None:
                if T(q) in OPEN: grid[q[1]][q[0]] = road; k += 1
                q = prev[q]
            log.append((p, 'to', goal, k)); continue
        c, k = p, 0                                           # nothing near: back to the junction
        while c is not None and k < 14 and c not in fixed and c not in keep and T(c) == ROAD:
            nb = [q for q in near(c) if T(q) == ROAD or T(q) in JOIN]
            if len(nb) > 1: break
            grid[c[1]][c[0]] = plain; k += 1
            c = nb[0] if nb else None
        log.append((p, 'back', k))
    return log
