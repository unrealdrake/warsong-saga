"""Serpent 121 (mercenary, big 24x24) v1: sea serpent rising from its own coils - green scales, tan belly scutes,
red fin frill down the back of the neck, open jaw with fangs, gold eye. Own pixels (ancestor 87 is a coiled
sand worm: the same mound of coils at the bottom, the neck now rising out of it)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from draw import grid
S = [
'........................',  # 0
'..........k.k...........',  # 1
'.........krkrkkkkk......',  # 2
'.........krrggggggkk....',  # 3
'........krrgggyGgggwk...',  # 4
'........krgGGgggGGkkk...',  # 5
'........krgGGkwkwkw.....',  # 6
'........krgGksssssk.....',  # 7
'.......krggGksskkk......',  # 8
'.......krgGGkbsk........',  # 9
'......krrggkssk.........',  # 10
'......krgGGksbs.........',  # 11
'......krgGgkkssk........',  # 12
'.......kgGGGkbss........',  # 13
'...kkkkkggGGkssskkkkk...',  # 14
'..kggggkkgGGkkbskggGGk..',  # 15
'.kgGkkkggkggGkskggGGnk..',  # 16
'kggkssskkGgGGkkgGGnnk...',  # 17
'kgkskksbskkggGgGGnnnkk..',  # 18
'kgksk.kkbsbskkkGnnnkggk.',  # 19
'kGksk...kkssbsbkkkkgGGnk',  # 20
'.kGgkkkkkkkkkkbsbsknnnk.',  # 21
'..kkGGGgGGgGnnnnkkkkkk..',  # 22
'....kkkkkkkkkkkkk.......',  # 23
]
NUM = grid(S, 24)
if __name__ == '__main__':
    for i, r in enumerate(S): print('%2d %s' % (i, r))

def _shift(g, rows, dx):
    out = [list(r) for r in g]
    for y in rows:
        r = g[y]
        out[y] = list(('.' * dx + r[:24 - dx]) if dx >= 0 else (r[-dx:] + '.' * -dx))
    return [''.join(r) for r in out]
# strike: the head lunges forward and down 1 px, jaw wide
A = _shift(S, range(1, 9), 2); A = _shift(A, range(9, 12), 1)
A = [A[0]] + A[0:8] + A[9:]          # head rows down 1 (row 8 throat merges with the neck)
A[8] = A[8][:13] + 'kwkwk' + A[8][18:]   # lower fangs show in the wide jaw
# windup: the head drawn back 1 px, mouth closed
B = _shift(S, range(1, 9), -1)
B[6] = B[6][:12] + 'kkkkkk' + B[6][18:]
G_A, G_B = A, B
BIG = [grid(S, 24), grid(A, 24), grid(B, 24)]

# ---- walk 16x16 (map): the serpent slithers, head raised, body in an S along the ground
W1 = [
'................',
'........kk.k....',
'.......krkrkkk..',
'.......krgggGgk.',
'......krgGgygwk.',
'......krGGkkkkk.',
'......krgGkssk..',
'......krgGkssk..',
'......kkgGkssk..',
'..kkk.kgGGkssk..',
'.kgGGkgGGkksskk.',
'kgGkkgGGkkssssk.',
'kGkssskkssskkGk.',
'kGkkkssssskkGGnk',
'.kGGGkkkkkGGnnk.',
'..kkkkkkkkkkkk..',
]
W2 = [
'................',
'........kk.k....',
'.......krkrkkk..',
'.......krgggGgk.',
'......krgGgygwk.',
'......krGGkkkkk.',
'......krgGkssk..',
'......krgGkssk..',
'.....kkgGkssk...',
'.....kgGGkssk...',
'..kkkgGGkksskk..',
'.kgGkGGkkssssk..',
'kgGkskkssskkGk..',
'kGkksssssskGGnk.',
'.kkGGkkkkkGnnk..',
'...kkkkkkkkkk...',
]
for r in W1 + W2: assert len(r) == 16, r
SMALL = [grid(W1, 16), grid(W2, 16)]
# ---- projectile: a glob of venom with drops behind
PROJ = grid([
'................',
'..........kkk...',
'.g..g....kggGk..',
'..G...kkkgwgGGk.',
'.g..GkgggggGGGk.',
'.....kkkGGGGGk..',
'..G......kkkk...',
'................',
], 16)
