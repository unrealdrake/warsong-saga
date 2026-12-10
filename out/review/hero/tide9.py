import sys; sys.path.insert(0, '.'); from draw import *
from PIL import Image, ImageDraw
G = [['.']*24 for _ in range(24)]
def put(y, x, t):
    assert x + len(t) <= 24, (y, x, t)
    for i, c in enumerate(t):
        if c != ' ': G[y][x+i] = c
# trident in the front hand (shaft x13)
put(0, 10, 'kykykyk'); put(1, 10, 'kykykyk'); put(2, 10, 'kyyyyyk'); put(3, 12, 'kyk')
for y in range(4, 17): put(y, 12, 'kyk')
# Tiberon (helm of the original class + gold rim)
put(1, 2, 'kk'); put(2, 1, 'kwk'); put(3, 2, 'kwkkkk'); put(4, 3, 'kwwwlk')
put(5, 3, 'kwwlllldk'); put(6, 3, 'kyyyyyybk'); put(7, 3, 'klldkkkkk'); put(8, 3, 'kdldsssk')
put(9, 4, 'kdkbsbk'); put(10, 5, 'kbbbk')
put(11, 2, 'kwwlklldkk'); put(12, 1, 'knwlllkwldk')
put(13, 1, 'knuklwllldk'); put(14, 1, 'knuklllddkdss')
put(15, 1, 'knukyyyybkkyk'); put(16, 2, 'kukdllldk')
# sea-dragon head, bigger: fin crest, brow, eye, long snout, fangs
put(1, 18, 'kk')
put(2, 17, 'kyykkkk')
put(3, 16, 'kybcccck')
put(4, 15, 'kkbcwccck')
put(5, 15, 'kccwckkcck'[:9]); G[5][23] = 'k'
put(6, 15, 'kccccrccck'[:9]); G[6][23] = 'k'
put(7, 15, 'kucccccuuk'[:9]); G[7][23] = 'k'
put(8, 15, 'kuukwkwkwk'[:9])
put(9, 15, 'kunuunkk')
put(10, 15, 'kuuunk')
# neck, wider, belly plates on the front
put(11, 15, 'kcuusk'); put(12, 15, 'kcuubk'); put(13, 14, 'kccuuusk'); put(14, 14, 'kcuuuubk')
put(15, 14, 'kcuuuuusk'); put(16, 14, 'kcuuuuubk')
# body: seat arch, the back part slants down-left (not a column), front coil under the chest
put(16, 11, 'kk')
put(17, 3, 'kcwcckdkcwcuuuuuuunk')
put(18, 2, 'kcwuuuukdkuuuuuunnnk')
put(19, 1, 'kcuunkkkkkkkknnnnnk')
put(20, 0, 'kcunk........kcunk')
put(21, 0, 'kunk........kcuunk.kk')
put(22, 0, 'kcuwccccwcccccuunkkcwk')
put(23, 1, 'kkkkkkkkkkkkkkkkkkkkk')
G = [''.join(r) for r in G]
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
    im.save(ROOT + '/out/review/hero/tide9.png')
