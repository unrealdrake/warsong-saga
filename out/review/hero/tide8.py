import sys; sys.path.insert(0, '.'); from draw import *
from PIL import Image, ImageDraw
G = [['.']*24 for _ in range(24)]
def put(y, x, t):
    assert x + len(t) <= 24, (y, x, t)
    for i, c in enumerate(t):
        if c != ' ': G[y][x+i] = c
# trident
put(0, 12, 'kykykyk'); put(1, 12, 'kykykyk'); put(2, 12, 'kyyyyyk'); put(3, 13, 'kkykk')
for y in range(4, 17): put(y, 14, 'kyk')
# Tiberon: rounded helm with one horn swept back like the original class, gold rim (tier 3), visor, beard
put(1, 2, 'kk')
put(2, 1, 'kwk')
put(3, 2, 'kwkkkk')
put(4, 3, 'kwwwlk')
put(5, 3, 'kwwlllldk')
put(6, 3, 'kyyyyyybk')
put(7, 3, 'klldkkkkk')
put(8, 3, 'kdldsssk')
put(9, 4, 'kdkbsbk')
put(10, 5, 'kbbbk')
put(11, 2, 'kwwlklldkk')
put(12, 1, 'knwlllkwlddk')
put(13, 1, 'knuklwllldkdk')
put(14, 1, 'knuklllddkdldss')
put(15, 1, 'knukyyyybkkkkyk')
put(16, 2, 'kukdllldk'); put(16, 11, 'k')
# serpent: head with brow and fangs
put(1, 20, 'kk'); put(2, 19, 'kyyk'); put(3, 18, 'kyybk')
put(4, 17, 'kccccck')
put(5, 16, 'kcwcccck')
put(6, 16, 'kckrccuk')
put(7, 16, 'kuccuunk')
put(8, 16, 'kuukwkwk')
put(9, 16, 'kunuuk')
put(10, 16, 'kcuunk')
# neck with belly plates, curving down to the chest
put(11, 16, 'kcuusk'); put(12, 16, 'kcuubk'); put(13, 16, 'kccuusk'); put(14, 16, 'kcuuubk')
put(15, 16, 'kcuuusk'); put(16, 16, 'kcuuubk')
# body: an arch out of the water - down to the ground behind him, the front coil under the chest, tail on the ground
put(16, 1, 'k')
put(17, 1, 'kcck'); put(17, 4, 'kcwcckdkcwccuuuunk')
put(18, 0, 'kcwcuuuuukdkuuuuunnnk')
put(19, 0, 'kcuunnkkkkkkknnnnnk')
put(20, 0, 'kuunk.......kcunk')
put(21, 0, 'kuunk......kcuunk.kk')
put(22, 0, 'kcuwcccwccccuuunkkcwk')
put(23, 1, 'kkkkkkkkkkkkkkkkkkkk')
for y in range(24):
    G[y] = ''.join(G[y])
F = grid(G, 24)
if __name__ == '__main__':
    print('\n'.join(G))
    import orig
    os.chdir(ROOT)
    Z = 10; im = Image.new('RGB', (2*(24*Z+16) + 2*(24*2+8), 24*Z+30), (74,110,60))
    fr = (orig.frames(orig.tiles(22))[3], F)
    for i, f in enumerate(fr):
        paste(im, f, i*(24*Z+16), 24, Z); paste(im, f, 2*(24*Z+16) + i*(24*2+8), 24, 2)
    d = ImageDraw.Draw(im)
    for i, t in enumerate(('orig 22', 'draft')): d.text((i*(24*Z+16)+4, 6), t, fill=(255,255,255))
    im.save(ROOT + '/out/review/hero/tide8.png')
