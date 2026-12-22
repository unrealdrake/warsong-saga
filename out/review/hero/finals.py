"""all final battle frames of every class, for the phone: python3 finals.py OUT_PREFIX"""
import sys
import tuned as U
from pixelart import RGB0
from PIL import Image, ImageDraw, ImageFont
n = U.A.tables(); F = ImageFont.load_default(24)
for part, ids in enumerate((range(91, 102), range(102, 113), range(113, 125))):
    rows = [(c, [U.get(*n, k) for k in U.frames(*n, c) if k[2] in ('battle', 'big') or (c >= 113 and k[2] == 'small' and 'big' not in n[1][str(c)] and 'battle' not in n[1][str(c)])]) for c in ids]
    size = lambda f: 7 if len(f) <= 24 else 4
    H = [max(len(f) * size(f) for f in fs) + 12 for _, fs in rows]; W = max(sum(len(f[0]) * size(f) + 10 for f in fs) for _, fs in rows) + 60
    im = Image.new('RGB', (W, sum(H)), (96, 128, 84)); d = ImageDraw.Draw(im); Y = 6
    for (c, fs), h in zip(rows, H):
        d.text((6, Y), str(c), font=F, fill='white'); X = 58
        for f in fs:
            z = size(f)
            for y, r in enumerate(f):
                for x, v in enumerate(r):
                    if v: im.paste(RGB0[v], (X + x*z, Y + y*z, X + x*z + z, Y + y*z + z))
            X += len(f[0]) * z + 10
        Y += h
    im.save('%s_%d.png' % (sys.argv[1], part + 1)); print(im.size, {c: len(fs) for c, fs in rows})
