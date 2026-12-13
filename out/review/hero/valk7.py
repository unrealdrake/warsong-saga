"""Valkyrie 109 (Vesna) v7 - cleaned by the sprite-sanity skill (2026-12-13 audit: v6 was grey-black noise, the rider
merged with the dragon). Same design as the approved v6: Tiberon's winged helm, blonde braid, blue shoulders, long
lance, the dark boss dragon (orig 59).  Changes: the dragon is orig 59 one tone darker (white -> grey, grey -> dark
grey, dark grey -> navy: three tones instead of grey + black holes), its brown wing back; the lance a solid wooden
shaft (no s/b ladder); one black line between the rider and the dragon instead of two."""
import os, sys, io, contextlib
HERE = os.path.dirname(os.path.abspath(__file__)); _cwd = os.getcwd()
sys.path[:0] = [HERE, HERE + '/../spr', HERE + '/../../../tools', HERE + '/../../../saga']
with contextlib.redirect_stdout(io.StringIO()):
    import valk6, orig, drag_all
os.chdir(_cwd)
from draw import grid, paste
L = '.ldsbcuyrgGmpnkw'
SHIFT = {}                    # chosen: orig 59 itself is the dark dragon (v6 had darkened it into noise)
O59 = [[''.join(L[v] for v in r) for r in f] for f in orig.frames(orig.tiles(59))[:2]]

def dragon(f):
    return [[SHIFT.get(c, c) for c in r] for r in f]

def frame(o):
    g = dragon(o)
    v = [list(r) for r in valk6.G]
    for y in range(0, 7):                       # the rider (helm, face, braid, shoulders) as approved
        for x in range(0, 9): g[y][x] = v[y][x]
    for y in range(1, 7):                       # the dragon's head keeps its lit crest
        for x in range(9, 16):
            c = o[y][x]
            g[y][x] = SHIFT.get(c, c)
    g[4][12] = 'r'                              # the red eye
    g[7] = list('kkkkkkkkkk') + g[7][10:]
    g[8] = list('ykbbbbbbbbbllwwk')             # lance: grip by the braid, wooden shaft, steel point
    for y in range(9, 16):                      # the body's white glints -> grey: the rider's white helm is the
        for x in range(16):                     # one bright spot (white everywhere made the frame speckle)
            if g[y][x] == 'w': g[y][x] = 'l'
    return g

W1 = [''.join(r) for r in frame(O59[0])]
W2 = [''.join(r) for r in frame(O59[1])]
if __name__ == '__main__':
    for a, b in zip(W1, W2): print(a, b)

# battle: stand = walk1; attack = the approved v6 thrust (white-hot point with sparks, claws raised one row) on v7;
# fallen and the projectile stay v6's
def _attack(rows):
    G = [list(r) for r in rows]
    G[8][12:16] = list('wwww'); G[7][14] = '*'; G[9][14] = '*'; G[7][12] = '+'; G[9][12] = '+'
    for y in range(11, 16): G[y - 1][9:15] = G[y][9:15]
    G[15][9:15] = list('......')
    return [''.join(r) for r in G]
with contextlib.redirect_stdout(io.StringIO()):
    import valk_all
os.chdir(_cwd)
ATK = _attack(W1)
SMALL = [grid(W1, 16), grid(W2, 16)]
BATTLE = [grid(W1, 16), grid(ATK, 16), valk_all.BATTLE[2]]
PROJ = valk_all.PROJ
