"""are the approved frames in the built ROM? python3 inrom.py "out/Warsong Saga.gen" """
import sys, os
os.chdir(os.path.abspath(__file__ + '/../../../..')); sys.path[:0] = ['tools', 'saga', 'out/review/hero']
import pixelart, hero_motion as H, tuned as U
from gfxenc import encode2
rom = open(sys.argv[1], 'rb').read(); m, a = U.tables(); lost, wrong = [], []
for c in range(91, 125):
    r = pixelart.resource(c); s = str(c)
    if encode2(r) not in rom: lost.append(c)
    fr = m[s]['walk'] + ([H.large(x) for x in m[s]['battle']] if c != 104 else []) if s in m else a[s]['small'] + (a[s].get('big') or [])
    for i, x in enumerate(fr):
        if s in m and not H.scripted(c) and i - 2 in (2, 4, 5): continue             # NATIVE classes keep three poses
        if H.tiles(x) not in r: wrong.append((c, i))
print('classes missing from the ROM:', lost, ' approved frames that differ:', wrong)
