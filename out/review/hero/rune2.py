import sys, os; sys.path.insert(0, '.'); from draw import *
from PIL import Image, ImageDraw
G = [['.']*24 for _ in range(24)]
def put(y, x, t):
    assert x + len(t) <= 24, (y, x, t)
    for i, c in enumerate(t):
        if c != ' ': G[y][x+i] = c
# rune sword, raised (blade white, runes glow light blue)
put(0, 13, 'kwk')
for y, c in zip(range(1, 9), 'wcwwcwwc'): put(y, 13, 'k' + c + 'k')
put(9, 12, 'kyyyk')
put(10, 13, 'ss'); put(11, 13, 'kyk')
# rider: dark hair, blue band (the 16/17 knights), plate, red cape
put(1, 7, 'kkkk'); put(2, 6, 'knnnnk'); put(3, 6, 'kuuuuk'); put(4, 6, 'knsssk')
put(5, 6, 'knbsss'); put(5, 12, 'k'); put(6, 7, 'kssbk'); put(7, 7, 'kklk')
put(8, 3, 'krkwwlldk'); put(9, 2, 'krrkwllldk'); put(10, 2, 'krbklwlldlls')
put(11, 2, 'krrkllddkk'); put(12, 2, 'krbkyyybk')
# horse head: ears, eye, long face, nostril
put(2, 18, 'kk'); put(2, 20, 'k')
put(3, 17, 'kwkwk')
put(4, 16, 'kwwlwk')
put(5, 16, 'kwkwwwk')
put(6, 16, 'klwwwwwk')
put(7, 16, 'kllwwwlk')
put(8, 16, 'kdlklllk')
put(9, 16, 'kddkddk')
put(10, 15, 'kudkkk')
# neck with the blue crinet, chest
put(11, 15, 'kuwldk')
put(12, 14, 'kuuwlldk')
put(13, 14, 'kuwwlldk')
# saddle cloth, back and rump
put(13, 1, 'kkwwk'); put(13, 6, 'kdlllk'); put(13, 12, 'yy')
put(14, 0, 'kwwlwkuuuuuuyulwldk')
put(15, 0, 'kwlllkcuuuunyldldk')
put(16, 0, 'kwlldkunnnnnylddk')
put(14, 9, 'kdk'); put(15, 9, 'kdk'); put(16, 9, 'kkk')
put(17, 0, 'kldldkkkkkkkkkdlk')
# legs in stride: hind leg with hock, other hind forward, front leg straight, other front lifted
put(18, 1, 'kdlk'); put(18, 7, 'kdlk'); put(18, 13, 'kdlk'); put(18, 17, 'kdlk')
put(19, 2, 'kdlk'); put(19, 7, 'kdlk'); put(19, 13, 'kdlk'); put(19, 18, 'kdlk')
put(20, 2, 'kdk'); put(20, 7, 'kdk'); put(20, 13, 'kdk'); put(20, 19, 'kdlk')
put(21, 2, 'kdk'); put(21, 7, 'kdk'); put(21, 13, 'kdk'); put(21, 20, 'kkk')
put(22, 1, 'kkkk'); put(22, 6, 'kkkk'); put(22, 12, 'kkkk')
put(23, 1, '_____________________')
for y in range(24): G[y] = ''.join(G[y])
F = grid(G, 24)
if __name__ == '__main__':
    print('\n'.join(G))
    import orig, sprites2_classes as SC
    os.chdir(ROOT)
    Z = 10; im = Image.new('RGB', (3*(24*Z+16) + 3*(24*2+8), 24*Z+30), (74,110,60))
    fr = (orig.frames(orig.tiles(16))[3], SC.big_frames(93)[0], F)
    for i, f in enumerate(fr):
        paste(im, f, i*(24*Z+16), 24, Z); paste(im, f, 3*(24*Z+16) + i*(24*2+8), 24, 2)
    d = ImageDraw.Draw(im)
    for i, t in enumerate(('orig 16', 'now 93', 'draft')): d.text((i*(24*Z+16)+4, 6), t, fill=(255,255,255))
    im.save(ROOT + '/out/review/hero/rune2.png')
