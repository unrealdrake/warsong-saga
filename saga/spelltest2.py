import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness import Harness
rom, cls, sid = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
h = Harness(rom); h.start_scenario(21); h.r.run(300); h.finish_dialogs()
ram = h.ram(); p = h.l(0xFF311A, ram) & 0xFFFF
gx, gy = ram[p + 0xb], ram[p + 0xc]
h.r.poke(0xFF0000 + p, bytes([cls])); h.r.poke(0xFF0000 + p + 6, bytes([48]))
q = h.group_ptr(8, ram) & 0xFFFF
h.r.poke(0xFF0000 + q + 0xb, bytes([gx, gy + 3]))
def troops():
    ram = h.ram(); out = 0
    for g in range(8, 16):
        for s in range(16):
            u = h.l(0xFF517C + g * 64 + 4 * s, ram) & 0xFFFF
            if u and not ram[u + 2] & 6: out += ram[u + 3]
    return out
def status():
    ram = h.ram(); out = []
    for g in range(8, 16):
        for s in range(16):
            u = h.l(0xFF517C + g * 64 + 4 * s, ram) & 0xFFFF
            if u and ram[u + 2] & 0x30: out.append((g, s, hex(ram[u + 2])))
    return out
before = troops(); st0 = status()
h.tokens('B w40 C w60 DOWN w30 DOWN w30 C w60 C w60 C w60 C w300 C w300 C w300 C w300')
ram = h.ram()
print(f'class {cls} spell {sid}: cast={h.w(0xF120)} mp {48}->{ram[p+6]} enemy troops {before}->{troops()} flags {st0}->{status()} exc={h.exception()}')
