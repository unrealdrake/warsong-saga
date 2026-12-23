"""The only way to change the ROM (NFR-02, NFR-03).

Every patch names its requirement and the original bytes it replaces; patches, extension blocks, work RAM
regions and reserved vectors may never overlap.  A violation stops the build.
"""
import os, re, struct, sys, tomllib

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, 'saga'))            # tooling only: the assembler
sys.path.insert(0, os.path.join(ROOT, 'tools'))           # tooling only: graphics codec
from asm68k import assemble as _assemble

ORIGINAL = os.path.join(ROOT, 'rom', 'Warsong (USA).gen')
DATA = os.path.join(ROOT, 'sdd', 'data')
ORIG_SIZE, MAX_SIZE = 0x80000, 0x200000
VECTORS = range(0x30, 0x60)                               # reserved exception vectors: free for trampolines


class BuildError(Exception):
    pass


def data(name):
    with open(os.path.join(DATA, name + '.toml'), 'rb') as f:
        return tomllib.load(f)


def asm(src, org):
    """assemble, refusing the two forms asm68k silently turns into 0"""
    code = '\n'.join(line.split(';')[0] for line in src.split('\n'))
    bad = re.search(r'\b0x[0-9a-fA-F]+', code) or re.search(r'#\s*[A-Za-z_]\w*', code)
    if bad:
        raise BuildError(f'asm: {bad.group()!r} would assemble as 0')
    return _assemble(src, org)


def _overlap(spans, a, b, what, label):
    for x, y, other in spans:
        if a < y and x < b:
            raise BuildError(f'{what} ${a:X}..${b - 1:X} ({label}) overlaps ${x:X}..${y - 1:X} ({other})')


class Build:
    def __init__(self, src=ORIGINAL):
        with open(src, 'rb') as f:
            self.orig = f.read()
        self.rom = bytearray(b'\xff' * 0x100000)
        self.rom[:len(self.orig)] = self.orig
        self.ptr = ORIG_SIZE
        self.patches = []          # (start, end, requirement) in the original ROM
        self.blocks = []           # (start, end, requirement) in the extension
        self.ram = []              # (start, end, name) work RAM
        self.shared = {}           # values modules pass to each other (table addresses)
        self.deferred = []         # called once before the checksum (tables that grow while modules run)
        self.res_new = []          # graphics resources added to the original 187
        self.res_replaced = {}     # number of an original resource -> its new data

    # ---------------------------------------------------------------- reading the original
    def u16(self, a): return struct.unpack('>H', self.orig[a:a + 2])[0]
    def s16(self, a): return struct.unpack('>h', self.orig[a:a + 2])[0]
    def u32(self, a): return struct.unpack('>I', self.orig[a:a + 4])[0]

    # ---------------------------------------------------------------- patches of the original
    def patch(self, a, new, old, req):
        """replace len(old) bytes at a; `old` must be what the original ROM has there"""
        old = bytes.fromhex(old) if isinstance(old, str) else bytes(old)
        new = bytes(new)
        if len(new) != len(old):
            raise BuildError(f'patch ${a:X} ({req}): {len(new)} bytes for {len(old)}')
        if self.orig[a:a + len(old)] != old:
            raise BuildError(f'patch ${a:X} ({req}): expected {old.hex()}, the ROM has {self.orig[a:a + len(old)].hex()}')
        _overlap(self.patches, a, a + len(old), 'patch', req)
        self.patches.append((a, a + len(old), req))
        self.rom[a:a + len(old)] = new

    def repoint(self, sites, old, new, req):
        """each site holds the 32-bit address `old`; make it `new`"""
        for s in sites:
            self.patch(s, struct.pack('>I', new), struct.pack('>I', old), req)

    def hook(self, a, target, old, req, call=True, fill='4e71'):
        """jsr/jmp target over `old`, padded with nop"""
        old = bytes.fromhex(old) if isinstance(old, str) else bytes(old)
        code = bytes.fromhex('4eb9' if call else '4ef9') + struct.pack('>I', target)
        pad = len(old) - len(code)
        if pad < 0 or pad % 2:
            raise BuildError(f'hook ${a:X} ({req}): {len(old)} bytes cannot hold a jsr/jmp')
        self.patch(a, code + bytes.fromhex(fill) * (pad // 2), old, req)

    def vector(self, slot, target, req):
        """a `jmp target` in the reserved vectors; returns its address (callable with jsr abs.w)"""
        if slot not in VECTORS or slot + 6 > VECTORS.stop:
            raise BuildError(f'vector ${slot:X} is not reserved space')
        self.patch(slot, bytes.fromhex('4ef9') + struct.pack('>I', target), self.orig[slot:slot + 6], req)
        return slot

    # ---------------------------------------------------------------- extension area
    def alloc(self, n, req, align=2):
        self.ptr = (self.ptr + align - 1) // align * align
        a = self.ptr
        self.ptr += n
        if self.ptr > MAX_SIZE:
            raise BuildError(f'ROM full ({req})')
        if self.ptr > len(self.rom):
            self.rom.extend(b'\xff' * (MAX_SIZE - len(self.rom)))
        self.blocks.append((a, a + n, req))
        return a

    def add(self, blob, req, align=2):
        a = self.alloc(len(blob), req, align)
        self.rom[a:a + len(blob)] = blob
        return a

    def code(self, src, req):
        """assemble into a block of exactly the needed size; returns {label: address} with 'start'"""
        size = len(asm(src, ORIG_SIZE)[0])
        a = self.alloc(size, req)
        blob, labels = asm(src, a)
        if len(blob) != size:
            raise BuildError(f'{req}: code size depends on its address')
        self.rom[a:a + size] = blob
        return dict(labels, start=a)

    # ---------------------------------------------------------------- graphics resources
    RES_TABLE, RES_N, RES_SITE = 0x3BA00, 187, 0x58E4

    def resource(self, blob, req):
        """append a graphics resource (already encoded); returns its number"""
        self.res_new.append(self.add(blob, req))
        return self.RES_N + len(self.res_new) - 1

    def replace_resource(self, n, blob, req):
        """the original resource n gets new (already encoded) data"""
        if n in self.res_replaced:
            raise BuildError(f'{req}: resource {n} is replaced twice')
        self.res_replaced[n] = self.add(blob, req)

    def reserve_ram(self, a, n, name):
        _overlap(self.ram, a, a + n, 'RAM', name)
        self.ram.append((a, a + n, name))
        return a

    # ---------------------------------------------------------------- result
    def finish(self):
        for fn in self.deferred:
            fn(self)
        self.deferred = []
        if self.res_new or self.res_replaced:
            ptrs = [self.res_replaced.get(i, self.u32(self.RES_TABLE + 4 * i)) for i in range(self.RES_N)] + self.res_new
            a = self.add(struct.pack(f'>{len(ptrs)}I', *ptrs), 'ART-01 resource directory')
            self.repoint([self.RES_SITE], self.RES_TABLE, a, 'ART-01')
            self.res_new, self.res_replaced = [], {}
        rom = self.rom
        rom[0x1A4:0x1A8] = struct.pack('>I', len(rom) - 1)
        s = sum(struct.unpack(f'>{(len(rom) - 0x200) // 2}H', bytes(rom[0x200:]))) & 0xFFFF
        rom[0x18E:0x190] = struct.pack('>H', s)
        return bytes(rom)
