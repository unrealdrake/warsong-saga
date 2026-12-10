import sys, os; sys.path.insert(0, '.'); _H = os.getcwd()
sys.path[:0] = ['../spr', '../../../tools', '../../../saga']
import orig
os.chdir(_H)
from draw import *
from PIL import Image, ImageDraw
L = '.ldsbcuyrgGmpnkw'
# Star Ranger 94 (final tier of class 9, the hooded shuriken thrower), big class: 24x24 battle stance draft.
# Head = orig 9 battle frame rows 0-5, cols 3-15 pixel for pixel (hood with the gold band). New: a long red scarf
# streaming back from the neck, dark leather armour with steel bracers, a long hooded coat wrapped in front down to
# the shins (the approved Sword Saint idea) with the near leg in a dark boot stepping out, a big steel throwing star
# held forward ready to throw, a short blade's hilt over the shoulder.
O = [''.join(L[v] for v in r) for r in orig.frames(orig.tiles(9))[3]]
W = 24
G = [list('.' * W) for _ in range(W)]
def put(y, x, t):
    for i, c in enumerate(t):
        if c != ' ': G[y][x + i] = c
for y in range(6):
    for x, c in enumerate(O[y][3:16]):
        if c != '.': G[y + 1][x + 3] = c
# blade hilt over the back shoulder
put(0, 3, 'k'); put(1, 2, 'kdk'); put(2, 2, 'kd')
# scarf around the neck, two tails streaming back
put(7, 1, 'rrrr.krrrrrrk')
put(8, 0, 'krbbrr..krrbk')
put(9, 0, 'kbk.rbr')
put(10, 3, 'kbrr')
# torso: dark leather, lit upper-left, steel shoulder plate, belt with a gold buckle
put(8, 9, 'sbbbk')
put(9, 8, 'ksbbbkldk')
put(10, 8, 'ksbbbkldlk')
put(11, 8, 'kbbbbkkdllss')
put(12, 8, 'kyyrrrk..kss')
put(13, 8, 'kbbbbbk')
# long coat wrapped in front (dark brown, lit edge s, a fold), red edging at the opening, back tail flaring
for y in range(14, 22):
    e = 12 + (y - 14) // 4
    row = 'k' + ''.join('s' if x == 8 else ('k' if x == 11 else 'b') for x in range(8, e)) + 'rk'
    put(y, 7, row)
    w = 1 + (y - 14) // 3
    put(y, 7 - w - 1, 'k' + 'b' * w)
put(21, 3, 'kbbbk'); put(22, 2, 'kkk')
# near leg: dark boot with a steel shin plate
for y, x, t in ((16, 13, 'kdlk'), (17, 13, 'kdlk'), (18, 13, 'kdwk'), (19, 13, 'kdlk'), (20, 13, 'kddk'), (21, 13, 'kddk'),
                (22, 12, 'kddddk'), (22, 8, 'kddk')):
    put(y, x, t)
# throwing star held forward: four steel blades (w lit, l, d shade), gold hub
put(6, 20, 'w'); put(7, 19, 'kwk'); put(8, 18, 'kldlk')
put(9, 16, 'wwlylldd')
put(10, 18, 'kdldk'); put(11, 19, 'kdk'); put(12, 20, 'd')
S = [''.join(r) for r in G]
if __name__ == '__main__':
    print('\n'.join(S))
    os.chdir(ROOT)
    Z = 10
    fr = [(orig.frames(orig.tiles(9))[3], 'orig 9'), (grid(S, 24), 'Star Ranger v1')]
    im = Image.new('RGB', (16*Z + 24*Z + 40 + 120, 24*Z + 30), (74,110,60)); d = ImageDraw.Draw(im)
    x = 0
    for f, t in fr:
        paste(im, f, x, 24 + (24 - len(f)) * Z, Z); d.text((x + 4, 6), t, fill=(255,255,255)); x += len(f[0]) * Z + 20
    paste(im, fr[0][0], x, 24 + 16, 2); paste(im, fr[1][0], x + 44, 24, 2)
    im.save(ROOT + '/out/review/hero/star1.png')
