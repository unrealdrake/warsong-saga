import sys, os; sys.path.insert(0, '.'); from draw import *
from PIL import Image, ImageDraw
G = [['.']*24 for _ in range(24)]
def put(y, x, t):
    assert x + len(t) <= 24, (y, x, t)
    for i, c in enumerate(t):
        if c != ' ': G[y][x+i] = c
# rune sword raised in the front hand (x12)
put(0, 11, 'kwk')
for y, c in zip(range(1, 9), 'wcwwcwwc'): put(y, 11, 'k' + c + 'k')
put(9, 10, 'kyyyk'); put(10, 11, 'ss'); put(11, 11, 'kyk')
# rider: dark hair, blue band, plate, red cape
put(1, 6, 'kkkk'); put(2, 5, 'knnnnk'); put(3, 5, 'kuuuuk'); put(4, 5, 'knsssk')
put(5, 5, 'knbsss'); put(6, 6, 'kssbk'); put(7, 3, 'krkklk')
put(8, 2, 'krkwwlldk'); put(9, 2, 'krkwllldk'); put(10, 2, 'krklwlldll')
put(11, 2, 'krkllddkk'); put(12, 2, 'krkyyyybk')
put(13, 2, 'krkkdlllk'); put(14, 7, 'kdk'); put(15, 7, 'kdk'); put(16, 7, 'kkk')
# horse head: ears, eye, long face, nostril
put(2, 17, 'kk'); put(2, 20, 'k')
put(3, 16, 'kwkkwk')
put(4, 16, 'kwwlwk')
put(5, 15, 'kwwkwwwk')
put(6, 15, 'kwlwwwwwk')
put(7, 15, 'kllwwwwlk')
put(8, 15, 'kldlklllk')
put(9, 14, 'kuddkddkk')
put(10, 13, 'kuudkkkk')
# neck with the blue crinet, chest
put(11, 13, 'kuuwldk')
put(12, 12, 'kuuuwlldk')
# body: saddle cloth (blue, gold trim), white flank, round rump
put(13, 10, 'kuuuwwlldk')
put(13, 0, 'kk')
put(14, 0, 'kwwk'); put(14, 4, 'kuuu'); put(14, 10, 'yuuuwlllldk')
put(15, 0, 'kwlwwkcuuuuyywwllldk')
put(16, 0, 'kwlllkunnnnyywllldk')
put(17, 0, 'kllddkyyyyyylllddk')
put(18, 1, 'kddlllllllllllddk')
put(19, 1, 'kkddkkkkkkkkkdddk')
# legs in stride
put(20, 1, 'kdlk'); put(20, 6, 'kdlk'); put(20, 13, 'kdlk'); put(20, 17, 'kdlk')
put(21, 2, 'kdlk'); put(21, 6, 'kdk'); put(21, 13, 'kdk'); put(21, 18, 'kdlk')
put(22, 2, 'kkkk'); put(22, 5, 'kkkk'); put(22, 12, 'kkkk'); put(22, 19, 'kkkk')
put(23, 1, '______________________')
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
    im.save(ROOT + '/out/review/hero/rune3.png')
