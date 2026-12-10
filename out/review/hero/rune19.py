import sys, os; sys.path.insert(0, '.')
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()):
    import rune18
from draw import *
from PIL import Image, ImageDraw
G = [list(r) for r in rune18.G]
# --- unicorn head (the 16/17 knights ride unicorns): small long head of thin strokes, gold horn, flowing blue mane
for y in range(0, 11):
    for x in range(13, 24): G[y][x] = '.'
UNI = {   # x12..x23
0:  "...........y",
1:  "..........yk",
2:  ".........yk.",
3:  ".....kwkyk..",
4:  "...ukwwwk...",
5:  "..uuklwkwk..",
6:  "..ukllwwwwk.",
7:  ".uukdlllwwlk",
8:  ".ukldddllldk",
9:  "uklwlkkkddk.",
10: "uklwldk.....",
}
for y, r in UNI.items():
    for i, c in enumerate(r):
        x = 12 + i
        if x == 12 and c in '.': continue
        if c != '.' or x > 12: G[y][x] = c
# --- hero head in profile: narrower face, more hair at the back
for y in range(0, 9):
    for x in range(0, 10): G[y][x] = '.'
HEAD = {
0: "..kkkk...",
1: ".knuunk..",
2: "knnnnnnk.",
3: "knnwwwyk.",
4: "knnnbssk.",
5: "knnnsksk.",
6: "knnnbsssk",
7: ".knnsbsk.",
8: "..kkssk..",
}
for y, r in HEAD.items():
    for i, c in enumerate(r):
        if c != '.': G[y][1+i] = c
G = [''.join(r) for r in G]
F = grid(G, 24)
if __name__ == '__main__':
    print('\n'.join(G[:14]))
    import orig
    os.chdir(ROOT)
    Z = 10; im = Image.new('RGB', (3*(24*Z+16) + 3*(24*2+8), 24*Z+30), (74,110,60))
    fr = (orig.frames(orig.tiles(16))[3], rune18.F, F)
    for i, f in enumerate(fr):
        paste(im, f, i*(24*Z+16), 24, Z); paste(im, f, 3*(24*Z+16) + i*(24*2+8), 24, 2)
    d = ImageDraw.Draw(im)
    for i, t in enumerate(('orig 16', 'v18', 'v19')): d.text((i*(24*Z+16)+4, 6), t, fill=(255,255,255))
    im.save(ROOT + '/out/review/hero/rune19.png')
