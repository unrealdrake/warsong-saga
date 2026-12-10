import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness import Harness
rom, n = sys.argv[1], int(sys.argv[2])
h = Harness(rom); h.start_scenario(n); h.r.run(300); h.finish_dialogs()
last = None
for t in range(4):
    t0 = h.turn(); h.tokens('B w40 B w40 START w60 C w60 C w60')
    for i in range(600):
        h.r.run(4, 'C'); h.r.run(56); h.protect()
        ram = h.ram()
        pl = [(u['g'], u['char'], hex(u['flags']), u['hp']) for u in h.units() if u['g'] < 8]
        if h.w(0xAEC8, ram) or h.w(0xE8DA, ram) == 1:
            print('LOSE flag: aec8', h.w(0xAEC8, ram), 'e8da', h.w(0xE8DA, ram), 'turn', h.turn(), 'e8d4', hex(h.w(0xE8D4, ram)), 'e8dc', hex(h.w(0xE8DC, ram)))
            print('players', last); print('now', pl); sys.exit()
        last = pl
        if h.turn() != t0: break
print('no defeat in 4 turns', h.turn(), h.scenario())
