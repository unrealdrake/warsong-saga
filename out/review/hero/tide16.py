import sys, os; sys.path.insert(0, '.'); from draw import *
from PIL import Image
S16 = open('tide16b.txt').read().split('\n')
for i, r in enumerate(S16): assert len(r) == 16, (i, r)
F16 = grid(S16, 16)
if __name__ == '__main__':
    import orig, sprites2_classes as SC
    os.chdir(ROOT)
    O = orig.frames(orig.tiles(22))
    Z = 12; im = Image.new('RGB', (3*(16*Z+16) + 140, 16*Z+10), (74,110,60))
    for i, f in enumerate((O[0], SC.pixels(98)[0], F16)): paste(im, f, i*(16*Z+16), 0, Z)
    for i, f in enumerate((O[0], SC.pixels(98)[0], F16)): paste(im, f, 3*(16*Z+16) + 4 + i*40, 10, 2)
    im.save(ROOT + '/out/review/hero/tide16.png')
