"""One shared build of the ROM for the static tests, and readers of its tables."""
import struct
from functools import lru_cache
from . import req                                                      # noqa: F401 (sys.path)
from sdd.build.__main__ import build
import gfx


@lru_cache(maxsize=1)
def built():
    b = build()
    return b, b.finish()


def u16(a): return struct.unpack('>H', built()[1][a:a + 2])[0]
def s16(a): return struct.unpack('>h', built()[1][a:a + 2])[0]
def u32(a): return struct.unpack('>I', built()[1][a:a + 4])[0]


def resource(n):
    """decoded tiles of graphics resource n, read through the ROM's own directory"""
    rom = built()[1]
    p = u32(u32(0x58E4) + 4 * n)
    saved, gfx.R = gfx.R, rom
    try:
        return bytes(gfx.decode1(p + 2) if u16(p) == 1 else gfx.decode2(p + 2))
    finally:
        gfx.R = saved


def class_field(cid, off):
    return s16(u32(0xB620) + 128 * cid + off)
