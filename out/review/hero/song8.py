import sys, os; sys.path.insert(0, '.'); _H = os.getcwd()
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()):
    import song6, orig
os.chdir(_H)
from draw import *
from PIL import Image, ImageDraw
C = [list(r) for r in song6.V['C: red + song, no staff']]
def put(y, x, t):
    for i, c in enumerate(t):
        if c != ' ': C[y][x+i] = c
# full-length gown that narrows into a trailing hem curving back: she hovers, nothing is cut off
for y in range(12, 16):
    for x in range(0, 16):
        if C[y][x] not in '+*' and not (y <= 13 and x >= 12): C[y][x] = '.'
put(12, 3, 'kprwwk')
put(13, 2, 'kprwyk')
put(14, 1, 'kpyk')
put(15, 0, 'kk')
put(15, 6, '____')
# light aura around her: soft blue glow along the outline, two white sparkles
for y, x in ((0, 2), (1, 1), (2, 1), (12, 10), (13, 9), (14, 6), (11, 11), (4, 11), (5, 12)):
    if C[y][x] == '.': C[y][x] = '+'
for y, x in ((0, 0), (10, 13)):
    if C[y][x] == '.': C[y][x] = '*'
G = [''.join(r) for r in C]
G2 = ['.' * 16] + G[:14] + [G[15]]           # bob: one pixel lower, shadow stays
G2[15] = G[15]
if __name__ == '__main__':
    print('\n'.join(G))
    os.chdir(ROOT)
    Z = 12; im = Image.new('RGB', (3*(16*Z+16) + 140, 16*Z+30), (74,110,60)); d = ImageDraw.Draw(im)
    fr = [(orig.frames(orig.tiles(31))[0], 'orig 31'), (grid(G, 16), 'hover'), (grid(G2, 16), 'hover, bob')]
    for i, (f, t) in enumerate(fr):
        paste(im, f, i*(16*Z+16), 24, Z); d.text((i*(16*Z+16)+4, 6), t, fill=(255,255,255)); paste(im, f, 3*(16*Z+16) + 8 + i*44, 24, 2)
    im.save(ROOT + '/out/review/hero/song8.png')
    frames = []
    for i in range(8):
        imf = Image.new('RGB', (24*4, 20*4), (36, 108, 36)); paste(imf, grid((G, G2)[(i // 2) % 2], 16), 4*4, 2*4, 4); frames.append(imf)
    frames[0].save(ROOT + '/out/review/hero/song_hover2.gif', save_all=True, append_images=frames[1:], duration=220, loop=0)
