"""HARBOUR: tileset 19, the port of Sulras (S31 The Masked Herald).  2026-12-17.

Made like snow_art.py / desert_art.py / ember_art.py: an own map palette (mappal.PALETTES[19] = PAL); every tile keeps
the detail of the original town tile (tileset 2) with its colours moved into a sea-port ramp:

  water (t6, t7)      -> a deep green-blue harbour with light swell lines; the land in the shore tiles becomes
                         cobbled quay with a dark stone lip at the water
  road (t3)           -> cobblestones (the same pattern as the quays, so they join)
  grass               -> a darker, salt-worn green
  houses, warehouses  -> terracotta roofs, timber, grey stone
  bridges (t11)       -> wooden piers on posts over the water

Slots the town map never needs (S31 has no hills) are drawn new, over another tile's pixels (PXSRC):
  hills t4  10 11 21 12 / 15 16 22 17 -> a moored ship 2 cells deep: bow, waist, hatch, stern (decks are walkable:
            a hill for the rules - slow, and a good place to hold);  20 -> a rowing boat
  t9 27 / 32 -> the lighthouse: lantern on top, striped tower below (wall: nobody walks through it)
  t2 42 -> stacked crates on the quay;  t0 49 -> barrels
Shining Force II's harbours were the reference for the look; nothing is copied from it."""
import math
from terrain_art import h, vn

TID, SRC = 19, 2
THEME = {31: TID}
PAL = [(0, 0, 0), (252, 252, 252), (108, 180, 216), (180, 144, 108), (144, 108, 72), (108, 72, 36), (72, 36, 0),
       (72, 144, 36), (36, 72, 0), (180, 180, 180), (144, 144, 144), (72, 72, 72), (180, 72, 36),
       (252, 216, 72), (0, 108, 144), (0, 36, 72)]
SEA, DEEP, SWELL, FOAM = 14, 15, 2, 1

SHIP = {10: (0, 0), 11: (1, 0), 21: (2, 0), 12: (3, 0), 15: (0, 1), 16: (1, 1), 22: (2, 1), 17: (3, 1)}
BOAT, LAMP, TOWER, CRATES, BARRELS, PIER_V, PIER_H, QUAY = 20, 27, 32, 42, 49, 23, 24, 45
QUAYK = {1: 0, 2: 1, 4: 2, 8: 3, 3: 5, 6: 7, 12: 8, 9: 9}   # land beside: N 1, E 2, S 4, W 8 -> water slot
PXSRC = {18: 13, **{s: 6 for s in SHIP}, **{s: 6 for s in QUAYK.values()}, BOAT: 6, LAMP: 45, TOWER: 45, CRATES: 45, BARRELS: 45, PIER_V: 6, PIER_H: 6}

# original colours (tileset 2) -> new, per kind of tile
HOUSE = {0: 0, 1: 4, 2: 5, 3: 12, 4: 6, 5: 9, 6: 7, 7: 8, 8: 10, 9: 12, 10: 14, 11: 15, 12: 11, 13: 0, 14: 0, 15: 1}
GRASS = {14: 0, 0: 0, 6: 7, 7: 8, 1: 4, 2: 5, 4: 6, 9: 3, 13: 8, 12: 11, 5: 10, 15: 9, 3: 12, 8: 10}
PAVE = {0: 0, 1: 9, 2: 10, 4: 11, 9: 3, 12: 10, 13: 11, 14: 0, 5: 9, 8: 10, 3: 12, 15: 1, 10: 14, 11: 15, 6: 7, 7: 8}


def cobble(x, y, N):
    """seamless quay paving: warm sandstone setts N/4 wide in shifted rows, soft joints (ground, not a wall)"""
    s = N // 4
    row = y // s
    xx = (x + (s // 2 if row % 2 else 0)) % N
    cx, cy = xx % s, y % s
    k = h((xx // s) % 4, row % 4, 5)
    if cy == s - 1 or cx == s - 1: return 5 if h(x, y, 6) > 0.25 else 4
    o = 3 if k > 0.45 else 4
    if h(x, y, 7) > 0.92: o = 4 if o == 3 else 5                         # grain
    return o


def sea(x, y, N, c=10):
    """the original's wave streaks (lavender) stay as the light swell, its blue as the sea, navy as the deep"""
    if c in (8, 15): return SWELL if h(x, y, 29) > 0.35 else SEA
    if c in (11, 14): return DEEP
    return DEEP if vn(x, y, N, 6, 23) < 0.3 else SEA


def shore(px, N):
    """water tiles: water pixels -> sea; the land corner -> quay paving with a grey kerb at the water, a dark
    shadow line on the water under it and a little foam"""
    wet = lambda x, y: px[y][x] in (10, 11, 8, 15, 14)
    nb = lambda x, y, f: any(0 <= x + dx < N and 0 <= y + dy < N and f(x + dx, y + dy)
                             for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))
    out = [[0] * N for _ in range(N)]
    for y in range(N):
        for x in range(N):
            if wet(x, y):
                if nb(x, y, lambda a, b: not wet(a, b)): out[y][x] = FOAM if h(x, y, 31) > 0.7 else DEEP
                else: out[y][x] = sea(x, y, N, px[y][x])
            else:
                out[y][x] = (9 if h(x, y, 33) > 0.2 else 10) if nb(x, y, wet) else cobble(x, y, N)
    return out


def ship(N):
    """one ship, 4 cells long and 2 deep, bow to the west; the waist and hatch cells have the same hull, so a
    3-cell ship (bow, waist, stern) joins as well"""
    W, H = 4 * N, 2 * N
    cy, a = H / 2, 0.82 * N
    def half(x):                                   # half the hull's width at x
        t = x / N
        if t < 0.12: return -1
        if t < 1: return a * math.sqrt((t - 0.12) / 0.88)
        if t > 3.88: return -1
        if t > 3.6: return a * (0.85 + 0.15 * (3.88 - t) / 0.28)
        return a
    img = [[None] * W for _ in range(H)]
    for y in range(H):
        for x in range(W):
            hw = half(x + 0.5)
            d = hw - abs(y + 0.5 - cy)
            if d < 0:
                if hw > 0 and 0 < (y + 0.5 - cy) - hw < 2.2 and x > 0.3 * N: img[y][x] = 'shadow'
                continue
            if d < 1: o = 0                                                  # outline
            elif d < 2.2: o = 4 if y < cy else 6                             # gunwale, lit above, shaded below
            elif d < 3.2: o = 5                                              # the rail's inner shade
            else:
                o = 3 if (y // 3) % 2 == 0 else 4                            # deck planks along the ship
                if y % 3 == 2: o = 5
                if (x + 7 * ((y // 3) % 3)) % N == 0: o = 5                  # plank butt joints
            img[y][x] = o
    def put(x, y, c):
        if 0 <= x < W and 0 <= y < H and img[y][x] not in (None, 'shadow'): img[y][x] = c
    mx, my = int(1.5 * N), int(cy)                                           # the mast and its furled sail
    for dy in range(-int(0.62 * N), int(0.62 * N) + 1):
        for dx in range(-1, 2):
            put(mx + dx, my + dy, 1 if dx < 1 else 9)
        put(mx + 2, my + dy, 0); put(mx - 2, my + dy, 0)
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1): put(mx + dx, my + dy, 6 if abs(dx) + abs(dy) < 2 else 5)
    hx, hy, hs = int(2.5 * N), int(cy), max(2, N // 6)                       # the cargo hatch
    for dy in range(-hs, hs + 1):
        for dx in range(-hs - 1, hs + 2):
            put(hx + dx, hy + dy, 0 if abs(dy) == hs or abs(dx) == hs + 1 else (6 if (dx + dy) % 3 == 0 else 5))
    sx = int(3.45 * N)                                                       # stern cabin
    for dy in range(-int(0.45 * N), int(0.45 * N) + 1):
        for dx in range(-int(0.2 * N), int(0.2 * N) + 1):
            edge = abs(dy) == int(0.45 * N) or abs(dx) == int(0.2 * N)
            put(sx + dx, my + dy, 0 if edge else (12 if dy < 0 else 5))
    bx = int(0.25 * N)                                                       # bowsprit
    for x in range(int(0.02 * N), bx + 2):
        if 0 <= x < W:
            img[my][x] = 4; img[my - 1][x] = 0 if img[my - 1][x] is None else img[my - 1][x]
            img[my + 1][x] = 0 if img[my + 1][x] is None else img[my + 1][x]
    return img


def boat(base, N):
    out = [r[:] for r in base]
    cx, cy, L, wd = N / 2, N / 2, 0.42 * N, 0.2 * N
    for y in range(N):
        for x in range(N):
            u, v = (x + 0.5 - cx) / L, (y + 0.5 - cy) / wd
            r = u * u + v * v
            if r < 1:
                o = 0 if r > 0.72 else (4 if v < -0.2 else 6) if r > 0.45 else (3 if (x // 3) % 2 else 5)
                out[y][x] = o
            elif u * u + ((y - 2.0 + 0.5 - cy) / wd) ** 2 < 1 and out[y][x] in (SEA, SWELL): out[y][x] = DEEP
    for k in (-1, 1):                                                        # oars
        for i in range(int(0.25 * N)):
            x, y = int(cx + k * 0.1 * N), int(cy + (wd + i) * (1 if i % 2 == 0 else 1)) if k > 0 else int(cy - wd - i)
            if 0 <= y < N: out[y][x] = 4
    return out


def pier(base, N, vertical):
    """planks across the pier, dark gaps, posts at the corners, the water seen at both sides"""
    out = [r[:] for r in base]
    a, b = int(0.16 * N), int(0.84 * N)
    for y in range(N):
        for x in range(N):
            u, v = (y, x) if vertical else (x, y)                            # u along the pier, v across
            if a <= v <= b:
                if v in (a, b): o = 0
                elif u % 4 == 3: o = 6
                else: o = 3 if h(u // 4, v // 6, 41) > 0.4 else 4
                if v == a + 1: o = 9 if u % 4 != 3 else o                     # lit edge
                out[y][x] = o
            elif v in (a - 1, b + 1) and out[y][x] in (SEA, SWELL): out[y][x] = DEEP
    for u in (1, N - 3):                                                     # posts
        for v in (a - 1, b - 1):
            for du in (0, 1):
                for dv in (0, 1):
                    x, y = (v + dv, u + du) if vertical else (u + du, v + dv)
                    out[y][x] = 0 if (du, dv) == (1, 1) else 5
    return out


def lighthouse(base, N, top):
    """a round tower, white with red bands, the lantern glowing on top; seen from above and in front like the
    houses"""
    out = [r[:] for r in base]
    cx, R = N / 2 - 0.5, 0.34 * N
    for y in range(N):
        for x in range(N):
            dx = x - cx
            if abs(dx) > R + 1: continue
            if top:
                yy = y - 0.62 * N                                               # gallery disc
                if (dx / (R + 2)) ** 2 + (yy / (0.22 * N)) ** 2 < 1 and y > 0.4 * N:
                    o = 0 if (dx / (R + 2)) ** 2 + (yy / (0.22 * N)) ** 2 > 0.75 else 11
                    out[y][x] = o
                if abs(dx) < 0.62 * R and 0.12 * N < y < 0.62 * N:          # lantern
                    out[y][x] = 0 if abs(dx) > 0.62 * R - 1 or y < 0.12 * N + 1 else (13 if (x + y) % 5 else 1)
                if abs(dx) < 0.2 * R and y <= 0.12 * N + 1: out[y][x] = 12    # the cap
                if 0.66 * N < y and abs(dx) < R:                              # the tower below the gallery
                    out[y][x] = 0 if abs(dx) > R - 1 else (1 if dx < 0 else 9)
            else:
                if abs(dx) < R + (1 if y > 0.8 * N else 0):
                    edge = abs(dx) > R - 1 + (1 if y > 0.8 * N else 0)
                    band = (y // max(3, N // 5)) % 2 == 1
                    o = (12 if dx < R * 0.2 else 5) if band else (1 if dx < -R * 0.2 else 9 if dx < R * 0.5 else 10)
                    out[y][x] = 0 if edge or y == N - 1 else o
                if abs(dx) < 2 and int(0.35 * N) <= y <= int(0.5 * N): out[y][x] = 0      # a window
    return out


def crates(base, N, barrels):
    out = [r[:] for r in base]
    s = N // 2 - 1
    spots = ((1, N - s - 1), (N - s - 1, N - s - 2), (N // 4, 1)) if not barrels else \
        ((1, N - s - 1), (N - s - 1, N - s - 1), (N // 2 - s // 2, 2))
    for (X, Y) in spots:
        for y in range(s):
            for x in range(s):
                if barrels:
                    r = ((x + 0.5 - s / 2) / (s / 2)) ** 2 + ((y + 0.5 - s / 2) / (s / 2)) ** 2
                    if r >= 1: continue
                    o = 0 if r > 0.75 else 6 if r > 0.55 else (11 if y == s // 2 else 4 if x < s / 2 else 5)
                else:
                    edge = x in (0, s - 1) or y in (0, s - 1)
                    o = 0 if edge else 6 if x == y or x == s - 1 - y else (3 if y < s // 2 else 4)
                out[Y + y][X + x] = o
    return out


def quay(base, key, N):
    """open water with the quay on the land sides: a quay north of the water shows its stone face (we look from
    the south), the other sides a grey kerb of dressed stones; a dark shadow line and a little foam at its foot"""
    out = [r[:] for r in base]
    D, K = N // 3, max(3, N // 5)
    for y in range(N):
        for x in range(N):
            o = None
            if key & 1 and y < D:                                       # the face of the north quay
                row, s = y // max(2, D // 2), N // 4
                xx = (x + (s // 2 if row % 2 else 0)) % s
                o = 11 if xx == s - 1 or y % max(2, D // 2) == max(2, D // 2) - 1 else (9 if row == 0 else 10)
                if y == 0: o = 3
            for bit, d in ((4, N - 1 - y), (2, N - 1 - x), (8, x)):
                if key & bit and d < K:
                    u = x if bit == 4 else y                              # along the kerb
                    o = 0 if d == K - 1 else 9 if d == K - 2 else 11 if u % (N // 4) == 0 else 10
            if o is None:
                near = (key & 1 and y == D) or (key & 4 and N - 1 - y == K) or (key & 2 and N - 1 - x == K) or (key & 8 and x == K)
                if near: o = FOAM if h(x, y, 51) > 0.75 else DEEP
            if o is not None: out[y][x] = o
    return out


def tree(out, N, cx, cy, r, seed):
    """a round broad-leaved crown (lime, chestnut): leaf clumps, lit from the upper left, dark outline, a trunk and a
    shadow on the grass to the lower right"""
    for y in range(N):                                                   # shadow
        for x in range(N):
            if ((x - cx - 0.35 * r) / r) ** 2 + ((y - cy - 0.55 * r) / (0.8 * r)) ** 2 < 1 and out[y][x] in (7, 8):
                out[y][x] = 8 if out[y][x] == 7 else 0
    tw = max(1, int(r) // 4)
    for y in range(int(cy + 0.5 * r), min(N, int(cy + 1.25 * r) + 1)):  # trunk
        for x in range(int(cx) - tw, int(cx) + tw + 1):
            if 0 <= x < N: out[y][x] = 0 if x in (int(cx) - tw, int(cx) + tw) else 5
    def inside(x, y):
        a = math.atan2(y - cy, x - cx)
        rr = r * (0.9 + 0.12 * math.sin(5 * a + seed) + 0.06 * math.sin(9 * a + 2 * seed))
        return (x - cx) ** 2 + (y - cy) ** 2 < rr * rr
    for y in range(N):
        for x in range(N):
            if not inside(x + 0.5, y + 0.5): continue
            edge = not all(inside(x + 0.5 + dx, y + 0.5 + dy) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))
            if edge: out[y][x] = 0; continue
            lx, ly = (x - cx) / r, (y - cy) / r
            l = -0.7 * lx - 0.7 * ly + 0.55 * (vn(x, y, N, 4, 70 + seed) - 0.5)
            o = 13 if l > 0.62 else 7 if l > -0.05 else 8
            if o == 8 and l < -0.55 and h(x, y, seed) > 0.5: o = 0
            out[y][x] = o


def trees(base, m, N):
    out = [r[:] for r in base]
    if N > 16: tree(out, N, 11.5, 9.5, 10.2, 1)
    else: tree(out, N, 7.5, 6.3, 6.8, 1)
    return out


_ship = {}


def paint(m, t, px, N):
    if m in SHIP:
        if N not in _ship: _ship[N] = ship(N)
        img, (cx, cy) = _ship[N], SHIP[m]
        base = shore(px, N)
        out = [r[:] for r in base]
        for y in range(N):
            for x in range(N):
                o = img[cy * N + y][cx * N + x]
                if o == 'shadow': out[y][x] = DEEP
                elif o is not None: out[y][x] = o
        return out
    if m == BOAT: return boat(shore(px, N), N)
    if m in QUAYK.values():
        return quay([[sea(x, y, N, c) for x, c in enumerate(row)] for y, row in enumerate(px)], next(k for k, v in QUAYK.items() if v == m), N)
    if t == 1:                                                     # trees: new drawings, round crowns lit from the left
        return trees([[GRASS.get(c, 7) for c in row] for row in px], m, N)
    if m in (PIER_V, PIER_H): return pier(shore(px, N), N, m == PIER_V)
    if m in (LAMP, TOWER):
        return lighthouse([[cobble(x, y, N) for x in range(N)] for y in range(N)], N, m == LAMP)
    if m in (CRATES, BARRELS):
        return crates([[cobble(x, y, N) for x in range(N)] for y in range(N)], N, m == BARRELS)
    if t in (6, 7): return shore(px, N)
    if m == 38:                                   # bones on the cobbles / in the graveyard grass
        return [[8 if c in (1, 2, 4, 9) else HOUSE.get(c, 10) for x, c in enumerate(row)] for y, row in enumerate(px)]
    if t == 3 or m == QUAY: return [[cobble(x, y, N) for x in range(N)] for y in range(N)]   # streets, quays, floors
    out = [[0] * N for _ in range(N)]
    for y in range(N):
        for x in range(N):
            c = px[y][x]
            if t in (1, 2): o = GRASS.get(c, 7) if m not in (34, 39, 44) or c != 6 else 8   # fences stand in the dark grass
            elif t == 0: o = PAVE.get(c, 10)
            else: o = HOUSE.get(c, 10)
            out[y][x] = o
    return out
