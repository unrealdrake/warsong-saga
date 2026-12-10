import sys, os; sys.path.insert(0, '.')
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()):
    import rune_frames, orig
from draw import *
from PIL import Image, ImageDraw
L = '.ldsbcuyrgGmpnkw'
OW = [''.join(L[v] for v in r) for r in orig.frames(orig.tiles(16))[0]]
# walk: the ancestor's own heads (rows 0-6), new body: big red cape, silver armour with gold, blue barding
W1 = OW[0:7] + [
"krrkywllkdlwdkk.",
"yrrkllldklwlk...",
"yrbkyyyykllwk...",
"yrrkuuukkwwlk...",
"ybrkuuuukwldk...",
"yrkkyyyykllddk..",
"ykdddddddllddk..",
"kllk..kd..lldk..",
"kkk...kk..kkk...",
]
W2 = ['.'*16] + W1[0:13] + [
"kldk.kd...ldk...",
"kkk..kk...kkk...",
]
for r in W1 + W2: assert len(r) == 16, r
SMALL = [grid(W1, 16), grid(W2, 16)]
BIG = rune_frames.FR24
PROJ_ROWS = [            # rune crescent: a sword beam with a gold rune in its heart
"........kkk.....",
".......kwwck....",
"......kcwwwck...",
"kkkkkkuwyywwck..",
"kuuucccwyywwwck.",
"kkkkkkuwwwwck...",
"......kcwwck....",
".......kkkk.....",
]
PROJ = grid(PROJ_ROWS, 16)
if __name__ == '__main__':
    os.chdir(ROOT)
    O = orig.frames(orig.tiles(16))
    Z = 8; im = Image.new('RGB', (1400, 2*(24*Z+40) + 90), (74,110,60)); d = ImageDraw.Draw(im)
    for row, (sm, bg, lab) in enumerate(((O[:2], O[3:6], 'original 16'), (SMALL + [PROJ], BIG, 'Rune Knight 93 (new)'))):
        y = 10 + row*(24*Z+40); d.text((4, y), lab, fill=(255,255,255)); y += 16
        x = 0
        for f in sm: x += paste(im, f, x, y, Z) + 10
        x += 20
        for f in bg: x += paste(im, f, x, y, Z) + 10
    y = 2*(24*Z+40) + 20; d.text((4, y - 14), 'game scale', fill=(255,255,255)); x = 4
    for f in O[:2] + O[3:6]: x += paste(im, f, x, y, 2) + 8
    x += 30
    for f in SMALL + [PROJ] + BIG: x += paste(im, f, x, y, 2) + 8
    im.save(ROOT + '/out/review/hero/rune_sheet.png')
