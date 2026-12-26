"""Open the ways on the redrawn maps (2026-12-26, the user: "enemies / allies cannot get through the walls, horses
cannot pass at all").

Terrain 8 of the built tilesets (foot cost 4, closed to riders) was drawn as doors, carpets and daises, so riders -
and the undead, who move like them - could not leave a room.  On every redrawn map:
  1. a thick patch of it (a 3x3 block: a floor, not a wall) and a small one that stands in a doorway become floor;
  2. then every area of 4 tiles or more still cut off from the deploy tiles for riders is joined - a closed room or
     hall gets a two-tile doorway - through terrain 8 where it can be, through walls, rocks or water where it must.
Flyers and swimmers are not considered.
"""
import collections, heapq, struct

RIDER = 76                      # class record used as the measure: the Horseman
N4 = ((1, 0), (-1, 0), (0, 1), (0, -1))
DOOR_MAX = 8


def open_ways(class_rec, mi, deploy, units):
    """mi: a GridInfo (changed in place); deploy: [(x, y)]; units: [(x, y)] of every unit of the scenario.
    Returns the number of tiles changed."""
    W, H, g = mi.W, mi.H, mi.g
    cost = lambda t: struct.unpack('>h', bytes(class_rec[RIDER][0x28 + 2 * t:0x2A + 2 * t]))[0]
    move = struct.unpack('>h', bytes(class_rec[RIDER][0xA:0xC]))[0]
    T = lambda p: mi.terrain(*p)
    ok = lambda p: 0 < cost(T(p)) <= move
    inside = lambda p: 0 <= p[0] < W and 0 <= p[1] < H
    near = lambda p: [q for q in ((p[0] + dx, p[1] + dy) for dx, dy in N4) if inside(q)]
    cells = [(x, y) for y in range(H) for x in range(W)]
    PLAIN = (0, 1, 10, 11, 12, 2, 3)            # open ground for riders, the plainest first
    floors = collections.Counter(g[y * W + x] for x, y in cells if ok((x, y)) and T((x, y)) in PLAIN)
    changed = set()

    def pave(p):
        around = collections.Counter(g[y * W + x] for x, y in ((p[0] + dx, p[1] + dy) for dx in (-1, 0, 1)
                                     for dy in (-1, 0, 1)) if inside((x, y)) and ok((x, y)) and T((x, y)) in PLAIN)
        g[p[1] * W + p[0]] = (around or floors).most_common(1)[0][0]
        changed.add(p)

    def flood(starts, pred):
        seen, stack = set(starts), list(starts)
        while stack:
            for q in near(stack.pop()):
                if q not in seen and pred(q): seen.add(q); stack.append(q)
        return seen

    # 1. floors and doorways drawn with terrain 8
    done = set()
    for p in cells:
        if p in done or T(p) != 8: continue
        comp = flood([p], lambda q: T(q) == 8)
        done |= comp
        thick = any(all((x + dx, y + dy) in comp for dx in range(3) for dy in range(3)) for x, y in comp)
        door = len(comp) <= DOOR_MAX and any(
            all(inside(q) and ok(q) for q in ((x - dx, y - dy), (x + dx, y + dy)))
            for x, y in comp for dx, dy in ((1, 0), (0, 1), (2, 0), (0, 2)))
        if thick or door:
            for q in comp: pave(q)

    # 2. join what is still cut off
    start = [p for p in deploy if inside(p) and ok(p)]
    if not start: return len(changed)
    for _ in range(80):
        reach = flood(start, ok)
        areas, seen = [], set()
        for p in cells:
            if p not in reach and p not in seen and ok(p):
                comp = flood([p], ok); seen |= comp
                if len(comp) >= 4 or any(u in comp for u in units): areas.append(comp)
        if not areas: break
        step = lambda q: 1 if ok(q) else 20 if T(q) == 8 else 1000
        dist, prev = {p: 0 for p in reach}, {}
        heap = [(0, p) for p in reach]
        heapq.heapify(heap)
        while heap:
            d, p = heapq.heappop(heap)
            if d > dist[p]: continue
            for q in near(p):
                nd = d + step(q)
                if nd < dist.get(q, 1 << 30): dist[q], prev[q] = nd, p; heapq.heappush(heap, (nd, q))
        comp = min(areas, key=lambda a: min(dist[q] for q in a))
        p = min(comp, key=lambda q: dist[q])
        path = []
        while p in prev: path.append(p); p = prev[p]
        opened = [q for q in path if not ok(q)]
        for q in opened: pave(q)
        for q in opened:                                    # a second tile beside it: a doorway, not a crack
            i = path.index(q)
            a = path[i - 1] if i else path[i + 1] if len(path) > 1 else q
            side = (0, 1) if a[1] == q[1] else (1, 0)
            for sx, sy in (side, (-side[0], -side[1])):
                w = (q[0] + sx, q[1] + sy)
                along = ((w[0] + sy, w[1] + sx), (w[0] - sy, w[1] - sx))
                if inside(w) and not ok(w) and all(inside(v) and ok(v) for v in along): pave(w); break
    return len(changed)
