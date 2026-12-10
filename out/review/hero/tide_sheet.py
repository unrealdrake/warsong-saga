import sys, os; sys.path.insert(0, '.')
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()):
    import tide_frames, tide16, tide_heads
from draw import *
from PIL import Image, ImageDraw
W1 = tide_heads.F16
W2 = [[0]*16] + [r[:] for r in W1[0:13]] + [W1[14][:], W1[15][:]]
SMALL = [W1, W2]; BIG = tide_frames.FR24
if __name__ == '__main__':
    import orig
    os.chdir(ROOT)
    O = orig.frames(orig.tiles(22))
    Z = 8; im = Image.new('RGB', (1400, 2*(24*Z+40) + 90), (74,110,60)); d = ImageDraw.Draw(im)
    for row, (sm, bg, lab) in enumerate(((O[:2], O[3:6], 'original 22'), (SMALL, BIG, 'Tide Lord 98 (new)'))):
        y = 10 + row*(24*Z+40); d.text((4, y), lab, fill=(255,255,255)); y += 16
        x = 0
        for f in sm: x += paste(im, f, x, y, Z) + 10
        x += 20
        for f in bg: x += paste(im, f, x, y, Z) + 10
    y = 2*(24*Z+40) + 20; d.text((4, y - 14), 'game scale', fill=(255,255,255)); x = 4
    for f in O[:2] + O[3:6]: x += paste(im, f, x, y, 2) + 8
    x += 30
    for f in SMALL + BIG: x += paste(im, f, x, y, 2) + 8
    im.save(ROOT + '/out/review/hero/tide_sheet.png')
