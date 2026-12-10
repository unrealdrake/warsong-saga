import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fastram import harness
ROM, N, OUT = sys.argv[1], int(sys.argv[2]), sys.argv[3]
os.makedirs(OUT, exist_ok=True)
h = harness.Harness(ROM); h.start_scenario(N); h.r.run(300); h.finish_dialogs(); h.r.run(60)
ram = h.ram()
def grp(g):
    out = []
    for k in range(16):
        q = int.from_bytes(ram[0x517C + 4*(16*g+k):0x5180 + 4*(16*g+k)], 'big') & 0xFFFF
        if q: out.append((k, q))
    return out
for k, q in grp(0):
    h.r.poke(0xFF0000 + q + 3, bytes([5 if k == 0 else 3]))
ram = h.ram()
def show(tag):
    ram = h.ram(); print(tag, [(k, ram[q+3], ram[q+0xB], ram[q+0xC], ram[q+2]) for k, q in grp(0)], 'cur', ram[0xF028:0xF02C].hex())
show('before')
h.shot(os.path.join(OUT, 'a.png'))
h.tokens('C w40'); h.shot(os.path.join(OUT, 'b.png'))
h.tokens('DOWN w20 DOWN w20 DOWN w20'); h.shot(os.path.join(OUT, 'c.png'))
h.tokens('C w60'); h.shot(os.path.join(OUT, 'd.png'))
h.tokens('C w60 w200'); h.shot(os.path.join(OUT, 'e.png'))
show('after cmd treat')
