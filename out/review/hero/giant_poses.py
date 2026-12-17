"""Revenant 104: the attack poses derived from the approved giant11 art (shared by giant_export and giant_anim).
2026-12-13 fix: the raised pose no longer leaves the staff's rings and the old forearm behind (they read as
broken black bits and a grey slab), and the flameless hand is a clenched gauntlet instead of a cut-off stump."""
import giant7base, giant11
GS = giant11.S
UP = 15                                           # how far the staff is thrown up (rows)
SKULL = {(x, y) for y in range(0, 14) for x in range(36, 48)
         if giant7base.OWN[y][x] in ('skull', 'sh1', 'sh2') or (x in (42, 43) and y >= 11)}
EYES = [(x, 19) for x in range(20, 34) if GS[19][x] in 'rw']
FIST_L = ['.kkkkkkkk..', '.kuunnnndk.', '.kunknkndk.', '.kunknkndk.', '.kunnnnddk.', 'kkyyyyyybkk']
def noflame_grid():
    g = [list(''.join('.' if (y <= 13 and x <= 13 and c in 'pmw') else c for x, c in enumerate(r)))
         for y, r in enumerate(GS)]
    for y in range(0, 13):                        # the finger lines left of the flame
        for x in range(0, 11): g[y][x] = '.'
    for j, r in enumerate(FIST_L):                # a clenched gauntlet on the raised forearm
        for i, c in enumerate(r): g[8 + j][i] = c
    return [''.join(r) for r in g]
def raised_grid():
    g = [list(r) for r in GS]
    for (x, y) in SKULL: g[y][x] = '.'
    for y in range(11, 79):                       # the whole staff: shaft, rings and their outline
        for x in range(40, 46): g[y][x] = '.'
    for x in range(40, 46): g[79][x] = '_' if g[79][x] != '.' else '.'
    for y in range(36, 44):                       # the old forearm: the torso goes on under the pauldron
        for x in range(28, 46):
            g[y][x] = 'd' if (x < 30 and y > 36) else ('k' if (x < 30) else '.')
    for j, r in enumerate([' kunndk'] * 7 + [' kunnddk'] * 4):   # vambrace going up from the near pauldron
        for i, c in enumerate(r):
            if c != ' ' and g[11 + j][37 + i] in '.kdn': g[11 + j][37 + i] = c
    return [''.join(r) for r in g]
def staff_grid():
    h = 80 - 11 + 14
    g = [['.'] * 12 for _ in range(h)]
    for (x, y) in SKULL:
        if y < 14: g[y][x - 36] = GS[y][x]
    for y in range(14, h):
        g[y][6] = 'l' if y < 30 else 'd'; g[y][7] = 'd'
        if y in (16, 40, 60): g[y][5:9] = list('kyyk')
    return [''.join(r) for r in g]
FIST = ['.kkkkkk.', 'kuunnnnk', 'kunknknk', 'kunknknk', 'kddddddk', '.kyyyybk']
