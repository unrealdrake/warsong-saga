"""Encoder for Warsong graphics resources (type 2: bitplanes with a byte mask) + resource table."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'tools'))
import gfx

RES_TABLE, RES_N = 0x3BA00, 187


def encode2(tiles4bpp):
    """tiles4bpp: bytes, 32 per tile (packed 4bpp, high nibble = left pixel) -> type-2 resource body"""
    masks, raw = bytearray(), bytearray()
    for t in range(len(tiles4bpp) // 32):
        tile = tiles4bpp[32 * t:32 * t + 32]
        px = []
        for b in tile:
            px += [b >> 4, b & 15]
        buf = bytearray(32)
        for row in range(8):
            for x in range(8):
                v = px[row * 8 + x]
                for k, off in enumerate((0x18, 0x08, 0x10, 0x00)):     # msb plane first
                    if v & (8 >> k):
                        buf[off + row] |= 0x80 >> x
        for q in range(4):
            m = 0
            for bit in range(8):
                byte = buf[q * 8 + bit]
                if byte:
                    m |= 0x80 >> bit
                    raw.append(byte)
            masks.append(m)
    body = bytes([0x00, 0x01]) + len(masks).to_bytes(2, 'big') + bytes(masks) + bytes(raw)
    return (2).to_bytes(2, 'big') + body


def decode2_bytes(data):
    """decode a type-2 resource given as bytes (for round-trip tests)"""
    saved = gfx.R
    try:
        gfx.R = data + b'\0' * 16
        return gfx.decode2(2)
    finally:
        gfx.R = saved


class Resources:
    def __init__(self, rom):
        self.rom = rom
        self.ptr = [rom.o32(RES_TABLE + 4 * i) for i in range(RES_N)]

    def add(self, data):
        self.ptr.append(self.rom.add(data))
        return len(self.ptr) - 1

    def finish(self):
        a = self.rom.add(b''.join(p.to_bytes(4, 'big') for p in self.ptr))
        self.rom.repoint([0x58E4], RES_TABLE, a, 'graphics resources')


if __name__ == '__main__':
    for res in (30, 94, 112, 59):
        g = gfx.decode_res(res)
        enc = encode2(g)
        back = decode2_bytes(enc)
        print(res, len(g), 'roundtrip', back[:len(g)] == g, 'size', len(enc))
