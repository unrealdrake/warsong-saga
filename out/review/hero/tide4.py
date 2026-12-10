import sys; sys.path.insert(0, '.'); from draw import *
from PIL import Image, ImageDraw
STAND = ['..y.y.y........by.......', '..y.y.y..yyy...byy......', '..yyyyy.kwwlk..byccc....', '....b..kwllldk.bcwccc...', '....y..ddddddd.ucuukrcc.', '....y..dbssksd.uuuuuuun.', '....y..dbssbs..unnkwkw..', '....b...kllk...unuun....', '....y.nwwllldk.cuuns....', '....snuwllldd..cuunb....', '....ynulwlddld.cuuuns...', '....bnuyyyyblsscuuunb...', '....ynudddddbk.ccuuuns..', '....ynn.kdddbk.cuuuunb..', '....ycwcccccdkcwcuun....', '....cuccucuukkuuuuunn...', '...cwuuuuuuuuuuuuuunnn..', '..cuunnnnnnnnnnnnnnny...', '..cun.............cuy...', '..cuccwcccwcccwcccuu....', '...uuuuuuuuuuuuuuun.....', '....nnnnnnnnnnnnnn......', '..____________________..', '........................']
F = grid(STAND, 24)
import orig, sprites2_classes as SC
os.chdir(ROOT)
Z = 8; im = Image.new('RGB', (3*(24*Z+16), 24*Z+40), (74,110,60))
paste(im, orig.frames(orig.tiles(22))[3], 0, 30, Z)
paste(im, SC.big_frames(98)[0], 24*Z+16, 30, Z)
paste(im, F, 2*(24*Z+16), 30, Z)
d = ImageDraw.Draw(im)
for i, t in enumerate(('orig 22', 'now 98', 'draft')): d.text((i*(24*Z+16)+4, 8), t, fill=(255,255,255))
# game scale x2
for i, f in enumerate((orig.frames(orig.tiles(22))[3], SC.big_frames(98)[0], F)): pass
im.save(ROOT + '/out/review/hero/tide4.png')
