"""Sheet for enemy commanders 110-112: each row = the ancestor's frames, then all new frames, at 4x."""
import os, sys, importlib, io, contextlib
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from draw import paste
from PIL import Image, ImageDraw
with contextlib.redirect_stdout(io.StringIO()):
    mods = [(110, 37, importlib.import_module('warlord_all')), (111, 46, importlib.import_module('bishop_all')),
            (112, 50, importlib.import_module('grave_all'))]
import orig
Z = 4
im = Image.new('RGB', (1500, 3 * 130 + 20), (110, 140, 80)); d = ImageDraw.Draw(im)
for i, (cid, anc, m) in enumerate(mods):
    y = 20 + i * 130; x = 10
    d.text((x, y - 14), f'{cid}  (anc {anc})', fill=(255, 255, 255))
    of = orig.frames(orig.tiles(anc))
    for f in [of[3], of[4], of[5], of[0], of[1], of[2]]:
        paste(im, f, x, y, Z); x += len(f[0]) * Z + 8
    x += 30
    for f in m.BIG + m.SMALL + [m.PROJ]:
        paste(im, f, x, y, Z); x += len(f[0]) * Z + 8
im.save(os.path.join(HERE, 'review_110_112_frames.png'))
