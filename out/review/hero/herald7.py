"""Herald 107 v7 - user on v6: "unclear, standing or levitating". Rebuilt in the layout of the approved big heroes
(king8, saint10): hood of ancestor 52 with the visible face of v6; grey capelet; blue cloak behind falling to the
ground with a gold hem; red tabard to the knee with a gold belt and hem; two legs in dark hose with brown boots
planted on a ground shadow; the near arm holds a long gold horn upright, red pennant hanging from it.
CAST: horn to the lips, bell forward; FALL as v5."""
import os, sys, io, contextlib
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
with contextlib.redirect_stdout(io.StringIO()):
    import herald6 as H6, herald5 as H5
from draw import grid
W = 24
def blank(): return [list('.' * W) for _ in range(W)]
def put(G, y, x, t):
    for i, c in enumerate(t):
        if c != ' ': G[y][x + i] = c
def body(G, arm=True):
    # cloak behind: lit edge c, cloth u, shade n, gold hem
    for y in range(8, 22):
        w = 2 + (y - 8) // 3
        x0 = 6 - w
        put(G, y, x0, 'c' + 'u' * (w - 1) + 'n' + 'k')
    put(G, 21, 6 - (2 + 13 // 3), 'y' * (2 + 13 // 3 + 1) + 'k')
    # tabard: red, shade b on the right, gold belt and hem
    for y in range(8, 16): put(G, y, 7, 'krrrrbk')
    put(G, 8, 8, 'yyyy')                              # gold collar edge of the tabard
    for y in (13, 14, 15): put(G, y, 10, 'b')         # one fold below the belt
    put(G, 12, 7, 'kyyyyyk')
    put(G, 16, 7, 'kyyyyyk')
    # legs: far leg darker, near leg lit; one black gap between them
    for y in range(17, 20): put(G, y, 7, 'kddkldk')
    put(G, 20, 7, 'kbbkbbk')
    put(G, 21, 6, 'kbbbkbbbk')
    put(G, 22, 3, '_' * 14)
    if arm:   # near arm: blue sleeve from the shoulder down to a fist on the horn
        put(G, 8, 13, 'kuuk'); put(G, 9, 13, 'kuunk'); put(G, 10, 14, 'kuunk'); put(G, 11, 15, 'kunk')
def stand():
    G = blank()
    for y in range(8): G[y] = list(H6.S[y])
    G[7][1] = '.'; G[7][2] = '.'
    body(G)
    for y in range(8, 22): put(G, y, 19, 'kyk')     # horn tube
    for y in (13, 18): put(G, y, 19, 'kbk')          # bands
    put(G, 8, 22, 'yy')                              # pennant fringe (from v6)
    put(G, 11, 18, 'ksssk'); put(G, 12, 18, 'kssbk')  # fist round the tube
    put(G, 22, 18, 'kyyk')                           # mouthpiece foot on the ground
    return [''.join(r) for r in G]
def cast():
    G = blank()
    for y in range(6): G[y] = list(H6.S[y][:16] + '.' * 8)
    for y in range(6, 8): G[y] = list(H6.S[y][:18] + '.' * 6)
    G[7][1] = '.'; G[7][2] = '.'
    body(G, arm=False)
    # horn to the lips, bell forward and a little up
    put(G, 4, 14, 'kyyyyykk'); put(G, 3, 20, 'kkyk'); put(G, 2, 21, 'kwy'); put(G, 3, 22, 'yy'); put(G, 4, 22, 'yy')
    put(G, 5, 21, 'kyy'); put(G, 1, 21, 'kkk')
    put(G, 5, 18, 'krrk'); put(G, 6, 18, 'krrbk'); put(G, 7, 19, 'krk')   # pennant hangs under the tube
    # arm: upper arm forward from the shoulder, forearm up, fist under the tube at the lips
    put(G, 8, 13, 'kuuuk'); put(G, 7, 14, 'kuunk'); put(G, 6, 15, 'kunk'); put(G, 5, 15, 'ksk'); put(G, 5, 14, 'k')
    put(G, 3, 15, '+'); put(G, 1, 23, '+'); put(G, 6, 23, '+')
    return [''.join(r) for r in G]
S = stand(); CAST = cast(); FALL = H5.FALL
BIG = [grid(S, W), grid(CAST, W), grid(FALL, W)]
def walk(legs):
    g = [list(r) for r in H6.W1[:6]]
    rows = [''.join(r) for r in g] + [
        'kdllwkkklldk' + 'kyk.',
        'kcukrrrbkuuk' + 'kyk.',
        'kcukrrrbkuunk' + 'yk.',
        'kcukrrrbkkuk' + 'sss.',
        'kcukyyyyk...' + 'kbk.',
        'kcukrrbbk...' + 'kyk.',
        'kcukrrbbk...' + 'kyk.',
        'kyykyyyyk...' + 'kyk.'] + legs
    return rows
W1 = walk(['kkkddkldk...kyk.', '..kbbkkbbk..kyk.', '..kkkk.kkkk.kyk.'])
W2 = walk(['kkkldkddk...kyk.', '...kbbkbbk..kyk.', '...kkkkkkk..kkk.'])
for r in W1 + W2: assert len(r) == 16, r
SMALL, PROJ = [grid(W1, 16), grid(W2, 16)], H6.PROJ
FRAMES = BIG + SMALL + [PROJ]
NUM = BIG[0]
if __name__ == '__main__':
    for n, f in (('S', S), ('CAST', CAST)):
        print(n)
        for i, r in enumerate(f): print('%2d %s' % (i, r))
