import sys, os
sys.path.insert(0, 'saga')
from harness import Harness
rom = sys.argv[1]
def all_units(h):
    ram = h.ram(); r = []
    for k in range(256):
        p = h.l(0xFF517C + 4 * k, ram) & 0xFFFF
        if p: r.append((k, ram[p], ram[p + 1], ram[p + 2], ram[p + 3], ram[p + 0xB], ram[p + 0xC], p))
    return r
def setup(n):
    h = Harness(rom); h.start_scenario(n); h.r.run(300); h.finish_dialogs()
    ram = h.ram(); gp = h.l(0xFF311A, ram) & 0xFFFF
    h.r.poke(0xFF0000 + gp, bytes([97])); h.r.poke(0xFF0000 + gp + 8, bytes([9]))
    return h
n = int(sys.argv[2]); out = 'out/test/mech'
h = setup(n)
ram = h.ram(); gp = h.l(0xFF311A, ram) & 0xFFFF; gx, gy = ram[gp + 0xB], ram[gp + 0xC]
us = all_units(h)
eg = [u for u in us if u[0] >= 128 and not u[3] & 2]
cls_pick = int(sys.argv[3]) if len(sys.argv) > 3 else None
grp = [u for u in eg if cls_pick is None or u[1] == cls_pick][:1]
g = grp[0][0] // 16
ring = [(gx + dx, gy + dy) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1), (2, 1), (-2, 1), (1, 2), (-1, 2), (2, -1), (-2, -1), (1, -2), (-1, -2), (3, 0), (-3, 0), (0, 3), (0, -3))]
mem = [u for u in us if u[0] // 16 == g]
for u, (x, y) in zip(mem, ring):
    h.r.poke(0xFF0000 + u[7] + 0xB, bytes([x, y]))
print('group', g, 'classes', [u[1] for u in mem], 'garett at', gx, gy)
h.tokens('B w40 B w40 START w60 C w60 C w60')
k = 0
from PIL import Image
for f in range(300):
    (h.r.run(20, 'C') if f % 15 == 0 else h.r.run(20)); h.protect()
    p = out + '/x%02d_%03d.png' % (n, k); h.shot(p)
    im = Image.open(p).convert('RGB'); W, H = im.size
    sky = im.crop((0, 0, W, 40)).resize((1, 1)).getpixel((0, 0))
    pan = im.crop((0, H - 70, W, H - 20)).resize((1, 1)).getpixel((0, 0))
    k += 1
    if h.turn() != 1: break
print('frames', k, 'turn', h.turn(), 'exc', h.exception())
