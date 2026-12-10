"""screenshots of AI Treat: python vis.py ROM N HP OUTDIR"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fastram import harness
ROM, N, HP, OUT = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
os.makedirs(OUT, exist_ok=True)
h = harness.Harness(ROM); h.start_scenario(N); h.r.run(300); h.finish_dialogs()
h.end_phase(); h.finish_dialogs()
ram = h.ram()
for g in range(8, 16):
    q = int.from_bytes(ram[0x517C + 64 * g:0x5180 + 64 * g], 'big') & 0xFFFF
    if q and not ram[q + 2] & 6: h.r.poke(0xFF0000 + q + 3, bytes([HP]))
h.tokens('B w40 B w40 START w60 C w60 C w60')
n = 0; last = None; f = 0; t0 = h.turn()
while f < 20000 and n < 12 and h.turn() == t0:
    h.r.run(4, 'C'); h.r.run(4); f += 8
    ram = h.ram()
    on = ram[0xF120] << 8 | ram[0xF121]
    st = (on, ram[0xEF25] & 4, ram[0xF126+1], ram[0xF128+1])
    if on == 0xE and st[1] and st != last:
        for k in range(6):
            h.r.run(12); h.shot(os.path.join(OUT, 'tr%02d_%d.png' % (n, k)))
        n += 1
    last = st
print('shots', n, 'frames', f)
