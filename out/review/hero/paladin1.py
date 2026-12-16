"""Paladin 118 (mercenary, big 24x24) v1: holy knight on a white horse - silver helm with a gold band and a white
plume, plate, blue tabard, kite shield with a gold cross, couched lance; the horse in a blue caparison with a gold
hem down to the knees. Own pixels; layout of the original riders (13, 38)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from draw import grid
S = [
'...www..................',  # 0
'..wwlwk.kkkk............',  # 1
'..wlkkkkwllwk...........',  # 2
'...k..kwlllldk....y.....',  # 3
'......kyyyyyyk...kky....',  # 4
'......klkkklldk.kllkk...',  # 5
'......kwllllddkkldcuk...',  # 6
'.....kkkdlllkkkkldwcuk..',  # 7
'....klwlkuukkldldwwkudk.',  # 8
'..kkkllkuunkllkkdwllcuk.',  # 9
'.kuuyuukluukdlkdwlddlcuk',  # 10
'.kuuyuukdunkklllwlkkdydk',  # 11
'.kyyyyykkkkkkkkkwwwwllld',  # 12
'.kuuyuukuuunkkkkkkkkkk..',  # 13
'.kuuyuukuunkkuuuunk.....',  # 14
'kkkuyukkkdkkuucunnk.....',  # 15
'kuckuukudldkucuunnk.....',  # 16
'kuuukkuukwkkuuunnnk.....',  # 17
'knuuunuuukkuuuunnk......',  # 18
'kyyyyyyyyyyyyyyyyk......',  # 19
'kkkwlkkkkkkkkwlkk.......',  # 20
'...kwlk......kwlk.......',  # 21
'..kkddkkkkkkkkddkkkkk...',  # 22
'........................',  # 23
]
S[12] = S[12][:24]
NUM = grid(S, 24)
if __name__ == '__main__':
    for i, r in enumerate(S): print('%2d %s' % (i, r))

def _cp(g): return [list(r) for r in g]
# strike: the lance dips and drives forward past the horse's muzzle
A = _cp(S)
for x in range(16, 24): A[12][x] = '.'
for x, c in zip(range(16, 20), 'wwww'): A[12][x] = c
A[13][16:24] = list('kkkkwlld')
# windup: the lance drawn back - fist 2 px back, tip at x 21
B = _cp(S)
B[11][12:16] = list('llkk')
for x in range(12, 24): B[12][x] = '.'
for x, c in zip(range(11, 22), 'kkkkwwwwlld'): B[12][x] = c
B[11][21] = '.'; B[11][22] = 'k'
G_A, G_B = [''.join(r) for r in A], [''.join(r) for r in B]
BIG = [grid(S, 24), grid(G_A, 24), grid(G_B, 24)]

# ---- walk 16x16 (map): plume, helm, shield with the cross, white horse head, blue caparison
W1 = [
'.ww.............',
'.wlkkkk...kk....',
'..kwllldk.kwkk..',
'..kyyyyyk.klylk.',
'..klkkldk.lwkuwk',
'..kwlllkk.lwwwuk',
'.kkkkukkkkwwlkk.',
'kuuykuukldwwk...',
'kyyykdukldwlk...',
'kuuykuukllkkwwwk',
'kkuykkkkkkkkkkk.',
'kuuuuuuuunnnk...',
'knuuuuuuuunnk...',
'kyyyyyyyyyyyk...',
'.kwlk...kwlk....',
'.kddk...kddk....',
]
W2 = ['................'] + W1[:13] + [
'.kwlkk..kkwlk...',
'..kkk.....kkk...',
]
for r in W1 + W2: assert len(r) == 16, r
SMALL = [grid(W1, 16), grid(W2, 16)]
# ---- projectile: a lance of holy light (gold shaft, white head, a glow trail)
PROJ = grid([
'................',
'................',
'...........kk...',
'+*+kkkkkkkkwwkk.',
'++*yyyyyyyywwwwk',
'+*+kkkkkkkkwwkk.',
'...........kk...',
'................',
], 16)
