"""Force enemy commanders to classes that only know the new spells and watch them cast."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness import Harness
rom, n, cls = sys.argv[1], int(sys.argv[2]), [int(x) for x in sys.argv[3].split(',')]
h = Harness(rom); h.start_scenario(n); h.r.run(300); h.finish_dialogs()
ram = h.ram()
k = 0
for g in range(8, 16):
    p = h.group_ptr(g, ram)
    if p and k < len(cls):
        a = p & 0xFFFF
        h.r.poke(0xFF0000 + a, bytes([cls[k]])); h.r.poke(0xFF0000 + a + 6, bytes([48])); k += 1
for t in range(3):
    ok = h.end_phase()
    print('turn', h.turn(), 'phase ok', ok, 'exception', h.exception(), 'spells', sorted(h.spells))
    if h.exception(): break
h.shot('out/emu/spell.png')
