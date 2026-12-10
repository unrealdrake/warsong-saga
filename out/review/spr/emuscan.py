import sys, os
sys.path.insert(0, os.path.abspath(__file__ + '/../../../..').replace(os.sep, '/') + '/out/review/fix/p10/scripts')
from fastram import harness
from PIL import Image
ROM, N, OUT = sys.argv[1], int(sys.argv[2]), sys.argv[3]
h = harness.Harness(ROM); h.start_scenario(N); h.r.run(300); h.finish_dialogs()
print([u for u in h.units()][:40])
