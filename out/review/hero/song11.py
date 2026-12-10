import sys, os; sys.path.insert(0, '.'); _H = os.getcwd()
sys.path[:0] = ['../spr', '../../../tools', '../../../saga']
import orig
os.chdir(_H)
from draw import *
from PIL import Image, ImageDraw
L = '.ldsbcuyrgGmpnkw'
O = [''.join(L[v] for v in r) for r in orig.frames(orig.tiles(31))[0]]
HEAD = [r[:11] for r in O[:5]]              # Mina's own head, pixel for pixel
def make(dress, light, shade):
    D, Lt, S = dress, light, shade
    body = [
        ".kunkwwssk",                                  # hair falls behind, white collar, chin
        "kunkw" + Lt + D + D + S + "k",                # shoulder
        "kunk" + Lt + D + D + D + D + "ss",            # sleeve reaching forward, hand on the staff
        "kunk" + Lt + D + D + S + "k",
        "kkkyyyyyyk",                                  # gold belt
        ".k" + Lt + D + S + D + D + D + S + "k",       # skirt with two folds
        ".k" + Lt + D + S + D + D + S + S + "k",
        "k" + Lt + D + D + S + D + D + S + S + "k",
        "k" + Lt + D + D + S + D + D + D + S + "k",
        "k" + Lt + D + D + S + D + D + S + S + S + "k",
        "kyyyyyyyyyyk",                                # gold hem
    ]
    G = [list(h.ljust(16, '.')) for h in HEAD] + [list(b.ljust(16, '.')) for b in body]
    for y in range(0, 16):                   # golden crescent-moon staff
        for x in range(11, 16): G[y][x] = '.' if y < 5 or x != 12 else G[y][x]
    for y, r in ((0, 'kkk.'), (1, 'kyyk'), (2, 'kyk.'), (3, 'kyyk'), (4, 'kkyk'), (5, '.kyk')):
        for i, c in enumerate(r):
            if c != '.': G[y][11+i] = c
    for y in range(6, 16):
        G[y][11] = 'k' if G[y][11] == '.' else G[y][11]; G[y][12] = 's' if y % 2 else 'b'; G[y][13] = 'k'
    G[15][11] = 'k'
    return [''.join(r[:16]) for r in G]
V = {'red': make('r', 'r', 'p'), 'white': make('w', 'w', 'c'), 'green': make('G', 'g', 'k'), 'purple': make('p', 'm', 'n')}
if __name__ == '__main__':
    for k, g in V.items(): print(k); print('\n'.join(g))
    os.chdir(ROOT)
    Z = 12; n = 1 + len(V); im = Image.new('RGB', (n*(16*Z+16) + n*44, 16*Z+30), (74,110,60)); d = ImageDraw.Draw(im)
    fr = [(orig.frames(orig.tiles(31))[0], 'orig 31')] + [(grid(g, 16), k) for k, g in V.items()]
    for i, (f, t) in enumerate(fr):
        paste(im, f, i*(16*Z+16), 24, Z); d.text((i*(16*Z+16)+4, 6), t, fill=(255,255,255)); paste(im, f, n*(16*Z+16) + i*44, 24, 2)
    im.save(ROOT + '/out/review/hero/song11.png')
