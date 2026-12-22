"""2026-12-22, second round after "не под нужным углом, по-детски, ноги коня смешные, хватает несерьёзности".
Rules applied (docs/claude/hero-sprite-lessons.md 1-5): mounts keep the anatomy and the head of the game's own frames,
faces are the ancestor's profile, bodies are turned 3/4 to the right, no toy colours.
Replaces the first-round frames of 91, 94, 99, 105, 108, 109, 115, 122; 106, 107, 112, 119 go back to the 3/4 versions."""
import sys
import recast_all as A
from recast_all import comp, cut, small, L, HERE, ROOT, orig, wing
import polish22 as P
W, B = A.W, A.B
for c in (106, 107, 112, 119): W.pop(c), B.pop(c)
t = lambda f: [''.join(L[v] for v in r) for r in f]
full = lambda c, k, n=24: cut(c, k, (0, n), (0, n))
def paint(f, rule):
    """rule(x, y, colour) -> new colour; the drawing (outline, anatomy) stays"""
    return [''.join(rule(x, y, c) for x, c in enumerate(r)) for y, r in enumerate(f)]
def tone(s):
    m = dict(zip(s[::2], s[1::2])); return lambda c: m.get(c, c)
def shift(f, dx, dy=0):
    n = len(f); g = [['.'] * n for _ in range(n)]
    for y in range(n):
        for x in range(n):
            if 0 <= x - dx < n and 0 <= y - dy < n: g[y][x] = f[y - dy][x - dx]
    return [''.join(r) for r in g]

# ---- horses: the ancestor's own (class 16 has the whole neck free), the archer taken out
SEAT = {3: 15, 4: 14, 5: 13}
HORN = {3: (5, 20), 4: (4, 19), 5: (3, 18)}
def horse(k, head, body, horn=True):
    hd, bd = tone(head), tone(body)
    def rule(x, y, c):
        if not horn and y <= HORN[k][0] and x >= HORN[k][1]: return '.' if (y, x) != HORN[k] else 'k'
        if y <= 8 and x < SEAT[k]: return '.'
        if c in 'srbynuc' : return 'k'
        return hd(c) if y <= 10 and x >= SEAT[k] or x >= 19 else bd(c)
    return paint(full(16, k), rule)
def horse16(k, head, body):
    hd, bd, s = tone(head), tone(body), (11, 9)[k]
    def rule(x, y, c):
        if y <= 4 and x < s: return '.'
        if c in 'srbynuc': return 'k'
        return hd(c) if x >= s and y <= 6 else bd(c)
    return paint(full(16, k, 16), rule)
OFF = {3: 0, 4: -1, 5: -2}
FOLDS = ['....aa', '..aaab', '.aaabb', '.aabab', 'aaabab', 'aabbab', 'aabab.', 'aabab.', 'yyyy..']
def cape(a, b, k, dy=0): return ([r.replace('a', '1').replace('b', b).replace('1', a) for r in FOLDS], max(0, 1 + OFF[k]), 7 + dy)

# ---- 105 Death Knight: black charger with a bone-white head, horned helm, great scythe
HELM = ['w.......w', 'wl.....ld', '.wllwldd.', '..lwldd..', '..ldddn..', '..dkkrk..', '..lddkn..', '...ddn...']
MAIL = ['lwldd.', 'wlddn.', 'lddnn.', 'yyyyy.']
TRAP = ['rrrrrrr', 'rrbrrbr', 'rbbrbbr', 'yyyyyyy']
SCY = (['b'] * 11, 13, 2), (['...wwwww..', '.wwwlllwww', '.....ddllw', '........lw', '.........w'], 11, 0)
def reaper(k, pole, blade, dy=0, arm=None, hd=0):
    o = OFF[k]
    return comp([(horse(k, '', 'wllddn', False), 0, 0), cape('r', 'b', k, dy), (TRAP, 4 + o, 13), (['ddn', 'ldn', '.ld', '.dd'], 8 + o, 14), (MAIL, 6 + o, 9 + dy),
                 pole, blade, (HELM, 4 + o, dy), arm or (['lwd..', 'dddll', '..ddl'], 9 + o, 9 + dy)])
def mv(p, dx, dy=0): return (p[0], p[1] + dx, p[2] + dy)
RED = lambda f: f
swing = (['....bb', '...bb.', '..bb..', '.bb...', 'bb....'], 12, 5), (['wwwwww.', '.wlllww', '....llw', '.....lw', '......w', '......w'], 16, 1)
low = (['bb.....', '.bbb...', '...bbb.', '.....bb'], 10, 11), (['...wwwww.', '.wwwlllww', 'wwl...llw', '.......lw', '.......lw', '........w'], 15, 14)
B[105] = [reaper(3, *SCY), reaper(5, mv(SCY[0], -2), mv(SCY[1], -2)), reaper(4, *swing), reaper(4, *low), reaper(4, mv(low[0], 0, 1), mv(low[1], -1, 2), 1), reaper(3, mv(SCY[0], 0, 1), mv(SCY[1], 0, 1), 1)]
def reaper16(k):
    o = -k
    return small((horse16(k, '', 'wllddn'), 0, 0), (['.rr', 'rrb', 'rbr', 'rbr', 'yy.'], 0, 6), (['rrrrr', 'rbrbr', 'yyyyy'], 3 + o, 10),   # on the map the horse's bone head stays free, the scythe is for the battle
                 (['wldd', 'lddn', 'yyyy'], 3 + o, 7), (['l...l', 'wl.ld', '.wld.', '.dkrk', '.ldd.'], 2 + o, 1), (['ld.', '.ll'], 7 + o, 7))
W[105] = [reaper16(0), reaper16(1)]

# ---- 115 Reaver: the ancestor's hooded head, leather, a long lance with a red pennant, a dark grey horse
HD76 = cut(76, 3, (0, 7), (0, 10))
LEATHER = ['sbbb..', 'bbkbn.', 'bbkbn.', 'yyyyy.']
def raider(k, *lance, dy=0):
    o = OFF[k]
    return comp([(horse(k, 'wlld', 'wlld', False), 0, 0), ([r.replace('a', 'r') for r in FOLDS[:7]], max(0, 1 + o), 7), (['GGg', 'Ggb', '.bb', '.bs', '.dd'], 7 + o, 13), (LEATHER, 5 + o, 9), *lance, (HD76, 3 + o, 2)])
FLAG = ['rrrr', 'brrr', 'rrr.', 'b...']
up = [(FLAG, 14, 1), (['.......w', '......wl', '.....ll.', '....bb..', '...bb...', '..bb....', '.bb.....', 'bb......'], 12, 3), (['bbs'], 10, 10)]
flat = [(['rrr', 'rr.', 'r..'], 15, 14), (['bbbbbbbbbbbbllww'], 8, 12), (['bbs'], 8, 11)]
high = [(FLAG, 12, 1), (['w', 'w', 'l'] + ['b'] * 11, 11, 0), (['bs'], 9, 9)]
B[115] = [raider(3, *up), raider(5, *high), None, raider(4, *flat), None, None]
W[115] = [t(f) for f in P.ART0['115']['small']]

# ---- dragons: the wyvern of class 23 and the wild dragon of class 58, drawn by the game itself
def region23(k, x, y):
    if k == 3: return 'rider' if 4 <= x <= 13 and y <= 10 else 'head' if y <= 10 else 'wing' if x <= 14 and y >= 12 and not (y in (18, 19) and x <= 5) else 'body'
    if k == 4: return 'rider' if 4 <= x <= 13 and y <= 9 else 'head' if y <= 10 else 'wing' if x <= 14 and 12 <= y <= 17 else 'body'
    return 'wing' if (y <= 9 and x <= 16) or (y <= 16 and x <= 15) else 'head' if y <= 9 else 'body'
def wyvern(k, head, wings, body):
    h, w, b = tone(head), tone(wings), tone(body); f = full(23, k)
    def rule(x, y, c):
        if y in ((11,) if k == 3 else (12,) if k == 4 else (13,)) and (x <= 5 or x >= 17): return 'k'      # the short pike goes
        r = region23(k, x, y)
        return c if r == 'rider' or c in 'uc' and r != 'head' else {'head': h, 'wing': w, 'body': b}[r](c)
    return paint(f, rule)
def region16(k, x, y):
    if k == 0: return 'rider' if x <= 9 and y <= 6 else 'head' if y <= 7 else 'wing' if x <= 8 else 'body'
    return 'wing' if (y <= 6 and x <= 9) or (y <= 10 and x <= 8) else 'head' if y <= 7 else 'body'
def wyvern16(k, head, wings, body):
    h, w, b = tone(head), tone(wings), tone(body)
    def rule(x, y, c):
        r = region16(k, x, y); return c if r == 'rider' or c in 'uc' and r != 'head' else {'head': h, 'wing': w, 'body': b}[r](c)
    return paint(full(23, k, 16), rule)
def pike(x0, tip, y): return (['yb' + 'b' * (tip - x0 - 5) + 'llww'], x0, y)
BLACK, BLOOD = 'wllddn', 'wrlbdb'
WINGUP = 'wlldrrdr'
def lord(k, tip, dy=0):
    y = {3: 11, 4: 12, 5: 13}[k]
    f = wyvern(k, BLACK, BLOOD if k != 5 else 'wllddr', BLACK)
    return comp([(f, 0, dy), pike(max(0, tip - 22), tip, y + dy)] + ([(['ss'], 11, y + dy)] if k != 5 else []))
B[99] = [lord(3, 23), lord(5, 20), lord(5, 22), lord(4, 23), lord(4, 22), lord(3, 21)]
W[99] = [comp([(wyvern16(0, BLACK, BLOOD, BLACK), 0, 0), pike(1, 15, 8)], 16, 16), comp([(wyvern16(1, BLACK, 'wllrdr', BLACK), 0, 0), pike(5, 15, 9)], 16, 16)]

VES = ['w....w.', 'lw..wl.', '.lwwld.', 'ylwlldd', 'yylkss.', 'yy.ssb.', 'yb.cuu.', 'y.cuun.', '..uunn.']
CREST = 'yusubnwllddn'
def vesna(k, tip):
    y = {3: 11, 4: 12, 5: 13}[k]
    f = wyvern(k, CREST, 'wcludn' if k != 5 else 'wclcdu', 'wllddn')
    lay = [(f, 0, 0)]
    if k != 5: lay = [([r[:4] + ('.' * 10 if (2 if k == 3 else 3) <= i <= (10 if k == 3 else 11) else r[4:14]) + r[14:] for i, r in enumerate(f)], 0, 0), (VES, 5, 2 if k == 3 else 3)]
    return comp(lay + [pike(max(0, tip - 22), tip, y)] + ([(['ss'], 11, y)] if k != 5 else []))
B[109] = [vesna(3, 23), vesna(5, 20), vesna(5, 22), vesna(4, 23), vesna(4, 22), vesna(3, 21)]
def vesna16(k):
    f = wyvern16(k, CREST, 'wcludn' if k == 0 else 'wcludu', 'wllddn')
    if k: return comp([(f, 0, 0), pike(5, 15, 9)], 16, 16)
    f = ['.' * 9 + r[9:] if i <= 6 else r for i, r in enumerate(f)]
    return comp([(f, 0, 0), (['w...w', 'lw.wl', '.lwl.', 'ylwld', 'yykss', 'y.cu.', '.cuun'], 2, 0), pike(1, 15, 8)], 16, 16)
W[109] = [vesna16(0), vesna16(1)]

# ---- 108 Ash Wyrm, 122 Drake: the standing dragon of class 56 (long snout, horns, thick tail) with a wing behind the back
def hide(f, scale, lit, dark, spine, horn, head):
    """body = 3 tones, one ridge colour along the back, horns of bone; red eye stays"""
    def rule(x, y, c):
        if len(f) == 16 and c == 'u': return dark if y >= 10 and x >= 9 else 'k'
        if c in 'uc' or c == 'w' and y > head: return spine
        if y <= head and c in 'ysb' and not (c == 'b' and y == head): return {'y': horn[0], 's': horn[1], 'b': horn[2]}[c]
        return {'g': lit, 'G': scale, 'y': lit, 'b': dark, 's': lit, 'w': horn[0]}.get(c, c)
    return paint(f, rule)
def wing24(edge, web, rib):
    m = {'g': edge, 'G': web, 'y': web, 'b': rib, 's': edge}
    return [''.join(m.get(c, c) for c in r[:15]).ljust(24, '.') if y <= 9 else '.' * 24 for y, r in enumerate(full(58, 5))]
def under(a, b): return [''.join(q if q != '.' else p for p, q in zip(r, s)) for r, s in zip(a, b)]
BREATH = ['...ryr', '.ryyyr', 'ywwwyy', 'ywwwwy', '.yywyr', '..ryr.']
def wyrm(k, w, spine, dx=0, fire=False):
    f = shift(hide(full(56, k), 'd', 'l', 'b', spine, 'wld', 5), dx)
    f = under(shift(wing24('l', 'b', 'd'), w[0] + dx, w[1]), f)
    return comp([(f, 0, 0)] + ([(BREATH, 18, 5)] if fire else []))
B[108] = [wyrm(3, (-1, 3), 'r'), wyrm(5, (-1, 1), 'y'), wyrm(4, (-1, 2), 'y'), wyrm(4, (0, 2), 'y', -5, True), wyrm(4, (-1, 4), 'r'), wyrm(3, (-1, 4), 'r')]
UPW = ['aa.....', '.aaa...', 'wwwaa..', '.wrwwa.', 'w.wrwwa', '..w.rwa', '.....ww']
DNW = ['.......', '...aaa.', '..aawwa', '.awwrwa', '.awrww.', 'awrw...', 'aw.....']
def dragon16(k, up, *c, wing=('l', 'b', 'd'), at=0):
    w = [r.replace('a', 'E').replace('w', wing[1]).replace('r', wing[2]).replace('E', wing[0]) for r in (UPW if up else DNW)]
    return comp([(under([''.join(r) for r in comp([(w, 0, at if up else at + 2)], 16, 16)], hide(full(56, k, 16), *c, 3)), 0, 0)], 16, 16)
W[108] = [dragon16(0, True, 'd', 'l', 'b', 'r', 'wld'), dragon16(1, False, 'd', 'l', 'b', 'r', 'wld')]
# the drakes fly over the field: the game's own flying wyvern (class 23) without the rider and the pike, in fire colours
def drake(k, dx=0, fire=False):
    w, b, h = tone('wrlsdbubcbsbnk'), tone('wrlrdbubcbsy'), tone('wrlrdbubcbry')
    f = full(23, k, 16)
    if k == 0: f = ['.' * 9 + r[9:] if y <= 5 else r for y, r in enumerate(f)]
    def rule(x, y, c):
        if y == 8 + k and x >= 10: return 'k'                       # the pike's end under the jaw
        z = region16(k, x, y); return (h if z == 'head' else w if z == 'wing' or k == 0 and x <= 8 else b)(c)
    f = shift(trim(paint(f, rule)), dx)
    if k == 0: f = comp([(f, 0, 0), (['...rr', '..rrr', '.rrrb', 'rrrb.'], 6, 4)], 16, 16)      # the neck the rider used to hide
    return comp([(f, 0, 0)] + ([(['.ryr', 'ywwy', 'ywyr', '.ry.'], 12, 6)] if fire else []), 16, 16)
def drakes():
    W[122] = [drake(1), drake(0)]
    B[122] = [drake(1), drake(1, -4, True), comp([(['....rr..........', '..brrrbb........', '.brrbrrrbb.yb...', 'brrbbrrrrrbrrr..', 'rrbyyyyrrrrrkrrr', '.bbbbyyyybbrrkkk'], 0, 10)], 16, 16)]

# ---- 91 Sword Saint: dark steel, dark red cape, a stride to the right; the long blade in both hands
KAPA = ['.....rrr', '....rrrb', '...rrrbr', '...rrbrr', '..rrrbrb', '..rrbrrb', '..rrbrbb', '.rrrbrbb', '.rrbrrbb', '.rrbrrbb', '.rrbrbb.', 'rrrbrbb.', 'rrbrrbb.', 'rrbrrb..', 'yyyyyy..']
FLOW = ['.....rrrr', '...rrrrbr', '.rrrrbrrb', 'rrrbbrrbb', 'rrbrrrbb.', 'rbrrbb...', 'yyyy.....']
CUIR = ['.lwlld.', 'lwwlddn', 'lwllddn', '.lddnn.', 'yyyryy.', 'lldkddn', 'lddkddn', 'ddnkdnn']
BACK = ['ddn..', 'ddn..', 'ldn..', 'ldn..', 'ldn..', 'lddd.', 'llddd']
FRONT = ['ddd...', 'lddn..', '.lldn.', '.lddn.', '..ldn.', '..lddd', '..lldd']
LB, LF = ['....ddd', '...lddn', '..lddn.', '.lddn..', 'lddn...', 'lddd...'], ['ddddd...', 'llllddn.', '...lddn.', '....ldn.', '....ldn.', '....lddd']
HEAD7 = cut(7, 3, (0, 6), (0, 11))
KAT = ['........ww', '.......wwl', '......wwl.', '......wl..', '.....wwl..', '....wwl...', '....wl....', '...wwl....', '..wwl.....', '..wl......']
def saint(cp, legs, blade, dx=0, dy=0):
    return comp([cp, *legs, blade, (CUIR, 8 + dx, 7 + dy), (HEAD7, 5 + dx, dy), (['yyyy', 'lldd', '.ddn', '..dll', '....s'], 12 + dx, 8 + dy), (['yy.', '.ys', '.ss'], 15 + dx, 10 + dy)], shadow=(3, 19))
STEP = [(BACK, 7, 16), (FRONT, 11, 16)]; LUNGE = [(LB, 3, 17), (LF, 10, 17)]
B[91] = [saint((KAPA, 1, 7), STEP, (KAT, 14, 0)), saint((KAPA, 1, 8), STEP, (['w.'] + ['wl'] * 9, 16, 1), -1, 1), saint((KAPA, 1, 7), STEP, (['.....ww', '...wwl.', '.wwl...', 'wl.....'], 17, 7)),
         saint((FLOW, 0, 8), LUNGE, (['wwwwwwwl', 'llllllw.'], 16, 11), -1, 1), saint((FLOW, 0, 9), LUNGE, (['wl.....', '.wwl...', '..lwwl.', '....lww'], 16, 14), -1, 2), saint((KAPA, 1, 8), STEP, (KAT, 14, 1), 0, 1)]
W[91] = [t(f) for f in P.MOT['91']['walk']]

# ---- 112 Grave Lord and 107 Doom Herald keep their 3/4 turn: a gold crown instead of the comb, a calm robe instead of specks
def crown(f):
    e = next((y for y, r in enumerate(f[:5]) if 'y' in r), 1)
    return [r.replace('y', 'R').replace('w', 'y').replace('R', 'r') if y <= e else r for y, r in enumerate(f)]
def robe(f):
    n = len(f); top, right = (10, 13) if n == 24 else (6, 10)
    def rule(x, y, c): return ('p' if x <= (8 if n == 24 else 5) else 'n') if y >= top and x <= right and c in 'mpns' else c
    return paint(f, rule)
for c, fn in ((112, crown), (107, robe)):
    W[c] = [fn(t(f)) for f in P.MOT[str(c)]['walk']]; B[c] = [fn(t(f)) for f in P.MOT[str(c)]['battle']]

B[95] = B[95][:5] + [A.king(0, A.spear(8, 13))]
# ---- the empty black fields left where the ancestor's rider or pike was: only the 1 px outline stays (the ground shadow too)
def trim(f):
    n = len(f); g = [list(r) for r in f]; col = lambda x, y: 0 <= x < n and 0 <= y < n and f[y][x] not in '.k'
    lim = n - 2 if n == 24 else n
    todo = [(x, y) for y in range(lim) for x in range(n) if x in (0, n-1) or y == 0 or any(f[v][u] == '.' for u, v in ((x-1, y), (x+1, y), (x, y-1), (x, min(n-1, y+1))))]
    seen = set()
    while todo:
        x, y = todo.pop()
        if (x, y) in seen or not (0 <= x < n and 0 <= y < lim): continue
        seen.add((x, y))
        if g[y][x] == '.': pass
        elif g[y][x] == 'k' and not any(col(x + i, y + j) for i in (-1, 0, 1) for j in (-1, 0, 1)): g[y][x] = '.'
        else: continue
        todo += [(x-1, y), (x+1, y), (x, y-1), (x, y+1)]
    return [''.join(r) for r in g]
drakes()
for c in (93, 95, 96, 99, 105, 108, 109, 115, 122):
    if c != 115: W[c] = [trim(f) for f in W[c]]
    B[c] = [b and trim(b) for b in B[c]]
for c in (107, 112): A.SOCK.pop(c)      # their hands did not move
A.SOCK[108] = [22, 8]
if __name__ == '__main__':
    if sys.argv[1] == '--embed': A.embed(sys.argv[2] if len(sys.argv) > 2 else ROOT)
    else: A.view(sys.argv[1], [int(v) for v in sys.argv[2].split(',')])
