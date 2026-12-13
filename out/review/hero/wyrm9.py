"""Ash Wyrm 108 v9 - drawn from scratch on a hand-made part map: the crouch of the original drake 57 (upright neck at
the right, head on top facing right, body sloping down-left into a tail on the ground) plus its own identity: a folded
bat wing raised like a sail on the back, swept horns, smouldering belly. Texture: per-part light ramp from the upper
left (l / d / k) with a staggered scale pattern like the originals' dense rendering; belly plates b/r with sparks."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from draw import grid
PARTS = [
'........................',
'.............hh.........',
'..............hh..h.....',
'..............hhHHhh....',
'...............HHHHHHH..',
'..............HHHHHHHHH.',
'..............HHHHHHHHHH',
'..............HHHHHJJJJ.',
'...............NNNJJJ...',
'......W.......NNNN......',
'.....WWW......NNNN......',
'....WMMMW....NNNNN......',
'...WMMMMMW...NNNNP......',
'..WMMMMMMMW.BBNNNP......',
'.WMMMMMMMMMWBBBNNP......',
'..BBBBBBBBBBBBBBNPF.....',
'.BBBBBBBBBBBBBBBBPFF....',
'TBBBBBBBBBBBBBBBPPFF....',
'TTRRRBBBBBBBBBPPP.FF....',
'T.RRRRPPPPPPPPP..FFF....',
'..RR.RR.........FF.F....',
'.RR...RR.......FF..FF...',
'RRR..RRR......FFF.FFF...',
'........................',
]
NAMES = dict(h='horns', H='head', J='lower jaw', N='neck', W='wing bone (folded, leading edge)', M='wing membrane',
             B='body', P='belly plates', F='fore leg', R='hind leg', T='tail tip')
ORDER = 'TRMWBPNJHhF'
RANK = {c: i for i, c in enumerate(ORDER)}
H, Wd = len(PARTS), len(PARTS[0])
def at(x, y): return PARTS[y][x] if 0 <= x < Wd and 0 <= y < H else '.'
def build():
    g = [['.'] * Wd for _ in range(H)]
    for y in range(H):
        for x in range(Wd):
            p = at(x, y)
            if p == '.': continue
            if any(at(x + dx, y + dy) in RANK and RANK[at(x + dx, y + dy)] > RANK[p] and not (p == 'P' and at(x + dx, y + dy) == 'N')
                   for dx, dy in ((1, 0), (0, 1), (-1, 0), (0, -1))):
                g[y][x] = 'k'; continue
            up = at(x, y - 1) != p; lf = at(x - 1, y) != p; dn = at(x, y + 1) != p; rt = at(x + 1, y) != p
            if p == 'M':      c = 'r' if (x + y) % 4 == 0 else ('b' if (x - y) % 3 else 'k')
            elif p == 'W':    c = 'l'
            elif p == 'h':    c = 'l' if up or lf else 'd'
            elif p == 'P':    c = 'r' if x % 3 == 0 else ('y' if (x + y) % 7 == 0 else 'b')
            else:
                if up or lf:  c = 'l'
                elif dn or rt: c = 'k' if p in 'FR' and dn else 'd' if p in 'FR' else 'k'
                else:         c = 'l' if (x + 2 * y) % 4 == 0 else ('k' if (x + 2 * y) % 4 == 2 and (x + y) % 2 else 'd')
            g[y][x] = c
    # head details: eye, jaw line, nostril, teeth
    g[5][17] = 'r'; g[5][16] = 'k'
    for x in range(19, 23): g[7][x] = 'k' if g[7][x] != '.' else '.'
    g[6][23] = 'k'; g[8][19] = 'w'
    # claws
    for x in (14, 15, 16, 18, 19, 20): g[22][x] = 'l' if PARTS[22][x] == 'F' else g[22][x]
    return [''.join(r) for r in g]
S = build()
NUM = grid(S, 24)
if __name__ == '__main__':
    for i, r in enumerate(S): print('%2d %s' % (i, r))
