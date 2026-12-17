"""Chimera 124 v1 (mercenary, big 24x24; replaces the Dire Wolf, user 2026-12-16: 'make the Dire Wolf a chimera').
A lion facing right - tan body lit from the top-left, red-brown mane, roaring jaw with white fangs; a grey goat head
rising from the middle of the back with long horns swept back and a red eye; the tail is a green serpent curling up
with its own head. Strike - fire from the lion's maw; windup - the lion draws back, the goat rears, fire glows in the maw."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from draw import grid
S = [
'........................',  # 0
'......www...............',  # 1
'.....wdkll..............',  # 2
'....wd.kllrl............',  # 3
'....l...dllll.yyb.......',  # 4
'...gg...ddlldkybbbb.....',  # 5
'..gygr..dlwwkyybbbksk...',  # 6
'..Ggg...dlwkyybbksyysk..',  # 7
'.gG.....dldkybbbkssksyk.',  # 8
'.gG.....dldkybbkkssssssk',  # 9
'.gG..yyyykdkbbbbkbsssssb',  # 10
'..gGyssssskkbbkbkbbskkkk',  # 11
'...kssssbssskbbbbkbkwrrw',  # 12
'...kssssbsssskbbkkbskwr.',  # 13
'...ksssbsssssbkbbbkbbsk.',  # 14
'...ksssbbsssbbbkbbkbbk..',  # 15
'...kbssbkbbbbbbkbkbsbk..',  # 16
'....kbsbkkbbbbkkbkbsk...',  # 17
'....kbsbk.kbk...bkbsk...',  # 18
'.....kbsk.kbk...bkbsk...',  # 19
'.....kbsk.kbk..kbkbsk...',  # 20
'....kwbwk.kwk..kwkwbwk..',  # 21
'...______._____________.',  # 22
'........................',  # 23
]
NUM = grid(S, 24)

def _cp(g): return [list(r) for r in g]
# strike: the whole beast lunges a pixel forward, the jaws gape and fire bursts from the maw
A = [list(r[1:] + '.') for r in S]
A[11][19:24] = list('kkkky')
A[12][19:24] = list('wrryw')
A[13][19:24] = list('kwyyr')
A[14][20:24] = list('kkry')
A[10][23] = 'r'
G_A = [''.join(r) for r in A]
# windup: the lion rears its head (head and mane a pixel up), fire glows in the open maw, the serpent coils
B = _cp(S)
for y in range(3, 16):                 # head and mane rear up by 2 px
    for x in range(13, 24):
        B[y][x] = S[y + 2][x]
for y in range(24):
    for x in range(19, 24):
        if B[y][x] == 'r' and y > 6: B[y][x] = 'y'
B[2][5:7] = list('ww'); B[1][6:9] = list('.ww')   # the goat tosses its horns
G_B = [''.join(r) for r in B]
# 2026-12-16 gallop: the engine runs frames 0,1,2,1 (stand, strike, wind-up) while the troop moves, as the
# original riders' leg phases - user: 'horses and chimeras do not step, they float'. Legs differ per frame.
_GA = {18: '..kbsbk..kbk...kbbsk....', 19: '.kbsk...kbk.....kbbsk...', 20: 'kbsk...kbk.......kbbsk..', 21: 'wbwk..kwk.........kwbwk.', 22: '______________..______..'}
_GB = {18: '.....kbsbkkbk..kbsk.....', 19: '......kbsk.kbk.kbsk.....', 20: '.......kbsk.kbkbsk......', 21: '......kwbwk.kwbwk.......', 22: '.....____________.......'}
G_A = [(_GA[i] if i in _GA else r) for i, r in enumerate(G_A)]
G_B = [(_GB[i] if i in _GB else r) for i, r in enumerate(G_B)]
BIG = [grid(S, 24), grid(G_A, 24), grid(G_B, 24)]

# ---- walk 16x16 (map): the same beast small - lion right, goat head on the back, serpent tail
W1 = [
'................',  # 0
'...www..........',  # 1
'..wd.ll.........',  # 2
'.....lrl.yyb....',  # 3
'.gg..dll.ybbkss.',  # 4
'gyg..dlkybbksysk',  # 5
'Gg...dlkbbbkssss',  # 6
'.g.yyskkbbbkbkkk',  # 7
'.gysssssbbbkbwrw',  # 8
'..ssssssbbkbbkw.',  # 9
'..sssbbbbkkbbk..',  # 10
'..kbsbkkkk.kbsk.',  # 11
'..kbsk.....kbsk.',  # 12
'..kbsk.....kbsk.',  # 13
'.kwbwk....kwbwk.',  # 14
'.______..______.',  # 15
]
W2 = [
'................',  # 0
'................',  # 1
'...www..........',  # 2
'..wd.ll.........',  # 3
'.gg..lrl.yyb....',  # 4
'gyg..dll.ybbkss.',  # 5
'Gg...dlkybbksysk',  # 6
'.g.yyskkbbbkssss',  # 7
'.gysssssbbbkbkkk',  # 8
'..ssssssbbbkbwrw',  # 9
'..sssbbbbbkbbkw.',  # 10
'..kbsbkkkkkbbk..',  # 11
'...kbsk..kbsk...',  # 12
'..kbsk....kbsk..',  # 13
'.kwbwk...kwbwk..',  # 14
'.______.______..',  # 15
]
SMALL = [grid(W1, 16), grid(W2, 16)]
# projectile: a gout of fire from the lion's maw
PROJ = grid([
'................',
'......rr........',
'...rryyyrr......',
'.rryywwwyyrr....',
'..ryywwwwyyrrr..',
'...rryyyyrr.....',
'.....rrr........',
'................',
], 16)
