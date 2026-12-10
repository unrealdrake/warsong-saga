import sys, os
sys.path.insert(0, os.path.abspath(__file__ + '/../../../..').replace(os.sep, '/') + '/out/review/fix/p10/scripts')
from fastram import harness
ROM, N, OUT = sys.argv[1], int(sys.argv[2]), sys.argv[3]
h = harness.Harness(ROM); h.start_scenario(N); h.r.run(300); h.finish_dialogs()
h.r.run(120); h.shot(os.path.join(OUT, 's%02d_map.png' % N))
# enemy phase: shoot every 90 frames, keep frames while combat ($E3BA nonzero)
h.tokens('START w60 C w60 C w60')
f = 0; n = 0; t0 = h.turn()
while f < 40000 and n < 6 and h.turn() == t0:
    h.r.run(30, 'C'); h.r.run(30); f += 60
    ram = h.ram()
    if ram[0xE3BA] | ram[0xE3BB]:
        h.r.run(90); h.shot(os.path.join(OUT, 's%02d_fight%d.png' % (N, n))); n += 1
        while (h.ram()[0xE3BA] | h.ram()[0xE3BB]) and f < 40000: h.r.run(60); f += 60
print(N, 'fights', n)
