import sys, os; sys.path.insert(0, '.')
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()):
    import tide9
from draw import *
from PIL import Image, ImageDraw
top = [
"..........kykykyk.......",
"..kk......kykykyk" + "kk" + ".....",
".kwk......kyyyyyk" + "yyk" + "....",
"..kwkkkk....kyk" + "kybkkk" + "...",
"...kwwwllk..kyk" + "kbcwcck" + "..",
"...kwwlllldkkyk" + "kcckkcck" + ".",
"...kyyyyyybkkyk" + "kcccrccck",
"...klldkkkkkkyk" + "kuccccukk",
"...kdldsssk.kyk" + "kuukwkwk" + ".",
"....kdkbsbk.kyk" + "kunwkk" + "...",
".....kbbbk..kyk" + "kuunk" + "....",
]
G = top + list(tide9.G[11:])
pass
for i, r in enumerate(G): assert len(r) == 24, (i, len(r), r)
F = grid(G, 24)
if __name__ == '__main__':
    print('\n'.join(G))
    import orig
    os.chdir(ROOT)
    Z = 10; im = Image.new('RGB', (3*(24*Z+16) + 3*(24*2+8), 24*Z+30), (74,110,60))
    fr = (orig.frames(orig.tiles(22))[3], tide9.F, F)
    for i, f in enumerate(fr):
        paste(im, f, i*(24*Z+16), 24, Z); paste(im, f, 3*(24*Z+16) + i*(24*2+8), 24, 2)
    d = ImageDraw.Draw(im)
    for i, t in enumerate(('orig 22', 'v9', 'v10')): d.text((i*(24*Z+16)+4, 6), t, fill=(255,255,255))
    im.save(ROOT + '/out/review/hero/tide10.png')
