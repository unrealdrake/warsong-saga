import sys, os; sys.path.insert(0, '.'); _H = os.getcwd()
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()):
    import rune_frames, orig
os.chdir(_H)
from draw import *
from PIL import Image, ImageDraw
G = [list(r) for r in rune_frames.G_S]       # ancestor 16's rider + unicorn heads (approved on Rune Knight)
def put(y, x, t):
    assert x + len(t) <= 24, (y, x, t)
    for i, c in enumerate(t):
        if c != ' ': G[y][x+i] = c
# cape: dark green with green folds, gold hem; the head's red scarf dot follows the cape colour
for y in range(6, 17):
    for x in range(0, 4):
        G[y][x] = {'r': 'G', 'b': 'g'}.get(G[y][x], G[y][x])
# armour: dark navy plate with blue highlights instead of silver
for y in range(8, 13):
    for x in range(5, 10):
        G[y][x] = {'w': 'c', 'l': 'u', 'd': 'n'}.get(G[y][x], G[y][x])
# saddle cloth green
for y in range(13, 16):
    for x in range(4, 9):
        if G[y][x] == 'u': G[y][x] = 'G'
# cape ends in a gold hem; white unicorn tail separated by a black line
put(16, 0, 'kyyyk')
for y, c in ((17, 'w'), (18, 'l'), (19, 'd')):
    G[y][0] = c
    if y < 19: G[y][1] = 'k'
# no raised sword: the free hand is raised, holding a spell orb
for y in range(0, 9):
    for x in (11, 12):
        G[y][x] = '.'
put(0, 11, 'kck'); put(1, 10, 'kcwck'); put(2, 11, 'kck')
put(3, 11, 'ssk')
for y in range(4, 8):
    put(y, 11, 'un')
    if G[y][13] == '.': G[y][13] = 'k'
put(8, 10, 'kun')
# the sword is held low, point down beside the unicorn's flank: gold guard, glowing blade
put(10, 9, 'nb')
put(11, 8, 'kyyyk')
for y in range(12, 21):
    G[y][9] = 'k'; G[y][10] = 'w' if y % 3 == 0 else 'c'; G[y][11] = 'k'
put(21, 10, 'k')
G = [''.join(r) for r in G]
F = grid(G, 24)
if __name__ == '__main__':
    for i, r in enumerate(G): print('%2d' % i, r)
    os.chdir(ROOT)
    Z = 10; im = Image.new('RGB', (4*(24*Z+16) + 4*(24*2+8), 24*Z+30), (74,110,60))
    fr = (orig.frames(orig.tiles(16))[3], rune_frames.FR24[0], __import__('cav_all').BIG[0], F)
    for i, f in enumerate(fr):
        paste(im, f, i*(24*Z+16), 24, Z); paste(im, f, 4*(24*Z+16) + i*(24*2+8), 24, 2)
    d = ImageDraw.Draw(im)
    for i, t in enumerate(('orig 16', 'Rune Knight', 'Cavalier Lord', 'Spellblade v1')): d.text((i*(24*Z+16)+4, 6), t, fill=(255,255,255))
    im.save(ROOT + '/out/review/hero/spell1.png')
