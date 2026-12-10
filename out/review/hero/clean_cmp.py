import sys, os, io, contextlib; sys.path.insert(0, '.'); H = os.getcwd()
with contextlib.redirect_stdout(io.StringIO()):
    import tide_sheet; os.chdir(H)
    import rune_sheet, cav_all
from draw import *
from PIL import Image, ImageDraw
os.chdir(ROOT)
Z = 6; im = Image.new('RGB', (2*16*Z + 3*24*Z + 140 + 16*Z, 3*(24*Z+24)), (74,110,60)); d = ImageDraw.Draw(im)
for row, (lab, sm, bg) in enumerate((('Tide Lord', tide_sheet.SMALL, tide_sheet.BIG), ('Rune Knight', rune_sheet.SMALL, rune_sheet.BIG), ('Cavalier Lord', cav_all.SMALL, cav_all.BIG))):
    y = row*(24*Z+24); d.text((4, y+2), lab, fill=(255,255,255)); y += 14; x = 0
    for f in sm: x += paste(im, f, x, y, Z) + 10
    x += 20
    for f in bg: x += paste(im, f, x, y, Z) + 10
im.save(ROOT + '/out/review/hero/heroes_clean.png')
