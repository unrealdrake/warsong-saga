import sys; sys.path.insert(0, '.'); from draw import *
from PIL import Image, ImageDraw
STAND = [
"............kykykyk.....",
".......kkk..kykykyk.....",
"......kyyyk.kyyyyykkk...",
"......kybyk..kkykkyybk..",
".....kkwwlkk..kykkccck..",
"....kwwlllldk.kykcwcccck",
"....kwllldddk.kykcckrcck",
"....klldkskssk" + "ky" + "kucccuuk",
"....kdldksssk.kykuukwkwk",
"....kddkbbsbk.kykunuuk..",
".....kkkbbbk..kykuunk...",
"...kwwlklldk..kykcusk...",
"..knwlllkwldk.kykcuubk..",
".knuklwllldkdkkykcuusk..",
".knuklllddkdldsskccuubk.",
".knuukyyyybkkkkykcuuusk.",
".knukkdllldd" + "k" + "kk" + "y" + "kcuuubk.",
".kccwcckdlddkccbccuuuuk.",
"kcwcucuckddkucuucuuunnk.",
"kuunuuuukkkkuuunuunnnk..",
"knnkkkkkkkkkknnnnk.kck..",
".kccwcccwccccuunnuckuk..",
".kuuuunuuuuuunuuuuuk....",
"..kkkkkkkkkkkkkkkkkk....",
]
for i, r in enumerate(STAND): assert len(r) == 24, (i, len(r))
F = [[M[c] for c in r] for r in STAND]
if __name__ == '__main__':
    import orig, sprites2_classes as SC
    os.chdir(ROOT)
    Z = 10; im = Image.new('RGB', (2*(24*Z+16) + 2*(24*2+8), 24*Z+30), (74,110,60))
    fr = (orig.frames(orig.tiles(22))[3], F)
    for i, f in enumerate(fr):
        paste(im, f, i*(24*Z+16), 24, Z); paste(im, f, 2*(24*Z+16) + i*(24*2+8), 24, 2)
    d = ImageDraw.Draw(im)
    for i, t in enumerate(('orig 22', 'draft')): d.text((i*(24*Z+16)+4, 6), t, fill=(255,255,255))
    im.save(ROOT + '/out/review/hero/tide6.png')
