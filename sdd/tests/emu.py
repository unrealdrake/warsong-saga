"""Real-emulator helpers (NFR-04): Genesis Plus GX through the test driver saga/harness.py (tooling).

The test ROM is the normal build plus an exception trap: a CPU exception stores the registers at $FF0F00.
"""
import os, sys, tempfile
from functools import lru_cache
from . import req                                                      # noqa: F401
from sdd.build import core
from sdd.build.__main__ import build

sys.path.insert(0, os.path.join(core.ROOT, 'saga'))
from harness import Harness, BOOT, HIRE_DEPLOY

PARTY_CLASS = 0xFF3004          # word per hero: his class
SHOTS = os.path.join(core.ROOT, 'out', 'sdd', 'emu')


def debug_build(extra=()):
    b = build()
    for m in extra:
        m.apply(b)
    L = b.code('''
        movem.l d0-d7/a0-a7,$ff0f00.l
        move.l  (sp),$ff0f40.l
        move.l  4(sp),$ff0f44.l
lp:     bra.w   lp''', 'NFR-04')
    for v in range(2, 12):
        b.patch(4 * v, L['start'].to_bytes(4, 'big'), b.orig[4 * v:4 * v + 4], 'NFR-04')
    return b.finish()


@lru_cache(maxsize=1)
def rom_path():
    path = os.path.join(tempfile.mkdtemp(prefix='sdd-'), 'debug.gen')
    with open(path, 'wb') as f:
        f.write(debug_build())
    return path


def start(path, scenario=1, party=None):
    """new game -> scenario n at its first preparation screen; `party` {hero: class} is applied there"""
    h = Harness(path)
    h.tokens(BOOT)
    h.r.pokew(0xFFAEAC, scenario - 1)
    for hero, cls in (party or {}).items():         # the party table and the unit record already made of it
        h.r.pokew(PARTY_CLASS + 2 * hero, cls)
        for u in h.units():
            if u['char'] == hero and u['g'] < 8:
                h.r.poke(0xFF0000 | h.group_ptr(u['g']) & 0xFFFF, bytes([cls]))
    h.tokens(HIRE_DEPLOY)
    return h


def shot(h, name):
    os.makedirs(SHOTS, exist_ok=True)
    h.shot(os.path.join(SHOTS, name + '.png'))
