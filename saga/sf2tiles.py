"""Shining Force II reference tiles (2026-12-17): decompress the map tilesets of the user's own SF2 ROM so they can
be studied and redrawn in Warsong's style.  Nothing from SF2 goes into the Warsong ROM directly.

ROM facts (US version): long at $64000 -> tileset pointer table, $64004 -> palette pointer table (32 bytes each), $64008 -> map
table.  Map entry: palette index, 5 tileset indices ($FF none), then pointers (blocks, layout, ...).  $1E48 is the
game's own decompressor (a0 = source, a1 = destination); we run it in a 68000 emulator (unicorn).
Current map number in RAM: $FFF711."""
import os, struct, sys
from unicorn import Uc, UC_ARCH_M68K, UC_MODE_BIG_ENDIAN
from unicorn.m68k_const import UC_M68K_REG_A0, UC_M68K_REG_A1, UC_M68K_REG_A7, UC_CPU_M68K_M68000

HERE = os.path.dirname(os.path.abspath(__file__))
ROM = os.path.join(HERE, '..', 'rom', 'Shining Force II (U).bin')
STOP = 0x00FFFFF0


class SF2:
    def __init__(self, path=ROM):
        self.rom = open(path, 'rb').read()
        L = self.L
        self.tilesets, self.palettes, self.maps = L(0x64000), L(0x64004), L(0x64008)

    def L(self, a): return struct.unpack_from('>I', self.rom, a)[0]

    def decompress(self, src, size=0x4000):
        mu = Uc(UC_ARCH_M68K, UC_MODE_BIG_ENDIAN)
        mu.ctl_set_cpu_model(UC_CPU_M68K_M68000)
        mu.mem_map(0, 0x200000); mu.mem_write(0, self.rom)
        mu.mem_map(0xFF0000, 0x10000)
        sp = 0xFFFE00
        mu.mem_write(sp, struct.pack('>I', STOP))
        mu.reg_write(UC_M68K_REG_A7, sp)
        mu.reg_write(UC_M68K_REG_A0, src)
        mu.reg_write(UC_M68K_REG_A1, 0xFF8000)
        mu.emu_start(0x1E48, STOP, count=20_000_000)
        return bytes(mu.mem_read(0xFF8000, size))

    def tileset(self, i):
        return self.decompress(self.L(self.tilesets + 4 * i))

    def palette(self, i):
        """-> 16 RGB tuples from Mega Drive colour words"""
        out = []
        for k in range(16):
            w = struct.unpack_from('>H', self.rom, self.L(self.palettes + 4 * i) + 2 * k)[0]
            out.append((((w >> 1) & 7) * 36, ((w >> 5) & 7) * 36, ((w >> 9) & 7) * 36))
        return out

    def map_entry(self, m):
        p = self.L(self.maps + 4 * m)
        return self.rom[p], list(self.rom[p + 1:p + 6]), p


def sheet(out_dir):
    """every tileset as 16x8 tiles of 8 px, coloured with the palette of the first map that uses it"""
    from PIL import Image, ImageDraw
    s = SF2()
    uses = {}
    m = 0
    while True:
        p = s.L(s.maps + 4 * m)
        if not (0x60000 <= p < 0x200000) or m > 120: break
        pal, ts, _ = s.map_entry(m)
        for t in ts:
            if t != 0xFF: uses.setdefault(t, []).append((m, pal))
        m += 1
    os.makedirs(out_dir, exist_ok=True)
    for t, ms in sorted(uses.items()):
        data = s.tileset(t)
        pal = s.palette(ms[0][1])
        im = Image.new('RGB', (128, 64))
        px = im.load()
        for k in range(128):
            for y in range(8):
                for x in range(8):
                    b = data[k * 32 + y * 4 + x // 2]
                    c = (b >> 4) if x % 2 == 0 else b & 15
                    px[(k % 16) * 8 + x, (k // 16) * 8 + y] = pal[c]
        im.resize((256, 128), Image.NEAREST).save(os.path.join(out_dir, 'ts%02x.png' % t))
    return uses, m


if __name__ == '__main__':
    u, n = sheet(os.path.join(HERE, '..', 'out', 'sf2', 'tiles'))
    print(n, 'maps;', len(u), 'tilesets used:', {('%02x' % k): [m for m, _ in v][:6] for k, v in sorted(u.items())})
