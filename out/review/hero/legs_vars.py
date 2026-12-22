"""2026-12-22: variants of the covered legs for 91 (Baldarov) and 94 (Star Ranger); stance only, to choose by letter.
A = the approved figure itself, only the legs under cloth; B = the ancestor's own solution (class 7: shield and cape to the ground)."""
import sys
import detail as D
from detail import P, t, comp, HEAD7, L, orig, edit, A as REC
from recast import cut
def put(f, rows, x0, y0): return edit(f, [(x0 + i, y0 + j, c) for j, r in enumerate(rows) for i, c in enumerate(r) if c != '-'])
o91 = t(P.MOT['91']['battle'][0]); o94 = t(P.MOT['94']['battle'][0])
A91 = put(o91, ['krrbbkbk', 'krrbbkbk.', 'krrbbkbbk.', 'krrbbkbbk.', 'krrbbkbbk..', 'krrbbkbbk..', 'krrbbkbbk..', 'krrbbkbbk..', 'kkkkkkkkk..'], 6, 15)
# B: the ancestor enlarged by hand: cape behind, kite shield before the body, cape again on the far side, blade low
CB = ['....rr', '...rrb', '..rrrb', '..rrbb', '..rrbb', '.rrrbb', '.rrbbr', '.rrbbr', '.rrbrr', 'rrrbrr', 'rrbbrr', 'rrbbrr', 'rrbrrb', 'rrbrrb', 'yyyyyy']
CF = ['bb..', 'rbb.', 'rbb.', 'rrbb', 'rrbb', 'rrbb', 'rrbb', 'yyyy']
SH = ['yyyyyyy', 'yGgyGGy', 'yGgyGGy', 'yyyyyyy', 'yGgyGGy', 'yGgyGGy', '.yGyGy.', '.yGyGy.', '..yyy..', '...y...']
def shield(m): return [''.join(m.get(c, c) for c in r) for r in SH]
BLADE = ['yy......', '.lw.....', '.dlw....', '..dlw...', '...dlw..', '....dlw.', '.....dlw', '......dl']
def B(sh): return comp([(CB, 1, 8), (CF, 12, 15), (['bbbb', 'rbbb', 'rrbb', 'rrbb', 'rrbb', 'yyyy'], 6, 17), (['lwlld.', 'wlllddn'[:6], 'lwlddn'], 7, 7), (BLADE, 15, 11), (shield(sh), 6, 10), (HEAD7, 5, 0), (['yyy', 'lld', '.dd', '.ss'], 13, 8)], shadow=(2, 18))
B91, C91 = B({}), B({'g': 'u', 'G': 'n'})
A94 = put(o94, ['kldnnnkdnk', 'kldnnnkdnk', 'kldnnnkdnk', 'kldnnnkdnk', 'kldnnnkdnnk', 'kldnnnkdnnk', 'kldnnnkdnnk', 'kkkkkkkkkkk'], 5, 16)
if __name__ == '__main__':
    from pixelart import RGB0
    from PIL import Image, ImageDraw, ImageFont
    z = 12; font = ImageFont.load_default(22)
    n = lambda f: [[L.index(v) for v in r] for r in f]
    rows = [[('orig 7', t(orig.frames(orig.tiles(7))[0])), ('old', o91), ('A', A91), ('B', B91), ('C', C91), ('last', D.B[91][0])], [('orig 9', t(orig.frames(orig.tiles(9))[0])), ('old', o94), ('A', A94), ('last', D.B[94][0])]]
    im = Image.new('RGB', (6 * 25 * z, 2 * (24 * z + 100)), (96, 128, 84)); d = ImageDraw.Draw(im)
    for j, row in enumerate(rows):
        for i, (lab, f) in enumerate(row):
            X, Y = i * 25 * z + 6, j * (24 * z + 100) + 32; d.text((X, Y - 28), lab, font=font, fill='white')
            for y, r in enumerate(n(f)):
                for x, v in enumerate(r):
                    if v:
                        im.paste(RGB0[v], (X + x*z, Y + y*z, X + x*z + z, Y + y*z + z)); im.paste(RGB0[v], (X + 2*x, Y + 24*z + 8 + 2*y, X + 2*x + 2, Y + 24*z + 10 + 2*y))
    im.save(sys.argv[1])
    for r in o94: print(r)
