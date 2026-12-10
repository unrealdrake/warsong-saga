import sys, os; sys.path.insert(0, '.'); from draw import *
from PIL import Image, ImageDraw
HORSE = [                      # adult proportions from the control-point silhouette (horse.py), finished by hand
".................w......",
".................wl.....",
".................wwl....",
"................wwwl....",
"...............wwkwwl...",
"...............wwwwwwl..",
"..............wlwwwwwwl.",
".............wllkwwwwlkl",
"............wwld..dlld..",
"...........wwlwld.......",
"wwwwwwwwwwwwlllld.......",
"wwwwwwwwwwwwwwlld.......",
"wwwwwwwwwwwwwlwld.......",
"wlllllllllllllldd.......",
"dllllllllllllllldd......",
"dllldd........dldd......",
"dlldd.ld......ldd.dl....",
".lld..ld......ld..dld...",
".dd...ld......ld...ld...",
"..ld...l......ld...ld...",
"..ld..ld......ld..dd....",
"..ld..ld......ld........",
"..kk..kk.....kkk........",
"........................",
]
G = [list(r) for r in HORSE]
def put(y, x, t):
    assert x + len(t) <= 24, (y, x, t)
    for i, c in enumerate(t):
        if c != ' ': G[y][x+i] = c
# tail
put(15, 0, 'n'); put(16, 0, 'n'); put(17, 0, 'nn'); put(18, 0, 'n'); put(19, 0, 'n')
# blue crinet on the crest of the neck, gold edge; bridle
put(3, 16, 'u'); put(4, 15, 'u'); put(5, 15, 'uy'); put(6, 14, 'uy'); put(7, 13, 'uy'); put(8, 12, 'uy'); put(9, 11, 'uy')
put(6, 19, 'k'); put(7, 18, 'k'); put(8, 19, 'k')
# saddle cloth (blue, gold trim) over the back
put(10, 3, 'kuuuuuuuk'); put(11, 3, 'kcuuuuunk'); put(12, 3, 'kuuuuunnk'); put(13, 3, 'kyyyyyyyk')
# rider: dark hair, blue band (the 16/17 knights), plate, red cape
put(0, 5, 'knnnk')
put(1, 4, 'kuuuuuk')
put(2, 4, 'knnsssk')
put(3, 4, 'knbssss'); put(3, 11, 'k')
put(4, 4, 'knssbk')
put(5, 2, 'krrkllk')
put(6, 1, 'krrkwwlldk')
put(7, 1, 'krbkwllldl')
put(8, 1, 'krrklllddk')
put(9, 1, 'krrkyyyybk')
put(10, 1, 'krk'); put(10, 5, 'kdllldk')
put(11, 1, 'kk'); put(11, 7, 'kddk')
put(12, 8, 'kdk'); put(13, 8, 'kdk'); put(14, 8, 'kkk')
# rune sword in the front hand
put(0, 10, 'kwk')
for y, c in zip(range(1, 6), 'cwwcw'): put(y, 10, 'k' + c + 'k')
put(6, 9, 'kyyyk'); put(7, 10, 'ss'); put(8, 10, 'kyk')
G[23] = list('.______________________.')
G = [''.join(r) for r in G]
for i, r in enumerate(G): assert len(r) == 24, (i, r)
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
    im.save(ROOT + '/out/review/hero/rune7.png')
