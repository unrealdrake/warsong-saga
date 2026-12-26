"""Updated map art and the scripted commander attack poses."""

import json
import struct
from functools import lru_cache
from pathlib import Path

# These classes keep their dedicated battle effects and original frame selectors.
NATIVE = {92, 94, 100, 101, 104, 123}
STAND, WIND, ADVANCE, STRIKE, FOLLOW, RECOVER = range(6)
TILE = {STAND: 10, STRIKE: 19, WIND: 28, ADVANCE: 37, FOLLOW: 46, RECOVER: 55}
ORDER = tuple(sorted(TILE, key=TILE.get))


@lru_cache(maxsize=1)
def art():
    path = Path(__file__).with_suffix('.json')
    return {int(cid): unit for cid, unit in json.loads(path.read_text(encoding='utf-8')).items()}


def scripted(cid):
    return cid in art() and cid not in NATIVE


def tiles(frame):
    h, w = len(frame), len(frame[0])
    return bytes(
        (frame[y+dy][x+dx] << 4) | frame[y+dy][x+dx+1]
        for x in range(0, w, 8)
        for y in range(0, h, 8)
        for dy in range(8)
        for dx in range(0, 8, 2)
    )


def large(frame):
    # A formerly small actor has the same width and foot line when its art
    # is used in the enlarged hardware sprite.
    if len(frame) == 24:
        return frame
    return [[0]*24 for _ in range(7)] + [[0]*4+row+[0]*4 for row in frame] + [[0]*24]


def resource(cid, original):
    unit = art().get(cid)
    if unit is None:
        return original
    base = b''.join(tiles(frame) for frame in unit['walk']) + original[8*32:10*32]
    if cid == 104:
        return base
    order = ORDER if scripted(cid) else (STAND, STRIKE, WIND)
    battle = b''.join(tiles(large(unit['battle'][pose])) for pose in order)
    tail = b'' if scripted(cid) else original[37*32:]
    return base + battle + tail


SWING = 11        # ticks of one attack (+ the end tick = 12, the original commanders' pace)


def pace(ticks):
    """2026-12-26: the scripted attacks ran 18-24 ticks a swing against the original 12 - the same phases in SWING"""
    out = [max(1, t * SWING // sum(ticks)) for t in ticks]
    while sum(out) < SWING:
        k = max(range(len(out)), key=lambda i: ticks[i] / (out[i] + 1))
        out[k] += 1
    while sum(out) > SWING and max(out) > 1:
        out[out.index(max(out))] -= 1
    return out


def scripts():
    """Tables shared by the existing ATKX interpreter."""
    ids = sorted(cid for cid in art() if scripted(cid))
    offsets, sockets, steps = bytearray(), bytearray(), bytearray()
    for cid in ids:
        unit = art()[cid]
        offsets.extend(struct.pack('>H', len(steps)))
        event = next(phase for phase in unit['timeline'] if phase.get('release'))
        x, y = unit['socket']
        left, top = (4, 7) if len(unit['battle'][0]) == 16 else (0, 0)
        sockets.extend(struct.pack('bb', x-12+left+event['x'], y-24+top+event['y']))
        for phase, ticks in zip(unit['timeline'], pace([q['ticks'] for q in unit['timeline']])):
            for tick in range(ticks):
                flag = int(tick == 0 and phase.get('release', False))
                steps.extend(struct.pack('BbbB', TILE[phase['pose']], phase['x'], phase['y'], flag))
        steps.extend(bytes((TILE[STAND], 0, 0, 2)))
    indices = bytes(ids.index(cid) if cid in ids else 255 for cid in range(ids[0], ids[-1]+1))
    return ids[0], indices, bytes(offsets), bytes(sockets), bytes(steps), len(ids)
