import sys, os, struct
sys.path.insert(0, os.path.abspath(__file__ + '/../../../../../..').replace(os.sep, '/') + '/saga'); sys.path.insert(0, os.path.abspath(__file__ + '/../../../../../..').replace(os.sep, '/') + '/tools')
from harness import Harness
rom, n = sys.argv[1], int(sys.argv[2])
h = Harness(rom); h.protect_heroes = True
h.start_scenario(n); h.r.run(300); h.finish_dialogs()
ram = h.ram(); gp = h.l(0xFF311A, ram) & 0xFFFF
if gp and ram[gp + 1] == 0:
    h.r.poke(0xFF0000 + gp, bytes([97])); h.r.poke(0xFF0000 + gp + 8, bytes([9]))
for k in range(4):
    ok = h.end_phase()
    print('turn', h.turn(), ok, bytes(h.ram()[0x8010:0x8014]).hex(), flush=True)
    if not ok: break
st = os.path.abspath(__file__ + '/../../../../../..').replace(os.sep, '/') + '/out/review/fix/p10/hang.st'
h.r.save(st)
d = open(st, 'rb').read()
pcs = []
for i in range(6):
    h.r.run(37); h.r.save(st); d = open(st, 'rb').read(); pcs.append(hex(struct.unpack('<I', d[0x23454:0x23458])[0]))
print('pcs', pcs)
h.shot(os.path.abspath(__file__ + '/../../../../../..').replace(os.sep, '/') + '/out/review/fix/p10/hang.png')
ram = h.ram()
print('f028', h.w(0xF028), h.w(0xF02A), 'f120', hex(h.w(0xF120)))
print('dialog?', h.in_dialog())
h.finish_dialogs()
for k in range(3):
    ok = h.end_phase(); h.finish_dialogs()
    print('after: turn', h.turn(), ok, bytes(h.ram()[0x8010:0x8014]).hex(), 'exc', h.exception(), flush=True)
