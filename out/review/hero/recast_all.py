"""All frames of the ten recast classes: battle poses (0 stand, 1 wind-up, 2 advance, 3 strike, 4 follow, 5 recover) and
the two 16x16 map steps. The stance and its layers live in recast.py; a pose replaces or moves layers of the stance.
  python out/review/hero/recast_all.py [out.png] [class,...]"""
import sys
from recast import *
from recast import S, comp, cut, wing, HERE, L
ALL = ()
def pose(c, new={}, move={}, shadow=None):
    out = []
    for i, (r, x, y) in enumerate(S[c].layers):
        if i in new:
            if new[i] is None: continue
            r, x, y = new[i]
        for ks, (dx, dy) in move.items():
            if i in ks: x, y = x + dx, y + dy
        out.append((r, x, y))
    return comp(out + new.get('top', []), shadow=shadow or S[c].shadow)
def small(*layers): return comp(layers, 16, 16)
B, W = {}, {}

# ---- 91 Sword Saint
LUNGE = ['.unnnnnnnn.....', 'uunnkuunnnnn...', 'unnnk.kunnnnn..', 'unnk....kunnnn.', 'nnn.......unnn.', 'unn........nnn.', 'yyy........yyyy', 'sbb........ssbb']
up = (1, 3, 4, 5, 6, 7)
B[91] = [S[91], pose(91, {1: (['w.'] + ['wl'] * 9, 16, 0)}, {(0, 3, 4, 5, 6, 7): (-1, 1)}),
         pose(91, {1: (['.....ww', '...wwl.', '.wwl...', 'wl.....'], 17, 7)}),
         pose(91, {1: (['wwwwwwwl', 'llllllw.'], 16, 11), 2: (LUNGE, 4, 15)}, {(3, 4, 5, 6, 7): (-2, 0)}),
         pose(91, {1: (['wl.....', '.wwl...', '..lwwl.', '....lww'], 16, 13), 2: (LUNGE, 4, 15)}, {(3, 4, 5, 6, 7): (-1, 1)}),
         pose(91, {}, {(0, 1, 3, 4, 5, 6, 7): (0, 1)})]
def saint(legs, dy): return small((['..rr', '.rrb', '.rbr', 'rrbr', 'rbrb', 'rbrr', 'yryy'], 0, 6), (['...ww', '..wwl', '.wwl.', '.wl..', 'wl...'], 11, 1 + dy),
    (legs, 4, 11), (['wlldd', 'lwldn', 'rrryr'], 5, 7 + dy), (cut(7, 3, (0, 6), (0, 11)), 1, dy), (['yyy.', '.sss'], 9, 7 + dy))
W[91] = [saint(['unnnnn.', 'uunkunn', 'unk.kun', 'yyb.yyb'], 0), saint(['.unnnn.', '.unknn.', '.unkun.', '.yy.yyb'], 0)]

# ---- 97 Bastion: the ancestor's beast walks and rears by its own frames, the sword is taken out of them
def beast(k, holes):
    f = cut(19, k, (0, 24), (0, 24))
    for y0, y1, x0, x1 in holes:
        for y in range(y0, y1): f[y] = f[y][:x0] + '.' * (x1 - x0) + f[y][x1:]
    return f
SH = S[97].layers[5][0]; PL, HN = S[97].layers[3][0], S[97].layers[4][0]
b3, b4, b5 = beast(3, [(0, 7, 13, 17)]), beast(4, [(2, 8, 14, 19)]), beast(5, [(6, 9, 16, 23)])
def bastion(b, haft, head, shield, dx=0): return comp([(b, 0, 0), haft, head, (PL, 11 + dx, 13), (HN, 19 + dx, 11), (SH, *shield)])
up97 = ((['b'] * 7, 14, 2), (['wlll', 'wlld', 'lldd'], 13, 0))
tilt = ((['...b', '..bb', '.bb.', 'bb..'], 14, 5), (['.wl.', 'wlld', '.ldd', '..d.'], 16, 1))
flat = ((['bbbbb'], 16, 8), (['lww', 'lwl', 'wll', 'lld', 'ldd'], 20, 5))
B[97] = [bastion(b3, *up97, (2, 11)), bastion(b3, *up97, (3, 10)), bastion(b4, *tilt, (2, 11)), bastion(b5, *flat, (1, 11), 1),
         bastion(b4, *tilt, (2, 12)), bastion(b4, *up97, (2, 12))]
def bastion16(k, holes, *ham):
    f = cut(19, k, (0, 16), (0, 16))
    for y0, y1, x0, x1 in holes:
        for y in range(y0, y1): f[y] = f[y][:x0] + '.' * (x1 - x0) + f[y][x1:]
    return small((f, 0, 0), *ham, (['.lw.', 'lwld'], 8, 9), (['yyyyyy', 'ycwuuy', 'ywwwwy', 'yuwnny', 'yuwnny', '.yyyy.'], 0, 9))
W[97] = [bastion16(0, [(0, 5, 11, 14)], (['b'] * 5, 12, 2), (['wlld', 'lldd'], 11, 0)), bastion16(1, [(2, 5, 11, 16)], (['..b', '.b.', 'b..'], 11, 3), (['wll', 'lld', 'ldd'], 13, 0))]

# ---- 99 Dragon Lord, 109 Valkyrie: the wings beat through the thrust, the lance slides back and then out
def lance(end, y=12): return (['yb' + 'b' * 15 + 'llwww'], end - 21, y)
far109 = (wing('u', 'n', 'c', 'n'), 0, 0)
hd = lambda c: S[c].layers[{99: 4, 109: 3}[c]][0]
OPEN = ['..{0}.......', '...{0}......', '..dlb...', '.dlldl..', 'dlkkwdl.', 'ddkrkldl', '.ddllllw', '.ddkwkwk', '..drrk..', '...dlll.']
def openhead(c): return hd(c)[:7] + ['.ddkwkwk', '..drrk..', '...dlll.']
B[99] = [S[99], pose(99, {5: None, 7: lance(19), 8: (['ss'], 10, 12)}, {(4,): (-1, 1)}), pose(99, {7: lance(21), 8: (['ss'], 11, 12)}),
         pose(99, {0: None, 4: (openhead(99), 15, 1)}, {(6,): (1, 1)}), pose(99, {0: None}, {(6,): (0, 1)}),
         pose(99, {5: None, 7: lance(21), 8: (['ss'], 11, 12)})]
def valk(up, down, end, head=None, **k):
    s = S[109].layers; r = [far109] if up else []
    r += [s[0], s[1], s[2], head or s[3]] + ([s[4]] if down else []) + [(s[5][0], s[5][1], s[5][2] + k.get('dy', 0)), lance(end), (['ss'], end - 11, 12)]
    return comp(r)
B[109] = [S[109], valk(1, 0, 20, (hd(109), 13, 1)), valk(1, 1, 21), valk(0, 1, 23, (openhead(109), 15, 1), dy=1), valk(0, 1, 22, dy=1), valk(1, 0, 21)]
def fly(wingcol, rider, horn, down, belly):
    o, a, b, x = wingcol; tr = str.maketrans('oabx', o + a + b + x)
    head = ([horn[0] + horn[1] + '....', '.' + horn[1] + 'll..', 'ddlwl.', 'dkrkll', 'ddllll', '.dkkk.'], 10, 0)
    core = [(['.....ldd', '...lddd' + belly, '.lddddd' + belly, 'ldddnd..', 'dd......'], 1, 10), (['ddd.', '.dss'], 9, 13), (['ldd', 'ld' + belly, 'dd' + belly, 'dd.'], 9, 6), head]
    pike = [(['y' + 'b' * 9 + 'lww'], 2, 8), (['s'], 8, 8)]
    if down: return small(*core, ([r.translate(tr) for r in ['.....oxo', '...ooaxo', '..oaaxao', '.oaxaaxo', 'oaaxaao.', 'axaab...', 'b.b.....']], 0, 9), rider, *pike)
    up = [r.translate(tr) for r in ['ooo......', 'axaooo...', 'aaxaaaoo.', '.aaxaaaxo', '.baaxaaxo', '..baaxaxo', '...b.axxo', '......bao', '.......ao']]
    return small(*core, (rider[0], rider[1], rider[2]), *pike, (up, 0, 1))
LANCE = lambda d: (cut(23, 3, (2, 8), (4, 13)), 1 + (not d), 1)
VES = lambda d: (['w....w', 'lw..wl', '.lwwl.', 'ylwlld', 'yylsks', 'yyksss', 'y.cu..'], 3, 0)
W[99] = [fly('lrbd', LANCE(1), 'yb', 1, 's'), fly('lrbd', LANCE(0), 'yb', 0, 's')]
W[109] = [fly('cunn', VES(1), 'cu', 1, 's'), fly('cunn', VES(0), 'cu', 0, 's')]

# ---- 105 Death Knight, 115 Reaver: the charger gallops
RUN = (['..ddd.........ddd..', '.ddd...........ddd.', '.dd.............ddd', 'dd...............dl', 'ld...............ll', 'l..................'], 1, 17)
GATHER = (['..ddd......ddd..', '..ddd......ddd..', '...ddd....ddd...', '....dl....dl....', '...dd......dd...', '...ll......ll...'], 3, 17)
rider = (0, 7, 8, 9)
LOW = (['bb....', '.bb...', '..bb..', '...bb.', '....bb'], 10, 11); LOWB = (['....wwww.', '.wwwlllww', 'ww....llw', '.......lw', '........w', '........w'], 15, 15)
def reap(legs, pole, blade, dy=0):
    s = S[105].layers; f = [(s[0][0], 0, 7 + dy), legs, s[3], s[4], s[6], (s[7][0], 6, 8 + dy), (s[8][0], 5, 1 + dy), pole, blade, (['lwd..', 'ldddd', '..dll', '..ll.'], 10 - (dy > 0), 8)]
    return comp(f, shadow=(2, 19))
B[105] = [S[105], pose(105, {2: GATHER}, {(1, 5): (-2, 0), (9,): (-1, 0)}),
          reap(S[105].layers[2], (['.....bb', '....bb.', '...bb..', '..bb...', '.bb....', 'bb.....'], 12, 4), (['wwwww..', '..lllww', '.....lw', '......w', '......w'], 17, 1)),
          reap(RUN, LOW, LOWB), reap(RUN, LOW, (LOWB[0], 14, 17), 1), pose(105, {}, {rider: (0, 1), (1, 5): (0, 1)})]
def charger16(head, legs): return [(legs, 1, 12), (['....lddddd..', '.ldldddddddn', 'dddddddddddn', 'd.ddnnnddnn.', 'd...........'], 0, 8), (head, 9, 3)]
L1, L2 = ['.dd......dd..', '.dl......dl..', '.ll......ll..'], ['ddd......ddd.', 'dl........dl.', 'll.........ll']
SK = ['.l..l..', '.wwwl..', 'rlrwwl.', 'rddlwww', 'rdd.kwk', 'ddd....']; HO = ['.d..d..', '.dlwl..', 'nddkwl.', 'ndddlll', 'nddd.ll', 'ddd....']
def death(legs, dy): return small((['.rrr', 'rrbr', 'rbrb', 'rrb.'], 0, 5 + dy), *charger16(SK, legs), (['b'] * 7, 9, 1 + dy), (['.wwww..', 'w.llwww', '.....lw', '......w'], 8, dy), (['rrrrrr', 'rbrbrr', 'yyyyyy'], 2, 9),
    (['lwd', 'lld', 'yyy'], 3, 6 + dy), (['w...w', 'wl.lw', '.lwl.', '.krkr', '.ldd.'], 2, dy), (['ld.', '.ll'], 6, 6 + dy))
W[105] = [death(L1, 0), death(L2, 0)]
flagv = (['rrrrr', 'rbrr.', 'rrrrr', '.rr..'], 14, 2)
B[115] = [S[115], None, None,
          pose(115, {0: RUN, 3: (['rrrr', 'brr.', 'rr..', 'r...'], 14, 12), 4: None, 9: None, 'top': [(['bb' + 'b' * 9 + 'lwww'], 8, 11), (['bbb.', '.bss'], 9, 9)]}),
          None, None]
B[115][1] = pose(115, {0: GATHER, 3: flagv, 4: (['w', 'w', 'l'] + ['b'] * 9, 13, 0)})
def reaver(legs, dy): return small(*charger16(HO, legs), (['rrr.', '.rrr'], 8, dy), (['....ww', '...wl.', '..bb..', '.bb...', 'bb....'], 8, 1 + dy), (['rrr', 'rb.'], 0, 5 + dy), (['bb', 'bb', 'ss'], 4, 10),
    (['sbbb', 'bbkb', 'yyyy'], 3, 6 + dy), (['.gGG.', 'gwgGG', 'gGkkk', 'GksKs'.lower(), '.rrr.'], 2, 1 + dy), (['bbs'], 7, 7 + dy))
W[115] = [reaver(L1, 0), reaver(L2, 0)]

# ---- 107 Herald

def staff(glow, dy=0, dx=0): return (glow + ['..y..'] + ['..l..'] * (14 - dy) + ['..d..'] * 3, 17 + dx, 1 + dy)
g0, g1, g2 = ['.ww..', 'wl..w', 'wl..l', '.wll.'], ['.ww..', 'wl.mw', 'wlmml', '.wll.'], ['wwww.', 'wlmmw', 'wmwmw', '.wmw.']
B[107] = [S[107], pose(107, {2: staff(g1, -1), 4: (S[107].layers[4][0], 2, 10), 5: (S[107].layers[5][0], 3, 9), 3: (['..nw', 'ppnw', 'pp..'], 16, 11)}), pose(107, {2: staff(g2, -1), 4: (S[107].layers[4][0], 2, 10), 5: (S[107].layers[5][0], 3, 9), 3: (['..nw', 'ppnw', 'pp..'], 16, 11)}),
          pose(107, {2: staff(g2, 0, 1), 4: (S[107].layers[4][0], 2, 10), 5: (S[107].layers[5][0], 3, 9), 3: (['ppp..', 'pppnw', '....w'], 16, 12)}), pose(107, {2: staff(g1, 0, 1), 3: (['ppp..', 'pppnw', '....w'], 16, 12)}), pose(107, {}, {(1,): (0, 1)})]
def herald(feet, dy): return small((['.lppppp..'[:8] + '.', 'lppykppnl', 'ppnplkpnn', 'pnyyyyynn', '.nnplkpn.', '.npplkpn.', '.npplkpn.', '.lllkkll.', feet], 2, 6),
    (['.pppp..', 'pmkkkn.', 'pwwwlkn', 'pmwmwkn', 'pwwwdkn', '.pwwkn.'], 3, dy), (['.w.', 'w.w', 'wlw', '.y.'] + ['.l.'] * 8 + ['.d.'] * 2, 12, dy), (['nw'], 11, 9 + dy))
W[107] = [herald('..dd.dd..', 0), herald('.dd...dd.', 1)]

# ---- 108 Ash Wyrm
FIRE = ['ww.........', '.lww.......', '..lllw.....', '..dlwl.....', '.dlldll....', 'ddkkwldl...', 'ddkrkllll..', 'dddllwkwryr', 'dddkrryywyy', '.dddryywwwy', '..ddwkwryyr', '...dddd.rr.']
JAW = FIRE[:7] + ['dddllwkw...', 'dddkryy....', '.dddrr.....', '..ddwkw....', '...dddd....']
FOLD = (['.........ll', '......lllbd', '...lllbbdbd', '.llbbdbbdbd', 'lbbbdbbbdbd', 'rbbbdbbdbbd', 'rb.bdbbdbd.', 'r..rdb.dbr.', '...r...r...'.replace('...r...r', '...r..r.')], 0, 8)
B[108] = [S[108], pose(108, {}, {(5,): (-1, 1)}), pose(108, {5: (JAW, 13, 0)}), pose(108, {5: (FIRE, 13, 1)}), pose(108, {0: FOLD, 5: (JAW, 13, 1)}), pose(108, {}, {(0, 5): (0, 1)})]
def wyrm(up, dy):
    w = (['ll.......', 'bbll.....', 'rbdbll...', '.rbdbbl..', '..rbdbbl.', '...r.bdbl', '......rdl', '........l'], 0, 0) if up else (['......ll', '...lllbd', '.llbdbbd', 'lbbdbbdb', 'rb.dbrd.', 'r..r.r..'], 0, 5)
    return small(w, (['..lddddd', '.ldd....', 'ldd....d', '.ldddddd'], 0, 11), (['dd', 'dl', 'ww'], 10, 13), (['.ldy.', '.lddr', 'lddy.', 'lddyr', 'lddr.', '.ddyr'], 7, 6), (['ww....', '.lww..', '..lll.', 'ddwlll', 'dkrkll', 'dlllll', '.dkwkw'], 9, dy))
W[108] = [wyrm(1, 0), wyrm(0, 0)]

# ---- 112 Grave Lord: the censer is swung back, then out with a flare of green fire
ch = lambda pts: [(['l' if i % 2 == 0 else 'd'], x, y) for i, (x, y) in enumerate(pts)]
def grave(arm, links, cens, dy=0):
    s = S[112].layers
    return comp([s[0], (s[1][0], 5, 2 + dy), (s[2][0], 7, dy), arm, *ch(links), cens], shadow=(4, 18))
dim, big = ['.G.', 'GgG', 'GGG', 'yyy', 'byb', '.b.'], ['..g..', '.gwg.', 'gwwwg', 'gwwgG', '.yyy.', '.byb.']
B[112] = [S[112], grave((['.ww', 'nnn', 'un.'], 16, 8), [(20, 10), (20, 11), (19, 12)], (dim, 18, 13)), grave((['uunww'], 16, 10), [(21, 12), (21, 13)], (S[112].layers[5][0], 20, 14)),
          grave((['unnww', '.nn..'], 16, 9), [(21, 11)], (big, 18, 12)), grave((['nun..', '.nnww'], 16, 10), [(20, 13), (21, 14)], (big, 18, 15)), grave(S[112].layers[3], [(19, 13), (19, 14), (19, 15)], (S[112].layers[5][0], 18, 16), 1)]
def grave16(feet, dy): return small((['.lnnlnnl.', 'lnunlnnnd', 'nnungnnnn', 'n.unnkn.n', '..unnkn..', '..unnkn..', '.unnnkdn.', '.lddlkdd.', feet], 1, 6), (['.nnnn.', 'nn..nn', 'n....n', 'nn..nn', '.n..n.'], 3, 1),
    (['yyyy', 'yryy', 'wwwl', 'gkgk', 'wwwl', '.wl.'], 4, 0), (['nww'], 10, 8), (['l', 'd'], 13, 9), (['.g.', 'gwg', 'yyy', '.b.'], 12, 11 + dy))
W[112] = [grave16('..dd.dd..', 0), grave16('.dd...dd.', 0)]

# ---- 122 Drake (small format: stand, strike, fallen)
bd, hd2, wg = S[122].layers
DN = (['....sds', '..ssrds', '.srrdrs', 'srrdrrs', 'rrdrrs.', 'rbdrb..', 'b..b...'], 0, 6)
LEG2 = (bd[0][:6] + ['.rrb.rrbrr..', '..rb.rb..rr.', '..yy.yy...yy'], 1, 6)
W[122] = [S[122], comp([LEG2, hd2, DN], 16, 16)]
F122 = comp([(['....rrrrr.....', '.rrrrrrrryy...', 'rrbbrrryyy....'], 0, 12), (['..ssss..', 'ssdrrds.', 'rrdrrdrs', 'brrdbrb.'], 1, 9), (['.yb...', 'yrrr..', 'rrkrrr', 'rrrrrr', '.bbkkk'], 10, 10)], 16, 16)
S122 = comp([bd, (['yb......', '.yb.....', '.rrrr...', 'rrrkyrr.', 'rbrrrrrw', 'rbrkryyw', '.brrrkwy', '..rrr...'], 8, 0), wg], 16, 16)
B[122] = [S[122], S122, F122]

# ---- 93 Rune Knight, 95 Cavalier Lord, 96 Spellblade: the ancestor's unicorn, new riders on it
U = [cut(16, k, (0, 24), (0, 24)) for k in (3, 4, 5)]
OFF = (0, -1, -2)                                                       # the saddle moves with the horse
CLOAK = ['...aa', '..aab', '.aaab', '.aakb', 'aabkb', 'aabkb', 'abbkb', 'yyyyy']      # two clean folds, no chequer
def cloak(a, b, k): return ([r.replace('a', 'X').replace('b', b).replace('X', a) for r in CLOAK], max(0, 1 + OFF[k]), 8)
def rider24(k, cape, coat, *arms): return comp([(U[k], 0, 0), (coat[1], 7 + OFF[k], 13), (coat[0], 6 + OFF[k], 8), cape(k), *[(r, x, y) for r, x, y in arms]])
steel = (['lwuun', 'wluun', 'luunn', 'yyyyy'], ['uun', 'uun', 'lwd', '.dd'])
red = lambda k: cloak('r', 'b', k)
RUNE = ['.w', 'cw', 'cw', 'uw', 'cw', 'cw', 'uw', 'cw']
def sword(x, y): return [(RUNE, x, y), (['yyyy', '.b..', '.s..'], x - 1, y + 8)]
FWD = [(['wwwwwwwww', 'cucucuccw'], 14, 12), (['y', 'y', 'y', 'y'], 12, 11), (['uss'], 9, 11)]
B[93] = [rider24(0, red, steel, *sword(14, 0)), rider24(2, red, steel, *sword(12, 0)), rider24(1, red, steel, *sword(14, 0)), rider24(1, red, steel, *FWD),
         rider24(1, red, steel, *[(r, x, y + 1) for r, x, y in FWD]), rider24(0, red, steel, *sword(14, 1))]
royal = (['yppny', 'pmppn', 'ppnnn', 'yyyyy'], ['ppn', 'ppn', 'lwd', '.dd'])
vio = lambda k: cloak('p', 'n', k)
CROWN = ['y.y.y', 'yyryy']
KITE = ['yyyyyy', 'ycuuny', 'yuyyny', 'yuyyny', '.yuny.', '..yy..']
def king(k, *lance, dy=0): return rider24(k, vio, royal, *lance, (KITE, 4 + OFF[k], 9 + dy), (CROWN, 6 + OFF[k], 0 if k == 0 else 0))
def spear(x, y): return (['b' * (20 - x) + 'llww'], x, y)
B[95] = [king(0, spear(10, 13)), king(2, (['w', 'w', 'l'] + ['b'] * 11, 12, 0)), king(1, spear(12, 13)), king(1, spear(9, 12)), king(1, spear(10, 13)), king(0, spear(11, 13), dy=1)]
mage = (['cuuun', 'uugun', 'uuunn', 'yyyyy'], ['uun', 'uun', 'gGd', '.dd'])
grn = lambda k: cloak('g', 'G', k)
def blade96(k): return (['w....', 'cw...', '.cw..', '..cw.', '...cy', '...yb'], max(0, OFF[k] + 1) - 0, 2)
O1, O2, O3 = ['.c.', 'cwc', '.c.'], ['.cc.', 'cwwc', 'cwwc', '.cc.'], ['..c..', '.cwc.', 'cwwwc', '.cwc.', '..c..']
def caster(k, orb, x, y, hand): return rider24(k, grn, mage, blade96(k), hand, (orb, x, y))
B[96] = [caster(0, O1, 14, 5, (['uus', '.uu'], 11, 8)), caster(2, O2, 12, 1, (['.s', 'uu', 'u.'], 11, 5)), caster(1, O2, 14, 4, (['uus', '.uu'], 10, 8)), caster(1, O3, 18, 11, (['uuuuss'], 10, 12)),
         caster(1, O1, 18, 12, (['uuuuss'], 10, 12)), caster(0, O1, 14, 6, (['uus', '.uu'], 11, 9))]
U16 = [cut(16, k, (0, 16), (0, 16)) for k in (0, 1)]
def rider16(k, a, b, coat, *arms): return small((U16[k], 0, 0), (['uuu', 'lw.'] if a != 'p' else ['ppn', 'lw.'], 4 - k, 11), (coat, 3 - k, 7), ([a + b, a + b, a + b, b + a, 'yy'], 0, 8), *arms)
W[93] = [rider16(k, 'r', 'b', ['lwuun', 'luunn', 'yyyyy'], (['w', 'w', 'c', 'w', 'c', 'w'], 11 - k, 0), (['yyy', '.s.'], 10 - k, 6)) for k in (0, 1)]
W[95] = [rider16(k, 'p', 'n', ['pmppn', 'ppnnn', 'yyyyy'], (['b' * 6 + 'lww'], 7 - k, 10), (['yyyy', 'ycuy', 'yuny', '.yy.'], 2 - k, 7), (['y.y.y', 'yyryy'], 3 - k, 0)) for k in (0, 1)]
W[96] = [rider16(k, 'g', 'G', ['cuuun', 'uuunn', 'yyyyy'], (['uus'], 8 - k, 7), (O1, 11 - k, 4 + k)) for k in (0, 1)]

# ---- 94 Star Ranger (the ROM shows stand, strike, wind): hat, scarf and star as approved, a readable body
import polish22 as P22
_s = [''.join(L[v] for v in r) for r in P22.MOT['94']['battle'][0]]
HEAD94 = ['-'.join([]) + r[:16] for r in _s[:8]]
STAR = [r[15:24] for r in _s[1:11]]
def over(layers, shadow, raw):
    f = [list(r) for r in comp(layers, shadow=shadow)]; rows, X, Y = raw
    for j, r in enumerate(rows):
        for i, c in enumerate(r):
            if c != '.' and 0 <= Y + j < 24: f[Y + j][X + i] = c
    return [''.join(r) for r in f]
def ranger(star, arm, dy=0, sc=0):
    return over([(['...rr', '..rrb', '..rrb', '.rrbb', '.rrbr', '.rbbr', 'rrbrb', 'rrbrb', 'rrbb.', 'yyyy.'], 1, 9 + dy), (['ddn..', 'ddn..', 'ldn..', 'ldn..', 'ldn..', 'sbb..', 'ssbbb'], 6, 16), (['dddd..', 'llddn.', '.lddn.', '..ldn.', '..ldn.', '..sbb.', '..ssbbb'], 10, 16),
                 (['lddnd', 'ldynd', 'lydnd', 'dddnn', 'yyyyy'], 7, 10 + dy), (['rrrrrrr'], 5, 8 + dy), (['rrr.', 'brrr'], 0, 7 + dy + sc)] + arm + star, shadow=(5, 17), raw=(HEAD94, 0, dy))
B[94] = [ranger([(STAR, 15, 1)], [(['dd..', '.ddl', '..ss'], 12, 10), (['ss'], 18, 10)]), ranger([(STAR, 15, 0)], [(['..ss', '.dd.', 'dd..'], 14, 9)], 1, -1), None, ranger([], [(['dddddss', 'nnnnn..'], 12, 10)], 0, -1), None, None]
B[94][0] = ranger([(STAR, 15, 1)], [(['...ss', '.ddd.', 'ddd..'], 12, 10)])
W[94] = [[''.join(L[v] for v in r) for r in f] for f in P22.MOT['94']['walk']]          # the approved steps stay

# ---- 106 Lich (small format in all poses)
def lich(flame, fx, fy, hand, dy=0, step=0):
    staff_ = (['b'] * (15 - fy - len(flame)), fx + len(flame[0]) // 2, fy + len(flame))
    return small((['.gGGGGGG.', 'gGGgkGGGn', 'GGgGyGGnn', 'G.yyyyy.n', '..gGkGn..', '..gGkGn..', '.ggGkGnn.', '.lldkldd.', ['..dd.dd..', '.dd...dd.'][step]], 1, 6), (['.ggGGG..', 'ggGGGGGn', 'gG....Gn', 'gG....Gn', 'gG....Gn', '.GG..Gn.'], 1, dy), (['.wl', 'wwl', 'rwr', 'wwl', '.l.'], 4, 1 + dy), staff_, (flame, fx, fy), hand)
f0, f1_, f2_ = ['.c.', 'cwc', '.c.'], ['.u.', 'ucu', '.u.'], ['.c.c.', 'ccwcc', 'cwwwc', '.cwc.']
B[106] = [lich(f0, 12, 1, (['ww'], 11, 8)), lich(f1_, 12, 2, (['ww'], 11, 9), 1), lich(f0, 12, 0, (['Gww'], 10, 7)), lich(f2_, 11, 0, (['Gww'], 11, 7)), lich(f2_, 11, 0, (['ww'], 12, 8)), lich(f0, 12, 2, (['ww'], 11, 9), 1)]
W[106] = [lich(f0, 12, 1, (['ww'], 11, 8)), lich(f0, 12, 2, (['ww'], 11, 9), 0, 1)]

# ---- 119 Arbalest (small format: stand, strike, fallen)
def arb(legs, dx=0, bolt=1): return small((legs, 2, 11), (['rbrrb', 'brrbr', 'rbrrb', 'yyyyy'], 2, 7), (['sssk', 'bsks', '.ss.'], 3, 3), (['..lww..', '.lwlldd.'[:7], 'lllllddd'], 1, 0),
    (['bbbbbbbb' + ('ww' if bolt else '')], 5 + dx, 8), (['w.', 'lw', '.l', '.l', '.l', 'lw', 'w.'], 11 + dx, 5), (['ss'], 9 + dx, 9), (['rbss'], 4 + dx, 10))
A1, A2 = ['dd.dd', 'ld.ld', 'bb.bb', 'bbs.bbs'], ['.dddd', '.ld.d', '.bb.b', '.bbsbs']
W[119] = [arb(A1), arb(A2)]
F119 = [''.join(L[v] for v in r) for r in P22.ART0['119']['battle'][2]]
B[119] = [arb(A1), arb(['dd..dd', 'ld..ld', 'bb..bb', 'bbs.bbs'], -1, 0), F119]

SOCK = {91: [23, 11], 93: [22, 12], 95: [23, 12], 96: [20, 13], 97: [22, 7], 99: [23, 12], 105: [22, 16], 106: [13, 2], 107: [20, 3], 108: [22, 10], 109: [23, 12], 112: [20, 14]}
def apply(mot, art):
    """put the new frames into the two art tables of the game"""
    num = lambda f: [[L.index(v) for v in r] for r in f]
    for c in W:
        k = str(c)
        for f in W[c]: assert len(f) == 16 and all(len(r) == 16 for r in f), c
        n = {f and (len(f), len(f[0])) for f in B[c] if f}; assert n in ({(24, 24)}, {(16, 16)}), (c, n)
        if k in mot:
            b = [f or B[c][3] if i != 5 else f or B[c][0] for i, f in enumerate(B[c])]
            mot[k]['walk'] = [num(f) for f in W[c]]; mot[k]['battle'] = [num(f) for f in b]
            if c in SOCK: mot[k]['socket'] = SOCK[c]
        else:
            art[k]['small'] = [num(f) for f in W[c]]
            if 'big' in art[k]: art[k]['big'] = [num(B[c][i]) for i in (0, 3, 1)]
            else: art[k]['battle'] = [num(f) for f in B[c]]

def view(out, ids, z=6):
    import polish22 as P
    from pixelart import RGB0
    from PIL import Image, ImageDraw, ImageFont
    font = ImageFont.load_default(18); C = 24 * z + 8; ims = []
    n = lambda f: [[L.index(v) for v in r] for r in f]
    for c in ids:
        old = P.frames(c, P.MOT0, P.ART0) if c != 115 else P.ART0['115']['small'] + P.ART0['115']['big']
        a = P.ANCESTOR.get(c, {112: 50, 115: 76, 96: 16, 119: 67}.get(c)); o = orig.frames(orig.tiles(a))
        for lab, fs in (('orig %d' % a, o), ('%d old' % c, old), ('%d NEW' % c, [n(f) for f in W[c] + [b for b in B[c] if b]])):
            im = Image.new('RGB', (90 + 2 * (16 * z + 8) + 6 * C, max(map(len, fs)) * z + 10), (96, 128, 84)); d = ImageDraw.Draw(im); d.text((4, 4), lab, font=font, fill='white'); x = 90
            for f in fs:
                for j, r in enumerate(f):
                    for i, v in enumerate(r):
                        if v: im.paste(RGB0[v], (x + i*z, 5 + j*z, x + i*z + z, 5 + j*z + z))
                x += len(f[0]) * z + 8
            ims.append(im)
    big_ = Image.new('RGB', (ims[0].width, sum(i.height for i in ims))); y = 0
    for i in ims: big_.paste(i, (0, y)); y += i.height
    big_.save(out)
def tables():
    import copy, polish22 as P
    mot, art = copy.deepcopy(P.MOT), copy.deepcopy(P.ART); apply(mot, art); return mot, art

def embed(root):
    import polish22 as P
    mot, art = tables()
    if P.MOT0['109'] == mot['109']: raise SystemExit('already embedded')
    P.dump(mot, root + '/saga/hero_motion.json', '', '\r\n'); P.dump(art, root + '/saga/hero_art.json', ' ')

if __name__ == '__main__' and sys.argv[1] == '--embed':
    embed(sys.argv[2] if len(sys.argv) > 2 else ROOT)               # only after the user's OK
elif __name__ == '__main__':
    view(sys.argv[1], [int(v) for v in sys.argv[2].split(',')])
