import sys, os; sys.path.insert(0, '.'); from draw import *
from PIL import Image, ImageDraw
G = [['.']*24 for _ in range(24)]
def put(y, x, t):
    assert x + len(t) <= 24, (y, x, t)
    for i, c in enumerate(t):
        if c != ' ': G[y][x+i] = c
# rune sword raised (x12)
put(0, 11, 'kwk')
for y, c in zip(range(1, 6), 'cwwcw'): put(y, 11, 'k' + c + 'k')
put(6, 10, 'kyyyk'); put(7, 11, 'ss'); put(8, 11, 'kyk')
# rider
put(0, 6, 'kkkk'); put(1, 5, 'knnnnk'); put(2, 5, 'kuuuuk'); put(3, 5, 'knsssk')
put(4, 5, 'knbsss'); put(5, 3, 'krkssbk')
put(6, 2, 'krkwwlldk'); put(7, 2, 'krkwllldll'); put(8, 2, 'krklwlldkk')
put(9, 2, 'krkyyyybk')
put(10, 2, 'krkkdlllk'); put(11, 7, 'kdk'); put(12, 7, 'kdk'); put(13, 7, 'kkk')
# horse head (ears, eye, long face, nostril)
put(0, 18, 'kk'); put(0, 21, 'k')
put(1, 17, 'kwkkwk')
put(2, 16, 'kwwlwwk')
put(3, 15, 'kwwkwwwk')
put(4, 15, 'kwlwwwwwk')
put(5, 15, 'kllwwwwlk')
put(6, 15, 'kldlklllk')
put(7, 14, 'kuddkddkk')
# neck with the blue crinet
put(8, 13, 'kuudkkk')
put(9, 13, 'kuuwldk')
put(10, 12, 'kuuuwlldk')
# body
put(10, 0, 'kk')
put(11, 0, 'kwwk'); put(11, 4, 'kuuu'); put(11, 10, 'yuuuwwlllk')
put(12, 0, 'kwlwwkcuuuuyywwllldk')
put(13, 0, 'kwlllkunnnnyywllldk')
put(14, 0, 'kllddkyyyyyylllddk')
put(15, 1, 'kddlllllllllllddk')
put(16, 1, 'kkddkkkkkkkkkdddk')
# legs: hind legs with hocks, front legs, one lifted
put(17, 1, 'kdlk'); put(17, 5, 'kdlk'); put(17, 13, 'kdlk'); put(17, 16, 'kdlk')
put(18, 0, 'kdlk'); put(18, 5, 'kdk');  put(18, 13, 'kdk');  put(18, 17, 'kdlk')
put(19, 0, 'kdk');  put(19, 5, 'kdk');  put(19, 13, 'kdk');  put(19, 18, 'kdlk')
put(20, 1, 'kdk');  put(20, 5, 'kdk');  put(20, 13, 'kdk');  put(20, 19, 'kkk')
put(21, 1, 'kdk');  put(21, 5, 'kdk');  put(21, 13, 'kdk')
put(22, 0, 'kkkk'); put(22, 4, 'kkkk'); put(22, 12, 'kkkk')
put(23, 1, '____________________')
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
    im.save(ROOT + '/out/review/hero/rune4.png')
