import sys, os; sys.path.insert(0, '.'); _H = os.getcwd()
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()):
    import song6, orig
os.chdir(_H)
from draw import *
from PIL import Image, ImageDraw
def float_up(rows, bob=0):
    """hover: the dress ends in a gold hem at row 12 with a wisp trailing back, ground shadow at the bottom"""
    G = [list(r) for r in rows[:12]]
    hem = list(rows[12])
    for x in range(16):
        if hem[x] not in '.k' and x <= 10: hem[x] = 'y'
    G.append(hem)
    G.append(list('..kcck..........' if True else ''))
    for r in (G[-1],):
        for x in range(10, 16):
            if rows[13][x] != '.' and x >= 11: r[x] = rows[13][x]
    G[-1][11:14] = list('kkk') if rows[13][12] != '.' else G[-1][11:14]
    G.append(list('.' * 16))
    G.append(list('....______......'))
    if bob:
        G = [list('.' * 16)] + G[:13] + [list('.' * 16), G[15]]
    return [''.join(r) for r in G]
V = {k: (float_up(g), float_up(g, 1)) for k, g in song6.V.items() if not k.startswith('A')}
if __name__ == '__main__':
    for k, (a, b) in V.items(): print(k); print('\n'.join(a))
    os.chdir(ROOT)
    Z = 12; im = Image.new('RGB', (5*(16*Z+16) + 260, 16*Z+30), (74,110,60)); d = ImageDraw.Draw(im)
    fr = [(orig.frames(orig.tiles(31))[0], 'orig 31')]
    for k, (a, b) in V.items(): fr += [(grid(a, 16), k[:2] + ' float'), (grid(b, 16), k[:2] + ' float, bob')]
    for i, (f, t) in enumerate(fr):
        paste(im, f, i*(16*Z+16), 24, Z); d.text((i*(16*Z+16)+4, 6), t, fill=(255,255,255))
    for i, (f, t) in enumerate(fr): paste(im, f, 5*(16*Z+16) + 8 + i*48, 24, 2)
    im.save(ROOT + '/out/review/hero/song7.png')
    # hover GIF on grass at game scale x4
    fl = []
    for k, (a, b) in V.items():
        pass
    frames = []
    for i in range(8):
        imf = Image.new('RGB', (2*20*4, 20*4), (36, 108, 36))
        for j, (k, (a, b)) in enumerate(V.items()):
            paste(imf, grid((a, b)[(i // 2) % 2], 16), (2 + j*20)*4, 2*4, 4)
        frames.append(imf)
    frames[0].save(ROOT + '/out/review/hero/song_hover.gif', save_all=True, append_images=frames[1:], duration=200, loop=0)
