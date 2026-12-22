"""Sheet with the linters' findings marked: marks(OUT.png, {name: frames}); yellow = pxl orphan, white = pxl jaggy, pink = banding, cyan = Pixelize jaggy"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from review import review, RGB0
from PIL import Image, ImageDraw
COL = (('p_jaggy', (0, 255, 255)), ('p_banding', (255, 90, 255)), ('orphan', (255, 255, 0)), ('jaggy', (255, 255, 255)))
def marks(out, sets, z=8, bg=(96, 128, 84)):
    R = review(sets); n = max(len(f) for f in sets.values()); im = Image.new('RGB', (60 + n * 25 * z, len(sets) * 25 * z), bg); d = ImageDraw.Draw(im)
    for j, (name, fs) in enumerate(sets.items()):
        d.text((4, j * 25 * z + 4), str(name), fill='white')
        for i, f in enumerate(fs):
            X, Y = 60 + i * 25 * z, j * 25 * z
            for y, r in enumerate(f):
                for x, v in enumerate(r):
                    if v: im.paste(RGB0[v], (X + x*z, Y + y*z, X + x*z + z, Y + y*z + z))
            for k, c in COL:
                for x, y in R[str(name)][i][k]: d.rectangle((X + x*z + 1, Y + y*z + 1, X + x*z + z - 2, Y + y*z + z - 2), outline=c)
    im.save(out)
