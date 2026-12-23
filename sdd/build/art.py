"""ART-01, ART-02: pack the approved frames (sdd/assets/sprites.json) into the engine's sprite resources.

Resource layout: walk1 (tiles 0-3), walk2 (4-7), projectile 16x8 (8-9), battle poses from tile 10:
16x16 poses of 4 tiles or 24x24 poses of 9 tiles, column order.  24x24 pose order (stand, strike, wind-up,
advance, follow, recover) keeps the first three where the engine's large-sprite handler looks for them.
"""
import json, os
from functools import lru_cache
from . import core
import gfx                                   # tools/gfx.py: resource decoder
from gfxenc import encode2                   # saga/gfxenc.py: resource encoder (tooling)

GIANT = 104      # CMB-12: a 48x80 body drawn by its own routine, tiles after the map frames (assets/giant104.json)


@lru_cache(maxsize=1)
def assets():
    with open(os.path.join(core.ROOT, 'sdd', 'assets', 'sprites.json')) as f:
        raw = json.load(f)
    frame = lambda rows: [[int(ch, 16) for ch in r] for r in rows]
    return {int(c): {k: [frame(x) for x in v] if k != 'proj' else frame(v) for k, v in u.items()}
            for c, u in raw.items()}


def tiles(px):
    """pixels (width and height multiples of 8) -> 4bpp tiles in column order"""
    out = bytearray()
    for tx in range(len(px[0]) // 8):
        for ty in range(len(px) // 8):
            for y in range(8):
                for x in range(0, 8, 2):
                    out.append((px[ty * 8 + y][tx * 8 + x] << 4) | px[ty * 8 + y][tx * 8 + x + 1])
    return bytes(out)


def original_tiles(b, res):
    """tiles of an original graphics resource"""
    p = b.u32(b.RES_TABLE + 4 * res)
    saved, gfx.R = gfx.R, b.orig
    try:
        kind = b.u16(p)
        return bytes(gfx.decode1(p + 2) if kind == 1 else gfx.decode2(p + 2))
    finally:
        gfx.R = saved


def sprite_tiles(b, cid):
    u = assets()[cid]
    out = b''.join(tiles(f) for f in u['walk']) + tiles(u['proj'])
    if cid == GIANT:
        with open(os.path.join(core.ROOT, 'sdd', 'assets', 'giant104.json')) as f:
            return out + bytes.fromhex(json.load(f)['tiles'])
    return out + b''.join(tiles(f) for f in u['battle'])


def add_resources(b, ids):
    """{class: resource number}"""
    return {c: b.resource(encode2(sprite_tiles(b, c)), 'ART-01') for c in ids}
