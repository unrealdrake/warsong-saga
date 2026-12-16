"""Moon Lord 123 v4 (mercenary, big 24x24) - after concept C chosen by the user (2026-12-16): a hooded moon sorcerer
turned 3/4 to the right; deep navy hood and robe lit from the top-left (u light, n body, k folds), shadowed face with
two cyan eyes, silver trim down the front and on the hem, a gold crescent on the chest (the one warm accent), a silver
staff in the front hand and a white-cyan crescent floating above it with a glow inside."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from draw import grid
S = [
'....................ww..',  # 0
'...................wc...',  # 1
'..................wc.+..',  # 2
'........unn.......wc.+..',  # 3
'.......uunnn.......wc...',  # 4
'.......unnkkkl......ww..',  # 5
'.......unkckcl..........',  # 6
'.......nnkkkkl......yy..',  # 7
'......pnnnkkl.......ld..',  # 8
'.....ppunnnynnn.....ld..',  # 9
'....ppnkunnlnnun....ld..',  # 10
'...pppnkunynlnkuunnsld..',  # 11
'...pppnkuynnlnkunnksld..',  # 12
'..ppppnkunynlnknnnlkld..',  # 13
'..ppppnkkkkkykkklk..ld..',  # 14
'..ppppnkunnnlnnnk...ld..',  # 15
'..pkppnkunnnlnwnk...ld..',  # 16
'.ppkppnkuwnnlnnnnk..ld..',  # 17
'.ppkppnkunnnlnnnnk..ld..',  # 18
'.ppkppnkunknlnnnnnk.ld..',  # 19
'pppkppnkunknlnnnnnk.ld..',  # 20
'pppnnnnkllllllllllk.ld..',  # 21
'.___________________ld..',  # 22
'........................',  # 23
]
NUM = grid(S, 24)

def _cp(g): return [list(r) for r in g]
# strike: the crescent flares white, sparks fly off it, the eyes blaze
A = _cp(S)
for y in range(0, 8):
    for x in range(16, 24):
        if A[y][x] == 'c': A[y][x] = 'w'
        if A[y][x] == '+': A[y][x] = '*'
for x, y in ((16, 1), (23, 0), (23, 5), (16, 6), (22, 7)): A[y][x] = '*'
A[6][10] = A[6][12] = 'w'
G_A = [''.join(r) for r in A]
# windup: the crescent fills with cold light, charging
B = _cp(S)
for x, y in ((20, 1), (20, 2), (20, 3), (20, 4), (21, 1), (21, 4)):
    if B[y][x] == '.': B[y][x] = '+'
G_B = [''.join(r) for r in B]
BIG = [grid(S, 24), grid(G_A, 24), grid(G_B, 24)]

# ---- walk 16x16 (map): the hooded sorcerer with the staff and the floating crescent
W1 = [
'............ww..',  # 0
'...........wc.+.',  # 1
'.....unn...wc.+.',  # 2
'....uunnn...ww..',  # 3
'....unckcl..yy..',  # 4
'....nnkkl...ld..',  # 5
'...pnnnynn..ld..',  # 6
'..ppkunlnuunsd..',  # 7
'..ppkuynlnnksd..',  # 8
'..ppkunlnnnkld..',  # 9
'.pppkunlnnnkld..',  # 10
'.pppkunlnwnkld..',  # 11
'.pppkunlnnnkld..',  # 12
'.pppkunlnnnkld..',  # 13
'ppnnklllllllkd..',  # 14
'.___________ld..',  # 15
]
W2 = [
'............ww..',  # 0
'...........wc.+.',  # 1
'...........wc.+.',  # 2
'.....unn....ww..',  # 3
'....uunnn...yy..',  # 4
'....unckcl..ld..',  # 5
'....nnkkl...ld..',  # 6
'...pnnnynnunsd..',  # 7
'..ppkunlnuuksd..',  # 8
'..ppkuynlnnkld..',  # 9
'.pppkunlnnnkld..',  # 10
'.pppkunlnwnkld..',  # 11
'.pppkunlnnnkld..',  # 12
'ppppkunlnnnkld..',  # 13
'pnnnklllllllkd..',  # 14
'.___________ld..',  # 15
]
SMALL = [grid(W1, 16), grid(W2, 16)]
# projectile: a spinning crescent blade of moonlight with a cold trail
PROJ = grid([
'................',
'.........ww.....',
'..........wcc...',
'...+.++....wcw..',
'....++.+...wcw..',
'..........wcc...',
'.........ww.....',
'................',
], 16)
