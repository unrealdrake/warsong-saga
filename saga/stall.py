import sys; sys.path.insert(0,'saga')
from harness import Harness
rom, n, T = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
h=Harness(rom); h.start_scenario(n); h.r.run(300); h.finish_dialogs()
ram=h.ram(); gp=h.l(0xFF311A,ram)&0xFFFF
h.r.poke(0xFF0000+gp,bytes([97])); h.r.poke(0xFF0000+gp+8,bytes([9]))
for k in range(T):
    ok=h.end_phase(); print('phase',k+1,ok,'turn',h.turn(),'state',bytes(h.ram()[0x8010:0x8014]).hex(),'dlg',h.in_dialog(),'AEB6',h.w(0xAEB6))
    if not ok: break
h.shot('out/test/mech/stall%02d.png'%n)
import struct
sts=[]
for i in range(6):
    h.r.run(7+i); h.r.save('out/test/mech/st%d.bin'%i); sts.append(open('out/test/mech/st%d.bin'%i,'rb').read())
print('PC', [hex(struct.unpack('<I', s[0x23454:0x23458])[0]) for s in sts])
