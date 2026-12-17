"""Dark Bishop 111: five concepts from scratch (user: magic focus, serious, no thin legs, grand and dangerous).
Shared: tall mitre, stern bearded face 3/4, broad cope from the shoulders, robe to the floor with boot toes.
1 Grimoire: an open book floating at the shoulder with a violet glyph, a gold crozier.
2 Orb: both hands hold a violet orb of power in front of the chest, white-grey robe, purple cope.
3 Sun staff: a black-gold sunburst with a red eye on a tall staff, grey cope over white, violet flame in the palm.
4 Storm: the arms spread the red cope like wings, lightning crackles between the hands and the sky.
5 Dark crozier: black cope with a gold lining, crozier with a crescent blade burning violet, red eyes."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from draw import grid
W = 24
HEAD = [
'..........kk',
'.........kpyk',
'........kpyyyk',
'........kppynk',
'........kyyyyyk',
'........kbssksk',
'........kbsssdk',
'........kkbbbkk',
]
BODY = [
'...kAAAAAkbsbkBBBBk',
'..kAAAAAAykbkyBBBBBk',
'..kAAAAAAAyCyBBBBBBk',
'..kAAAAAAkyCykBBBBBk',
'..kAAAAAkCCyDDkBBBBk',
'..kAAAAAkyyyyykBBBBk',
'..kAAAAkCCCyDDDkBBBk',
'..kAAAAkCCCyDDDkBBBk',
'..kAAAkCCCCyDDDDkBBk',
'..kAAAkCCCCyDDDDkBBk',
'.kAAAAkCCCCyDDDDkBBBk',
'.kAAAAkCCCCyDDDDkBBBk',
'.kAAAAkCCCCyDDDDkBBBk',
'.kyyyykyyyyyyyyykyyyk',
'..kkkk.kddk.kddk.kkk',
'..________________',
]
def base(A, B, C, D, eyes='k'):
    rows = HEAD + BODY[:1] + BODY[1:]
    rows = [r.ljust(W, '.') for r in rows]
    rows = [r.replace('A', A).replace('B', B).replace('C', C).replace('D', D) for r in rows]
    if eyes != 'k': rows[6] = rows[6][:12] + eyes + rows[6][13:]
    return [list(r) for r in rows]
def put(G, y, x, t):
    for i, c in enumerate(t):
        if c != ' ' and 0 <= x + i < W: G[y][x + i] = c
def fin(G):
    R = [''.join(r) for r in G]
    assert len(R) == W and all(len(r) == W for r in R), [len(r) for r in R]
    return R
# 1 Grimoire
G = base('p', 'n', 'u', 'n')
put(G, 2, 1, 'kkkkk')
put(G, 3, 0, 'kpppywk')
put(G, 4, 0, 'kpyypwk')
put(G, 5, 0, 'kppypwk')
put(G, 6, 0, 'knnnnwk')
put(G, 7, 1, 'kkkkk')
put(G, 1, 0, '+'); put(G, 0, 3, '*'); put(G, 8, 6, '+'); put(G, 1, 6, '+')
put(G, 0, 19, ' kkk'); put(G, 1, 19, 'kyyyk'); put(G, 2, 19, 'ky kyk'); put(G, 3, 19, 'kk kyk'); put(G, 4, 21, 'kyk')
put(G, 5, 21, 'kyk')
for y in range(6, 23): put(G, y, 21, 'kbk')
put(G, 11, 20, 'kssk'); put(G, 12, 20, 'kssk')
V1 = fin(G)
# 2 Orb
G = base('p', 'n', 'l', 'd')
put(G, 9, 8, ' kkkkk')
put(G, 10, 7, 'kcwwcuk')
put(G, 11, 6, 'kscwcuusk')
put(G, 12, 6, 'ksccuunsk')
put(G, 13, 7, 'kuuunnk')
put(G, 14, 8, ' kkkkk')
put(G, 8, 7, '*'); put(G, 8, 15, '*'); put(G, 15, 6, '*'); put(G, 15, 16, '*')
V2 = fin(G)
# 3 Sun staff
G = base('d', 'n', 'w', 'l', eyes='r')
put(G, 0, 17, ' y y y')
put(G, 1, 17, 'yykkkyy')
put(G, 2, 17, ' kywyk ')
put(G, 3, 16, 'yykyrykyy')
put(G, 4, 17, ' kyyyk ')
put(G, 5, 17, 'yykkkyy')
put(G, 6, 17, ' y kyk y')
for y in range(7, 23): put(G, y, 19, 'kbk')
put(G, 11, 18, 'kssk'); put(G, 12, 18, 'kssk')
put(G, 12, 0, '  +  '); put(G, 13, 0, ' +p+ '); put(G, 14, 0, ' kpk '); put(G, 15, 0, 'kssk')
V3 = fin(G)
# 4 Storm
G = base('r', 'b', 'p', 'n', eyes='r')
for y in range(10, 14):
    put(G, y, 0, 'kr' if y > 10 else ' k'); put(G, y, 20, 'bk' if y > 10 else 'k ')
put(G, 11, 0, 'kssk'); put(G, 11, 19, 'kssk')
put(G, 10, 1, 'k'); put(G, 10, 21, 'k')
put(G, 9, 1, 'w'); put(G, 8, 2, 'c'); put(G, 7, 1, 'w'); put(G, 6, 2, 'c'); put(G, 5, 1, 'w'); put(G, 4, 2, 'w'); put(G, 3, 1, 'c')
put(G, 9, 21, 'w'); put(G, 8, 20, 'c'); put(G, 7, 21, 'w'); put(G, 6, 20, 'c'); put(G, 5, 21, 'w'); put(G, 4, 20, 'w'); put(G, 3, 21, 'c')
put(G, 1, 1, '*'); put(G, 1, 21, '*')
V4 = fin(G)
# 5 Dark crozier
G = base('d', 'n', 'r', 'b', eyes='r')
for y in range(10, 22):
    G[y] = [('y' if c == 'k' and 0 < x < 23 and G[y][x - 1] == 'd' and G[y][x + 1] in 'nyk' and x < 8 else c) for x, c in enumerate(G[y])]
put(G, 0, 17, ' kkkk')
put(G, 1, 16, 'kwllldk')
put(G, 2, 16, 'kwk  kdk')
put(G, 3, 16, 'kk ++kdk')
put(G, 4, 17, ' +pp+kyk')
put(G, 5, 18, ' ++ kyk')
for y in range(6, 23): put(G, y, 21, 'kbk')
put(G, 11, 20, 'kssk'); put(G, 12, 20, 'kssk')
V5 = fin(G)
FRAMES = [grid(v, W) for v in (V1, V2, V3, V4, V5)]
NUM = FRAMES[0]
