import sys, os
sys.path.insert(0, 'saga')
from harness import Harness
rom, n, pick = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
out = 'out/test/mech'
h = Harness(rom); h.start_scenario(n); h.r.run(300); h.finish_dialogs()
ram = h.ram(); gp = h.l(0xFF311A, ram) & 0xFFFF; gx, gy = ram[gp + 0xB], ram[gp + 0xC]
units = []
for k in range(256):
    p = h.l(0xFF517C + 4 * k, ram) & 0xFFFF
    if p: units.append((k, ram[p], p))
g = [u for u in units if u[0] >= 128 and u[1] == pick][0][0] // 16
mem = [u for u in units if u[0] // 16 == g]
ring = [(gx + 1, gy), (gx + 2, gy), (gx + 1, gy + 1), (gx + 1, gy - 1), (gx + 2, gy + 1), (gx + 2, gy - 1), (gx + 3, gy), (gx + 2, gy + 2), (gx + 2, gy - 2)]
for u, (x, y) in zip(mem, ring): h.r.poke(0xFF0000 + u[2] + 0xB, bytes([x, y]))
h.r.run(30)
seq = sys.argv[4].split(',')
for i, t in enumerate(seq):
    h.tokens(t); h.r.run(int(os.environ.get('W', '40')))
    h.shot(out + '/p%02d.png' % i)
k = 0
for f in range(int(os.environ.get('F', '40'))):
    h.r.run(10); h.shot(out + '/q%03d.png' % f)
print('exc', h.exception())
