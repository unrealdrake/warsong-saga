"""targeted checks: transform (S14), revive (S19), combat scenes with new-sprite classes (S23)"""
import sys, os
from harness import Harness
rom = sys.argv[1] if __name__ == '__main__' else None; out = 'out/test/mech'; os.makedirs(out, exist_ok=True)

def all_units(h):
    ram = h.ram(); r = []
    for k in range(256):
        p = h.l(0xFF517C + 4 * k, ram) & 0xFFFF
        if p: r.append((k, ram[p], ram[p + 1], ram[p + 2], ram[p + 3], ram[p + 0xB], ram[p + 0xC], p))
    return r

def setup(n):
    h = Harness(rom); h.start_scenario(n); h.r.run(300); h.finish_dialogs()
    ram = h.ram(); gp = h.l(0xFF311A, ram) & 0xFFFF
    h.r.poke(0xFF0000 + gp, bytes([97])); h.r.poke(0xFF0000 + gp + 8, bytes([9]))
    return h

h = setup(14)
before = sorted(set(u[1] for u in all_units(h)))
h.set_turn(7); h.end_phase(); h.r.run(200); h.finish_dialogs()
after = sorted(set(u[1] for u in all_units(h)))
print('S14 classes before', before, 'after', after, 'turn', h.turn(), 'exc', h.exception())
h.shot(out + '/s14_transform.png')

# revive
h = setup(19)
en = [u for u in all_units(h) if u[0] >= 8 * 16 // 2]
dead = []
ram = h.ram()
for g in range(8, 16):
    p = h.group_ptr(g, ram)
    if not p: continue
    for m in range(1, 16):
        q = h.l(0xFF517C + (g * 16 + m) * 4, ram) & 0xFFFF
        if q and not ram[q + 2] & 2:
            h.r.poke(0xFF0000 + q + 2, bytes([ram[q + 2] | 2])); dead.append(q); break
h.set_turn(5); h.end_phase(); h.r.run(200); h.finish_dialogs()
ram = h.ram()
print('S19 killed', len(dead), 'revived', sum(1 for q in dead if not ram[q + 2] & 2), 'turn', h.turn(), 'exc', h.exception())

# combat scenes (no skipping)
for n in (23, 14, 31):
    h = setup(n)
    h.tokens('B w40 B w40 START w60 C w60 C w60')
    k = 0
    for f in range(60):
        h.r.run(120); h.protect()
        if f % 3 == 0: h.shot(out + '/c%02d_%02d.png' % (n, k)); k += 1
        if h.exception(): break
    print('combat', n, 'exc', h.exception(), 'turn', h.turn())
