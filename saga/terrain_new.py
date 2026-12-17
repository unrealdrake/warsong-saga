"""Tilesets with NEW shapes (2026-12-16), not only new colours: crystal caves, marble halls, harbour.

terrain_art.paint() hands these themes here.  Each painter keeps the terrain kind and the outline of the source
tile (where rock ends and floor begins, where a wall stands) but draws new objects on it: crystal prisms, marble
flagstones with gold inlay, stained glass, sea waves and piers.  Everything is drawn for both tile sizes (16 and 24
px) from the same description, so the map tiles and the battle-preview tiles agree.

Palette line 3: 0 black 1 tan 2 brown 3 rust-red 4 dark brown 5 light grey 6 green 7 dark green 8 lavender 9 gold
10 blue 11 navy 12 grey 13 charcoal 14 black 15 white."""
from terrain_art import h, vn

LUM = {0: 0, 14: 0, 13: 1, 4: 1, 11: 1, 7: 2, 12: 2, 2: 2, 3: 3, 10: 3, 6: 4, 1: 4, 8: 4, 5: 5, 9: 5, 15: 6}


def put(px, N, x, y, c):
    if 0 <= x < N and 0 <= y < N: px[y][x] = c


# ---------------------------------------------------------------------------------------------------- crystal
def prism(px, N, cx, by, w, hgt, tilt, cols, mask=None):
    """one crystal: a hexagonal column with a pointed tip, lit from the upper left.
    cols = (light, mid, dark, edge); cx, by = centre of the foot; tilt = sideways lean per row"""
    light, mid, dark, edge = cols
    tip = max(2, w + 1)
    pts = []
    for k in range(hgt):
        y = by - k
        off = int(round(k * tilt))
        hw = w if k < hgt - tip else max(0, int(w * (hgt - k) / tip))
        for dx in range(-hw, hw + 1):
            pts.append((cx + off + dx, y, dx, hw, k))
    own = {(x, y) for x, y, *_ in pts}
    for x, y, dx, hw, k in pts:
        if mask and not mask(x, y): continue
        if dx == -hw or dx == hw or k == hgt - 1: c = edge
        elif dx < 0: c = light if dx == -hw + 1 or k > hgt - tip - 1 else mid
        elif dx == 0: c = mid
        else: c = dark
        put(px, N, x, y, c)
    # glint near the tip
    gx, gy = cx + int(round((hgt - tip) * tilt)) - max(0, w - 2), by - hgt + tip
    if not mask or mask(gx, gy): put(px, N, gx, gy, 15)
    return own


CRY = [(15, 10, 11, 0), (15, 8, 11, 0), (10, 8, 11, 0), (15, 5, 8, 0)]   # blue, lavender, deep, pale


def cluster(px, N, s, cx, by, size, mask=None, n=3):
    """a little group of crystals growing from one foot, tallest in the middle"""
    for i in range(n):
        side = (i - (n - 1) / 2)
        hgt = max(3, int(size * (1.0 - 0.28 * abs(side)) * (0.8 + 0.4 * h(i, s, 3))))
        w = max(1, size // 5 + (1 if i == n // 2 else 0))
        tilt = side * 0.35 + (h(i, s, 7) - 0.5) * 0.2
        cols = CRY[int(h(i, s, 9) * len(CRY))]
        prism(px, N, cx + int(side * (w + 1)), by, w, hgt, tilt, cols, mask)


def crystal(m, t, px, N):
    s = m * 31 + N
    src = [row[:] for row in px]
    out = [row[:] for row in px]
    for y in range(N):
        for x in range(N):
            c = src[y][x]; L = LUM.get(c, 3)
            n1, n2, r = vn(x, y, N, 6, 7 + m), vn(x, y, N, 3, 11), h(x, y, 99 + m)
            if t == 14:                                       # the abyss: black, a few far sparks
                o = 0 if r < 0.993 else 8 if r < 0.997 else 11
            elif t in (9, 5, 4, 13):                          # cave rock: dark navy stone with lavender veins
                o = {14: 0, 0: 0, 4: 12, 13: 13, 12: 8, 2: 12, 8: 10, 5: 15, 15: 15, 1: 5, 9: 5}.get(c, 12)
                if c == 4 and n1 > 0.6: o = 13
                if c == 12 and n2 > 0.75: o = 5
                if t == 13 and c in (14, 0): o = 0
            elif t in (12, 2):                                # floor: slate, crystal dust glitters
                o = {14: 0, 0: 0, 13: 13, 4: 13, 12: 12, 5: 12}.get(c, 13)
                if c == 4 and n1 > 0.58: o = 11
                if c in (6, 7): o = 8 if c == 6 else 11         # old moss -> glowing lichen
                if r > 0.993: o = 10
                elif r > 0.988: o = 8
            elif t == 1:                                      # crystal meadow: dark ground, shoots added below
                o = 0 if c in (14, 0) else 13 if c in (13, 4) else 11
            elif t == 11:                                     # bridges: frosted planks
                o = {2: 12, 4: 13, 9: 5, 1: 5, 14: 0, 12: 11}.get(c, c)
            else:
                o = c
            out[y][x] = o
    # new objects
    if t == 9:                                                # crystals grow out of the rock face here and there
        if h(m, 1, 5) > 0.35:
            cluster(out, N, s, int(N * (0.25 + 0.5 * h(m, 2, 5))), int(N * (0.7 + 0.28 * h(m, 3, 5))), N * 10 // 16,
                    n=2 + int(h(m, 4, 5) * 2))
    elif t == 5:                                              # crystal spires: the dominant of the cave
        cluster(out, N, s, N // 2 + int((h(m, 2, 6) - 0.5) * N * 0.3), N - 1, N * 15 // 16, n=3)
        if h(m, 5, 6) > 0.4:
            cluster(out, N, s + 7, int(N * (0.15 + 0.7 * h(m, 6, 6))), N - 1 - N // 8, N * 6 // 16, n=2)
    elif t == 4:                                              # crystal ridge
        cluster(out, N, s, N // 2, N - 2, N * 10 // 16, n=4)
    elif t == 1:                                              # meadow of small glowing shoots
        for k in range(3 if N == 16 else 5):
            cluster(out, N, s + k * 13, int(N * (0.15 + 0.7 * h(k, m, 8))), int(N * (0.4 + 0.55 * h(m, k, 8))),
                    N * 6 // 16, n=2)
    elif t == 13:                                             # shattered crystal: shards lying on the rock
        for k in range(4):
            x0, y0 = int(N * h(k, m, 2)), int(N * (0.3 + 0.6 * h(m, k, 2)))
            for j in range(2 + k % 2):
                put(out, N, x0 + j, y0 - j // 2, 10 if j else 15)
                put(out, N, x0 + j, y0 - j // 2 + 1, 8)
    return out


# ---------------------------------------------------------------------------------------------------- marble
GLASS = [10, 3, 9, 8, 10, 6, 3, 11, 9, 10]


def marble(m, t, px, N):
    """white marble hall: checkered marble floor with gold studs, white walls veined lavender, blue carpets with
    gold borders, stained glass where the source had blue brick"""
    from collections import Counter
    src = [row[:] for row in px]
    out = [row[:] for row in px]
    cnt = Counter(v for row in src for v in row)
    carpet = t == 10 and cnt[11] > 30 and cnt[4] < 100
    inlay = t == 10 and cnt[4] >= 100                  # the source's patterned floor: marble with a lavender diamond
    redcarpet = t == 10 and cnt[3] > 40
    glass = t == 9 and cnt[11] > 50
    floor = t == 10 and not carpet and not redcarpet
    q = N // 2
    for y in range(N):
        for x in range(N):
            c = src[y][x]
            n1, r = vn(x, y, N, 5, 3 + m), h(x, y, 17 + m)
            o = c
            if c in (14, 0):
                o = c
            elif glass and c in (11, 8, 13):                # stained glass: coloured panes, black leading
                k = max(2, N // 5)
                if x % k == 0 or y % k == 0: o = 0
                else: o = GLASS[int(h(x // k, y // k, m) * len(GLASS))]
            elif carpet:                                   # blue carpet, gold edge, pale pattern
                o = {11: 11, 4: 9, 12: 10, 13: 11, 5: 15, 2: 9}.get(c, c)
            elif redcarpet:                                # the red runner becomes royal blue
                o = {3: 10, 13: 11, 9: 9, 4: 11}.get(c, c)
            elif floor:                                    # white marble slabs, one per cell
                gx, gy = x % N, y % N
                o = 15
                if abs(n1 - 0.5) < 0.03: o = 5                  # soft veins
                if gx == 0 or gy == 0: o = 12
                if gx == N - 1 or gy == N - 1: o = 5
                if (gx, gy) == (0, 0): o = 9                    # gold stud where four slabs meet
                if inlay:
                    d = abs(gx - N // 2) + abs(gy - N // 2)
                    if d == N // 4: o = 9
                    elif d < N // 4: o = 8
            elif c in (5, 12, 13, 15):                     # walls and columns: white marble, lavender shade
                o = {15: 15, 5: 15, 12: 5, 13: 8}[c]
                if c == 12 and abs(n1 - 0.5) < 0.04: o = 8
            elif c == 4 and t in (8, 9): o = 2              # dark wood warms up
            out[y][x] = o
    return out


# ---------------------------------------------------------------------------------------------------- harbour
def harbour(m, t, px, N):
    """a sea port: dark sea with white wave crests and surf along every shore, wet sand, grey weathered piers and
    planking, cobbled quays instead of grass"""
    src = [row[:] for row in px]
    out = [row[:] for row in px]
    WET = (10, 11, 8)
    LAND = (1, 9, 2, 6, 7, 4, 3)
    wet = lambda x, y: not (0 <= x < N and 0 <= y < N) or src[y][x] in WET or (t in (6, 7) and src[y][x] not in LAND)
    for y in range(N):
        for x in range(N):
            c = src[y][x]
            n1, n2, r = vn(x, y, N, 6, 7), vn(x, y, N, 3, 11), h(x, y, 31 + m)
            o = c
            if 0 <= x < N and wet(x, y):                    # sea: navy swell, lighter bands
                v = 0.6 * vn(x + y, y, N, 8, 4) + 0.4 * n2
                o = 11 if v < 0.55 else 10 if v < 0.9 else 8
                if any(not wet(x + dx, y + dy) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                    o = 15 if r > 0.35 else 5                   # surf on the shore line
            elif t in (6, 7) and c in (1, 9, 2, 6, 7):       # wet sand of the beach
                o = 1 if c in (1, 9, 6) else 2
                if r > 0.95: o = 5
            elif t == 11 or (t == 9 and c in (2, 4, 9, 1)):  # piers and timber: grey weathered planks
                o = {9: 5, 1: 5, 2: 12, 4: 13, 3: 2}.get(c, c)
            elif t == 2 and c in (6, 7):                    # quays: cobbles where the grass was
                gx = (x + (N // 4 if (y // (N // 4)) % 2 else 0)) % (N // 4)
                o = 13 if gx == 0 or y % (N // 4) == 0 else (12 if n1 < 0.55 else 5)
            out[y][x] = o
    if t == 7 and h(m, 1, 9) > 0.3:                         # wave crests: little white arcs
        for k in range(2 if N == 16 else 3):
            cx, cy = int(N * (0.15 + 0.7 * h(k, m, 3))), int(N * (0.2 + 0.6 * h(m, k, 3)))
            for dx in range(-2, 3):
                yy = cy - (1 if abs(dx) < 2 else 0)
                if wet(cx + dx, yy): put(out, N, cx + dx, yy, 15 if abs(dx) < 2 else 5)
    return out


PAINTERS = {'crystal': crystal, 'marble': marble, 'harbour': harbour}
