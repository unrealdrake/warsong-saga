"""ROM buffer with an allocator for the extension area and safe patch helpers."""
import struct

ORIG_SIZE = 0x80000


class Rom:
    def __init__(self, data, size=0x100000):     # grows to 2 MB in alloc() when needed (SRAM sits at $200001)
        self.b = bytearray(size)
        self.b[:] = b'\xff' * size
        self.b[:len(data)] = data
        self.orig = bytes(data)
        self.ptr = ORIG_SIZE
        import os
        if os.environ.get('SAGA_EXT_HI'): self.ptr = 0x100000      # test build: every addition above 1 MB
        self.log = []

    # --- raw access ---
    def u8(self, a): return self.b[a]
    def u16(self, a): return struct.unpack('>H', self.b[a:a + 2])[0]
    def s16(self, a): return struct.unpack('>h', self.b[a:a + 2])[0]
    def u32(self, a): return struct.unpack('>I', self.b[a:a + 4])[0]
    def o16(self, a): return struct.unpack('>H', self.orig[a:a + 2])[0]
    def o32(self, a): return struct.unpack('>I', self.orig[a:a + 4])[0]
    def w8(self, a, v): self.b[a] = v & 0xFF
    def w16(self, a, v): self.b[a:a + 2] = struct.pack('>H', v & 0xFFFF)
    def w32(self, a, v): self.b[a:a + 4] = struct.pack('>I', v & 0xFFFFFFFF)

    def put(self, a, data): self.b[a:a + len(data)] = data

    # --- allocation in the extension area ---
    def alloc(self, n, align=2):
        while self.ptr % align: self.ptr += 1
        a = self.ptr
        self.ptr += n
        if self.ptr > len(self.b):
            # Leave smaller builds at 1 MiB. The expanded art uses the next
            # standard cartridge size and the existing absolute addresses.
            if self.ptr > 0x200000:
                raise MemoryError('ROM full')
            self.b.extend(b'\xff' * (0x200000 - len(self.b)))
        return a

    def add(self, data, align=2):
        a = self.alloc(len(data), align)
        self.put(a, data)
        return a

    # --- patches with verification of the original bytes ---
    def patch(self, a, new, old=None, why=''):
        if old is not None and bytes(self.orig[a:a + len(old)]) != bytes(old):
            raise ValueError(f'patch @{a:x} ({why}): expected {bytes(old).hex()} got {self.orig[a:a+len(old)].hex()}')
        self.put(a, new)
        self.log.append((a, why))

    def repoint(self, sites, old, new, why=''):
        """Replace a 32-bit absolute address operand at each site (address of the long)."""
        for s in sites:
            if self.o32(s) != old:
                raise ValueError(f'repoint @{s:x} ({why}): expected {old:x} got {self.o32(s):x}')
            self.w32(s, new)
        self.log.append((sites[0], f'{why}: {old:x} -> {new:x} at {len(sites)} site(s)'))

    def find_long_refs(self, v, lo=0x200, hi=ORIG_SIZE):
        return [i for i in range(lo, hi - 3, 2) if self.o32(i) == v]

    def finish(self):
        self.w32(0x1A4, len(self.b) - 1)
        s = 0
        for a in range(0x200, len(self.b), 2):
            s = (s + self.u16(a)) & 0xFFFF
        self.w16(0x18E, s)
        return bytes(self.b)
