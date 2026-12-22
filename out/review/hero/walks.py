"""map steps and small frames of all classes, old over NEW: python3 walks.py OUT.png"""
import sys
import tuned as U, polish22 as P
from pixelart import RGB0
from PIL import Image, ImageDraw, ImageFont
n = U.A.tables(); F = ImageFont.load_default(18); z = 5; im = Image.new('RGB', (6 * 200, 6 * 205), (96, 128, 84)); d = ImageDraw.Draw(im)
for i, c in enumerate(range(91, 125)):
    X, Y = i % 6 * 200 + 6, i // 6 * 205; d.text((X, Y + 2), str(c), font=F, fill='white')
    ks = [k for k in U.frames(*n, c) if k[2] in ('walk', 'small')][:2]
    for j, s in enumerate(((P.MOT0, P.ART0), n)):
        for q, k in enumerate(ks):
            for y, r in enumerate(U.get(*s, k)):
                for x, v in enumerate(r):
                    if v: im.paste(RGB0[v], (X + 26 + q*84 + x*z, Y + 22 + j*88 + y*z, X + 26 + q*84 + x*z + z, Y + 22 + j*88 + y*z + z))
im.save(sys.argv[1])
