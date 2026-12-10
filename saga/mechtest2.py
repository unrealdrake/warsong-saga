import sys
sys.path.insert(0, 'saga')
from harness import Harness
rom = sys.argv[1]
def units(h):
    ram = h.ram(); r = []
    for k in range(256):
        p = h.l(0xFF517C + 4 * k, ram) & 0xFFFF
        if p: r.append((k, ram[p], ram[p + 2], p))
    return r
def setup(n):
    h = Harness(rom); h.start_scenario(n); h.r.run(300); h.finish_dialogs()
    ram = h.ram(); gp = h.l(0xFF311A, ram) & 0xFFFF
    h.r.poke(0xFF0000 + gp, bytes([97])); h.r.poke(0xFF0000 + gp + 8, bytes([9]))
    return h
# S39: ghouls -> wraiths on turn 3
h = setup(39); b = sorted({u[1] for u in units(h) if u[0] >= 128})
h.set_turn(2); h.end_phase(); h.r.run(200); h.finish_dialogs()
a = sorted({u[1] for u in units(h) if u[0] >= 128})
print('S39 enemy classes', b, '->', a, 'turn', h.turn(), 'exc', h.exception())
# revive in S24 (turn 3) and S38 (turn 5)
for n, t in ((24, 3), (38, 5)):
    h = setup(n); ram = h.ram(); dead = []
    for k, c, f, p in units(h):
        if k >= 128 and k % 16 and not f & 2 and len(dead) < 8:
            h.r.poke(0xFF0000 + p + 2, bytes([f | 2])); dead.append(p)
    h.set_turn(t - 1); h.end_phase(); h.r.run(200); h.finish_dialogs()
    ram = h.ram()
    print('S%d killed %d revived %d turn %d exc %s' % (n, len(dead), sum(1 for p in dead if not ram[p + 2] & 2), h.turn(), h.exception()))
