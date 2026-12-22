"""old / NEW stance of every changed class, large, for the phone: python3 compare.py OUT.png"""
import sys
import straight, recast_all as A, polish22 as P
from pixelart import RGB0
from PIL import Image, ImageDraw, ImageFont
mot, art = A.tables(); ids = [91, 94, 93, 95, 97, 99, 105, 107, 109, 112, 115, 122, 92, 98, 100, 101, 103, 111, 123]
z = 9; C = 24 * z + 12; font = ImageFont.load_default(26); cols = 2
one = lambda m, a, c: m[c]['battle'][0] if c in m else a[c].get('big', a[c].get('battle'))[0]
rows = (len(ids) + cols - 1) // cols; im = Image.new('RGB', (cols * (2 * C + 30), rows * (C + 40)), (96, 128, 84)); d = ImageDraw.Draw(im)
for i, c in enumerate(ids):
    X, Y = (i % cols) * (2 * C + 30) + 10, (i // cols) * (C + 40); d.text((X, Y + 4), '%d   old' % c, font=font, fill='white'); d.text((X + C, Y + 4), 'NEW', font=font, fill='yellow')
    for k, f in enumerate((one(P.MOT0, P.ART0, str(c)), one(mot, art, str(c)))):
        for y, r in enumerate(f):
            for x, v in enumerate(r):
                if v: im.paste(RGB0[v], (X + k*C + x*z, Y + 40 + y*z, X + k*C + x*z + z, Y + 40 + y*z + z))
im.save(sys.argv[1])
