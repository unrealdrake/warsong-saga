import sys, os; sys.path.insert(0, '.'); _H = os.getcwd()
sys.path[:0] = ['../spr', '../../../tools', '../../../saga']
import orig
os.chdir(_H)
from draw import *
from PIL import Image, ImageDraw
L = '.ldsbcuyrgGmpnkw'
O = [''.join(L[v] for v in r) for r in orig.frames(orig.tiles(32))[0]]
G = [list(('.' + r)[:16]) for r in O]          # her own head and staff, shifted right 1 px to make room for the wings
for y in range(6, 16):
    for x in range(0, 12): G[y][x] = '.'
for y in range(0, 6):
    for x in range(0, 4): G[y][x] = '.'
BODY = {                                        # white robe (w lit, c shade), thin gold stole down the front, gold belt; she hovers
6:  "....kwkyykcck",
7:  "....kwwwyccck",
8:  "....kwwwyccyss",
9:  "....kyyyyyyck",
10: "...ksbwwycck",
11: "....kwwycck",
12: "...kwwwyccck",
13: "...kyyyyyyyk",
15: ".....____",
}
for y in range(9, 14): G[y][12] = '.'
for y, r in BODY.items():
    for i, c in enumerate(r):
        if c != '.': G[y][i] = c
for y in range(13, 16):                          # staff shaft ends with her
    for x in range(12, 16): G[y][x] = '.' if y > 13 else G[y][x]
# wing raised behind her back, 4 x 13 px: arched top, white coverts, then two tiers of long feathers
# shaded with light/dark blue (like the robe's shade), lit tips stepping down-left (variants kept for comparison)
VARS = {
'A v4': {0:"..kk",1:".kww",2:"kwww",3:"wwwl",4:"dldd",5:"wlwd",6:"wlwl",7:"wlwl",8:"wlwd",9:"wlwd",10:"wld",11:"wl",12:"w"},
'B': {0:"..kk",1:".kww",2:"kwww",3:"wwwc",4:"wwcc",5:"cccu",6:"wwcu",7:"wcwc",8:"wwcu",9:"wcwc",10:"wcu",11:"wc",12:"w"},
'C': {0:"..kk",1:".kww",2:"kwww",3:"wwwc",4:"wwcc",5:"ccuu",6:"wwwc",7:"wwcu",8:"cwwc",9:"wwcu",10:"cwc",11:"wc",12:"c"},
'E': {0:"..kk",1:".kww",2:"kwww",3:"wwwc",4:"wwcc",5:"ccuu",6:"wwwc",7:"wwcu",8:"cwwc",9:"wwcu",10:"wwc",11:"wc",12:"w"},
'D': {0:"..kk",1:".kww",2:"kwwc",3:"wwcc",4:"ccuu",5:"wwwc",6:"wwcu",7:"wwcu",8:"wcuk",9:"wcuk",10:"wck",11:"wc",12:"c"},
}
WING = VARS[os.environ.get('W','E')]
for y, r in WING.items():
    for i, c in enumerate(r): G[y][i] = c
for y in range(0, 10): G[y][4] = 'k'                # black line between wing and head / robe
G = [''.join(r) for r in G]
if __name__ == '__main__':
    print('\n'.join(G))
    os.chdir(ROOT)
    Z = 12; fr = [(orig.frames(orig.tiles(32))[0], 'orig 32'), (grid(G, 16), 'Seraph v5 ' + os.environ.get('W','E'))]
    n = len(fr); im = Image.new('RGB', (n*(16*Z+16) + n*44, 16*Z+30), (74,110,60)); d = ImageDraw.Draw(im)
    for i, (f, t) in enumerate(fr):
        paste(im, f, i*(16*Z+16), 24, Z); d.text((i*(16*Z+16)+4, 6), t, fill=(255,255,255)); paste(im, f, n*(16*Z+16) + i*44, 24, 2)
    im.save(ROOT + '/out/review/hero/seraph5' + ('' if os.environ.get('W','E') == 'E' else os.environ['W'][0]) + '.png')
