import sys, os; sys.path.insert(0, '.'); from draw import *
from PIL import Image, ImageDraw
# a sea-serpent head made of water lunging right, foam mane, gold eye, white fangs, spray trailing behind
P = [
"..kk....kkkkk...",
".kwwk.kkcwcyykk.",
"kwccwkccccccccck",
"kcuccuuuuuuuwkwk",
".kcuunnnnuk.....",
"kwcunnnnnuuwkwk.",
".kwcnnnnnnuuuuk.",
"..kkkkkkkkkkkk..",
]
for r in P: assert len(r) == 16, r
PX = [[M[c] for c in r] for r in P]
if __name__ == '__main__':
    import sprites6
    os.chdir(ROOT)
    old = sprites6.proj(98)
    Z = 14; im = Image.new('RGB', (2*(16*Z+20) + 140, 8*Z+50), (74,110,60)); d = ImageDraw.Draw(im)
    paste(im, old, 0, 20, Z); paste(im, PX, 16*Z+20, 20, Z)
    d.text((4, 4), 'now', fill=(255,255,255)); d.text((16*Z+24, 4), 'new', fill=(255,255,255))
    paste(im, old, 2*(16*Z+20), 20, 2); paste(im, PX, 2*(16*Z+20) + 40, 20, 2)
    im.save(ROOT + '/out/review/hero/tide_proj.png')
