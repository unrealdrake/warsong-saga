import sys
sys.path.insert(0, 'saga')
from harness import Harness
rom = sys.argv[1]
for c in [int(x) for x in sys.argv[2].split(',')]:
    h = Harness(rom); h.start_scenario(23); h.r.run(300); h.finish_dialogs()
    ram = h.ram(); a = h.l(0xFF517C + 12 * 64, ram) & 0xFFFF
    h.r.poke(0xFF0000 + a, bytes([c])); h.r.poke(0xFF0000 + a + 6, bytes([60]))
    seen = set()
    for t in range(2):
        h.spells = set(); h.end_phase(); seen |= h.spells
    print(c, 'spells', sorted(seen), 'MP left', h.ram()[a + 6], 'exc', h.exception(), flush=True)
