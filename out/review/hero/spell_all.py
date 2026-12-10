import sys, os; sys.path.insert(0, '.'); _H = os.getcwd()
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()):
    import spell3, rune_sheet, orig
os.chdir(_H)
from draw import *
from PIL import Image, ImageDraw
L = '.ldsbcuyrgGmpnkw'
S = [list(r) for r in spell3.G]
def cp(g): return [r[:] for r in g]
def put(g, y, x, t):
    assert x + len(t) <= len(g[0]), (y, x, t)
    for i, c in enumerate(t):
        if c != ' ': g[y][x+i] = c
# ---- strike: the spell is released - the orb flares into a burst thrust forward past the unicorn's neck
A = cp(S)
put(A, 7, 10, '..'); put(A, 7, 12, '.'); put(A, 8, 10, 'kuuk'); put(A, 9, 10, 'skk')
put(A, 6, 12, 'k'); put(A, 7, 12, 'kck')
put(A, 8, 12, 'kcwck')
put(A, 9, 12, 'kcwwwc')
put(A, 10, 12, 'kcwck')
put(A, 11, 12, 'kck'); put(A, 12, 13, 'k')
put(A, 5, 11, 'c'); put(A, 13, 11, 'c'); put(A, 9, 18, 'c')
# ---- rear: the unicorn rears, forelegs folded high
B = cp(S)
for y in range(17, 23):
    for x in range(13, 24): B[y][x] = '.'
put(B, 16, 17, 'k')
put(B, 17, 14, 'lllllldk')
put(B, 18, 14, 'kdddddlldk')
put(B, 19, 14, 'k.ldk..lld')
put(B, 20, 15, 'ldk...kkk')
put(B, 21, 15, 'kkk')
BIG = [grid([''.join(r) for r in g], 24) for g in (S, A, B)]
G_S, G_A, G_B = (tuple(''.join(r) for r in g) for g in (S, A, B))
# ---- walk 16x16: the ancestor's walk heads, green cape, navy armour, orb at the chest, blade glint low
OW = [''.join(L[v] for v in r) for r in orig.frames(orig.tiles(16))[0]]
body = []
for y, r in enumerate(rune_sheet.W1[7:]):
    r = list(r)
    for x in range(16):
        c = r[x]
        if x < 4: c = {'r': 'G', 'b': 'n'}.get(c, c)
        elif x < 8 and y < 3: c = {'w': 'c', 'l': 'u', 'd': 'n'}.get(c, c)
        elif x < 8 and y in (3, 4): c = {'u': 'G'}.get(c, c)
        r[x] = c
    body.append(r)
W = [list(r) for r in OW[0:7]] + body
W[5][1] = 'G'   # ancestor's red scarf dot -> cape green
put(W, 7, 7, 'kck'); put(W, 8, 6, 'kcwck'); put(W, 9, 7, 'kck')
put(W, 13, 5, 'kck')
W1 = [''.join(r) for r in W]
W2 = ['.'*16] + W1[0:13] + [rune_sheet.W2[14], rune_sheet.W2[15]]
for r in W1 + W2: assert len(r) == 16, r
SMALL = [grid(W1, 16), grid(W2, 16)]
PROJ_ROWS = [            # spell orb with a sparkling trail
"........kkkk....",
"..c....kcuuck...",
"......kcccccck..",
".u..kkccwwccuk..",
"ucckcccwwwccuk..",
"......kcccccck..",
"..u....kcuuck...",
"........kkkk....",
]
PROJ = grid(PROJ_ROWS, 16)
if __name__ == '__main__':
    for g in (G_A, G_B): print('\n'.join(g)); print()
    print('\n'.join(W1))
    os.chdir(ROOT)
    O = orig.frames(orig.tiles(16))
    Z = 8; im = Image.new('RGB', (1400, 2*(24*Z+40) + 90), (74,110,60)); d = ImageDraw.Draw(im)
    for row, (sm, bg, lab) in enumerate(((O[:2], O[3:6], 'original 16'), (SMALL + [PROJ], BIG, 'Spellblade 96 (new)'))):
        y = 10 + row*(24*Z+40); d.text((4, y), lab, fill=(255,255,255)); y += 16
        x = 0
        for f in sm: x += paste(im, f, x, y, Z) + 10
        x += 20
        for f in bg: x += paste(im, f, x, y, Z) + 10
    y = 2*(24*Z+40) + 20; d.text((4, y - 14), 'game scale', fill=(255,255,255)); x = 4
    for f in O[:2] + O[3:6]: x += paste(im, f, x, y, 2) + 8
    x += 30
    for f in SMALL + [PROJ] + BIG: x += paste(im, f, x, y, 2) + 8
    im.save(ROOT + '/out/review/hero/spell_sheet.png')
