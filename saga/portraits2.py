"""Part II portraits, second generation (2026-12-16).

The first generation (portraits.py: shaded volumes painted by code) did not match the game - the originals are anime
illustrations: strand-by-strand hair, white-and-iris eyes with a catch-light, heavy line, 3-4 tones per material.
So these portraits START FROM an original portrait of the same kind (age, build, pose) and are then redrawn: hair and
cloth regions get their own ramps, features are painted over (masks, scars, eyepatch, glowing eyes, beards) by hand
with the original's own line weight. `Pt` is the working canvas: 48x48 palette indices + a 16-colour palette
(r, g, b in 0..7); index 0 is the transparent background colour."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'tools'))
N = 48


def _load(c, rom):
    import gfx
    gfx.R = rom
    gfx.res_ptr = lambda i: int.from_bytes(rom[0x3ba00 + 4 * i:0x3ba00 + 4 * i + 4], 'big')
    res = int.from_bytes(rom[0x2AC8C + 6 * c:0x2AC8C + 6 * c + 2], 'big')
    pa = int.from_bytes(rom[0x2AC8E + 6 * c:0x2AC8E + 6 * c + 4], 'big')
    d = gfx.decode_res(res)
    g = [[0] * N for _ in range(N)]
    for ty in range(6):
        for tx in range(6):
            px = gfx.tile_px(d, ty * 6 + tx)
            for i, v in enumerate(px): g[ty * 8 + i // 8][tx * 8 + i % 8] = v
    pal = []
    for k in range(16):
        w = int.from_bytes(rom[pa + 2 * k:pa + 2 * k + 2], 'big')
        pal.append(((w >> 1) & 7, (w >> 5) & 7, (w >> 9) & 7))
    return g, pal


class Pt:
    def __init__(self, c, rom):
        self.g, self.pal = _load(c, rom)

    def px(self, x, y, i):
        if 0 <= x < N and 0 <= y < N: self.g[y][x] = i

    def paste(self, rows, x0, y0, legend):
        """rows of characters; '.' = leave, other characters map through legend to palette indices"""
        for j, row in enumerate(rows):
            for i, ch in enumerate(row):
                if ch != '.': self.px(x0 + i, y0 + j, legend[ch])

    def recolor(self, mapping, box=None):
        """mapping: palette index -> palette index, applied to pixels (inside box x0,y0,x1,y1 if given)"""
        x0, y0, x1, y1 = box or (0, 0, N, N)
        for y in range(y0, y1):
            for x in range(x0, x1):
                if self.g[y][x] in mapping: self.g[y][x] = mapping[self.g[y][x]]

    def line(self, x0, y0, x1, y1, i):
        dx, dy = abs(x1 - x0), -abs(y1 - y0); sx = 1 if x0 < x1 else -1; sy = 1 if y0 < y1 else -1; e = dx + dy
        while True:
            self.px(x0, y0, i)
            if x0 == x1 and y0 == y1: break
            e2 = 2 * e
            if e2 >= dy: e += dy; x0 += sx
            if e2 <= dx: e += dx; y0 += sy

    def setpal(self, i, rgb): self.pal[i] = tuple(rgb)

    def flip(self):
        self.g = [r[::-1] for r in self.g]

    def region(self, x0, y0, x1, y1, f):
        for y in range(y0, y1):
            for x in range(x0, x1): self.g[y][x] = f(x, y, self.g[y][x])

    def md(self):
        tiles = bytearray()
        for ty in range(6):
            for tx in range(6):
                for y in range(8):
                    for x in range(0, 8, 2):
                        tiles.append((self.g[ty * 8 + y][tx * 8 + x] << 4) | self.g[ty * 8 + y][tx * 8 + x + 1])
        pb = b''.join(((b << 9) | (g << 5) | (r << 1)).to_bytes(2, 'big') for r, g, b in self.pal)
        return bytes(tiles), pb

    def image(self, Z=1):
        from PIL import Image
        im = Image.new('RGB', (N * Z, N * Z))
        for y in range(N):
            for x in range(N):
                r, g, b = self.pal[self.g[y][x]]
                im.paste((r * 36, g * 36, b * 36), (x * Z, y * Z, (x + 1) * Z, (y + 1) * Z))
        return im

    def dump(self):
        return '\n'.join(''.join('0123456789abcdef'[v] for v in r) for r in self.g)


def rom_orig():
    return open(os.path.join(HERE, '..', 'rom', 'Warsong (USA).gen'), 'rb').read()


# character -> the original portrait it starts from
BASE = {59: 9, 24: 3, 36: 2, 35: 5, 33: 7, 28: 57, 34: 62, 23: 13, 60: 67, 46: 72, 49: 66}


K, G1, G2, G3 = 14, 1, 2, 3          # outline black, the three grey ramp slots (dark, mid, light)


def kestrel(p):
    """Momus' old comrade: the lean brown-haired soldier 9, hair gone iron grey, an eyepatch over the left eye"""
    p.recolor({5: G1, 9: G2, 6: K, 11: 11}, (0, 0, 48, 34))
    p.line(10, 21, 5, 15, K); p.line(11, 21, 6, 15, G1)                         # strap behind the temple
    p.line(19, 22, 26, 15, K); p.line(19, 21, 26, 14, G1); p.line(26, 15, 33, 10, K)
    p.paste(['...kkkk...', '..kkkkkk..', '.kkGGkkkk.', '.kkGkkkkk.', '.kkkkkkkk.', '..kkkkkk..', '...kkkk...'], 10, 21,
            {'k': K, 'G': G2})


def _id(p): pass


def vesna(p):
    """Vesna the Valkyrie: the green-eyed girl 3 mirrored, hair gold, blue panel, a pair of white feathers at the temple"""
    p.flip()
    p.setpal(5, (3, 2, 0)); p.setpal(6, (5, 4, 1)); p.setpal(9, (7, 6, 2)); p.setpal(4, (1, 3, 6))
    wing = ['............kkk', '..........kkWWWk', '........kkWWWwwk', '......kkWWWwwwlk', '....kkWWWwwwllk.', '...kWWWwwwlllk..',
            '..kWWwwwllllk...', '.kWwwwllllkkk...', 'kWwwlllkkk......', 'kwllkkk.........', '.kkk............']
    p.paste(wing, 1, 8, {'k': 14, 'W': 15, 'w': 3, 'l': 2})
    p.line(15, 15, 22, 13, 14); p.line(16, 16, 22, 14, 3); p.line(23, 13, 33, 14, 14)      # a silver circlet over the fringe


def seraphine(p):
    """Seraphine the priestess: the purple-haired girl 2, hair platinum, pale blue panel, gold circlet and gem"""
    p.setpal(5, (4, 4, 4)); p.setpal(6, (6, 6, 5)); p.setpal(9, (7, 7, 6)); p.setpal(4, (2, 4, 7))
    p.setpal(10, (7, 6, 0)); p.setpal(8, (1, 3, 7))
    for x, y in ((17, 19), (18, 18), (19, 17), (20, 16), (21, 16), (22, 15), (23, 15), (24, 15), (25, 15), (26, 15), (27, 15), (28, 16),
                 (29, 16), (30, 17), (31, 18), (32, 19)):
        p.px(x, y, 14); p.px(x, y + 1, 10)
    p.paste(['.8.', '888', '.8.'], 23, 13, {'8': 8})
    p.px(24, 14, 15)


def kord(p):
    """Kord the veteran: the scarred long-haired fighter 5, hair and beard-stubble shadow gone copper red"""
    p.setpal(1, (3, 1, 0)); p.setpal(2, (5, 2, 0)); p.setpal(3, (7, 4, 1))


def hadrian(p):
    """Hadrian, scarred captain: the scarred man 7, hair dark brown-black instead of blue"""
    p.setpal(5, (1, 0, 0)); p.setpal(9, (2, 1, 0)); p.setpal(7, (4, 2, 1)); p.setpal(4, (2, 0, 0))


def pale_king(p):
    """The Pale King: Alfador 13 drained - skin and beard the colour of ash and moonlight, the circlet kept"""
    p.setpal(11, (1, 1, 2)); p.setpal(12, (3, 3, 4)); p.setpal(13, (5, 5, 6)); p.setpal(15, (7, 7, 7)); p.setpal(7, (1, 1, 2))
    p.setpal(2, (2, 2, 3)); p.setpal(3, (4, 4, 5)); p.setpal(8, (4, 4, 5))
    p.setpal(4, (1, 0, 2)); p.setpal(5, (2, 0, 3)); p.setpal(9, (1, 0, 2))


def abbot(p):
    """Abbot Crane: the craggy old man 62, the white turban turned into a dark violet cowl, beard kept grey"""
    p.recolor({1: 6, 2: 9, 3: 10, 15: 4}, (0, 0, 48, 19))             # slots 4, 6, 9, 10 are unused by the face
    p.setpal(6, (1, 0, 2)); p.setpal(9, (2, 1, 3)); p.setpal(10, (3, 2, 5)); p.setpal(4, (5, 4, 6))


def herald(p):
    """The Masked Herald: the hooded figure 57 - hood violet, the ornament silver, the face replaced by a white mask"""
    p.setpal(5, (1, 0, 2)); p.setpal(9, (3, 1, 5)); p.setpal(7, (5, 3, 7)); p.setpal(10, (6, 6, 7)); p.setpal(4, (1, 0, 2))
    p.setpal(8, (5, 0, 7))
    p.recolor({11: 14, 12: 14, 13: 14, 15: 14}, (12, 20, 38, 47))
    for y in range(21, 46):
        t = (y - 21)
        hw = 11 - (t * 7 // 24) if y < 40 else max(2, 6 - (y - 40))
        for x in range(25 - hw, 25 + hw + 1):
            edge = x in (25 - hw, 25 + hw) or y in (21, 45)
            lit = x < 25 - hw // 3
            p.px(x, y, 14 if edge else (15 if lit else (3 if x < 25 + hw // 2 else 2)))
    p.paste(['.8k.8k', '8kkk8kk'][0:0] or [], 0, 0, {})
    for x0 in (17, 28):                                   # the eye slits with a violet glint
        p.paste(['.kkkkk.', 'k88kkkk', '.kkkkk.'], x0, 28, {'k': 14, '8': 8})
    for y in range(31, 38): p.px(25, y, 2)               # nose ridge
    p.paste(['kkkkk'], 23, 40, {'k': 14})


def lich(p):
    """The Lich: the skull 67 in sickly green light - cloak dark green, the eyes and the forehead gem burn green"""
    p.setpal(8, (1, 6, 1)); p.setpal(9, (0, 3, 0)); p.setpal(7, (0, 1, 0)); p.setpal(3, (3, 7, 2))


def wyrm(p):
    """Ash Wyrm: the green dragon 72 burnt to charcoal grey, embers kept on the horns and the glowing throat"""
    p.setpal(1, (1, 1, 1)); p.setpal(2, (2, 2, 2)); p.setpal(3, (4, 3, 3))


def leviathan(p):
    """Leviathan: the sea dragon 66 as the game painted it"""
    pass


BUILD = {59: kestrel, 24: vesna, 36: seraphine, 35: kord, 33: hadrian, 28: herald, 34: abbot, 23: pale_king, 60: lich, 46: wyrm,
         49: leviathan}


def build(c, rom):
    p = Pt(BASE[c], rom)
    BUILD[c](p)
    return p
