"""2026-12-22 new images for the weakest classes, drawn by hand on the structure of the game's own units.
A figure = layers of letter grids; every layer gets a 1 px black line around it, so parts never touch colour to colour.
  python out/review/hero/recast.py   -> recast.png (ancestor, what the game shows now, the new one)"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(HERE + '/../../..')
sys.path[:0] = [HERE, ROOT + '/out/review/spr', ROOT + '/tools', ROOT + '/saga']; os.chdir(ROOT)
import orig
L = '.ldsbcuyrgGmpnkw'

class Fig(list): pass
def comp(layers, W=24, H=24, shadow=None):
    g = [['.'] * W for _ in range(H)]
    if shadow:
        for x in range(shadow[0], shadow[1] + 1): g[H-1][x] = 'd'
    for rows, X, Y in layers:
        cells = {(X + i, Y + j): c for j, r in enumerate(rows) for i, c in enumerate(r) if c != '.'}
        for (x, y), c in cells.items():
            if c not in '-k':          # a cut frame brings its own outline: no second line around it
                for u, v in ((x+1, y), (x-1, y), (x, y+1), (x, y-1)):
                    if (u, v) not in cells and 0 <= u < W and 0 <= v < H: g[v][u] = 'k'
        for (x, y), c in cells.items():
            if c != '-' and 0 <= x < W and 0 <= y < H: g[y][x] = c
    f = Fig(''.join(r) for r in g); f.layers, f.shadow = list(layers), shadow
    return f

def cut(cid, frame, ys, xs):
    """a piece of an original frame (heads of the hero's ancestor stay as they are)"""
    f = orig.frames(orig.tiles(cid))[frame]
    return [''.join(L[f[y][x]] for x in range(*xs)) for y in range(*ys)]
S = {}

# ---- 91 Sword Saint: wide stance, long blade raised in both hands, cape blown back
CAPE = ['.....rrr', '...rrrbr', '..rrbrbb', '..rbrrbb', '.rrbrbbr', '.rbrrbbr', '.rbrrbrr', 'rrbrrbrb', 'rbrrbbrb', 'rbrrbrrb', 'rbrbbrb.', 'yryyyyy.']
HAKAMA = ['..unnnnunn....', '.uunnkuunnn...', '.unnnkkunnnn..', 'uunnk..kunnn..', 'unnnk...kunnn.', 'unnk.....kunnn', 'yyy.......yyyy', '.sbb.......sbb']
S[91] = comp([(CAPE, 0, 7), (['........ww', '.......wwl', '......wwl.', '......wl..', '.....wwl..', '....wwl...', '....wl....', '...wwl....', '..wwl.....', '..wl......'], 14, 0),
              (HAKAMA, 5, 15), (['lwwldd', 'lwlddd', 'yyyydd', 'lwlldn', 'llddnn', 'rrrryr'], 8, 8), (cut(7, 3, (0, 6), (0, 11)), 5, 1),
              (['llwd..', 'yyldd.', '..kddl', '...kss'], 11, 8), (['yy..', '.yy.', 'ssyy', '.sb.'], 14, 9), (['wwl', 'lld', 'yyy'], 6, 8)], shadow=(4, 19))

# ---- 107 Herald: the man in the white mask. The mask alone is bright, everything else is quiet
HOOD = ['..pppp...', '.pmpppnn.', 'pmpkkkpn.', 'ppwwwlkpn', 'pkwwwwlkn', 'pkkwwkkkn', 'pkwmwmlkn', 'pnwwwwdkn', '.pnwwdkn.']
ROBE = ['.llppp.pppll.', 'lppppkykppppl', 'lppnpplkppnnl', 'pppnpplkppnnn', 'pn.npplknpn.n', 'pn.nyyyyynn.n', '...npplknpn..', '...npplknpn..', '...pnplkpnn..', '...pnplkpnn..',
        '..ppnplkpnnn.', '..pnpplkpnnn.', '..llllkkllll.', '...dd...dd...']
S[107] = comp([(ROBE, 4, 9), (HOOD, 6, 0),
               (['.ww..', 'wl..w', 'wl..l', '.wll.', '..y..'] + ['..l..'] * 14 + ['..d..'] * 3, 17, 1),
               (['pp..', 'ppnw', '...w'], 16, 13), (['ss', 'wl', 'wl', 'rr', 'wl', 'wl', 'ss'], 2, 13), (['pp', 'pp', 'ws'], 3, 12)], shadow=(5, 20))

# ---- 105 Death Knight: skeletal charger, horned black rider, great scythe
def charger(head): return [(['dd............dd', '.dd..........ddd', '..dd.........dd.', '..dl.........dl.', '.dd..........dd.', '.lll.........lll'], 3, 17),
               (['.....llddd', '..lldddddddddd', '.ldlddddddddddd', 'ddldddddddddddn', 'd.dddnnnnnddnn.', 'd..............', 'nd.............'], 1, 13), (head, 14, 7)]
S[105] = comp([(['....rrr', '..rrrbr', '.rrbrbb', 'rrbrrbb', 'rbrrbb.', 'rbrbb..'], 0, 7),
               (['.....wwwwww....', '....wwllllwww..', '.....d....llwwl', '............lwl', '.............ww', '..............w'], 9, 0)]
              + charger(['...l.l...', '..wwwl...', '.rlwrwl..', '.rdlwwwl.', 'rddklwwwl', 'rdddkwkwk', 'rddddk...', '.dddd....']) + [
               (['b'] * 10, 14, 2),
               (['rrrrrrrrr', 'rbrrbrrbr', 'rbrrbrrbr', 'yyyyyyyyy'], 4, 13),
               (['lwldd', 'wlddn', 'llddn', 'dlldn', 'yyyyy'], 6, 8),
               (['w.....w', 'wl...lw', '.lwlld.', '.wlddd.', '.lkrkr.', '.dlddd.', '..dkd..'], 5, 1),
               (['lwd..', 'ldddd', '..dll', '...ll'], 10, 7)], shadow=(2, 19))
# ---- 115 Reaver: raider in a green hood, lance with a red pennant
S[115] = comp(charger(['...d.d...', '..dlld...', '.ndlwll..', '.nddkwll.', 'nddddllll', 'nndd.dlwl', 'nddd..dll', '.ddd.....']) + [
               (['rrrrr', '.rrrb', 'rrrb.', '.rb..'], 13, 0), (['......ww', '.....wwl', '.....lb.', '....bb..', '...bb...', '..bb....', '.bb.....', 'bb......'], 12, 1),
               (['.rrr', 'rrrb', 'rbb.', 'rb..'], 1, 7), (['bsbbb', 'bbkbb', 'yybyy', 'bbkbb', 'bb.bb', 'ssb..', 'dd...'], 6, 13),
               (['.sbbb.', 'sbbkbb', 'bbbkbb', 'yyyyyy'], 5, 9), (['.ggGG.', 'gwgGGG', 'ggGGGG', 'gGkkkG', 'gkskss', 'GGkssb', '.rrrr.'], 6, 2),
               (['bbb.', '.bbs', '..ss'], 10, 8)], shadow=(2, 19))

# ---- dragons: the wing is a raised triangle: a bone from the tip to the shoulder, fingers fan out, the edge is scalloped
def wing(a, b, bone, dark):
    w = ['oo..........', 'aooo........', 'aaxooo......', '.aaxaaoo....', '.aaaxaaaoo..', '..aaxaaaaoo.', '..baaxaaaaoo', '...baxaaaxao', '...b.aaxaaxo', '.....baxaaxo', '......b.axao', '........bbxo', '..........oo']
    return [r.translate(str.maketrans('oabx', bone + a + b + dark)) for r in w]
HEADD = ['yb......', '.syb....', '..dlb...', '.dlldl..', 'dlkkwdl.', 'ddkrkldl', '.ddllllw', '.dkkkkk.', '..ddl...']
BODY = ['..........ldddd..', '.......lldldddds.', '....llddldddddsb.', '..lldddddddddsb..', 'lldddnn.nddddb...', 'ddnn......nnn....', 'd................']
NECK = ['..ldd', '.ldds', '.ldsb', 'lddsb', 'lddds', 'ldddds', '.ldddds']
CLAW = ['ddd...', '.ddd..', '..dsss', '.ss.s.']
# ---- 99 Dragon Lord: black wyvern, blood-red wing raised, the lance levelled past the neck
S[99] = comp([(wing('r', 'b', 'l', 'd'), 0, 0), (BODY, 1, 14), (CLAW, 13, 19), (NECK, 13, 8), (HEADD, 14, 0),
              (['.......ldrl', '.....ldrrdl', '....ldrrdrl', '...ldrrdrbl', '..ldrrdrrdl', '.ldrrdrrbl.', 'ldrrdrrbl..', 'drrbdrbl...', 'rb.drbl....', 'b..rb......'], 0, 13),
              (cut(23, 3, (2, 10), (4, 13)), 5, 4), (['yb' + 'b' * 15 + 'llwww'], 2, 12), (['ss'], 12, 12)])
# ---- 108 Ash Wyrm: ember belly, no rider, the tail in a coil
S[108] = comp([(wing('b', 'r', 'l', 'd'), 0, 0), (['.....llddd', '..lldddddd', '.lddddddnn', 'ldddnn....', 'lddn......', 'lddd.....d', '.ldddddddd', '..nnddddn.'], 0, 14),
               (['dddd', '.ddd', '.dll', 'w.w.w'], 14, 19), (['ddd.', 'ddd.', 'ldd.', 'w.w.w'], 9, 19),
               (['..lddy', '.lddyr', '.lddyr', 'lddyr.', 'lddyr.', 'ldddyr', 'lddddyr', '.ldddyr', '.ldddry', '.lddry.', '.nddr..'], 10, 9),
               (['ww.......', '.lww.....', '..lllw...', '..dlwl...', '.dlldll..', 'ddkkwldl.', 'ddkrkllll', 'dddllllll', '.ddkwkwkw', '..dddll..'], 13, 0)], shadow=(2, 19))
# ---- 109 Valkyrie: Vesna on the silver-black dragon with the blue crest, the wing sweeping down, a long pike
S[109] = comp([(BODY, 1, 14), (CLAW, 13, 19), (NECK, 13, 8),
               (['cu......', '.cuu....', '..clu...', '.dlldl..', 'dlkkwdl.', 'ddkrkldl', '.ddllllw', '.dkkkkk.', '..ddl...'], 14, 0),
               (['.......lcul', '.....lcunul', '....lcunuul', '...lcunuucl', '..lcunuuncl', '.lcunuuncl.', 'lcunuuncl..', 'cunnuncl...', 'un.uncl....', 'n..un......'], 0, 13),
               (['w....w', 'lw..wl', '.lwwl.', 'ylwlld', 'yylsks', 'yyksss', 'y.cu..', 'b.ucud', 'y.uund'], 6, 3), (['yb' + 'b' * 15 + 'llwww'], 2, 12), (['ss'], 12, 12)])

# ---- 97 Bastion: the golden beast of the ancestor in steel plate, a man-high shield with the white cross, a war hammer
S[97] = comp([(cut(19, 3, (0, 24), (0, 24)), 0, 0), (['b'] * 7, 14, 2), (['wlll', 'wlld', 'lldd'], 13, 0),
              (['..lww..', '.lwlld.', 'lwllddd', 'yyyyyyy'], 11, 13), (['wl', 'ld'], 19, 11),
              (['yyyyyyy', 'ycuwuuy', 'ycuwuuy', 'ywwwwly', 'yuuwnny', 'yuuwnny', 'yuuwnny', '.yulny.', '..yyy..'], 2, 11)])

# ---- 112 Grave Lord: crowned skull, ribs, a navy shroud, the censer of green fire
S[112] = comp([(['..lddl...lddl..', '.lnnnnl.lnnnnd.', 'lnunnnnlnnnnnnd', 'nnunnnnynnnnnnn', 'nn.unnngnnnn.nn', 'nn.unnunnnnn.nn', '...unnunnkdn...', '...unnunnkdn...', '...unuunnkdn...',
                 '..unnunnnkdnn..', '..unnunknnkdn..', '..unnunknnkdn..', '..unnunknnkdn..', '..ldldlkdldld..', '...dd.....dd...'], 2, 8),
               (['..nnnnn..', '.nnuunnn.', 'nnu...nnn', 'nu.....nn', 'nn.....nn', '.nn...nn.', '..nn.nn..'], 5, 2),
               (['y.y.y', 'yyryy', 'wwwwl', 'kkwkk', 'gkwgk', 'wwkwl', '.wwl.', '.lkl.'], 7, 0),
               (['nun.', '.nnn', '..ww'], 15, 10), (['l', 'd', 'l', 'd'], 19, 12), (['.g.', 'gwg', 'GgG', 'yyy', 'byb', '.b.'], 18, 16)], shadow=(4, 18))

# ---- 122 Drake (16x16): small fire dragon, wing up, long neck
S[122] = comp([(['.......rry..', '.......rry..', '......rrry..', '.....rrrsy..', '...rrrrrsy..', '..rrbbrrry..', '.rrb..rrbr..', '.rb...rb.rr.', '..r...yy.yy.'], 1, 6),
               (['yb......', '.yb.....', '.rrrr...', 'rrrkyrr.', 'rbrrrrrr', 'rbrkkkk.', '.brrr...'], 8, 0),
               (['ss......', 'rdsss...', 'rrdrrss.', '.rrdrrrs', '.brrdrrs', '..brrdrs', '...b.rds', '.....bds'], 0, 1)], 16, 16)

def view(out, z=9, ids=None):
    import polish22 as P
    from pixelart import RGB0
    from PIL import Image, ImageDraw
    ids = ids or sorted(S); C = 24 * z + 10; im = Image.new('RGB', ((C * 3 + 70) * 2, C * -(-len(ids) // 2)), (96, 128, 84)); d = ImageDraw.Draw(im)
    for n, c in enumerate(ids):
        j, X = n // 2, n % 2 * (3 * C + 70)
        fr = P.frames(c, P.MOT0, P.ART0) if c != 115 else P.ART0['115']['big']; old = fr[2] if c != 115 else fr[0]; a = P.ANCESTOR.get(c, {112: 50, 115: 76}.get(c))
        o = orig.frames(orig.tiles(a))[3]
        for i, f in enumerate((o, old, [[L.index(v) for v in r] for r in S[c]])):
            for y, r in enumerate(f):
                for x, v in enumerate(r):
                    if v:
                        im.paste(RGB0[v], (X + i*C + x*z, j*C + y*z, X + i*C + x*z + z, j*C + y*z + z))
                        if i == 2: im.paste(RGB0[v], (X + 3*C + x*2, j*C + 40 + y*2, X + 3*C + x*2 + 2, j*C + 42 + y*2))
        d.text((X + 3*C, j*C + 4), str(c), fill='white')
    im.save(out)
if __name__ == '__main__': view(sys.argv[1] if len(sys.argv) > 1 else HERE + '/recast.png')
