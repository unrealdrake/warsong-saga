import sys, os; sys.path.insert(0, '.'); from draw import *
from PIL import Image, ImageDraw
G = [
"..............k.........",
"........kkkk.kwk........",
".......knnnuk" + "kck" + "." + "kk" + ".....",
"......knnuuuk" + "kwk" + "kwkk" + "....",
"......knyyyyk" + "kwk" + "kwlwk" + "...",
"......knnsssk" + "kck" + "klwwwk" + "..",
"......knsbssk" + "kwk" + "kulkwwk" + ".",
".......knssbk" + "kwk" + "kulylwwk",
"...krrkklllk." + "kck" + "knllylwk",
"..krrkwwlldkk" + "kwk" + "kudlldlk",
"..krbklwlldl" + "kyyyk" + "nudkdkk",
"..krrklllddl" + "lssk" + "unldkkk.",
"..krbkyyyybk" + "kkyk" + "unllldk" + ".",
".krrkkdllldkccccuunlldk.",
"kcrrkcckdlkcwccuuunlldk.",
"kcukcwcckdkcccuuuunnldk.",
"kuuuuuuukkkuuuuunnnnldk.",
"k" + "y"*19 + "ldk.",
"..kdlkdlk.....kdlkkdlk..",
"..kdlkdlk.....kdlk.kdlk.",
"..kdlk.kdlk...kdlk..kdlk",
"..kdlk.kdlk...kdlk..kdlk",
"..kkkk.kkkk...kkkk..kkkk",
".______________________.",
]
for i, r in enumerate(G): assert len(r) == 24, (i, len(r), r)
F = grid(G, 24)
if __name__ == '__main__':
    import orig, sprites2_classes as SC
    os.chdir(ROOT)
    Z = 10; im = Image.new('RGB', (3*(24*Z+16) + 3*(24*2+8), 24*Z+30), (74,110,60))
    fr = (orig.frames(orig.tiles(16))[3], SC.big_frames(93)[0], F)
    for i, f in enumerate(fr):
        paste(im, f, i*(24*Z+16), 24, Z); paste(im, f, 3*(24*Z+16) + i*(24*2+8), 24, 2)
    d = ImageDraw.Draw(im)
    for i, t in enumerate(('orig 16', 'now 93', 'draft')): d.text((i*(24*Z+16)+4, 6), t, fill=(255,255,255))
    im.save(ROOT + '/out/review/hero/rune1.png')
