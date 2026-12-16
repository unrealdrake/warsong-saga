"""Original pixel art for the new classes, drawn from parts (no recolours of old sprites).

A sprite resource = 22 tiles: frames walk1 (0-3), walk2 (4-7), weapon 16x8 (8-9), attack (10-13), guard (14-17),
fallen (18-21). A 16x16 frame is 4 tiles in column order. Units face left.
Designs use semantic colours: 1 tan 2 brown 3 red 4 dark red 5 light grey 6 team 7 team dark 8 pale blue 9 skin
10 blue 11 dark blue 12 grey 13 dark grey 14 black 15 white 16 green 17 dark green 18 gold 19 magenta 20 purple.
They are written with the indices of palette line 0, like the original unit sprites: the combat scene draws troops
with line 0 (true colours) and the battle map draws the same tiles through the team lines 2/3 (a tint).
"""
# semantic colour -> index in palette line 0 (888 444 26a 026 ec4 c40 0ae 00c 4a0 060 e0e 606 600 000 eee)
HW = {0: 0, 1: 7, 2: 4, 3: 8, 4: 12, 5: 1, 6: 6, 7: 13, 8: 5, 9: 3, 10: 6, 11: 13, 12: 1, 13: 2, 14: 14, 15: 15,
      16: 9, 17: 10, 18: 7, 19: 11, 20: 12}
LINE0 = [0x000, 0x888, 0x444, 0x26a, 0x026, 0xec4, 0xc40, 0x0ae, 0x00c, 0x4a0, 0x060, 0xe0e, 0x606, 0x600, 0x000, 0xeee]
RGB0 = [((w & 0xe) * 18, ((w >> 4) & 0xe) * 18, ((w >> 8) & 0xe) * 18) for w in LINE0]

import random

O = 14   # outline


class Canvas:
    def __init__(self, w=16, h=16):
        self.w, self.h = w, h
        self.p = [[0] * w for _ in range(h)]

    def px(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h and c is not None:
            self.p[y][x] = c

    def rect(self, x0, y0, x1, y1, c):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, c)

    def line(self, x0, y0, x1, y1, c):
        n = max(abs(x1 - x0), abs(y1 - y0), 1)
        for i in range(n + 1):
            self.px(round(x0 + (x1 - x0) * i / n), round(y0 + (y1 - y0) * i / n), c)

    def outline(self):
        q = [row[:] for row in self.p]
        for y in range(self.h):
            for x in range(self.w):
                if self.p[y][x] == 0 and any(0 <= x + dx < self.w and 0 <= y + dy < self.h and self.p[y + dy][x + dx] not in (0, O)
                                             for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                    q[y][x] = O
        self.p = q
        return self

    def shift(self, dx, dy):
        q = [[0] * self.w for _ in range(self.h)]
        for y in range(self.h):
            for x in range(self.w):
                if 0 <= x - dx < self.w and 0 <= y - dy < self.h:
                    q[y][x] = self.p[y - dy][x - dx]
        self.p = q
        return self

    def rot_lying(self):
        """turn a standing figure into a fallen one (head to the left, on the ground)"""
        q = [[0] * self.w for _ in range(self.h)]
        for y in range(self.h):
            for x in range(self.w):
                v = self.p[y][x]
                if v:
                    X, Y = y, 15 - (x // 2) - 0
                    if 0 <= X < 16 and 0 <= Y < 16: q[Y][X] = v
        self.p = q
        return self


# ---------------------------------------------------------------- humanoid parts
def head(c, x, y, look):
    skin = look.get('skin', 9)
    c.rect(x - 1, y, x + 2, y + 3, skin)
    c.px(x - 1, y + 1, O)                       # eye (facing left)
    h = look.get('helm')
    if h == 'helm':
        c.rect(x - 1, y - 1, x + 2, y, look.get('metal', 12)); c.px(x + 2, y + 1, look.get('metal', 12))
    elif h == 'crown':
        c.rect(x - 1, y - 1, x + 2, y - 1, 9); c.px(x - 1, y - 2, 9); c.px(x + 2, y - 2, 9); c.px(x, y - 2, 3)
    elif h == 'hood':
        col = look.get('hood', 13)
        c.rect(x - 1, y - 1, x + 3, y - 1, col); c.rect(x + 2, y, x + 3, y + 4, col); c.px(x - 2, y, col)
    elif h == 'hat':
        col = look.get('hood', 11)
        c.rect(x - 2, y - 1, x + 3, y - 1, col); c.rect(x, y - 3, x + 2, y - 2, col); c.px(x + 1, y - 4, col)
    elif h == 'horns':
        c.rect(x - 1, y - 1, x + 2, y, 13); c.px(x - 2, y - 2, 15); c.px(x + 3, y - 2, 15); c.px(x - 2, y - 1, 15); c.px(x + 3, y - 1, 15)
    elif h == 'halo':
        c.rect(x - 1, y - 2, x + 2, y - 2, 9)
        c.rect(x - 1, y - 1, x + 2, y - 1, look.get('hair', 2))
    elif h == 'hair':
        c.rect(x - 1, y - 1, x + 2, y, look.get('hair', 2)); c.rect(x + 2, y, x + 3, y + 3, look.get('hair', 2))
    if look.get('face') == 'mask':
        c.rect(x - 1, y, x + 1, y + 3, 15); c.px(x - 1, y + 1, O); c.px(x, y + 3, 3)
    elif look.get('face') == 'skull':
        c.rect(x - 1, y, x + 2, y + 3, 15); c.px(x - 1, y + 1, O); c.px(x + 1, y + 1, O); c.px(x - 1, y + 3, 5)
    elif look.get('face') == 'glow':
        c.px(x - 1, y + 1, 3); c.rect(x - 1, y + 2, x + 1, y + 3, 13)


def weapon(c, kind, hx, hy, pose):
    """hand at (hx, hy); pose 'rest' / 'swing' / 'guard'"""
    if kind == 'sword':
        if pose == 'swing': c.line(hx, hy, hx - 5, hy - 1, 15); c.px(hx + 1, hy, 9)
        else: c.line(hx, hy, hx, hy - 6, 15); c.rect(hx - 1, hy - 1, hx + 1, hy - 1, 9)
    elif kind == 'greatsword':
        if pose == 'swing': c.line(hx, hy, hx - 6, hy - 2, 15); c.line(hx, hy + 1, hx - 6, hy - 1, 5)
        else: c.line(hx, hy, hx + 1, hy - 8, 15); c.line(hx + 1, hy, hx + 2, hy - 7, 5); c.rect(hx - 1, hy - 1, hx + 2, hy - 1, 9)
    elif kind == 'spear':
        if pose == 'swing': c.line(hx + 3, hy + 1, hx - 7, hy - 1, 2); c.px(hx - 8, hy - 1, 15); c.px(hx - 7, hy - 2, 5)
        else: c.line(hx, hy + 4, hx, hy - 9, 2); c.px(hx, hy - 10, 15); c.px(hx - 1, hy - 9, 5); c.px(hx + 1, hy - 9, 5)
    elif kind == 'axe':
        ax = hx - (3 if pose == 'swing' else 0)
        c.line(hx, hy + 2, ax, hy - 5, 2); c.rect(ax - 2, hy - 6, ax - 1, hy - 3, 15); c.px(ax - 3, hy - 5, 5)
    elif kind == 'staff':
        c.line(hx, hy + 4, hx - (2 if pose == 'swing' else 0), hy - 6, 2)
        g = (hx - (2 if pose == 'swing' else 0), hy - 7)
        c.rect(g[0] - 1, g[1] - 1, g[0] + 1, g[1] + 1, 8); c.px(g[0], g[1], 15)
    elif kind == 'scythe':
        c.line(hx, hy + 4, hx, hy - 7, 2); c.line(hx, hy - 7, hx - 5, hy - 5, 15); c.px(hx - 5, hy - 4, 5)
    elif kind == 'bow':
        for k in range(-4, 5): c.px(hx - 1 - (2 - abs(k) // 2), hy + k, 2)
        c.line(hx - 1, hy - 4, hx - 1, hy + 4, 5)
        if pose == 'swing': c.line(hx - 1, hy, hx - 6, hy, 1)
    elif kind == 'crossbow':
        c.rect(hx - 5, hy, hx + 1, hy, 2); c.line(hx - 5, hy - 2, hx - 5, hy + 2, 12)
        if pose == 'swing': c.px(hx - 7, hy, 15)
    elif kind == 'harp':
        c.line(hx - 3, hy - 4, hx - 3, hy + 2, 9); c.line(hx - 3, hy - 4, hx, hy - 1, 9); c.line(hx - 2, hy - 2, hx - 2, hy + 1, 15)
    elif kind == 'claw':
        c.line(hx, hy, hx - 2, hy + (1 if pose == 'swing' else 2), 15); c.px(hx - 3, hy, 15)
    elif kind == 'orb':
        c.rect(hx - 2, hy - 2, hx - 1, hy - 1, 8); c.px(hx - 2, hy - 2, 15)


def shield(c, x, y, col, emblem):
    c.rect(x, y, x + 3, y + 4, col); c.rect(x + 1, y + 5, x + 2, y + 5, col)
    if emblem: c.line(x + 1, y + 1, x + 1, y + 3, emblem); c.line(x, y + 2, x + 2, y + 2, emblem) if emblem == 3 else c.px(x + 2, y + 2, emblem)


def humanoid(look, pose):
    c = Canvas()
    body = look.get('body', 12); team = 6; robe = look.get('robe')
    lean = {'walk1': 0, 'walk2': 0, 'swing': -1, 'guard': 1}.get(pose, 0)
    hx, hy = 7 + lean, 4                                   # head origin
    # cape behind (right side)
    if look.get('cape'):
        cc = look.get('cape_col', team)
        c.rect(hx + 3, hy + 4, hx + 4, hy + 11, cc); c.px(hx + 5, hy + 10, cc)
    # legs
    if robe:
        c.rect(hx - 1, hy + 4, hx + 3, hy + 11, robe); c.rect(hx - 2, hy + 9, hx + 3, hy + 11, robe)
        c.px(hx - 1, hy + 11, look.get('trim', 9)); c.px(hx + 2, hy + 11, look.get('trim', 9))
    else:
        boots = look.get('boots', 13)
        if pose == 'walk1': c.rect(hx - 1, hy + 9, hx, hy + 11, boots); c.rect(hx + 2, hy + 9, hx + 3, hy + 11, boots)
        elif pose == 'walk2': c.rect(hx, hy + 9, hx + 1, hy + 11, boots); c.rect(hx + 2, hy + 9, hx + 2, hy + 11, boots)
        else: c.rect(hx - 2, hy + 9, hx - 1, hy + 11, boots); c.rect(hx + 2, hy + 9, hx + 3, hy + 11, boots)
        # torso
        c.rect(hx - 1, hy + 4, hx + 2, hy + 8, body)
        c.rect(hx, hy + 5, hx + 1, hy + 8, look.get('tabard', team))
        c.rect(hx - 1, hy + 8, hx + 2, hy + 8, look.get('belt', 2))
    if look.get('wings'):
        w = look['wings']
        for i in range(5):
            c.px(hx + 4 + i // 2, hy + 1 + i, w); c.px(hx + 5 + i // 2, hy + 1 + i, w)
        c.px(hx + 6, hy, w); c.px(hx + 7, hy + 1, 5)
    head(c, hx, hy, look)
    # arms + weapon
    arm = look.get('arm', body if not robe else robe)
    wk = look.get('weapon', 'sword')
    if pose == 'swing':
        c.rect(hx - 3, hy + 5, hx - 1, hy + 5, arm); weapon(c, wk, hx - 3, hy + 5, 'swing')
    elif pose == 'guard':
        c.rect(hx - 2, hy + 4, hx - 1, hy + 6, arm); weapon(c, wk, hx - 2, hy + 4, 'guard')
    else:
        c.rect(hx - 2, hy + 5, hx - 1, hy + 7, arm); weapon(c, wk, hx - 2, hy + 6, 'rest')
    if look.get('shield'):
        shield(c, hx + 2 if pose != 'guard' else hx - 4, hy + 4, look['shield'], look.get('emblem'))
    return c


def horse(c, col, pose, barding=None):
    ox = 0 if pose != 'walk2' else 1
    c.rect(4, 8, 13, 12, col)                              # body
    c.rect(1, 5, 4, 8, col); c.rect(0, 6, 1, 8, col)        # neck + head
    c.px(1, 6, O); c.px(3, 4, col); c.px(14, 9, look_tail(col)); c.px(15, 10, look_tail(col))
    legs = ((5, 12), (7, 12), (11, 12), (13, 12))
    for k, (x, y) in enumerate(legs):
        dx = (1 if k % 2 else -1) * (ox if pose in ('walk1', 'walk2') else 0)
        c.rect(x + dx, 13, x + dx, 15, col)
    if barding:
        c.rect(5, 8, 12, 10, barding)


def look_tail(col):
    return 13 if col != 13 else 14


def rider(look, pose):
    c = Canvas()
    horse(c, look.get('horse', 2), pose, look.get('barding'))
    f = humanoid(dict(look, robe=None, boots=look.get('boots', 13)), {'walk1': 'walk1', 'walk2': 'walk1'}.get(pose, pose))
    # paste the upper body of the rider onto the saddle
    for y in range(0, 11):
        for x in range(16):
            v = f.p[y][x]
            if v: c.px(x + 1, y - 3, v)
    return c


def quadruped(look, pose):
    """wolves"""
    c = Canvas(); col = look.get('fur', 13); dark = look.get('dark', 14)
    up = -1 if pose == 'swing' else 0
    c.rect(4, 7, 13, 11, col)
    c.rect(1, 5 + up, 5, 8 + up, col); c.rect(0, 7 + up, 1, 8 + up, col)        # head + snout
    c.px(2, 4 + up, col); c.px(4, 4 + up, col)                               # ears
    c.px(2, 6 + up, look.get('eye', 3))
    if pose == 'swing': c.rect(0, 9, 1, 9, 15)                                # fangs
    c.line(13, 8, 15, 5, col)                                                 # tail
    k = 1 if pose == 'walk2' else 0
    for x in (5 + k, 7 - k, 11 + k, 13 - k):
        c.rect(x, 12, x, 15, col)
    c.rect(6, 8, 11, 8, look.get('mane', dark))
    return c


def wyrm(look, pose):
    c = Canvas(); col = look.get('scale', 4); belly = look.get('belly', 9)
    flap = -2 if pose in ('walk2', 'guard') else 0
    c.rect(5, 8, 12, 12, col); c.rect(6, 11, 11, 12, belly)
    c.line(5, 9, 2, 5, col); c.line(6, 9, 3, 5, col)                         # neck
    c.rect(0, 3, 3, 5, col); c.px(1, 4, look.get('eye', 9))                  # head
    if pose == 'swing': c.line(0, 6, 0, 8, 3); c.px(0, 5, 9)                 # fire
    c.line(12, 10, 15, 13, col)                                              # tail
    for i in range(6):                                                       # wings
        c.px(8 + i, 7 - i // 2 + flap, look.get('wing', 3)); c.px(9 + i, 7 - i // 2 + flap, look.get('wing', 3))
    c.rect(6, 13, 6, 15, col); c.rect(11, 13, 11, 15, col)
    return c


def serpent(look, pose):
    c = Canvas(); col = look.get('scale', 6)
    w = 1 if pose == 'walk2' else 0
    c.rect(0, 12, 15, 15, 10)                                                # water
    pts = [(2, 3 + w), (3, 6), (5, 9 - w), (8, 11), (11, 9 + w), (13, 11)]
    for (a, b_), (cx, d) in zip(pts, pts[1:]):
        c.line(a, b_, cx, d, col); c.line(a + 1, b_, cx + 1, d, col)
    c.rect(0, 2 + w, 3, 4 + w, col); c.px(1, 3 + w, 3); c.px(0, 5 + w, 15)
    c.px(4, 1 + w, look.get('fin', 9)); c.px(5, 2 + w, look.get('fin', 9))
    return c


def wraith(look, pose):
    c = Canvas(); col = look.get('cloth', 8)
    bob = -1 if pose == 'walk2' else 0
    c.rect(5, 3 + bob, 10, 11 + bob, col); c.rect(4, 6 + bob, 11, 9 + bob, col)
    for x in range(4, 12, 2): c.px(x, 12 + bob, col)
    c.rect(6, 4 + bob, 8, 6 + bob, 14); c.px(6, 5 + bob, 3); c.px(8, 5 + bob, 3)
    arm = 1 if pose == 'swing' else 3
    c.line(5, 7 + bob, arm, 8 + bob, col); c.px(arm - 1, 8 + bob, 15)
    return c


def ghoul(look, pose):
    c = humanoid(dict(look, helm=None, face='glow', weapon='claw'), pose)
    c.shift(0, 1)
    return c


def build_frames(kind, look):
    poses = ('walk1', 'walk2', 'swing', 'guard')
    fn = {'human': humanoid, 'rider': rider, 'wolf': quadruped, 'wyrm': wyrm, 'serpent': serpent,
          'wraith': wraith, 'ghoul': ghoul}[kind]
    frames = [fn(look, p).outline() for p in poses]
    fallen = fn(look, 'walk1').rot_lying().outline() if kind in ('human', 'ghoul') else fn(look, 'guard').shift(0, 2).outline()
    return frames + [fallen]


def weapon_tile(kind):
    """16x8 weapon/projectile used by the combat scene"""
    c = Canvas(16, 8)
    if kind in ('bow', 'crossbow'):
        # UI-09: a thin arrow / bolt (1 px wooden shaft, light head and fletching), no black outline:
        # the outlined gold line looked like a flying bar
        n = 13 if kind == 'bow' else 9
        c.line(2, 4, n, 4, 9); c.px(0, 4, 15); c.px(1, 4, 15); c.px(1, 3, 5); c.px(1, 5, 5)
        c.px(n + 1, 3, 15); c.px(n + 1, 5, 15); c.px(n + 2, 2, 5); c.px(n + 2, 6, 5); c.px(n + 1, 4, 9)
        return c
    elif kind in ('staff', 'orb', 'harp'):
        c.rect(5, 2, 9, 5, 8); c.rect(6, 3, 8, 4, 15)
    elif kind == 'spear':
        c.line(0, 4, 13, 4, 2); c.line(13, 3, 15, 4, 15); c.line(13, 5, 15, 4, 15)
    elif kind in ('claw', 'fire'):
        c.line(2, 6, 7, 1, 3); c.line(6, 6, 11, 1, 3); c.line(10, 6, 15, 1, 9)
    else:
        c.line(1, 4, 12, 4, 15); c.line(1, 3, 12, 3, 5); c.rect(12, 2, 12, 5, 9); c.rect(13, 3, 15, 4, 2)
    return c.outline()


def to_tiles(frames, wtile):
    """5 frames + weapon -> 22 tiles of 4bpp packed bytes"""
    def tile(canvas, tx, ty):
        out = bytearray()
        for y in range(8):
            for x in range(0, 8, 2):
                out.append((HW[canvas.p[ty * 8 + y][tx * 8 + x]] << 4) | HW[canvas.p[ty * 8 + y][tx * 8 + x + 1]])
        return bytes(out)
    order = [(0, 0), (0, 1), (1, 0), (1, 1)]
    t = []
    for f in frames[:2]:
        t += [tile(f, x, y) for x, y in order]
    t += [tile(wtile, 0, 0), tile(wtile, 1, 0)]
    for f in frames[2:5]:
        t += [tile(f, x, y) for x, y in order]
    return b''.join(t)


# ---------------------------------------------------------------- the new classes
GOLDARM, STEEL, DARK, BONE = 9, 12, 13, 15
DESIGNS = {
    91: ('human', dict(body=15, tabard=6, helm='hair', hair=12, weapon='greatsword', cape=True, cape_col=15)),      # Sword Saint
    92: ('human', dict(body=18, tabard=6, helm='crown', weapon='greatsword', cape=True, cape_col=3, shield=18, emblem=3)),  # High King
    93: ('rider', dict(body=10, helm='helm', metal=8, weapon='sword', horse=15, barding=10, shield=8, emblem=15)),   # Rune Knight
    94: ('human', dict(body=17, tabard=16, helm='hood', hood=17, weapon='bow', cape=True, cape_col=17)),               # Star Ranger
    95: ('rider', dict(body=18, helm='helm', metal=18, weapon='spear', horse=2, barding=3, cape=True, cape_col=3)),   # Cavalier Lord
    96: ('rider', dict(body=11, helm='horns', weapon='sword', horse=13, barding=11)),                              # Spellblade
    97: ('human', dict(body=13, tabard=6, helm='helm', metal=13, weapon='axe', shield=12, emblem=6)),             # Bastion
    98: ('serpent', dict(scale=8, fin=15)),                                                                        # Tide Lord
    99: ('wyrm', dict(scale=3, belly=9, wing=4, eye=15)),                                                          # Dragon Lord
    100: ('human', dict(robe=11, trim=18, helm='hat', hood=11, weapon='staff')),                                    # Archsage
    101: ('human', dict(robe=15, trim=18, helm='halo', hair=18, weapon='staff')),                                    # Hierophant
    102: ('human', dict(robe=8, trim=15, helm='hair', hair=9, weapon='harp')),                                     # Songkeeper
    103: ('human', dict(robe=15, trim=18, helm='halo', hair=9, weapon='spear', wings=15)),                          # Seraph
    104: ('human', dict(body=5, tabard=13, helm='crown', face='skull', skin=8, weapon='greatsword', cape=True, cape_col=13)),  # Pale King
    105: ('rider', dict(body=13, helm='horns', face='glow', weapon='spear', horse=14, barding=13)),                 # Death Knight
    106: ('human', dict(robe=13, trim=8, helm='hood', hood=13, face='skull', weapon='scythe')),                    # Lich
    107: ('human', dict(robe=20, trim=19, helm='hood', hood=20, face='mask', weapon='orb', cape=True, cape_col=14)),  # Herald
    108: ('wyrm', dict(scale=13, belly=12, wing=4, eye=3)),                                                         # Ash Wyrm
    109: ('human', dict(body=5, tabard=6, helm='hair', hair=9, weapon='spear', wings=15, shield=8)),               # Valkyrie
    110: ('human', dict(body=4, tabard=3, helm='horns', weapon='axe', cape=True, cape_col=4)),                     # Warlord
    111: ('human', dict(robe=14, trim=19, helm='hood', hood=14, face='glow', weapon='staff')),                      # Dark Bishop
    112: ('human', dict(robe=20, trim=13, helm='hood', hood=20, face='skull', weapon='staff')),                      # Grave Lord
    113: ('ghoul', dict(body=16, skin=16, tabard=17, boots=17, arm=16)),                                               # Ghoul
    114: ('human', dict(body=15, skin=15, tabard=13, face='skull', helm=None, weapon='bow', boots=15)),             # Bonebow
    115: ('rider', dict(body=13, helm='helm', metal=13, face='glow', weapon='sword', horse=14)),                    # Reaver
    116: ('wraith', dict(cloth=8)),                                                                                  # Wraith
    117: ('human', dict(body=10, tabard=6, helm='helm', metal=12, weapon='spear')),                                 # Pikeman
    118: ('rider', dict(body=15, helm='helm', metal=15, weapon='spear', horse=15, barding=6, shield=15, emblem=3)),  # Paladin
    119: ('human', dict(body=2, tabard=6, helm='helm', metal=2, weapon='crossbow')),                               # Arbalest
    120: ('human', dict(body=15, tabard=15, helm='helm', metal=5, weapon='sword', shield=15, emblem=3)),           # Templar
    121: ('serpent', dict(scale=17, fin=16)),                                                                          # Serpent
    122: ('wyrm', dict(scale=2, belly=1, wing=3, eye=9)),                                                           # Drake
    123: ('wolf', dict(fur=12, mane=15, eye=3)),                                                                     # Moon Lord
    124: ('wolf', dict(fur=13, mane=14, eye=9)),                                                                     # Dire Wolf
}
WEAPON_OF = {k: v[1].get('weapon', 'claw') for k, v in DESIGNS.items()}
for k, v in DESIGNS.items():
    if v[0] in ('wolf', 'wraith', 'ghoul'): WEAPON_OF[k] = 'claw'
    if v[0] in ('wyrm', 'serpent'): WEAPON_OF[k] = 'fire'

# combat animation handler for each kind (22-tile sprites)
ARCH_HANDLER = 0x24EC    # mechanics.py: Archsage's big-class handler (ten bolts), after the Star Ranger's bytes
STAR_HANDLER = 0x2436    # mechanics.py: the big-class handler with Ganelon's attack, in the dead $2400.. bytes
ANIM = {'cmd_melee': 0x1CFC, 'cmd_mage': 0x2108, 'cmd_holy': 0x22E4, 'm_melee': 0x3AE, 'm_archer': 0x9D0, 'm_flyer': 0xFE4}


def resource(cid):
    import sprites2_classes                       # hand-drawn figures (the procedural ones above are kept for reference)
    if cid == 104:                                # 2026-12-11 Revenant: the giant (saga/giant104.py)
        import giant104
        return giant104.build(sprites2_classes.resource(cid)[:320])[0]
    if cid in sprites2_classes.C: return sprites2_classes.resource(cid)
    kind, look = DESIGNS[cid]
    return to_tiles(build_frames(kind, look), weapon_tile(WEAPON_OF[cid]))


def anim_handler(cid):
    if cid == 100: return ARCH_HANDLER              # 2026-12-10 Archsage: big frames + ten bolts, one per target (mechanics)
    if cid == 101: return ARCH_HANDLER              # 2026-12-11 Hierophant: the same handler; mechanics gives him the beam
    if cid == 104: return ARCH_HANDLER              # 2026-12-11 Revenant giant: the same handler; mechanics draws him (GFR)
    if cid in (110, 111, 112): return ARCH_HANDLER    # 2026-12-16 enemy commanders: scripted attack, the shot from the weapon (mechanics ATKX)
    if cid == 94: return STAR_HANDLER               # 2026-12-10 Star Ranger: big frames + Ganelon's column, of fire (mechanics)
    import sprites2_classes
    if cid in sprites2_classes.BIG: return 0x1DAA if cid < 113 else 0x488     # 37-tile riders / beasts
    kind, look = DESIGNS[cid]
    merc = cid >= 113
    w = WEAPON_OF[cid]
    if merc:
        if w in ('bow', 'crossbow'): return ANIM['m_archer']
        if kind in ('wraith', 'wyrm') or look.get('wings'): return ANIM['m_flyer']
        return ANIM['m_melee']
    if w in ('staff', 'orb', 'harp', 'scythe'): return ANIM['cmd_mage'] if w != 'harp' else ANIM['cmd_holy']
    return ANIM['cmd_melee']


if __name__ == '__main__':
    import os, sys
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from sprites_view import PAL
    from PIL import Image, ImageDraw
    Z = 4
    items = sorted(DESIGNS)
    im = Image.new('RGB', (6 * (5 * 17 * Z + 12), ((len(items) + 5) // 6) * (16 * Z + 18)), (60, 70, 60))
    d = ImageDraw.Draw(im)
    for k, cid in enumerate(items):
        kind, look = DESIGNS[cid]
        frames = build_frames(kind, look)
        x0, y0 = (k % 6) * (5 * 17 * Z + 12), (k // 6) * (16 * Z + 18)
        d.text((x0, y0), str(cid), fill=(255, 255, 0))
        for f, fr in enumerate(frames):
            for y in range(16):
                for x in range(16):
                    v = fr.p[y][x]
                    if v: d.rectangle([x0 + f * 17 * Z + x * Z, y0 + 12 + y * Z, x0 + f * 17 * Z + x * Z + Z - 1, y0 + 12 + y * Z + Z - 1], fill=RGB0[HW[v]])
    im.save(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'out', 'pixelart.png'))
