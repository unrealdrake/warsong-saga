import sys, struct, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness import Harness
rom, n = sys.argv[1], int(sys.argv[2])
h = Harness(rom); h.start_scenario(n); h.r.run(300); h.finish_dialogs()
ok = h.end_phase()
ram = h.ram()
regs = struct.unpack('>16I', ram[0x0f00:0x0f40]); fr = ram[0x0f40:0x0f50]
print('phase', ok, 'turn', h.turn(), 'exc', h.exception())
print('d', [hex(x) for x in regs[:8]]); print('a', [hex(x) for x in regs[8:]]); print('frame', fr.hex(' '))
print([(u['g'], u['char'], u['cls'], hex(u['flags']), u['x'], u['y']) for u in h.units()])
h.shot('out/emu/exc%02d.png' % n)
