"""projectiles of all classes: python3 projs.py OUT.png"""
import sys
import tuned as U
from pixelart import RGB0
from PIL import Image, ImageDraw, ImageFont
art = U.A.tables()[1]; F = ImageFont.load_default(18); z = 9; im = Image.new('RGB', (6 * 200, 6 * 105), (96, 128, 84)); d = ImageDraw.Draw(im)
for i, c in enumerate(range(91, 125)):
    X, Y = i % 6 * 200 + 40, i // 6 * 105 + 6; d.text((X - 34, Y), str(c), font=F, fill='white')
    for y, r in enumerate(art[str(c)]['proj']):
        for x, v in enumerate(r):
            if v: im.paste(RGB0[v], (X + x*z, Y + 10 + y*z, X + x*z + z, Y + 10 + y*z + z))
im.save(sys.argv[1])
