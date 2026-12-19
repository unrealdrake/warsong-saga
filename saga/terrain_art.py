"""New kinds of ground for Part II (2026-12-08): four extra map tilesets drawn for the saga.

  10 ASH     the burned lands (S27 Anzel's ashes, S35 Wings of Ash): ash fields, charred dead trees, slag mounds,
             black basalt crags veined with fire, rivers of lava, cinder roads
  11 BOG     the dead marshes (S24 Fog of Allenst, S39 Dead Wood): black bog water, moss and mud, grey dead trees
  12 STONE   the petrified city (S32): flagstone dust, cracked stone houses, stone trees
  13 CHAOS   the shrine of Chaos (S40): black stone veined with red, blood carpets, iron and bone

Each one keeps the tile LAYOUT of a source tileset (which picture of a shore, which corner of a wall is where, the
terrain kind of every tile) so the map generator, the terrain rules and the engine's move costs work unchanged, but
every surface is painted anew: the materials get fresh procedural textures (ash speckle, lava flow, bog water,
flagstones with cracks, veined stone), the trees are new drawings, mountains get new crags. Only the silhouettes
of edges (where a shore or a wall ends) follow the original tile.

The engine finds a tileset by its id in the 18-byte table at $23F10 (code $8C6A); the table is copied to the
extension with these entries appended and the pointer at $8C6C is repointed.  Entry: id, 16px half A, 16px half B,
24px half A, 24px half B (graphics resources, 100/225 tiles = 25 meta tiles each), terrain table ptr, minimap ptr.
All map tiles share palette line 3 ($23DF4), so the art uses those 16 colours."""
import os, sys, struct
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'tools'))
import gfx

TABLE, ORIG_N = 0x23F10, 9
# palette line 3: 0 black 1 tan 2 brown 3 rust-red 4 dark brown 5 light grey 6 green 7 dark green 8 lavender
# 9 gold 10 blue 11 navy 12 grey 13 charcoal 14 black 15 white
WATER, GREEN, EARTH, STONE = {8, 10, 11}, {6, 7}, {1, 2, 3, 4, 9}, {5, 12, 13}
THEMES = {10: ('ash', 3), 11: ('bog', 3), 12: ('petrify', 2), 
          14: ('sky', 3), 15: ('skyash', 3), 16: ('snow', 3), 17: ('desert', 1), 18: ('ember', 6), 19: ('harbour', 2), 20: ('crystal', 6), 21: ('marble', 7), 22: ('chaos', 7), 23: ('stone', 2), 24: ('cinder', 3), 25: ('deadwood', 3), 26: ('crypt', 7), 27: ('autumn', 3), 28: ('summer', 3)}   # 16 snow_art.py, 17 desert_art.py: own palettes (mappal)
# drafts: drawn for preview pictures only, NOT built into the ROM until the user approves them (2026-12-17: rejected
# as too simple next to the original tiles; to be redone by hand)
DRAFTS = {}   # new id -> (painter, source id)


def h(x, y, s):
    v = (x * 374761393 + y * 668265263 + s * 2246822519) & 0xFFFFFFFF
    v = ((v ^ (v >> 13)) * 1274126177) & 0xFFFFFFFF
    return ((v ^ (v >> 16)) & 0xFFFF) / 65536.0


def vn(x, y, N, cell, s):
    """value noise with period N (so every tile meets its neighbours without a seam)"""
    k = max(1, N // cell); fx, fy = x * k / N, y * k / N
    x0, y0 = int(fx), int(fy); tx, ty = fx - x0, fy - y0
    tx, ty = tx * tx * (3 - 2 * tx), ty * ty * (3 - 2 * ty)
    g = lambda i, j: h(i % k, j % k, s)
    a = g(x0, y0) * (1 - tx) + g(x0 + 1, y0) * tx
    b = g(x0, y0 + 1) * (1 - tx) + g(x0 + 1, y0 + 1) * tx
    return a * (1 - ty) + b * ty


def ramp(v, cols):
    return cols[min(len(cols) - 1, int(v * len(cols)))]


LUM = {0: 0, 14: 0, 13: 1, 4: 1, 11: 1, 7: 2, 12: 2, 2: 2, 3: 3, 10: 3, 6: 4, 1: 4, 8: 4, 5: 5, 9: 5, 15: 6}


def dead_tree(px, N, cx, cy, trunk, light, dark, s, leaves=None):
    """a leafless tree: a forked trunk with crooked branches and a shadow at its foot"""
    hgt = N * 9 // 16
    def put(x, y, c):
        if 0 <= x < N and 0 <= y < N: px[y][x] = c
    for dx in (-1, 0, 1, 2):
        put(cx + dx, cy + 1, dark)
    x = cx
    for k in range(hgt):
        y = cy - k
        put(x, y, trunk); put(x + 1, y, dark if k < hgt - 2 else trunk)
        if k == 1: put(x - 1, y, trunk)
        if h(cx, k, s) < 0.18 and k < hgt - 3: x += 1 if h(k, cy, s) < 0.5 else -1
    top = cy - hgt + 1
    for side in (-1, 1):                       # main branches, then twigs
        bx, by = x, top + 1 + int(h(side, cx, s) * 3)
        for k in range(N // 5 + 1):
            bx += side; by -= 1 if k % 2 == 0 else 0
            put(bx, by, light if side < 0 else trunk)
            if k == 1: put(bx + side, by + 1, trunk)
        put(bx + side, by - 1, light)
        if leaves is not None and h(bx, by, s) < 0.7:
            put(bx, by - 1, leaves); put(bx + side, by, leaves)
    put(x, top - 1, light); put(x - 1, top - 2, trunk)


def crack(px, N, s, glow, core, mask, n=2):
    """glowing fissures wandering over a rock face"""
    for j in range(n):
        x, y = int(h(j, 1, s) * N), int(h(j, 2, s) * N)
        for k in range(N):
            if 0 <= x < N and 0 <= y < N and mask(x, y):
                px[y][x] = core if k % 3 == 1 else glow
            r = h(j, k, s)
            x += 1 if r < 0.45 else -1 if r < 0.6 else 0
            y += 1 if h(k, j, s) < 0.55 else 0


def sky_tile(kind, m, N):
    """open air (terrain highmnt = impassable on foot, cost 1 for flyers): flat sky with small puffs that never touch the
    tile edge, so any two sky tiles join without a seam.  m == 25 is instead the underside of an island (rock face with a
    jagged edge, sky showing below it) - it is placed under the southern shore of every island."""
    import random
    rnd = random.Random(m * 131 + N)
    ash = kind == 'skyash'
    deep = m in (30, 31, 32, 36, 37)                     # the lower sky: darker, with soft lavender clouds far below
    base = (4 if deep else 0) if ash else (11 if deep else 10)
    out = [[base] * N for _ in range(N)]
    if m == 25:
        rock = [13, 12, 4, 0] if ash else [2, 12, 4, 13]
        edge = [int(N * (0.55 + 0.3 * h(x, 0, 41) * (1 if (x // 3) % 2 else 0.5))) for x in range(N)]
        for x in range(N):
            for y in range(N):
                if y < edge[x]:
                    v = vn(x, y, N, 4, 17)
                    o = rock[0] if v < 0.4 else rock[1] if v < 0.7 else rock[2]
                    if y >= edge[x] - 2: o = rock[3] if (x + y) % 3 else rock[2]
                    if y < 2: o = 7 if not ash else 12            # a lip of turf / slag where the island begins
                    out[y][x] = o
        if ash:
            for _ in range(3):
                x, y = rnd.randrange(N), rnd.randrange(N // 2)
                if out[y][x] in (13, 12): out[y][x] = 3
        return out
    top, under, shade = ((3, 13, 13) if deep else (12, 13, 13)) if ash else ((8, 10, 10) if deep else (15, 5, 8))
    for _ in range(0 if m in (28, 30, 36) else rnd.choice((0, 1, 1))):
        w = rnd.randint(N // 4, N // 2); hh = max(2, w // 3)
        cx = rnd.randint(w // 2 + 2, N - w // 2 - 3); cy = rnd.randint(hh + 2, N - hh - 3)
        cells = set()
        for k in range(3):
            ex, ey = cx + (k - 1) * w // 3, cy - (k % 2)
            for yy in range(N):
                for xx in range(N):
                    if ((xx - ex) / (w / 2.6)) ** 2 + ((yy - ey) / (hh / 1.1 + 0.5)) ** 2 <= 1: cells.add((xx, yy))
        for (xx, yy) in cells:
            if 1 <= xx < N - 1 and 1 <= yy < N - 1:
                low = (xx, yy + 1) not in cells
                out[yy][xx] = under if low else top
                if low and (xx, yy - 1) in cells and (xx + yy) % 2 == 0 and not ash: out[yy][xx] = shade
    if ash:
        for _ in range(N // 3):
            x, y = rnd.randrange(1, N - 1), rnd.randrange(1, N - 1)
            if out[y][x] == base: out[y][x] = rnd.choice((3, 3, 9)) if deep else rnd.choice((13, 13, 3))
    return out


def ledge_tile(kind, m, N):
    """a walkable rocky ledge at the rim of an island (terrain forest/hills: foot cost 2)"""
    ash = kind == 'skyash'
    out = [[0] * N for _ in range(N)]
    for y in range(N):
        for x in range(N):
            v = 0.5 * vn(x, y, N, 6, 5 + m) + 0.5 * vn(x, y, N, 3, 9 + m)
            if ash: o = 13 if v < 0.4 else 12 if v < 0.75 else 5
            else: o = 12 if v < 0.35 else 2 if v < 0.65 else 5
            if h(x, y, 77 + m) > 0.93: o = 7 if not ash else 3
            out[y][x] = o
    return out


ART = ('snow', 'desert', 'ember', 'harbour', 'crystal', 'marble', 'chaos', 'stone', 'cinder', 'deadwood', 'crypt', 'autumn', 'summer')     # themes painted by their own module <theme>_art.py, own palette


def paint(theme, m, t, px, N):
    """repaint meta tile m (terrain t) given as rows of palette indices; returns new rows"""
    import terrain_new
    if theme in ART:
        import importlib
        return importlib.import_module(theme + '_art').paint(m, t, px, N)
    if theme in terrain_new.PAINTERS: return terrain_new.PAINTERS[theme](m, t, px, N)
    sky_kind = None
    if theme in ('sky', 'skyash'):
        sky_kind = theme
        if t == 5: return sky_tile(theme, m, N)
        if t == 4: return ledge_tile(theme, m, N)
        theme = 'ash' if theme == 'skyash' else 'skyland'
    s = m * 31 + N
    src = [row[:] for row in px]
    out = [row[:] for row in px]
    for y in range(N):
        for x in range(N):
            c = src[y][x]; L = LUM.get(c, 3)
            n1, n2, r = vn(x, y, N, 6, 7), vn(x, y, N, 3, 11), h(x, y, 99)
            wet = c in WATER or (c == 15 and t in (6, 7, 11))
            if theme == 'ash':
                if wet:                                   # lava: crusted, flowing, white-hot seams
                    v = 0.6 * vn(x + y // 2, y, N, 8, 5) + 0.4 * n2
                    o = 4 if v < 0.28 else 3 if v < 0.62 else 9 if v < 0.9 else 15
                    if c == 15: o = 9
                elif c in GREEN or (t in (2, 1) and c in EARTH):   # ash fields
                    o = 13 if n2 < 0.22 else 12 if n1 < 0.62 else 5
                    if r < 0.012: o = 3
                    elif r > 0.995: o = 9
                elif t == 3 and c in EARTH:               # cinder road
                    o = 2 if n2 < 0.55 else 4 if n2 < 0.8 else 13
                    if r < 0.05: o = 12
                elif t in (5, 9) and c in STONE | {15}:  # basalt crags
                    o = [0, 13, 13, 12, 12, 12, 5][L] if L else 0
                elif t == 4 and c in EARTH:               # slag and ash dunes
                    o = [0, 13, 12, 12, 12, 5, 5][L]
                    if n2 > 0.86 and L >= 3: o = 1
                elif t == 11 and c in EARTH:              # scorched planks
                    o = {9: 1, 1: 2, 3: 2, 2: 4, 4: 13}[c]
                elif c in GREEN:
                    o = 13 if L < 3 else 12
                else:
                    o = c
            elif theme in ('snow', 'autumn', 'desert'):
                o = c
                water = t in (6, 7) or (t == 11 and wet)
                rock = t in (5, 9) and (c in STONE | WATER | {15})
                if theme == 'snow':
                    if water:                                 # frozen water: ice blue with white cracks, dark deep
                        if c == 15 or c == 5: o = 15
                        elif t == 7: o = 11 if c == 11 else 10
                        else: o = 10 if c == 11 else 5
                        if o != 15 and r > 0.97: o = 15
                    elif rock:                                # snow-capped crags
                        o = [0, 13, 12, 12, 5, 15, 15][L]
                        if c in (10, 11): o = 12 if c == 11 else 5
                    elif c in GREEN and t == 1:               # firs: dark needles, snow on the light side
                        o = 7 if c == 7 else 15
                    elif t == 4 and c in EARTH:               # frosted ledges
                        o = [0, 13, 12, 12, 5, 15, 15][L]
                    elif t == 3 and c in EARTH:               # trodden road: grey slush
                        o = 12 if c in (2, 4) else 5
                    elif c in GREEN or (t == 2 and c in EARTH):   # snowfield: white, faint blue-grey hollows
                        o = 15
                        if r > 0.975: o = 5
                        elif r < 0.01: o = 10
                elif theme == 'autumn':
                    if c in GREEN and t == 1:                 # russet and golden crowns
                        gold = h(m, 0, 5) > 0.45
                        o = (2 if gold else 3) if c == 7 else (9 if gold else 1) if n2 < 0.8 else 9
                        if c == 7 and not gold and n2 > 0.8: o = 4
                    elif t == 3 and c in EARTH:               # leaf-strewn track
                        o = c if r > 0.06 else 3
                    elif t == 4 and c in EARTH:               # bracken slopes
                        o = {9: 9, 1: 9, 3: 3, 2: 3, 4: 4}[c]
                    elif c in GREEN or (t == 2 and c in EARTH):   # ochre grass, scattered leaves
                        o = 1 if c in (6, 7) else 2 if c in (4, 2) else c
                        if r > 0.97: o = 3 if r > 0.985 else 9
                        elif r < 0.02: o = 9
                elif theme == 'desert':
                    if water:
                        o = c
                    elif rock:                                # red canyon walls
                        o = [0, 4, 4, 3, 3, 2, 1][L]
                        if c in (10, 11): o = 4 if c == 11 else 3
                    elif c in GREEN and t == 1:               # dry scrub, olive-brown
                        o = 2 if c == 7 else 9
                    elif t == 1 and c in (0, 14):             # scrub outlines: soft brown, not black
                        o = 4
                    elif t == 4 and c in EARTH:               # sandstone terraces
                        o = {9: 1, 1: 1, 3: 2, 2: 3, 4: 4}[c]
                    elif t == 3 and c in EARTH:               # caravan road: packed brown
                        o = 2 if c in (1, 9) else 4
                    elif c in GREEN or (t == 2 and c in EARTH):   # sand with ripples
                        o = 9 if c in (7, 4, 2) else 1
                        if r > 0.985: o = 2
                    elif t in (8, 13) and c in STONE:
                        o = {5: 1, 12: 2, 13: 4}[c]
            elif theme == 'skyland':
                if wet and t == 11: o = 10                # what was water under a bridge is open sky
                elif c in STONE and t in (8, 9, 13): o = {5: 15, 12: 5, 13: 12}.get(c, c)    # marble
                elif c in (8, 10, 11) and t in (8, 9, 13): o = 5    # blue shading of the stone -> light grey
                else: o = c
            elif theme == 'bog':
                if wet:                                   # black still water with scum and pale glints
                    v = 0.5 * n1 + 0.5 * n2
                    o = 13 if v < 0.35 else 11 if v < 0.8 else 7
                    if c == 15 or r > 0.992: o = 8
                elif c in GREEN or (t == 2 and c in EARTH):   # moss and mud
                    v = 0.65 * n1 + 0.35 * n2
                    o = 4 if v < 0.25 else 7 if v < 0.62 else 2 if v < 0.8 else 13
                    if r > 0.985: o = 6
                elif t == 3 and c in EARTH:               # muddy track with puddles
                    o = 2 if n2 < 0.6 else 4
                    if n1 > 0.82: o = 11
                elif t == 4 and c in EARTH:               # peat hummocks
                    o = [0, 4, 4, 2, 2, 1, 1][L]
                    if n2 > 0.8: o = 7
                elif t in (5, 9) and c in STONE | {15}:  # wet crags with lichen
                    o = [0, 13, 13, 12, 12, 5, 5][L]
                    if L >= 4 and n2 > 0.7: o = 7
                else:
                    o = c
            elif theme == 'petrify':
                if wet:                                   # still dark water among the stones
                    o = 11 if n1 < 0.7 else 13
                    if c == 15 or r > 0.99: o = 8
                elif c in GREEN or (t == 2 and c in EARTH):   # petrified ground: dust over flagstones
                    gx, gy = (x + (4 if (y // 4) % 2 else 0)) % N, y
                    o = 13 if gy % 4 == 3 or gx % 8 == 7 else (5 if n2 > 0.66 else 12)
                    if r < 0.02: o = 13
                elif c in EARTH:                          # stone instead of timber and thatch
                    o = [0, 13, 12, 12, 5, 5, 15][L]
                    if t == 9 and h(x // 3, y // 2, s) > 0.93: o = 13
                else:
                    o = c
            elif theme == 'chaos':
                if c in {8, 10, 11}:                      # carpets and banners: blood red
                    o = {8: 3, 10: 3, 11: 4}[c]
                    if n2 > 0.85: o = 9
                elif c in EARTH:                          # wood becomes black iron
                    o = [0, 13, 13, 12, 12, 5, 5][L]
                elif t in (10, 12) and c in STONE:        # floors: black flags veined with red
                    o = 13 if n1 < 0.55 else 12
                    if (x + (N // 2 if (y // (N // 2)) % 2 else 0)) % (N // 2) == 0 or y % (N // 2) == 0: o = 0
                elif c in STONE:
                    o = {5: 12, 12: 13, 13: 0}[c]
                else:
                    o = c
            out[y][x] = o
    # new objects on top
    if theme in ('ash', 'bog') and t == 1:
        trunk, light, dark = (13, 12, 0) if theme == 'ash' else (12, 5, 13)
        for (fx, fy) in ((0.3, 0.55), (0.72, 0.85), (0.8, 0.35)) if N == 16 else ((0.22, 0.5), (0.55, 0.9), (0.8, 0.45)):
            dead_tree(out, N, int(fx * N), int(fy * N), trunk, light, dark, s + int(fx * 10), 7 if theme == 'bog' else None)
    if theme == 'ash' and t in (5, 9):
        crack(out, N, s, 3, 9, lambda x, y: out[y][x] in (13, 12, 0) and src[y][x] in STONE, n=2 if N == 16 else 3)
    if theme == 'chaos' and t in (10, 12):
        crack(out, N, s, 4, 3, lambda x, y: out[y][x] in (13, 12), n=1)
    if theme == 'petrify' and t == 9:
        crack(out, N, s, 13, 13, lambda x, y: out[y][x] in (12, 5), n=1)
    return out


def tiles_to_meta(G, m, N):
    k = N // 8; px = [[0] * N for _ in range(N)]
    for s in range(k * k):
        tp = gfx.tile_px(G, m * k * k + s); tx, ty = (s % k) * 8, (s // k) * 8
        for i, c in enumerate(tp): px[ty + i // 8][tx + i % 8] = c
    return px


def meta_to_tiles(px, N):
    k = N // 8; out = bytearray()
    for s in range(k * k):
        tx, ty = (s % k) * 8, (s // k) * 8
        for yy in range(8):
            for xx in range(0, 8, 2):
                out.append(px[ty + yy][tx + xx] << 4 | px[ty + yy][tx + xx + 1])
    return bytes(out)


def entry(rom, tid):
    a = TABLE
    while rom.o16(a) != tid: a += 18
    return a


def pixel_source(theme):
    """{slot: slot whose original pixels it is painted over} (ember's lava shores sit on rock)"""
    if theme not in ART: return {}
    import importlib
    return getattr(importlib.import_module(theme + '_art'), 'PXSRC', {})


def themed(rom, theme, src):
    """-> {(half, N): 4bpp tile bytes} for a new tileset painted from source tileset src"""
    e = entry(rom, src)
    terr = rom.orig[rom.o32(e + 10):rom.o32(e + 10) + 50]
    res = {(0, 16): rom.o16(e + 2), (1, 16): rom.o16(e + 4), (0, 24): rom.o16(e + 6), (1, 24): rom.o16(e + 8)}
    out = {}
    pxsrc = pixel_source(theme)
    for (half, N), rid in res.items():
        data = bytearray()
        for m in range(25):
            mm = half * 25 + m; sm = pxsrc.get(mm, mm)          # a few themes draw some slots over another tile
            G = gfx.decode_res(res[(sm // 25, N)])
            data += meta_to_tiles(paint(theme, mm, terr[mm], tiles_to_meta(G, sm % 25, N), N), N)
        out[(half, N)] = bytes(data)
    return out


def apply(b):
    """add the new tilesets (ids 10..13) to the ROM; scenarios pick them through mapsP2.THEME"""
    from gfxenc import encode2
    r = b.rom
    ents = [bytes(r.orig[TABLE + 18 * k:TABLE + 18 * k + 18]) for k in range(ORIG_N)]
    for tid, (theme, src) in sorted(THEMES.items()):
        e = entry(r, src)
        art = themed(r, theme, src)
        ids = [b.RES.add(encode2(art[key])) for key in ((0, 16), (1, 16), (0, 24), (1, 24))]
        ents.append(struct.pack('>5H', tid, *ids) + bytes(r.orig[e + 10:e + 18]))
    a = r.add(b''.join(ents))
    r.repoint([0x8C6C], TABLE, a, 'tileset table')
