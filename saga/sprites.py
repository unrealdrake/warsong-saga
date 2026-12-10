"""New map/battle sprites for the new classes: recolours of a base sprite plus hand-placed details.

Palette indices of the unit palette (CRAM line 2):
 1 tan  2 brown  3 red  4 dark red  5 light grey  6 green  7 dark green  8 pale blue
 9 skin/orange  10 blue  11 dark blue  12 grey  13 dark grey  14 black  15 white
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'tools'))
import gfx
from gfxenc import encode2

LAYOUT = [(0, 0), (0, 1), (1, 0), (1, 1)]      # tile k of a 16x16 frame: column-major

# recolour maps
BLACK = {5: 13, 12: 13, 15: 12, 8: 12, 1: 13, 2: 14, 6: 13, 7: 14, 10: 13, 11: 14}
GOLD = {5: 1, 12: 2, 15: 9, 8: 1, 6: 9, 7: 2, 10: 1, 11: 2}
PALE = {9: 8, 1: 5, 2: 12, 3: 12, 4: 13, 6: 8, 7: 12, 10: 8, 11: 12}
RED = {6: 3, 7: 4, 10: 3, 11: 4, 8: 9}
GREEN = {3: 6, 4: 7, 10: 6, 11: 7, 1: 6, 2: 7}
WHITE = {2: 5, 4: 12, 3: 5, 12: 5, 13: 12, 6: 15, 7: 5, 10: 15, 11: 5}
BLUE = {6: 10, 7: 11, 3: 10, 4: 11, 2: 11}
TEAL = {3: 8, 4: 10, 6: 8, 7: 10, 2: 11}
PURPLE = {6: 3, 7: 11, 10: 3, 5: 8, 12: 11}
GHOST = {1: 8, 2: 12, 3: 8, 4: 12, 5: 8, 6: 8, 7: 12, 9: 8, 10: 8, 11: 12, 13: 12}
EMBER = {5: 12, 12: 13, 15: 9, 8: 3, 1: 13, 2: 14, 6: 3, 7: 4}
BONE = {1: 15, 2: 5, 3: 5, 4: 12, 6: 5, 7: 12, 9: 15, 10: 12, 11: 13}
ROT = {1: 7, 2: 13, 9: 6, 3: 7, 4: 13, 5: 12, 15: 5}


def comp(*maps):
    out = {}
    for v in range(16):
        x = v
        for m in maps:
            x = m.get(x, x)
        if x != v:
            out[v] = x
    return out


def frames(tiles, n):
    """tiles: list of 64-px lists -> list of 16x16 frames (list of rows)"""
    out = []
    for f in range(n):
        fr = [[0] * 16 for _ in range(16)]
        for k, (tx, ty) in enumerate(LAYOUT):
            px = tiles[f * 4 + k]
            for i, v in enumerate(px):
                fr[ty * 8 + i // 8][tx * 8 + i % 8] = v
        out.append(fr)
    return out


def unframe(fr, tiles, f):
    for k, (tx, ty) in enumerate(LAYOUT):
        tiles[f * 4 + k] = [fr[ty * 8 + i // 8][tx * 8 + i % 8] for i in range(64)]


def bbox(fr):
    pts = [(x, y) for y in range(16) for x in range(16) if fr[y][x]]
    if not pts:
        return 8, 4, 8
    y0 = min(y for x, y in pts)
    top = [x for x, y in pts if y <= y0 + 2]
    return sum(top) // len(top), y0, max(y for x, y in pts)


def put(fr, x, y, c):
    if 0 <= x < 16 and 0 <= y < 16:
        fr[y][x] = c


# ---- details (drawn relative to the top of the head) ----
def crown(fr, c=9):
    x, y, _ = bbox(fr)
    y = max(y, 2)
    for dx in range(-2, 3):
        put(fr, x + dx, y - 1, c)
    for dx in (-2, 0, 2):
        put(fr, x + dx, y - 2, c)
    put(fr, x, y - 1, 3)


def horns(fr, c=15):
    x, y, _ = bbox(fr)
    y = max(y, 2)
    for dx in (-3, 3):
        put(fr, x + dx, y, c); put(fr, x + dx + (1 if dx < 0 else -1) * 0, y - 1, c)
        put(fr, x + dx + (-1 if dx < 0 else 1), y - 2, c)


def mask(fr):
    x, y, _ = bbox(fr)
    for dy in (1, 2, 3, 4):
        for dx in (-2, -1, 0, 1, 2):
            put(fr, x + dx, y + dy, 15 if abs(dx) < 2 or dy in (2, 3) else 5)
    put(fr, x - 1, y + 2, 14); put(fr, x + 1, y + 2, 14); put(fr, x, y + 4, 3)


def eyes(fr, c=3):
    x, y, _ = bbox(fr)
    put(fr, x - 1, y + 2, c); put(fr, x + 1, y + 2, c)


def hood(fr, c=13):
    x, y, _ = bbox(fr)
    for dx in range(-2, 3):
        put(fr, x + dx, y - 1, c)
    for dy in range(0, 4):
        put(fr, x - 3, y + dy, c); put(fr, x + 3, y + dy, c)


def halo(fr):
    x, y, _ = bbox(fr)
    y = max(y, 2)
    for dx in range(-2, 3):
        put(fr, x + dx, y - 2, 9)
    put(fr, x - 3, y - 1, 9); put(fr, x + 3, y - 1, 9)


def wings(fr, c=15):
    x, y, b = bbox(fr)
    for i in range(5):
        put(fr, 1 + i // 2, y + 2 + i, c); put(fr, 14 - i // 2, y + 2 + i, c)
        put(fr, 0, y + 3 + i, 5); put(fr, 15, y + 3 + i, 5)


def shield(fr, c=8, emblem=3):
    for yy in range(7, 13):
        w = 2 if yy < 11 else 1
        for xx in range(2 - w + 1, 3 + w):
            put(fr, xx, yy, c)
    put(fr, 2, 9, emblem); put(fr, 2, 10, emblem)


def pike(fr):
    for yy in range(2, 16):
        put(fr, 13, yy, 2)
    put(fr, 13, 0, 15); put(fr, 13, 1, 5); put(fr, 12, 2, 5); put(fr, 14, 2, 5)


def cross(fr, c=3):
    x, y, b = bbox(fr)
    cy = (y + b) // 2 + 1
    for d in (-1, 0, 1):
        put(fr, x + d, cy, c); put(fr, x, cy + d, c)


def staff(fr, gem=8):
    for yy in range(3, 16):
        put(fr, 1, yy, 2)
    put(fr, 1, 2, gem); put(fr, 0, 2, gem); put(fr, 2, 2, gem); put(fr, 1, 1, 15)


def star(fr):
    x, y, _ = bbox(fr)
    put(fr, x, y - 3, 15); put(fr, x - 1, y - 2, 9); put(fr, x + 1, y - 2, 9); put(fr, x, y - 2, 15)


def crossbow(fr):
    for xx in range(9, 16):
        put(fr, xx, 8, 2)
    for yy in range(6, 11):
        put(fr, 12, yy, 12)


def harp(fr):
    for yy in range(7, 13):
        put(fr, 13, yy, 9)
    for xx in range(10, 13):
        put(fr, xx, 7, 9)
    for yy in range(8, 12):
        put(fr, 11, yy, 15)


def skull(fr):
    x, y, _ = bbox(fr)
    for dy in (0, 1, 2):
        for dx in (-1, 0, 1):
            put(fr, x + dx, y + dy, 15)
    put(fr, x - 1, y + 1, 14); put(fr, x + 1, y + 1, 14)


def flames(fr):
    for xx in range(0, 16, 3):
        _, y, b = bbox(fr)
        put(fr, xx, b, 9); put(fr, xx + 1, b - 1, 3)


# new class -> (base class, recolour, details)
SPRITES = {
    91: (7, WHITE, [halo]),                      # Sword Saint
    92: (8, GOLD, [crown]),                      # High King
    93: (16, BLUE, [star, shield]),              # Rune Knight
    94: (9, GREEN, [star]),                      # Star Ranger
    95: (13, comp(GOLD, RED), [shield, crown]),         # Cavalier Lord
    96: (16, {1: 8, 2: 11, 3: 10, 4: 11, 6: 3, 7: 4, 9: 8}, [eyes, star]),                    # Spellblade
    97: (19, BLACK, [shield]),                   # Bastion
    98: (22, TEAL, [crown]),                     # Tide Lord
    99: (23, {15: 9, 5: 3, 12: 4, 8: 3, 6: 3, 7: 4}, [horns]),                      # Dragon Lord
    100: (27, PURPLE, [star, staff]),            # Archsage
    101: (28, GOLD, [halo, cross]),             # Hierophant
    102: (31, WHITE, [harp, halo]),              # Songkeeper
    103: (32, WHITE, [wings, halo]),             # Seraph
    104: (54, GHOST, [crown, eyes]),             # Pale King
    105: (39, BLACK, [horns, eyes]),             # Death Knight
    106: (50, GHOST, [skull, hood, staff]),      # Lich
    107: (52, PURPLE, [mask, hood]),             # Herald
    108: (59, EMBER, [flames]),                  # Ash Wyrm
    109: (23, WHITE, [wings]),                   # Valkyrie
    110: (37, RED, [horns]),                     # Warlord
    111: (46, BLACK, [hood, cross]),             # Dark Bishop
    112: (50, ROT, [skull, staff]),              # Grave Lord
    113: (83, ROT, [eyes]),                      # Ghoul
    114: (77, BONE, [skull]),                    # Bone Archer
    115: (76, {1: 13, 2: 14, 9: 12, 3: 13, 4: 14, 5: 12, 6: 13, 7: 14}, [eyes]),                    # Dread Rider
    116: (88, GHOST, [eyes]),                    # Wraith
    117: (79, BLUE, [pike]),                     # Pikeman
    118: (66, WHITE, [cross]),                   # Holy Knight
    119: (67, GREEN, [crossbow]),                # Crossbowman
    120: (71, WHITE, [cross, shield]),           # Templar
    121: (87, GREEN, []),                        # Sea Serpent
    122: (70, {1: 3, 2: 4, 9: 3, 5: 9, 15: 9, 6: 3, 7: 4}, [horns]),                     # Drake
}


def make(base_res, recolour, details):
    g = gfx.decode_res(base_res)
    n = len(g) // 32
    tiles = [gfx.tile_px(g, t) for t in range(n)]
    tiles = [[recolour.get(v, v) for v in t] for t in tiles]
    frs = frames(tiles, 2)
    for f, fr in enumerate(frs):
        for d in details:
            d(fr)
        unframe(fr, tiles, f)
    out = bytearray()
    for t in tiles:
        for i in range(0, 64, 2):
            out.append((t[i] << 4) | t[i + 1])
    return bytes(out)


def build(sprite_res_of_class):
    """-> {class: encoded type-2 resource}"""
    return {c: encode2(make(sprite_res_of_class(base), rc, det)) for c, (base, rc, det) in SPRITES.items()}


if __name__ == '__main__':
    from PIL import Image, ImageDraw
    from sprites_view import PAL
    spr = lambda c: gfx.w(0x2C48C + 2 * c)
    Z, items = 4, list(SPRITES.items())
    cell = (16 * Z * 3 + 20, 16 * Z + 16)
    im = Image.new('RGB', (cell[0] * 6, cell[1] * ((len(items) + 5) // 6)), (40, 40, 40))
    d = ImageDraw.Draw(im)
    def blit(fr, x0, y0):
        for y in range(16):
            for x in range(16):
                if fr[y][x]:
                    d.rectangle([x0 + x * Z, y0 + y * Z, x0 + x * Z + Z - 1, y0 + y * Z + Z - 1], fill=PAL[fr[y][x]])
    for k, (c, (base, rc, det)) in enumerate(items):
        data = make(spr(base), rc, det)
        new = frames([gfx.tile_px(data, t) for t in range(8)], 2)
        old = frames([gfx.tile_px(gfx.decode_res(spr(base)), t) for t in range(8)], 1)
        x0, y0 = (k % 6) * cell[0], (k // 6) * cell[1]
        blit(old[0], x0, y0 + 14); blit(new[0], x0 + 16 * Z + 6, y0 + 14); blit(new[1], x0 + 32 * Z + 12, y0 + 14)
        d.text((x0, y0), f'{c} (base {base})', fill=(255, 255, 0))
    im.save('out/newsprites.png')
