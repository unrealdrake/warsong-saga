import sys, os; sys.path.insert(0, '.'); _H = os.getcwd()
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()):
    import song6, song8, orig
os.chdir(_H)
from draw import *
from PIL import Image, ImageDraw
# map walk: she walks, full-length gown (concept C)
W1 = song6.V['C: red + song, no staff']
# battle: levitating - the gown trails off (song8), the dark ground shadow becomes a pool of light,
# a soft glow ring follows her whole outline, notes around her
LEV = [r.replace('_', '.') for r in song8.G]
LEV[15] = '...+*++*+.......'
def with_aura(rows, step=2):
    px = grid(rows, 16)
    H, W = len(px), len(px[0]); out = [r[:] for r in px]
    for y in range(H):
        for x in range(W):
            if px[y][x] == 0 and any(0 <= y+dy < H and 0 <= x+dx < W and px[y+dy][x+dx] == 14 for dy, dx in ((0,1),(1,0),(0,-1),(-1,0))):
                if (x + y) % step == 0: out[y][x] = 5
    return out
ATK = with_aura(LEV)
if __name__ == '__main__':
    os.chdir(ROOT)
    Z = 12; im = Image.new('RGB', (4*(16*Z+16) + 180, 16*Z+30), (74,110,60)); d = ImageDraw.Draw(im)
    fr = [(orig.frames(orig.tiles(31))[0], 'orig 31 walk'), (grid(W1, 16), 'map: walks'), (orig.frames(orig.tiles(31))[4], 'orig 31 attack'), (ATK, 'battle: levitates')]
    for i, (f, t) in enumerate(fr):
        paste(im, f, i*(16*Z+16), 24, Z); d.text((i*(16*Z+16)+4, 6), t, fill=(255,255,255)); paste(im, f, 4*(16*Z+16) + 8 + i*44, 24, 2)
    im.save(ROOT + '/out/review/hero/song9.png')
