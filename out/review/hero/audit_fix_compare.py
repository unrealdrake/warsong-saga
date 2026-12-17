"""2026-12-13: before / after of the sprite-sanity audit fixes -> audit_fix_compare.png"""
import sys, os, io, contextlib
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(HERE + '/../../..')
sys.path[:0] = [HERE, HERE + '/../spr', ROOT + '/tools', ROOT + '/saga']
os.chdir(HERE)
with contextlib.redirect_stdout(io.StringIO()):
    import valk_all, valk7, star_all, star6, drag_all, drag7, tide_sheet, tide7
os.chdir(HERE)
import sprite_lint as SL
from PIL import Image, ImageDraw
from pixelart import RGB0
ROWS = [
    ('109 Valkyrie', valk_all, valk7, [('SMALL', 0), ('SMALL', 1), ('BATTLE', 0), ('BATTLE', 1)]),
    ('94 Star Ranger', star_all, star6, [('SMALL', 0), ('BIG', 0), ('BIG', 1), ('BIG', 2)]),
    ('99 Dragon Lord', drag_all, drag7, [('SMALL', 0), ('BIG', 0), ('BIG', 2)]),
    ('98 Tide Lord', tide_sheet, tide7, [('BIG', 0), ('BIG', 1), ('BIG', 2)]),
]
Z = 6
def draw(d, f, x0, y0, z):
    for y, r in enumerate(f):
        for x, v in enumerate(r):
            if v: d.rectangle([x0 + x * z, y0 + y * z, x0 + x * z + z - 1, y0 + y * z + z - 1], fill=RGB0[v])
def stat(fs):
    rs = [SL.lint(f)[0] for f in fs]
    return 'black %.2f  slab %d' % (sum(r['black'] for r in rs) / len(rs), sum(r['slab_px'] for r in rs) / len(rs))
W = 1500; H = len(ROWS) * (24 * Z + 60) + 30
im = Image.new('RGB', (W, H), (150, 120, 70)); d = ImageDraw.Draw(im)
d.text((10, 6), 'BEFORE (left)  ->  AFTER (right); last: x2 as in the game', fill=(0, 0, 0))
for r, (name, old, new, sel) in enumerate(ROWS):
    y0 = 30 + r * (24 * Z + 60)
    fo = [getattr(old, a)[i] for a, i in sel]
    fn = [getattr(new, a)[i] for a, i in sel]
    d.text((10, y0), '%s   before: %s   after: %s' % (name, stat(fo), stat(fn)), fill=(0, 0, 0))
    x = 10
    for side in (fo, fn):
        for f in side:
            draw(d, f, x, y0 + 14, Z); x += len(f[0]) * Z + 8
        x += 30
    for side in (fo, fn):
        for f in side:
            draw(d, f, x, y0 + 14, 2); x += len(f[0]) * 2 + 4
        x += 12
im = im.crop((0, 0, max(1, x + 10) if False else W, H))
im.save(HERE + '/audit_fix_compare.png')
print('ok')
