import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fastram import harness
import numpy as np
used = np.zeros(0x10000, dtype=bool)
for n in (1, 15, 30):
    h2 = harness.Harness(sys.argv[1])
    h2.start_scenario(n); h2.r.run(300); h2.finish_dialogs()
    for t in range(2):
        for k in range(150):
            h2.r.run(4, 'C'); h2.r.run(30)
            used |= np.frombuffer(h2.ram(), dtype=np.uint8) != 0
        h2.end_phase()
        used |= np.frombuffer(h2.ram(), dtype=np.uint8) != 0
run = None
for a in range(0x10000):
    if not used[a]:
        if run is None: run = a
    else:
        if run is not None and a - run >= 128: print(hex(0xFF0000 + run), a - run)
        run = None
