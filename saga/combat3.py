import sys, os
sys.path.insert(0, 'saga')
from harness import Harness
rom, n, seq = sys.argv[1], int(sys.argv[2]), sys.argv[3].split(',')
out = 'out/test/mech'
h = Harness(rom); h.start_scenario(n); h.r.run(300); h.finish_dialogs()
for i, t in enumerate(seq):
    h.tokens(t); h.r.run(40); h.shot(out + '/p%02d.png' % i)
for f in range(int(os.environ.get('F', '120'))):
    h.r.run(10); h.shot(out + '/q%03d.png' % f)
print('exc', h.exception())
