"""one class, repo frames over the proposed ones: python3 pair.py OUT.png 103 "Seraph" 0,1,3"""
import sys
import tuned as U, polish22 as P
from pixelart import RGB0
from PIL import Image, ImageDraw, ImageFont
F = ImageFont.load_default(26); z = 11; b = U.tables(); c = sys.argv[2]; I = [int(v) for v in sys.argv[4].split(',')]
im = Image.new('RGB', (2*17*z + len(I)*25*z + 20, 2*(24*z + 44)), (96, 128, 84)); d = ImageDraw.Draw(im)
for j, (lab, s) in enumerate((('old', P.MOT0), ('NEW', b[0]))):
    Y = j*(24*z + 44); d.text((8, Y + 4), '%s %s  %s' % (c, sys.argv[3], lab), font=F, fill='white'); X = 8
    for f in s[c]['walk'] + [s[c]['battle'][i] for i in I]:
        for y, r in enumerate(f):
            for x, v in enumerate(r):
                if v: im.paste(RGB0[v], (X + x*z, Y + 38 + y*z, X + x*z + z, Y + 38 + y*z + z))
        X += (len(f[0]) + 1)*z
im.save(sys.argv[1])
