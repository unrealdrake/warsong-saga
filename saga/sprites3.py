"""Large combat figures (24x24) for the new mounted and monster classes (2026-12-08).

The original riders, dragons and beasts show three 24x24 frames in the combat scene (37-tile sprites, handler
$1DAA for commanders, $0488 for mercenaries); the new ones only had 16x16 figures and looked small and toy-like
next to them. These are drawn anew, in layers of shapes (body masses, limbs, armour, cloth, weapon), each shaded
with light from the upper left and outlined in black where it meets the background or a layer behind it - the way
the original sprites separate rider from mount. All figures face right (the engine mirrors the right-hand army).

Materials are the tone letters of sprites2 (A armour, C cloth, H head, S skin, L boots, X accent, B beast, M mane,
W blade, g grip, E eye) so the class looks of sprites2_classes colour them."""
import math
from sprites2 import colour

TONES = {'A': 'Aa1', 'C': 'Cc2', 'H': 'Hh3', 'S': 'Sss', 'L': 'Lll', 'X': 'Xxx', 'B': 'Bb4', 'M': 'Mmm',
         'W': 'Www', 'G': 'ggg', 'E': 'EEE'}


class Canvas:
    def __init__(self, W=24, H=24):
        self.W, self.H = W, H
        self.mat = [[None] * W for _ in range(H)]     # material letter
        self.lay = [[-1] * W for _ in range(H)]       # layer id
        self.tone = [[None] * W for _ in range(H)]    # forced tone 0..2
        self.line = [[False] * W for _ in range(H)]   # inner outline
        self.n = 0

    # --- layers: every shape call draws one layer; outline=True separates it from what lies behind
    def _begin(self):
        self.n += 1
        self.cur = set()

    def _put(self, x, y, m, t=None):
        x, y = int(round(x)), int(round(y))
        if 0 <= x < self.W and 0 <= y < self.H:
            self.mat[y][x] = m; self.lay[y][x] = self.n; self.tone[y][x] = t; self.line[y][x] = False
            self.cur.add((x, y))

    def _end(self, outline):
        if not outline: return
        for (x, y) in self.cur:
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                X, Y = x + dx, y + dy
                if 0 <= X < self.W and 0 <= Y < self.H and (X, Y) not in self.cur and self.mat[Y][X] \
                        and self.lay[Y][X] < self.n and self.mat[Y][X] != 'E':
                    self.line[Y][X] = True

    def ellipse(self, cx, cy, rx, ry, m, outline=True, t=None, ang=0.0):
        self._begin()
        ca, sa = math.cos(ang), math.sin(ang)
        for y in range(self.H):
            for x in range(self.W):
                dx, dy = x - cx, y - cy
                u, v = dx * ca + dy * sa, -dx * sa + dy * ca
                if (u / (rx + 0.01)) ** 2 + (v / (ry + 0.01)) ** 2 <= 1.0: self._put(x, y, m, t)
        self._end(outline)

    def poly(self, pts, m, outline=True, t=None):
        self._begin()
        for y in range(self.H):
            for x in range(self.W):
                px, py, inside = x, y, False
                j = len(pts) - 1
                for i in range(len(pts)):
                    xi, yi = pts[i]; xj, yj = pts[j]
                    if (yi > py) != (yj > py) and px < (xj - xi) * (py - yi) / (yj - yi + 1e-9) + xi:
                        inside = not inside
                    j = i
                if inside: self._put(x, y, m, t)
        self._end(outline)

    def line_(self, pts, m, w=1, outline=True, t=None):
        """a limb or a shaft through points, w pixels thick"""
        self._begin()
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            n = int(max(abs(x1 - x0), abs(y1 - y0)) * 2) + 1
            for k in range(n + 1):
                x, y = x0 + (x1 - x0) * k / n, y0 + (y1 - y0) * k / n
                for ox in range(w):
                    for oy in range(w):
                        self._put(x + ox - (w - 1) / 2, y + oy - (w - 1) / 2, m, t)
        self._end(outline)

    def dots(self, pts, m, t=None, outline=False):
        self._begin()
        for x, y in pts: self._put(x, y, m, t)
        self._end(outline)

    def cut(self, pts):
        """carve explicit outline pixels (a mouth, a gap between legs)"""
        for x, y in pts:
            x, y = int(round(x)), int(round(y))
            if 0 <= x < self.W and 0 <= y < self.H and self.mat[y][x]: self.line[y][x] = True

    # --- light from the upper left
    def rows(self):
        W, H = self.W, self.H
        same = lambda x, y, l: 0 <= x < W and 0 <= y < H and self.lay[y][x] == l and not self.line[y][x]
        out = [['.'] * W for _ in range(H)]
        for y in range(H):
            for x in range(W):
                m = self.mat[y][x]
                if not m: continue
                if self.line[y][x]: out[y][x] = '#'; continue
                l = self.lay[y][x]
                t = self.tone[y][x]
                if t is None:
                    up, lf = same(x, y - 1, l), same(x - 1, y, l)
                    dn, rt = same(x, y + 1, l), same(x + 1, y, l)
                    if (not up or not lf) and (dn or rt): t = 0           # lit rim (upper / left edge)
                    elif not dn and up and same(x, y - 2, l): t = 2       # shadow under a thick mass
                    elif not rt and lf and same(x - 2, y, l) and not same(x + 1, y + 1, l): t = 2
                    else: t = 1
                out[y][x] = TONES[m][t]
        for y in range(H):                                # black outline around the whole figure
            for x in range(W):
                if out[y][x] == '.' and any(0 <= x + dx < W and 0 <= y + dy < H and out[y + dy][x + dx] not in '.#'
                                            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                    out[y][x] = '#'
        return out


# ------------------------------------------------------------------ the horse
def horse(c, pose=0, barding=False):
    """pose 0 standing, 1 charging (legs stretched), 2 rearing"""
    lift = (0, 1, 3)[pose]
    # tail and far legs first (behind)
    c.line_([(4, 11 + lift * 0.3), (1, 13), (1, 17)], 'M', 2)
    if pose == 1:
        c.line_([(6, 16), (3, 19), (2, 22)], 'B', 2, t=2); c.line_([(16, 15 - lift), (20, 18 - lift), (22, 19)], 'B', 2, t=2)
    else:
        c.line_([(6, 16), (6, 20), (5, 22)], 'B', 2, t=2); c.line_([(17, 16 - lift), (18, 19 - lift), (19, 22 - lift)], 'B', 2, t=2)
    # body
    c.ellipse(10.5, 15 - lift * 0.5, 7.5, 4.0, 'B', ang=-0.12 * lift)
    c.ellipse(16.5, 13.5 - lift, 3.6, 3.6, 'B', outline=False)                  # chest
    c.ellipse(5.0, 14.5, 3.6, 3.4, 'B', outline=False)                          # haunch
    # neck and head
    c.poly([(14, 13 - lift), (16.5, 6 - lift), (20, 4.5 - lift), (20.5, 12 - lift)], 'B', outline=False)
    c.poly([(17, 3.5 - lift), (21, 4.5 - lift), (23.6, 9 - lift), (22.5, 10.6 - lift), (19.5, 9.5 - lift),
            (17.5, 7.5 - lift)], 'B')
    c.dots([(17, 2 - lift), (18, 2 - lift), (18, 3 - lift)], 'B', outline=False)    # ears
    c.line_([(15, 12 - lift), (15.5, 7 - lift), (17, 4 - lift)], 'M', 2, outline=False)   # mane
    c.dots([(20, 6 - lift)], 'E', t=0)
    c.cut([(23, 9 - lift), (22, 9 - lift), (19, 6 - lift)])                                     # mouth
    # near legs
    if pose == 1:
        c.line_([(5, 16), (3, 19), (1, 21)], 'B', 2); c.line_([(15, 16 - lift), (19, 19 - lift), (21, 21 - lift)], 'B', 2)
        c.dots([(0, 22), (1, 22), (21, 21 - lift), (22, 21 - lift)], 'L', t=2)
    elif pose == 2:
        c.line_([(5, 16), (5, 20), (4, 22)], 'B', 2); c.line_([(15, 14 - lift), (18, 15 - lift), (19, 12 - lift)], 'B', 2)
        c.dots([(3, 22), (4, 22), (19, 11 - lift), (20, 11 - lift)], 'L', t=2)
    else:
        c.line_([(4, 16), (4, 20), (3, 22)], 'B', 2); c.line_([(15, 16), (15, 20), (15, 22)], 'B', 2)
        c.dots([(3, 22), (4, 22), (15, 22), (16, 22), (6, 22), (19, 22)], 'L', t=2)
    if barding:
        c.poly([(5, 11 - lift * 0.5), (14, 10.5 - lift), (16, 16 - lift), (5, 16.5)], 'C')
        c.line_([(5, 16.5), (16, 16 - lift)], 'X', 1, outline=False)


# ------------------------------------------------------------------ the rider
HELM = {
    'helm':  lambda c, x, y: (c.ellipse(x, y, 3.1, 3.0, 'H'), c.dots([(x + 1, y), (x + 2, y)], 'S', t=1),
                              c.cut([(x + 1, y - 1), (x + 2, y - 1)])),
    'horns': lambda c, x, y: (c.ellipse(x, y, 3.1, 3.0, 'H'), c.line_([(x - 1, y - 2), (x - 3, y - 4), (x - 3, y - 6)], 'X', 1),
                              c.line_([(x + 1, y - 2), (x + 2, y - 4), (x + 1, y - 6)], 'X', 1), c.dots([(x + 1, y)], 'E', t=0),
                              c.cut([(x + 2, y)])),
    'feather': lambda c, x, y: (c.ellipse(x, y, 3.1, 3.0, 'H'), c.dots([(x + 1, y), (x + 2, y)], 'S', t=1),
                                c.cut([(x + 1, y - 1), (x + 2, y - 1)]),
                                c.line_([(x, y - 2), (x - 2, y - 5), (x - 5, y - 5)], 'X', 1)),
    'crown': lambda c, x, y: (c.ellipse(x, y, 2.4, 2.6, 'S'), c.ellipse(x - 1, y - 0.5, 2.0, 2.6, 'H', outline=False),
                              c.dots([(x - 2, y - 3), (x, y - 3), (x + 2, y - 3), (x - 1, y - 3), (x + 1, y - 3)], 'X'),
                              c.dots([(x + 1, y)], 'E', t=1)),
}


def rider(c, look, pose=0, lift=0):
    """an armoured rider in the saddle; pose 0 lance couched, 1 striking, 2 guard"""
    x0, y0 = 8, 10 - lift
    c.line_([(x0 + 2, y0 + 2), (x0 + 4, y0 + 6), (x0 + 3, y0 + 9)], 'A', 3)           # thigh and greave
    c.dots([(x0 + 2, y0 + 10), (x0 + 3, y0 + 10), (x0 + 4, y0 + 10)], 'L', t=2)
    if look.get('cape'):
        c.poly([(x0 - 2, y0 - 6), (x0 + 1, y0 - 6), (x0 - 2, y0 + 3), (x0 - 7, y0 + 4)], 'C')
    c.poly([(x0 - 2, y0 - 6), (x0 + 4, y0 - 6), (x0 + 4.5, y0 + 2), (x0 - 2.5, y0 + 2)], 'A')   # breastplate
    c.poly([(x0 - 2.5, y0 - 1), (x0 + 4.5, y0 - 1), (x0 + 4.5, y0 + 3), (x0 - 2.5, y0 + 3)], 'C', outline=False)  # tabard
    c.line_([(x0 + 1, y0 - 1), (x0 + 1, y0 + 3)], 'X', 1, outline=False)
    c.ellipse(x0 + 1, y0 - 6, 3.2, 1.4, 'A', outline=False)                          # pauldrons
    HELM[look.get('helm', 'helm')](c, x0 + 1.5, y0 - 9.5)
    # weapon arm
    w = look.get('weapon', 'spear')
    if w in ('spear', 'lance'):
        if pose == 1: shaft = [(x0 - 3, y0 - 1), (x0 + 13, y0 - 5)]
        elif pose == 2: shaft = [(x0 - 1, y0 + 4), (x0 + 7, y0 - 10)]
        else: shaft = [(x0 - 3, y0 - 0), (x0 + 12, y0 - 8)]
        c.line_(shaft, 'G', 1)
        (hx, hy) = shaft[1]
        c.poly([(hx - 1, hy - 1.5), (hx + 2.5, hy), (hx - 1, hy + 1.5)] if pose != 2 else
               [(hx - 1.5, hy + 1), (hx + 0.5, hy - 2.5), (hx + 1.5, hy + 1)], 'W')
        hand = (x0 + 4, (y0 - 3) if pose == 0 else (y0 - 2))
    else:
        if pose == 1: blade = [(x0 + 4, y0 - 2), (x0 + 12, y0 - 8)]
        elif pose == 2: blade = [(x0 + 4, y0 - 1), (x0 + 5, y0 - 10)]
        else: blade = [(x0 + 4, y0), (x0 + 11, y0 + 2)]
        c.line_(blade, 'W', 2 if w == 'greatsword' else 1)
        bx, by = blade[0]
        c.line_([(bx - 1, by + 1), (bx + 1, by - 1)], 'X', 1)
        hand = (bx - 1, by)
    c.line_([(x0 + 1, y0 - 3), hand], 'A', 2)                                          # arm
    c.dots([hand], 'S', t=0)
    if look.get('shield'):
        c.ellipse(x0 - 2, y0 + 0, 2.2, 3.2, 'X')
        c.dots([(x0 - 2, y0 - 1), (x0 - 2, y0), (x0 - 2, y0 + 1)], 'A', t=1)


def wyrm(c, pose=0):
    """a winged dragon: pose 0 poised, 1 breathing fire, 2 wings raised"""
    wing_up = pose == 2
    # far wing
    c.poly([(9, 9), (14, 1 if wing_up else 3), (19, 2 if wing_up else 5), (14, 10)], 'M', t=2)
    # tail
    c.line_([(5, 15), (2, 17), (1, 20), (3, 22), (7, 22)], 'B', 2)
    c.dots([(8, 22), (9, 21)], 'X')
    # hind and fore legs (far)
    c.line_([(8, 17), (7, 21), (9, 22)], 'B', 2, t=2); c.line_([(15, 17), (16, 21), (18, 22)], 'B', 2, t=2)
    # body
    c.ellipse(11, 15, 6.5, 4.0, 'B', ang=-0.2)
    c.ellipse(11.5, 17.5, 5.0, 1.6, 'X', outline=False)                           # pale belly
    for x in range(7, 17, 2): c.dots([(x, 18)], 'X', t=1)
    # neck and head
    hx, hy = (19, 5) if pose != 1 else (20, 7)
    c.line_([(14, 13), (16, 9), (hx - 1, hy + 2)], 'B', 3, outline=False)
    c.poly([(hx - 3, hy - 2), (hx + 1, hy - 2.5), (hx + 4.5, hy + 0.5), (hx + 4.5, hy + 2.5), (hx - 2, hy + 3)], 'B')
    c.line_([(hx - 2, hy - 2), (hx - 4, hy - 4)], 'X', 1); c.line_([(hx, hy - 2.5), (hx - 1, hy - 5)], 'X', 1)   # horns
    c.dots([(hx + 1, hy)], 'E', t=0)
    c.cut([(hx + 2, hy + 2), (hx + 3, hy + 2), (hx + 4, hy + 2)])                    # jaw line
    for k in range(4): c.dots([(14 + k * 0.7, 12 - k * 1.2)], 'X', t=1)              # spines
    if pose == 1:                                                                     # fire
        c.poly([(hx + 4, hy + 1), (23.9, hy - 1), (23.9, hy + 6), (hx + 4, hy + 3)], 'X', t=0, outline=False)
        c.dots([(22, hy + 1), (23, hy + 2), (22, hy + 3), (23, hy + 4)], 'E', t=0)
    # near legs, claws
    c.line_([(7, 16), (6, 20), (4, 22)], 'B', 2); c.line_([(14, 17), (14, 21), (16, 22)], 'B', 2)
    c.dots([(3, 22), (4, 22), (16, 22), (17, 22)], 'X', t=1)
    # near wing, membrane with ribs
    tip = (4, 0) if wing_up else (2, 4)
    c.poly([(10, 11), tip, (6, 8), (5, 12), (8, 13)], 'M')
    c.line_([(10, 11), tip], 'B', 1, outline=False)
    c.line_([(9, 11), (6, 8)], 'B', 1, outline=False)


def serpent(c, pose=0):
    """a great sea serpent rising from its coils: 0 poised, 1 striking, 2 rearing"""
    hx, hy = ((18, 6), (21, 9), (17, 3))[pose]
    c.ellipse(8, 20, 7.5, 3.0, 'B')                                                   # coils
    c.ellipse(15, 19, 5.0, 2.6, 'B')
    c.line_([(4, 19), (10, 19)], 'B', 1, outline=False, t=2)
    c.line_([(14, 17), (15, 13), (hx - 2, hy + 6), (hx - 1, hy + 2)], 'B', 4)          # body column
    for k in range(5): c.dots([(15 + k * 0.4, 17 - k * 2), (16 + k * 0.4, 17 - k * 2)], 'X', t=1)   # belly plates
    c.poly([(hx - 3, hy - 3), (hx + 2, hy - 3), (hx + 5, hy + 1), (hx + 2, hy + 3), (hx - 2, hy + 3)], 'B')
    c.poly([(hx - 5, hy - 5), (hx - 1, hy - 3), (hx - 3, hy + 1)], 'M')                # crest fin
    c.line_([(12, 12), (9, 9), (10, 14)], 'M', 1)
    c.dots([(hx + 1, hy - 1)], 'E', t=0)
    c.cut([(hx + 2, hy + 1), (hx + 3, hy + 1), (hx + 4, hy + 1)])
    if pose == 1: c.dots([(hx + 5, hy + 2), (hx + 6, hy + 3)], 'W', t=0)            # fangs
    c.ellipse(20, 21, 3, 1.5, 'B', t=1)                                               # tail end
    c.dots([(22, 20), (23, 19)], 'M')


def wolf(c, pose=0):
    """a dire wolf: 0 stalking, 1 lunging, 2 howling"""
    lift = (0, 2, 0)[pose]
    c.line_([(4, 12), (1, 11), (0, 14)], 'B', 2)                                       # tail
    c.line_([(6, 16), (5, 20), (6, 22)], 'B', 2, t=2); c.line_([(16, 15 - lift), (18, 19 - lift), (19, 21 - lift)], 'B', 2, t=2)
    c.ellipse(10, 14 - lift * 0.5, 7, 3.4, 'B', ang=-0.1 * lift)
    c.ellipse(15.5, 12.5 - lift, 4, 4, 'M', outline=False)                            # ruff
    if pose == 2: hx, hy = 18, 4
    else: hx, hy = 19, 9 - lift
    c.poly([(hx - 3, hy - 2), (hx + 1, hy - 2), (hx + 4.5, hy + 1), (hx + 4.5, hy + 2.5), (hx - 2, hy + 3)], 'B')
    c.poly([(hx - 2, hy - 2), (hx - 1, hy - 5), (hx + 0.5, hy - 2)], 'B')               # ear
    c.dots([(hx + 1, hy)], 'E', t=0)
    c.cut([(hx + 2, hy + 2), (hx + 3, hy + 2), (hx + 4, hy + 2)])
    if pose == 1: c.dots([(hx + 3, hy + 3), (hx + 4, hy + 3)], 'W', t=0)
    c.line_([(5, 16), (3, 20), (4, 22)], 'B', 2); c.line_([(14, 16 - lift), (15, 20 - lift), (17, 21 - lift)], 'B', 2)
    c.dots([(5, 22), (17, 21 - lift)], 'M', t=2)
    for k in range(4): c.dots([(7 + k * 2, 11 - lift * 0.3)], 'M', t=1)              # hackles


def beast_frames(kind):
    out = []
    for pose in (0, 1, 2):
        c = Canvas()
        {'wyrm': wyrm, 'serpent': serpent, 'wolf': wolf}[kind](c, pose)
        out.append(c.rows())
    return out


def rider_frames(look):
    frames = []
    for pose in (0, 1, 2):
        c = Canvas()
        lift = (0, 1, 3)[pose]
        horse(c, pose, look.get('barding'))
        rider(c, look, pose, lift)
        frames.append(c.rows())
    return frames


if __name__ == '__main__':
    import os, pixelart
    from PIL import Image
    looks = [dict(helm='helm', weapon='spear', shield=True, barding=True,
                  m=dict(beast='white', armor='blue', cloth='sky', head='blue', accent='gold')),
             dict(helm='feather', weapon='spear', cape=True,
                  m=dict(beast='brown', armor='gold', cloth='red', head='gold', accent='white')),
             dict(helm='horns', weapon='spear', barding=True,
                  m=dict(beast='iron', armor='iron', cloth='crimson', head='iron', accent='bone', eye='red'))]
    Z = 6
    im = Image.new('RGB', (3 * 26 * Z, len(looks) * 26 * Z), (60, 90, 60))
    for r, lk in enumerate(looks):
        for k, fr in enumerate(rider_frames(lk)):
            px = colour(fr, lk['m'])
            for y in range(24):
                for x in range(24):
                    v = px[y][x]
                    if v or fr[y][x] == '#':
                        for a in range(Z):
                            for b in range(Z): im.putpixel(((k * 26 + x) * Z + a, (r * 26 + y) * Z + b), pixelart.RGB0[v])
    im.save(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'out', 'review', 'sprites3_riders.png'))
    bl = [('wyrm', dict(beast='red', mane='orange', accent='yellow', eye='yellow', blade='white')),
          ('wyrm', dict(beast='steel', mane='crimson', accent='bone', eye='orange', blade='white')),
          ('serpent', dict(beast='teal', mane='sky', accent='yellow', eye='yellow', blade='white')),
          ('wolf', dict(beast='iron', mane='black', accent='grey', eye='red', blade='white'))]
    im = Image.new('RGB', (3 * 26 * Z, len(bl) * 26 * Z), (60, 90, 60))
    for r, (kind, m) in enumerate(bl):
        for k, fr in enumerate(beast_frames(kind)):
            px = colour(fr, m)
            for y in range(24):
                for x in range(24):
                    v = px[y][x]
                    if v or fr[y][x] == '#':
                        for a in range(Z):
                            for b in range(Z): im.putpixel(((k * 26 + x) * Z + a, (r * 26 + y) * Z + b), pixelart.RGB0[v])
    im.save(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'out', 'review', 'sprites3_beasts.png'))
