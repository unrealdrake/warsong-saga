import sys; sys.path.insert(0, '.'); from draw import *
from PIL import Image, ImageDraw
STAND = [
#0123456789012345678901234
"...y.y.y..........yy....",   # 0  trident prongs, dragon fin
"...y.y.y.........yyb....",   # 1
"...yyyyy..yyy...yybccc..",   # 2  crest on helm
".....y...wwlld..ybcwccc.",   # 3
".....y..wllldd..bccccrcc",   # 4  eye
".....y..wllkkss.uccccckc",   # 5  visor, face
".....y..ldlkkbs.uccnwkww",   # 6  fangs
".....y..ldldsb..uccn....",   # 7
".....y.kwwllddk.uccwnww.",   # 8  pauldron; lower jaw
"....kssklllldsskuccunn..",   # 9  hand on shaft, arm forward to the reins
".....y.kdlwldd..kucccun.",   # 10 neck
".....y..kdlddk..kuccwcun",   # 11
".....y..yyyyyb...uccccun",   # 12 belt
".cc..y..kdddbbk..uccccun",   # 13 thigh
"cwcu.y.ccckddkccuucwccun",   # 14 back of the serpent under him
"cuun.yccwcckkdcwcccuccun",   # 15 boot
".cun.cwcccccccccccuuucun",   # 16
"..un.ucccuucccuuuuuuuun.",   # 17
"..uncuuuuunnnuuuuunnnn..",   # 18
"...ncccwccnnnccwcccnn...",   # 19 coil on the ground
"...uuuuuuuuuuuuuuuuun...",   # 20
"....nnnnnnnnnnnnnnnn....",   # 21
"..____________________..",   # 22 shadow
"........................",
]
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
im.save(ROOT + '/out/review/hero/tide2.png')
