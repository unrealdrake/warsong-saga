import sys; sys.path.insert(0, '.'); from draw import *
from PIL import Image, ImageDraw
rows = {}
def put(y, x, t):
    r = rows.setdefault(y, ['.']*24)
    assert x + len(t) <= 24, (y, x, t)
    for i, c in enumerate(t):
        if c != ' ': r[x+i] = c
put(0, 12, 'y y y'); put(1, 12, 'y y y'); put(2, 12, 'byyyb')
for y in range(3, 16): put(y, 14, 'b' if y in (6, 11) else 'y')
put(2, 18, 'byy'); put(3, 17, 'bycc')
put(4, 16, 'bccwcc')
put(5, 16, 'ucuukrc')
put(6, 16, 'uuuuuuun')
put(7, 17, 'nkwkwk')
put(8, 16, 'uunun')
put(9, 16, 'cuunb'); put(10, 16, 'cuuns'); put(11, 15, 'cuuunb'); put(12, 15, 'cuuuns'); put(13, 15, 'cuuunb')
put(1, 8, 'yyy'); put(2, 7, 'kwwlk'); put(3, 6, 'kwllldk'); put(4, 6, 'ddddddd')
put(5, 6, 'dbsskss'); put(6, 6, 'dbsssb'); put(7, 7, 'kllk')
put(8, 4, 'nuwwllldk'); put(9, 3, 'nuwllwllddss'); put(10, 3, 'nulwllldk')
put(11, 3, 'nuyyyyybk'); put(12, 3, 'nnddddddbk'); put(13, 4, 'n kdddbbk'); put(14, 11, 'dk'); put(15, 11, 'kk')
put(14, 3, 'cwccccc'); put(14, 13, 'ccuuunb')
put(15, 2, 'cwcuucuuuk'); put(15, 13, 'uuuuunn')
put(16, 1, 'cwuuuuuuuuuuuuunnnn')
put(17, 1, 'cuunnnnnnnnnnnnnnn'); put(17, 21, 'y')
put(18, 1, 'cun'); put(18, 19, 'cuy')
put(19, 1, 'cuccwcccuccwccccuu')
put(20, 2, 'uuuuuuuuuuuuuuuun')
put(21, 3, 'nnnnnnnnnnnnnnn')
put(22, 1, '_____________________')
g = [''.join(rows.get(y, ['.']*24)) for y in range(24)]
F = grid(g, 24)
import orig, sprites2_classes as SC
os.chdir(ROOT)
Z = 8; im = Image.new('RGB', (3*(24*Z+16) + 3*(24*2+8), 24*Z+40), (74,110,60))
fr = (orig.frames(orig.tiles(22))[3], SC.big_frames(98)[0], F)
for i, f in enumerate(fr):
    paste(im, f, i*(24*Z+16), 30, Z); paste(im, f, 3*(24*Z+16) + i*(24*2+8), 30, 2)
d = ImageDraw.Draw(im)
for i, t in enumerate(('orig 22', 'now 98', 'draft')): d.text((i*(24*Z+16)+4, 8), t, fill=(255,255,255))
im.save(ROOT + '/out/review/hero/tide5.png')
