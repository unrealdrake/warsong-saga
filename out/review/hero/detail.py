"""2026-12-22, third round: "доработай детали всех; ноги Star Ranger и прокачанного Балдарова закрыть плащом полностью".
Baldarov of the last tier = class 91 (S33: setclass BALDAROV, Sword Saint). Starts from serious.py; same --embed and sheet arguments."""
import sys
import serious as Q
from serious import W, B, A, P, comp, cut, small, L, ROOT, orig, t, tone, paint, trim, shift, HEAD7, KAT

# ---- 91 and 94: the figures of round 2 stay (head, armour, arms, blade, cape behind); only the legs go under a straight dark coat
# (rejected by the user on the way: a bell with a gold hem = "свадебное платье", a cloak thrown aslant = "крылья")
def coat(rows, a, b): return [''.join({'a': a, 'b': b}.get(c, c) for c in r) for r in rows]
STAND = ['aabbbkb', 'aabbbkb', 'aabbbkb', 'aabbbkbb', 'aabbbkbb', 'aabbbkbb', 'aabbbkbb']          # one cloth: the fold sits off the middle, or it reads as trousers
def saint(cp, rows, blade, dx=0, dy=0):
    return comp([cp, (['ldd.ldd'], 9 + dx, 22), (coat(rows, 'r', 'b'), 8 + dx, 15), blade, (Q.CUIR[:5] + ['lldkddn'], 8 + dx, 7 + dy), (HEAD7, 5 + dx, dy),
                 (['yyyy', 'lldd', '.ddn', '..dll', '....s'], 12 + dx, 8 + dy), (['yy.', '.ys', '.ss'], 15 + dx, 10 + dy)], shadow=(3, 19))
K = Q.KAPA; K1, K2 = K[:5] + K[6:], K[:5] + K[7:]                      # crouching: the cape loses rows, its hem stays
B[91] = [saint((K, 1, 7), STAND, (KAT, 14, 0)), saint((K1, 1, 8), STAND, (['w.'] + ['wl'] * 9, 16, 1), -1, 1), saint((K, 1, 7), STAND, (['.....ww', '...wwl.', '.wwl...', 'wl.....'], 17, 7)),
         saint((K1, 0, 8), STAND, (['wwwwwwwl', 'llllllw.'], 16, 11), -1, 1), saint((K2, 0, 9), STAND, (['wl.....', '.wwl...', '..lwwl.', '....lww'], 16, 14), -1, 2), saint((K1, 1, 8), STAND, (KAT, 14, 1), 0, 1)]
CAPE94 = ['...rr', '..rrb', '..rrb', '.rrbb', '.rrbr', '.rbbr', 'rrbrb', 'rrbrb', 'rrbb.', 'yyyy.']
def ranger(star, arm, dy=0, sc=0):
    return A.over([(CAPE94, 1, 9 + dy), (['bbs.bbs'], 8, 22), (coat(STAND, 'd', 'n'), 7, 15), (['lddnd', 'ldynd', 'lydnd', 'dddnn', 'yyyyy'], 7, 10 + dy), (['rrrrrrr'], 5, 8 + dy), (['rrr.', 'brrr'], 0, 7 + dy + sc)] + arm + star, shadow=(4, 17), raw=(A.HEAD94, 0, dy))
B[94] = [ranger([(A.STAR, 15, 1)], [(['...ss', '.ddd.', 'ddd..'], 12, 10)]), ranger([(A.STAR, 15, 0)], [(['..ss', '.dd.', 'dd..'], 14, 9)], 1, -1), None, ranger([], [(['dddddss', 'nnnnn..'], 12, 10)], 0, -1), None, None]

def edit(f, px):
    g = [list(r) for r in f]
    for x, y, c in px: g[y][x] = c
    return [''.join(r) for r in g]
def fill(f, rows, x0, y0): return edit(f, [(x0 + i, y0 + j, c) for j, r in enumerate(rows) for i, c in enumerate(r) if c != '-'])
w = [t(f) for f in P.MOT['91']['walk']]
W[91] = [fill(w[0], ['brrbbk', 'brrbbbk', 'brrbbbk'], 5, 12), fill(w[1], ['brrbbk', 'brrbbbk', 'brrbbbk'], 5, 12)]
w = [t(f) for f in P.MOT['94']['walk']]
W[94] = [fill(w[0], ['kddnnnnk', 'kddnnnnk', 'kddnnnnnk', 'kkkkkkkkk'], 2, 12), fill(w[1], ['kddnnnnk', 'kddnnnnk', 'kddnnnnnk', 'kkkkkkkkk'], 2, 12)]

# ---- 105: the bone horse gets a burning eye (its own eye pixel)
EYE = {3: (20, 8), 4: (19, 7), 5: (18, 7)}
for i, k in enumerate((3, 5, 4, 4, 4, 3)):
    x, y = EYE[k]
    if B[105][i][y][x] == 'k': B[105][i] = edit(B[105][i], [(x, y, 'r')])
POSE = (3, 5, 5, 4, 4, 3)

# ---- wings: a lit bone along the upper edge and ribs in the raised membrane
def wing(c, bone, web, rib):
    for i, f in enumerate(B[c]):
        k = POSE[i]; px = []
        for y in range(24):
            for x in range(24):
                if f[y][x] in 'k.' or Q.region23(k, x, y) != 'wing' or f[y][x] not in web: continue
                if k == 5:
                    if (x + y) % 4 == 0 and f[y][x] == web[0]: px.append((x, y, rib))
                elif x and f[y][x-1] in 'k.' and y > (13 if k == 3 else 14): px.append((x, y, bone))
        B[c][i] = edit(f, px)
wing(99, 'l', 'rb', 'b'); wing(109, 'w', 'ucn', 'n')

# ---- 108: white claws, ribs in the membrane
def claws(f):
    px = []
    for y in range(5, 22):                                            # finger bones of the wing
        for x in range(1, 14):
            if f[y][x] == 'b' and y < 12 and x < 11 and (x + y) % 4 == 0: px.append((x, y, 's'))
    for x in range(23):
        if f[22][x] in 'lb' and f[22][x+1] == 'k': px.append((x, 22, 'w'))
    return edit(f, px)
B[108] = [claws(f) for f in B[108]]

# ---- 112: the shroud falls in straight folds instead of specks
def shroud(f):
    def rule(x, y, c):
        if y < 14 or not 6 <= x <= 14 or c not in 'nd' or y >= 22: return c
        return 'd' if x in (9, 13) else 'n'
    return paint(f, rule)
B[112] = [shroud(f) for f in B[112]]

if __name__ == '__main__':
    if sys.argv[1] == '--embed': A.embed(sys.argv[2] if len(sys.argv) > 2 else ROOT)
    else: A.view(sys.argv[1], [int(v) for v in sys.argv[2].split(',')])
