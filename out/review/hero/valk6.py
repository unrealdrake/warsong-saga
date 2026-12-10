import sys, os; sys.path.insert(0, '.'); _H = os.getcwd()
sys.path[:0] = ['../spr', '../../../tools', '../../../saga']
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()):
    import orig, valk4
os.chdir(_H)
from draw import *
from PIL import Image, ImageDraw
L = '.ldsbcuyrgGmpnkw'
# Valkyrie 109 (Vesna) on the original BOSS dragon, class 59 (user's choice; pegasus/wyvern variants rejected:
# "это гриф, а не дракон"). Dragon = orig 59 walk1 pixel for pixel (head, eye, snout, wing, claws); Vesna's head
# (valk4 = orig 23 rider head, blonde, winged helm) sits on its back at the top left, in front of the crest's
# left end. Variant 'dark' recolours the dragon towards black: white -> grey, grey -> dark grey, dark -> navy.
D = [list(''.join(L[v] for v in r)) for r in orig.frames(orig.tiles(59))[0]]
def build(dark):
    G = [r[:] for r in D]
    if dark:
        S = [r[:] for r in G]
        for y in range(16):
            for x in range(16):
                c = S[y][x]
                lit = (y > 0 and S[y-1][x] == 'k') or (x > 0 and S[y][x-1] == 'k')
                if c == 'w': G[y][x] = 'w' if lit else 'l'
                elif c == 'l': G[y][x] = 'd'
                elif c == 'd': G[y][x] = 'n'
    for y in range(7):                                 # Vesna's head, shifted 1 px left
        for x in range(9):
            c = valk4.G[y][x + 1]
            if c != '.': G[y][x] = c
    for x in range(1, 8): G[7][x] = 'k' if G[7][x] in '.k' else G[7][x]
    return [''.join(r) for r in G]
VARS = [(build(False), 'E boss dragon 59'), (build(True), 'F boss dragon, dark')]
if __name__ == '__main__':
    for g, t in VARS: print(t); print('\n'.join(g))
    os.chdir(ROOT)
    for i, (g, t) in enumerate(VARS):
        Z = 20; f0 = orig.frames(orig.tiles(59))[0]; f = grid(g, 16)
        im = Image.new('RGB', (2*16*Z + 140, 16*Z + 40), (74,110,60)); d = ImageDraw.Draw(im)
        paste(im, f0, 10, 30, Z); d.text((10, 8), 'orig 59', fill=(255,255,255))
        paste(im, f, 16*Z + 30, 30, Z); d.text((16*Z + 30, 8), t, fill=(255,255,255))
        paste(im, f0, 2*16*Z + 50, 30, 4); paste(im, f, 2*16*Z + 50, 30 + 16*4 + 10, 4)
        im.save(ROOT + '/out/review/hero/valk6_' + 'EF'[i] + '.png')
