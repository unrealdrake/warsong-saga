"""Moon Lord 123 v3 (mercenary commander, big 24x24): werewolf lord standing tall - silver fur, wolf head in
profile with ears up and a gold eye, pale ruff, dark navy plate (pauldron, cuirass) with silver rims and a gold
belt, purple mantle behind, digitigrade furred legs; holds upright a glaive whose blade is a silver crescent moon.
User: v2 'the weakest, as if holding a machine gun' - the clawed arm thrust forward is gone."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from draw import grid
S = [
'.......k..k.......w....w',  # 0
'......kdkkdk......lw..wl',  # 1
'......kdlkdlk......lwwl.',  # 2
'.....kdllwlllk......ll..',  # 3
'.....kdlylllllkk.....d..',  # 4
'.....kdllllllllwk...kdk.',  # 5
'.....kddlllkkwkkk...kdk.',  # 6
'....kkkwlwlk........kdk.',  # 7
'..kkpkllwlkkkkk.....kdk.',  # 8
'.kppkdlllkknnlnk....kdk.',  # 9
'.kpnkdnlnknnnynlk...kdk.',  # 10
'kpnnkdnnnkknnnkldllssdk.',  # 11
'kpnnkdnnnnnkkkkkk...kdk.',  # 12
'kppnkdyyyyyyk.......kdk.',  # 13
'kpnnkdnnnnnnk.......kdk.',  # 14
'kppnkkllkllk........kdk.',  # 15
'kpnnkdlldkdlk.......kdk.',  # 16
'kppnkdlk.kkdlk......kdk.',  # 17
'.kpnkdlk...kdlk.....kdk.',  # 18
'.kpkkkdlk..kdlk.....kdk.',  # 19
'..kk..kdlk..kdlk....kdk.',  # 20
'......kdlk..kdlk....kdk.',  # 21
'.....kwkwk.kwkwk....kkk.',  # 22
'........................',  # 23
]
NUM = grid(S, 24)
if __name__ == '__main__':
    for i, r in enumerate(S): print('%2d %s' % (i, r))

def _glaive(g, dy):
    """move the glaive (columns 17..23) dy rows; the fist (row 11, x18-19) stays and grips the shaft"""
    g = [list(r) for r in g]
    col = [[g[y][x] for x in range(17, 24)] for y in range(24)]
    for y in range(24):
        src = y - dy
        for i, x in enumerate(range(17, 24)):
            g[y][x] = col[src][i] if 0 <= src < 24 else '.'
    g[11][17:20] = list('lss')
    return [''.join(r) for r in g]
# strike: the glaive is thrust up, the crescent flashes (the moon shot leaves the blade)
G_A = _glaive(S, -1)
G_A = [r if y not in (1, 2) else r for y, r in enumerate(G_A)]
# windup: the glaive lowered 2 px, the lord gathers
G_B = _glaive(S, 2)
BIG = [grid(S, 24), grid(G_A, 24), grid(G_B, 24)]

# ---- walk 16x16 (map): wolf head, armour, mantle, the crescent glaive upright
W1 = [
'....k.k....w..w.',
'...kdkdk...lw.wl',
'..kdlwllk...lll.',
'..kdyllllwk..d..',
'..kddllkkk..kdk.',
'.kkwlwk.....kdk.',
'kppklkkknk..kdk.',
'kpnkdnnnylkkssk.',
'kpnkdnnnkk..kdk.',
'kpnkdyyyyk..kdk.',
'kppkdnnnk...kdk.',
'kpnkklkdlk..kdk.',
'.kkkdlk.kdlkkdk.',
'...kdlk..kdlkdk.',
'..kdlk...kdlkdk.',
'..kwkk..kwkkkkk.',
]
W2 = ['................'] + W1[:13] + [
'..kdlkk..kdlkdk.',
'..kwkk..kwkk.kk.',
]
for r in W1 + W2: assert len(r) == 16, r
SMALL = [grid(W1, 16), grid(W2, 16)]
# ---- projectile: a crescent of moonlight thrown from the blade
PROJ = grid([
'..........kkk...',
'........kkcwwk..',
'..+....kcwkkk...',
'.+...kkcwk......',
'..+..kcwwk......',
'......kkcwkk....',
'........kcwwk...',
'..........kkk...',
], 16)
