"""Catalogue of designed structures for map sketches (Part I and II). Every builder draws into a mapgen.Sketch with
terrain classes (+ a few fixed prop tiles) and returns a dict of key points, so the map designer can link roads:

    from structures import castle, village, farmstead, watchpost, chapel, mill, camp, graveyard
    k = castle(m, 6, 4, 28, 24, gate='s', state='intact', seed=3)      # -> {'gate': (x, y), 'keep': (x, y), ...}
    m.path('road', [k['gate'], (16, 31)], 2)

Rules for using it (see .claude/skills/map-review): a structure is *designed*, not a rectangle - towers, a gatehouse, a
moat with a bridge, a courtyard with buildings, a keep with a hall; a village has a street, a square, houses of different
sizes with yards and fences, a well or pond. `state='ruined'` knocks holes, drops towers to rubble and burns roofs.
No pieces of the original maps are copied: only tile CLASSES plus the prop tiles of PROPS below, which are single
tiles of the tileset (fence posts, torches, throne, carpet...), so maps stay "brand new".

PROPS[tileset][name] = tile id; verified on the atlases in out/review/maps/atlas (python saga/mapcheck.py atlas).
"""
import random

PROPS = {
    1: dict(torch=37, pillar=49, carpet=41, throne=48, banner=26, well=31, yard=39, hall=29,
            cw_h=40, cw_v=30, cw_c=42, kw_h=43, kw_v=33, kw_ct=28, kw_cb=38, stair=44, rub1=27, rub2=32),   # castle tileset
    2: dict(fence_c=34, fence_h=44, fence_v=39, bed=48, bed2=29,                 # village tileset (wooden houses)
            house_c=36, house_h=41, house_v=31, floor=47, door=46),
    3: dict(fort_c=40, fort_cb=41, fort_h=46, fort_v=45, fort_floor=43, rubble=38)   # outdoor tileset: stone fort blocks
    # (as in the originals: 40 top corner post, 41 bottom corner, 46 wall along, 45 wall down, 43 floor)
}


# ------------------------------------------------------------------ small helpers
def _r(seed): return random.Random(seed * 7919 + 13)


def rect(m, c, x0, y0, x1, y1): m.fill(c, x0, y0, x1, y1)


def ring(m, c, x0, y0, x1, y1):
    m.fill(c, x0, y0, x1, y0); m.fill(c, x0, y1, x1, y1); m.fill(c, x0, y0, x0, y1); m.fill(c, x1, y0, x1, y1)


def prop(m, ts, name, x, y):
    """a fixed single tile (only when the tileset has that prop; otherwise nothing)"""
    t = PROPS.get(ts, {}).get(name)
    if t is not None and 0 <= x < m.W and 0 <= y < m.H:
        m.fixed[(x, y)] = t; m.cls[y][x] = 'any'


def fence(m, ts, x0, y0, x1, y1, gap=None):
    """a fenced yard with a gate gap (x, y); falls back to the 'wall' class where the tileset has no fence tiles"""
    P = PROPS.get(ts, {})
    if 'fence_c' not in P:
        ring(m, 'wall', x0, y0, x1, y1)
        if gap: m.cls[gap[1]][gap[0]] = 'plain'
        return
    for x in range(x0 + 1, x1): prop(m, ts, 'fence_h', x, y0); prop(m, ts, 'fence_h', x, y1)
    for y in range(y0 + 1, y1): prop(m, ts, 'fence_v', x0, y); prop(m, ts, 'fence_v', x1, y)
    for (x, y) in ((x0, y0), (x1, y0), (x0, y1), (x1, y1)): prop(m, ts, 'fence_c', x, y)
    if gap:
        m.fixed.pop(gap, None); m.cls[gap[1]][gap[0]] = 'road'


def _door(m, side, x0, y0, x1, y1, c='pave'):
    cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
    p = {'s': (cx, y1), 'n': (cx, y0), 'w': (x0, cy), 'e': (x1, cy)}[side]
    m.fill(c, p[0], p[1], p[0], p[1])
    return p


# ------------------------------------------------------------------ village houses
def house(m, x0, y0, x1, y1, door='s', rooms=True, interior='pave', wall='wall', ts=0, seed=0):
    """a house: wall ring, one door, a partition into 2 rooms when big enough (as the originals' L-shaped houses).
    With ts=2 it is built from the tileset's own log-wall tiles (corner posts, beams, beds) like the originals."""
    w, h = x1 - x0 + 1, y1 - y0 + 1
    if ts == 2:
        rnd = _r(seed + x0 * 31 + y0)
        P = PROPS[2]
        for x in range(x0 + 1, x1):
            prop(m, ts, 'house_h', x, y0); prop(m, ts, 'house_h', x, y1)
        for y in range(y0 + 1, y1):
            prop(m, ts, 'house_v', x0, y); prop(m, ts, 'house_v', x1, y)
        for (x, y) in ((x0, y0), (x1, y0), (x0, y1), (x1, y1)): prop(m, ts, 'house_c', x, y)
        for y in range(y0 + 1, y1):
            for x in range(x0 + 1, x1): prop(m, ts, 'floor', x, y)
        for _ in range(max(1, (w * h) // 9)):                      # beds and a hearth along the side walls
            y = rnd.randint(y0 + 1, y1 - 1); x = rnd.choice((x0 + 1, x1 - 1))
            prop(m, ts, rnd.choice(('bed', 'bed2')), x, y)
        cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
        if rooms and w >= 7 and h >= 5:
            px = x0 + w // 2
            if px == cx: px = cx + 1 if cx + 1 < x1 - 1 else cx - 1     # the partition must not stand under the door
            for y in range(y0 + 1, y1 - 1): prop(m, ts, 'house_v', px, y)
        cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
        p = {'s': (cx, y1), 'n': (cx, y0)}.get(door, (cx, y1))
        prop(m, ts, 'door', *p)
        for dx in (-1, 1):                                          # the originals hang a door between two posts
            if x0 + 1 < p[0] + dx < x1 - 1: prop(m, ts, 'house_c', p[0] + dx, p[1])   # (not against a corner post)
        return p
    ring(m, wall, x0, y0, x1, y1); rect(m, interior, x0 + 1, y0 + 1, x1 - 1, y1 - 1)
    if rooms and w >= 6 and h >= 4:
        px = x0 + w // 2
        rect(m, wall, px, y0 + 1, px, y1 - 2)                    # a partition with an opening at the bottom
    if rooms and h >= 7 and w >= 4:
        py = y0 + h // 2
        rect(m, wall, x0 + 1, py, x1 - 2, py)
    return _door(m, door, x0, y0, x1, y1, interior)


def village(m, x0, y0, x1, y1, seed=0, ts=2, houses=7, wall='wall', interior='pave', ring_fence=True, pond=True, square=True):
    """a walled-by-fence village: one main street (E-W), side lanes, a square with a well/pond, houses of different
    size with yards. Returns {'street': [(x0, y), (x1, y)], 'houses': [...], 'square': (x, y)}"""
    rnd = _r(seed)
    W, H = x1 - x0 + 1, y1 - y0 + 1
    sy = y0 + H // 2 + rnd.choice((-1, 0, 1))                        # main street row
    m.fill('plain', x0, y0, x1, y1)
    m.fill('road', x0 - 3, sy, x1 + 3, sy + 1)                       # the street leaves the village on both sides
    sx = x0 + W // 2 + rnd.randint(-3, 3)
    if square:
        m.fill('road', sx - 2, sy - 2, sx + 2, sy + 3)               # the square
        if pond: m.fill('shallow', sx, sy - 1, sx + 1, sy)          # a well-pond in the middle of the square
    lane = x0 + max(5, W // 4)
    m.fill('road', lane, y0 + 2, lane, y1 - 2)                       # a side lane
    if W > 22: m.fill('road', x1 - max(5, W // 4), y0 + 2, x1 - max(5, W // 4), y1 - 2)
    if ring_fence:
        fence(m, ts, x0, y0, x1, y1, gap=None)
        for gx in (x0, x1): m.fixed.pop((gx, sy), None); m.fixed.pop((gx, sy + 1), None)
        m.fill('road', x0, sy, x0, sy + 1); m.fill('road', x1, sy, x1, sy + 1)
    placed, tries = [], 0
    sizes = [(6, 5), (5, 4), (7, 5), (4, 4), (8, 6), (5, 5), (6, 4)]
    while len(placed) < houses and tries < 300:
        tries += 1
        w, h = rnd.choice(sizes)
        north = rnd.random() < 0.5
        if x1 - w - 1 < x0 + 2: continue
        x = rnd.randint(x0 + 2, x1 - w - 1)
        lo, hi = (y0 + 2, sy - h - 2) if north else (sy + 4, y1 - h - 1)
        if hi < lo: continue
        y = rnd.randint(lo, hi)
        box = (x - 1, y - 1, x + w, y + h)
        if any(not (box[2] < b[0] - 1 or box[0] > b[2] + 1 or box[3] < b[1] - 1 or box[1] > b[3] + 1) for b in placed): continue
        if abs((x + w // 2) - lane) < 2 or abs(x + w // 2 - sx) < 4 and abs(y - sy) < 6: continue
        placed.append((x, y, x + w - 1, y + h - 1))
        house(m, x, y, x + w - 1, y + h - 1, 's' if north else 'n', interior=interior, wall=wall, ts=ts, seed=seed)
        gate = (x + w // 2, y + h) if north else (x + w // 2, y - 1)
        m.path('road', [gate, (gate[0], sy if north else sy + 1)], 1, wobble=0) if 0 <= gate[1] < m.H else None
    return dict(street=[(x0 - 3, sy), (x1 + 3, sy)], houses=placed, square=(sx, sy))


def farmstead(m, x, y, seed=0, ts=2, wall='wall', interior='pave'):
    """a farm: a house, a barn, a fenced yard with a gate, a field of meadow rows. Origin = yard's top-left; 16x12."""
    rnd = _r(seed)
    fence(m, ts, x, y, x + 15, y + 11, gap=(x + 7, y + 11))
    m.fill('plain', x + 1, y + 1, x + 14, y + 10)
    house(m, x + 2, y + 2, x + 7, y + 6, 's', interior=interior, wall=wall, ts=ts, seed=seed)
    house(m, x + 9, y + 2, x + 13, y + 5, 's', rooms=False, interior=interior, wall=wall, ts=ts, seed=seed + 1)   # the barn
    m.fill('meadow', x + 2, y + 8, x + 13, y + 9)
    m.fill('road', x + 7, y + 7, x + 7, y + 11)
    return dict(gate=(x + 7, y + 11))


def chapel(m, x, y, seed=0, ts=2):
    """a chapel (village tileset): a log nave with a small apse and a bell tower, door to the south. 10x11"""
    house(m, x, y + 3, x + 6, y + 10, 's', rooms=False, ts=ts, seed=seed)         # nave
    house(m, x + 2, y, x + 4, y + 3, 's', rooms=False, ts=ts, seed=seed + 1)       # apse
    house(m, x + 7, y + 7, x + 9, y + 10, 's', rooms=False, ts=ts, seed=seed + 2)   # bell tower
    return dict(door=(x + 3, y + 10))


def graveyard(m, x0, y0, x1, y1, ts=2, seed=0):
    rnd = _r(seed)
    fence(m, ts, x0, y0, x1, y1, gap=((x0 + x1) // 2, y1))
    m.fill('plain', x0 + 1, y0 + 1, x1 - 1, y1 - 1)
    for _ in range((x1 - x0) * (y1 - y0) // 5):
        m.cls[rnd.randint(y0 + 1, y1 - 1)][rnd.randint(x0 + 1, x1 - 1)] = 'rubble'              # headstones


def mill(m, x, y, seed=0, wall='wall', interior='pave', ts=0):
    """a watermill: a house on a bank, a stream with a weir and a ford below it. 14x9"""
    m.fill('water', x, y + 5, x + 13, y + 7)
    house(m, x + 4, y, x + 9, y + 5, 's', rooms=False, interior=interior, wall=wall, ts=ts, seed=seed)
    m.fill('shallow', x + 11, y + 5, x + 12, y + 7)
    m.fill('road', x + 6, y + 6, x + 6, y + 8)
    m.fill('bridge', x + 6, y + 5, x + 6, y + 7) if False else None
    return dict(door=(x + 6, y + 5))


def camp(m, cx, cy, seed=0, r=5):
    """a camp / clearing: trampled ground, a fire ring, tents as small rubble/wall squares, a palisade piece"""
    rnd = _r(seed)
    m.blob('plain', cx, cy, r, seed=seed)
    for i in range(4):
        tx, ty = cx + rnd.randint(-r + 2, r - 2), cy + rnd.randint(-r + 2, r - 2)
        m.fill('rubble', tx, ty, tx + 1, ty)
    m.fill('road', cx - 1, cy, cx, cy)


# ------------------------------------------------------------------ fortifications
def watchpost(m, x, y, seed=0, state='intact', ts=3):
    """a small fort / watchtower: 7x6 stone box (outdoor tileset: its own fort blocks), corner turrets, a gate to the south;
    ruined: blocks missing, rubble inside. Other tilesets: classes."""
    rnd = _r(seed)
    P = PROPS.get(ts, {})
    if 'fort_c' not in P:
        ring(m, 'fort', x, y, x + 6, y + 5); rect(m, 'floor', x + 1, y + 1, x + 5, y + 4); m.fill('floor', x + 3, y + 5, x + 3, y + 5)
        return dict(gate=(x + 3, y + 6))
    for yy in range(y, y + 6):
        for xx in range(x, x + 7):
            cx, cy = xx in (x, x + 6), yy in (y, y + 5)
            if cx and cy: prop(m, ts, 'fort_c' if yy == y else 'fort_cb', xx, yy)
            elif cy: prop(m, ts, 'fort_h', xx, yy)
            elif cx: prop(m, ts, 'fort_v', xx, yy)
            else: prop(m, ts, 'fort_floor', xx, yy)
    m.fixed.pop((x + 3, y + 5), None); prop(m, ts, 'fort_floor', x + 3, y + 5)
    if state == 'ruined':
        for _ in range(7):
            xx, yy = rnd.choice([(x + i, y) for i in range(7)] + [(x + i, y + 5) for i in range(7)] + [(x, y + j) for j in range(6)])
            if (xx, yy) != (x + 3, y + 5): prop(m, ts, 'rubble', xx, yy)
    return dict(gate=(x + 3, y + 6))


def _box(m, ts, x0, y0, x1, y1, kind='keep', door=None):
    """a wall box from the tileset's own wall tiles (castle tileset 1): 'curtain' = outer wall (beam 40, side 30,
    post 42), 'keep' = inner building (cap 43, side 33, blue corner blocks 28 top / 38 bottom). Other tilesets: classes."""
    if ts != 1:
        ring(m, 'fort', x0, y0, x1, y1); rect(m, 'floor', x0 + 1, y0 + 1, x1 - 1, y1 - 1); return
    h, v, ct, cb = ('cw_h', 'cw_v', 'cw_c', 'cw_c') if kind == 'curtain' else ('kw_h', 'kw_v', 'kw_ct', 'kw_cb')
    for x in range(x0 + 1, x1): prop(m, ts, h, x, y0); prop(m, ts, h, x, y1)
    for y in range(y0 + 1, y1): prop(m, ts, v, x0, y); prop(m, ts, v, x1, y)
    prop(m, ts, ct, x0, y0); prop(m, ts, ct, x1, y0); prop(m, ts, cb, x0, y1); prop(m, ts, cb, x1, y1)
    if kind == 'curtain':                                                    # buttress posts every 4th cell of the beams
        for x in range(x0 + 4, x1 - 1, 4): prop(m, ts, 'cw_c', x, y0); prop(m, ts, 'cw_c', x, y1)
        for y in range(y0 + 4, y1 - 1, 4): prop(m, ts, 'cw_c', x0, y); prop(m, ts, 'cw_c', x1, y)


def _fill(m, ts, x0, y0, x1, y1, name):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1): m.fixed.pop((x, y), None); prop(m, ts, name, x, y)
    if ts != 1: rect(m, 'floor', x0, y0, x1, y1)


def castle(m, x0, y0, x1, y1, gate='s', moat=2, state='intact', seed=0, ts=1, keep=True, yard=True, bridge=True):
    """a castle: moat + drawbridge, a curtain wall with four corner towers and a gatehouse, a courtyard with two
    barracks/stables and a well, an inner keep with a throne hall (carpet, banners, torches).
    state: 'intact' | 'ruined' (holes in the wall, a fallen tower, rubble) | 'burned' (ruined + burnt barracks).
    Needs >= 20x18 cells.  Returns {'gate': (x, y) outside the bridge, 'keep': (x, y), 'yard': (x, y)}.
    Gate sides 's' / 'n' only (the keep stands opposite)."""
    rnd = _r(seed)
    W, H = x1 - x0 + 1, y1 - y0 + 1
    assert W >= 20 and H >= 18 and gate in 'sn', 'castle needs >= 20x18, gate s or n'
    if moat: m.fill('water', x0 - moat, y0 - moat, x1 + moat, y1 + moat)
    ring(m, 'fort', x0, y0, x1, y1); rect(m, 'floor', x0 + 1, y0 + 1, x1 - 1, y1 - 1)
    _fill(m, ts, x0 + 1, y0 + 1, x1 - 1, y1 - 1, 'yard')
    _box(m, ts, x0, y0, x1, y1, 'curtain')
    cx = (x0 + x1) // 2
    sgn = 1 if gate == 's' else -1
    gy0, gy1 = (y1 - 3, y1) if gate == 's' else (y0, y0 + 3)
    # corner towers: 4x4 keep-style boxes with a pillar inside
    corners = ((x0, y0), (x1 - 3, y0), (x0, y1 - 3), (x1 - 3, y1 - 3))
    for (tx, ty) in corners:
        _box(m, ts, tx, ty, tx + 3, ty + 3, 'keep'); _fill(m, ts, tx + 1, ty + 1, tx + 2, ty + 2, 'hall')
        prop(m, ts, 'pillar', tx + 1, ty + 1 if ty == y0 else ty + 2)
    # gatehouse: a 6x4 box in the wall, a 2-wide passage, torches either side
    _box(m, ts, cx - 3, gy0, cx + 2, gy1, 'keep'); _fill(m, ts, cx - 2, gy0 + 1, cx + 1, gy1 - 1, 'hall')
    _fill(m, ts, cx - 1, gy0, cx, gy1, 'yard')
    prop(m, ts, 'torch', cx - 2, gy0 + 1 if gate == 's' else gy1 - 1); prop(m, ts, 'torch', cx + 1, gy0 + 1 if gate == 's' else gy1 - 1)
    by0, by1 = (y1 + 1, y1 + moat) if gate == 's' else (y0 - moat, y0 - 1)
    if moat and bridge: m.fill('bridge', cx - 1, by0, cx, by1)
    out = (cx - 1, y1 + moat + 1) if gate == 's' else (cx - 1, y0 - moat - 1)
    info = dict(gate=out)
    # inner keep opposite the gate
    ky0 = y0 + 3 if gate == 's' else y1 - 12
    if keep:
        kw = min(13, W - 12) | 1
        kx = cx - kw // 2
        _box(m, ts, kx, ky0, kx + kw - 1, ky0 + 8, 'keep'); _fill(m, ts, kx + 1, ky0 + 1, kx + kw - 2, ky0 + 7, 'hall')
        for yy in range(ky0 + 2, ky0 + 8): prop(m, ts, 'carpet', cx, yy)
        prop(m, ts, 'throne', cx, ky0 + 1)
        for dx in (-2, 2): prop(m, ts, 'banner', cx + dx, ky0 + 1)
        for dx in (-3, 3): prop(m, ts, 'torch', cx + dx, ky0 + 3)
        for dx in (-4, 4): prop(m, ts, 'pillar', cx + dx, ky0 + 5)
        prop(m, ts, 'stair', cx, ky0 + 8)                                  # the keep door with steps
        m.fixed.pop((cx + 1, ky0 + 8), None); prop(m, ts, 'stair', cx + 1, ky0 + 8) if False else None
        info['keep'] = (cx, ky0 + 4)
    if yard:                                                                   # two barracks / stables and a well
        by = (y0 + 13) if gate == 's' else (y1 - 20)
        for bx in (x0 + 3, x1 - 8):
            _box(m, ts, bx, by, bx + 5, by + 4, 'keep'); _fill(m, ts, bx + 1, by + 1, bx + 4, by + 3, 'hall')
            prop(m, ts, 'stair', bx + 2, by + 4 if gate == 's' else by)
        prop(m, ts, 'well', cx - 5, by + 2); prop(m, ts, 'well', cx + 4, by + 2) if False else None
        info['yard'] = (cx, by + 2)
    if state in ('ruined', 'burned'):
        for _ in range(int(W * H / 12)):                                       # breaches and fallen stones in the curtain
            side = rnd.choice('nsew')
            xx, yy = {'n': (rnd.randint(x0, x1), y0), 's': (rnd.randint(x0, x1), y1),
                      'w': (x0, rnd.randint(y0, y1)), 'e': (x1, rnd.randint(y0, y1))}[side]
            if abs(xx - cx) > 2 or side in 'ew':
                m.fixed.pop((xx, yy), None); m.cls[yy][xx] = 'rubble'
                prop(m, ts, rnd.choice(('rub1', 'rub2')), xx, yy)
        tx, ty = corners[rnd.randrange(4)]
        for yy in range(ty, ty + 4):
            for xx in range(tx, tx + 4):
                if rnd.random() < 0.8: m.fixed.pop((xx, yy), None); prop(m, ts, rnd.choice(('rub1', 'rub2')), xx, yy)
        if state == 'burned':
            for xx in range(x0 + 3, x0 + 8):
                for yy in range(by, by + 5):
                    if rnd.random() < 0.6: m.fixed.pop((xx, yy), None); prop(m, ts, rnd.choice(('rub1', 'rub2')), xx, yy)
    return info


def keep_hall(m, x0, y0, x1, y1, ts=1, seed=0):
    """an interior great hall: columns along the sides, a carpet down the middle, a dais with a throne, braziers"""
    ring(m, 'fort', x0, y0, x1, y1); rect(m, 'floor', x0 + 1, y0 + 1, x1 - 1, y1 - 1)
    cx = (x0 + x1) // 2
    for y in range(y0 + 3, y1 - 1): prop(m, ts, 'carpet', cx, y)
    prop(m, ts, 'throne', cx, y0 + 1)
    for y in range(y0 + 3, y1 - 2, 3):
        prop(m, ts, 'pillar', x0 + 2, y); prop(m, ts, 'pillar', x1 - 2, y)
    for dx in (-2, 2): prop(m, ts, 'torch', cx + dx, y0 + 2)
    return dict(door=(cx, y1))
