import sys, os
sys.path.insert(0, os.path.abspath(__file__ + '/../../../..').replace(os.sep, '/') + '/out/review/fix/p10/scripts')
from fastram import harness
from PIL import Image
ROM, N, OUT, ch, x, y = sys.argv[1], int(sys.argv[2]), sys.argv[3], int(sys.argv[4]), int(sys.argv[5]), int(sys.argv[6])
os.makedirs(OUT, exist_ok=True)
h = harness.Harness(ROM); h.start_scenario(N); h.r.run(300); h.finish_dialogs()
h.move_char(ch, x, y); h.r.run(60)
shots = []; cnt = [0]; prot = h.protect
def p2():
    prot(); cnt[0] += 1
    if cnt[0] % 8 == 0 and len(shots) < 400:
        st = bytes(h.ram()[0x8010:0x8014]).hex()
        q = os.path.join(OUT, 'f%03d.png' % len(shots)); h.r.shot(q); shots.append((q, st))
h.protect = p2
h.end_phase(12000)
from collections import Counter
print(Counter(s for _, s in shots))
ims = [Image.open(q) for q, _ in shots]
W = 12; m = Image.new('RGB', (W * 128, (len(ims) + W - 1) // W * 90))
for i, im in enumerate(ims): m.paste(im.resize((128, 90)), (i % W * 128, i // W * 90))
m.save(os.path.join(OUT, 'montage.png'))
