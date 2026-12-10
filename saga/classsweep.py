"""combat scene for every new class: near-test ROM (S23 group 4 beside Garett), poke the class, attack, check frames"""
import sys, os
sys.path.insert(0, 'saga')
from harness import Harness
from PIL import Image
rom = sys.argv[1]; out = 'out/test/sweep'; os.makedirs(out, exist_ok=True)
classes = [int(x) for x in sys.argv[2].split(',')] if len(sys.argv) > 2 else list(range(91, 125))
h = Harness(rom); h.start_scenario(23); h.r.run(300); h.finish_dialogs()
st = out + '/base.st'; h.r.save(st)
res = {}
for c in classes:
    h.r.load(st)
    ram = h.ram()
    g = h.l(0xFF517C + 12 * 64, ram) & 0xFFFF
    if c < 113: h.r.poke(0xFF0000 + g, bytes([c]))
    else:
        for m in range(1, 16):
            q = h.l(0xFF517C + (12 * 16 + m) * 4, ram) & 0xFFFF
            if q: h.r.poke(0xFF0000 + q, bytes([c]))
    for t in os.environ.get("SEQ", "C,DOWN,C,RIGHT,C,C").split(','): h.tokens(t); h.r.run(40)
    frames = []
    for f in range(110):
        h.r.run(10)
        if f in (14, 22, 30, 40, 55): p = out + '/c%03d_%d.png' % (c, f); h.shot(p); frames.append(p)
        if h.exception(): break
    exc = h.exception()
    h.r.run(600); h.finish_dialogs(60)
    res[c] = (exc, h.turn())
    print(c, 'EXC' if exc else 'ok', flush=True)
# contact sheet: battlefield strip of frame 30 for each class
strips = []
for c in classes:
    p = out + '/c%03d_30.png' % c
    if os.path.exists(p): strips.append((c, Image.open(p).crop((0, 30, 320, 125))))
S = Image.new('RGB', (640 * 2, 95 * 2 * ((len(strips) + 1) // 2)))
from PIL import ImageDraw
d = ImageDraw.Draw(S)
for i, (c, im) in enumerate(strips):
    x, y = (i % 2) * 640, (i // 2) * 190
    S.paste(im.resize((640, 190), Image.NEAREST), (x, y)); d.text((x + 4, y + 4), str(c), fill=(255, 255, 0))
S.save(out + '/sheet.png')
