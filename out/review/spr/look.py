"""preview material-letter frames next to original classes: look.py OUT.png"""
import sys, os
sys.path.insert(0, os.path.abspath(__file__ + '/../../../..').replace(os.sep, '/') + '/saga'); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sprites2 import colour
from pixelart import RGB0
from PIL import Image, ImageDraw
def sheet(rows, path, Z=6):
    """rows: list of (label, [frame px (index grids)])"""
    W = max(sum(len(f[0]) + 2 for f in fr) for _, fr in rows) + 8
    H = sum(max(len(f) for f in fr) + 2 for _, fr in rows)
    im = Image.new('RGB', (W * Z + 40, H * Z + 4), (96, 128, 80))
    d = ImageDraw.Draw(im)
    y0 = 1
    for lab, fr in rows:
        d.text((2, y0 * Z + 2), str(lab), fill=(255, 255, 0))
        x0 = 0
        for f in fr:
            for y, row in enumerate(f):
                for x, v in enumerate(row):
                    if v:
                        X, Y = 40 + (x0 + x) * Z, (y0 + y) * Z
                        d.rectangle([X, Y, X + Z - 1, Y + Z - 1], fill=RGB0[v])
            x0 += len(f[0]) + 2
        y0 += max(len(f) for f in fr) + 2
    im.save(path)
