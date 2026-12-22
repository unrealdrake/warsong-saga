"""2026-12-22 full review of the 34 new classes against the originals: repairs of the frames the ROM really shows.
The game takes walk / battle poses from saga/hero_motion.json over saga/hero_art.json (see saga/hero_motion.py), so the
repairs are made on those effective frames. Poses: 0 stand, 1 wind-up, 2 advance, 3 strike, 4 follow, 5 recover.
  python out/review/hero/polish22.py          review sheet only (polish22_*.png)
  python out/review/hero/polish22.py --embed  write saga/hero_motion.json and saga/hero_art.json (after the user's OK)"""
import os, sys, json, copy
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
sys.path[:0] = [HERE, ROOT + '/out/review/spr', ROOT + '/tools', ROOT + '/saga']; os.chdir(ROOT)
L = '.ldsbcuyrgGmpnkw'
MOT = json.load(open('out/review/hero/base22/hero_motion.json', encoding='utf-8')); ART = json.load(open('out/review/hero/base22/hero_art.json'))
MOT0, ART0 = copy.deepcopy(MOT), copy.deepcopy(ART)
STAND, WIND, ADV, STRIKE, FOLLOW, RECOV = range(6)

def txt(f): return [''.join(L[v] for v in r) for r in f]
def num(f): return [[L.index(c) for c in r] for r in f]
def B(c): return [txt(f) for f in MOT0[str(c)]['battle']]
def W(c): return [txt(f) for f in MOT0[str(c)]['walk']]
def old(c, key='big'): return [txt(f) for f in ART0[str(c)][key]]
def fit(r, w=24): r = r.ljust(w, '.'); assert len(r) == w, (len(r), r); return r
def rows(f, d):
    f = list(f)
    for y, r in d.items(): f[y] = fit(r, len(f[0]))
    return f
def at(f, y, x, s): f = list(f); f[y] = f[y][:x] + s + f[y][x+len(s):]; return f
def cols(dst, src, ys, x0, x1, dx=0, dy=0):
    """dst[y][x0:x1] = src[y-dy][x-dx]"""
    out = [list(r) for r in dst]
    for y in ys:
        for x in range(x0, x1):
            u, v = x - dx, y - dy
            out[y][x] = src[v][u] if 0 <= u < len(src[0]) and 0 <= v < len(src) else '.'
    return [''.join(r) for r in out]
def crouch(f, cut): return ['.' * len(f[0])] + f[:cut] + f[cut+1:]      # the figure sinks 1 px, the feet stay
NEW = {}

# ---- 95 Cavalier Lord: whole lance in every pose
b = B(95); s = b[STAND]
adv = rows(s, {13: 'ynpkkyuuykkkwwwlddkkkk..', 14: 'ynpnkkyykkkssssssssslwk.', 15: 'ypkkykkkkdkbbbbbbbbbkk..'})
up = b[FOLLOW]
wind = list(up[:13]) + ['.' + r[:-1] for r in b[WIND][13:16]] + b[WIND][16:]
wind = cols(wind, s, range(0, 16), 0, 11)
for y in range(2, 13): wind = at(wind, y, 11, 'sb')
fol = s[:16] + b[WIND][16:]
NEW[95] = [s, wind, adv, b[STRIKE], fol, crouch(s, 11)]

# ---- 93, 95: the cape and the tail get their black outline at the frame's left edge (the originals never touch it)
def rim(f):
    out = []
    for r in f:
        if r[0] not in '.k': r = 'k' + r[0] + r[2:]
        out.append(r)
    return out
NEW[93] = [rim(f) for f in B(93)]
NEW[95] = [rim(f) for f in NEW[95]]

# ---- 98 Tide Lord: straight trident shaft, drawn back before the thrust
b = B(98); s = b[STAND]
foam = cols(s, b[FOLLOW], range(8, 11), 17, 24, dx=-2)
adv = rows(b[ADV], {11: '.kkwwllkwwldkkkcwkyyywk.', 12: 'kknwllkkwldkkkkkkkykkkk.', 13: 'kknukklldssbysyyyyyyywk.',
                    14: 'kknukkldkkkkukkkkkykkkk.', 15: 'kknukyldkkkcukkuckyyywk.'})
NEW[98] = [s, crouch(s, 10), adv, b[STRIKE], s, crouch(s, 10)]

# ---- 111 Dark Bishop: straight staff, clean stole, one body for all poses
b = B(111); s = b[STAND]
for y in (13, 14, 16, 17, 18, 19, 20): s = at(s, y, 7, 'krryrbk')
s = at(s, 15, 7, 'kyybyyk'); s = rows(s, {21: '..kkyyryyryyryyrykkkbkk.'})
t = b[STRIKE]
for y in (13, 14, 16, 17, 18, 19, 20): t = at(t, y, 7, 'krryrbk')
NEW[111] = [s, cols(s, b[WIND], range(0, 5), 16, 24, dx=1), cols(t, b[ADV], range(0, 5), 16, 24, dx=-1), t,
            cols(t, b[FOLLOW], range(0, 5), 16, 24, dx=-1), crouch(s, 17)]

# ---- 101 Hierophant (native: stand, wind, strike): the approved round orb held in both hands, the shaded robe below
b = B(101); o = old(101)
def hiero(top): return rows(top[:16] + b[STAND][16:], {22: b[WIND][22], 23: b[WIND][23]})
NEW[101] = [hiero(o[0]), hiero(o[2]), hiero(o[1]), hiero(o[1]), hiero(o[1]), hiero(o[0])]

# ---- 100 Archsage (native): no bare stump of an arm on the cape
b = B(100); s, w = b[STAND], b[WIND]
s = rows(s, {9: '....kppnkuunnn' + s[9][14:], 10: '....kppnkuunnn' + s[10][14:], 11: '...kkpppnkunnn' + s[11][14:],
             12: '...kkmppnkunnn' + s[12][14:], 13: '...kkppnkddrddd' + s[13][15:], 14: '..kkpppnkuunnnyn' + s[14][16:],
             22: b[ADV][22], 23: b[ADV][23]})
w = rows(w, {9: '..kkpnkuunnn' + w[9][12:], 10: '..kkpnkuunnn' + w[10][12:], 11: '.kkppnkuunnn' + w[11][12:],
             12: '.kkpmnkuunnnnkn' + w[12][15:], 13: '..kkppnkddrddkkkk', 14: '.kkpppnkuunnnynkk'})
NEW[100] = [s, w, b[ADV], b[ADV], b[ADV], b[RECOV]]

# ---- 123 Moon Lord (native): the violet cloak of the approved concept C instead of grey scraps; walk to match
b = B(123); o = old(123)
body = cols(b[ADV], b[ADV], range(2, 19), 0, 23, dx=-1)
def moon(k): return cols(body, o[k], range(24), 15, 24)
eyes = lambda f, c: at(f, 6, 10, c + 'k' + c)
m0, m1, m2 = eyes(moon(0), 'c'), eyes(moon(2), 'c'), moon(1)
NEW[123] = [m0, m1, m2, m2, m2, m0]
w = W(123); ow = old(123, 'small')[0]
W123 = [cols(cols(f, ow, range(5, 12), 0, 7), ow, range(12, 14), 0, 4) for f in w]

# ---- 94 Star Ranger (native): a whole star in the hand
b = B(94); o = old(94)
NEW[94] = [cols(b[STAND], o[0], range(0, 13), 14, 24)] + b[1:]

# ---- 92 High King (native): straight sceptre, raised one pixel, the orb lit
b = B(92); s = b[STAND]
w = cols(s, s, range(0, 22), 18, 24, dy=-1)
w = [''.join({'u': 'c', 'n': 'u'}.get(c, c) if x >= 17 and y < 7 else c for x, c in enumerate(r)) for y, r in enumerate(w)]
w = at(at(at(at(w, 0, 17, 'w'), 2, 23, 'w'), 7, 23, 'w'), 3, 19, 'ww')
NEW[92] = [s, w] + b[2:]

# ---- 99 Dragon Lord: lance heads
b = B(99)
b[WIND] = at(b[WIND], 13, 19, 'llwwk')
for k in (ADV, STRIKE):
    b[k] = at(at(b[k], 11, 19, 'kkkkk'), 12, 18, 'llwwwk')
b[ADV] = at(b[ADV], 13, 6, 'k')
NEW[99] = b

# ---- 103 Seraph: the staff goes on through the hand
b = B(103)
for k in (STAND, WIND, RECOV): b[k] = at(at(at(b[k], 10, 19, 'bk'), 11, 19, 'bk'), 12, 18, 'ksk')
NEW[103] = b

# ---- 107 Herald: one straight staff, the hand on it
b = B(107); s = b[STAND]
for k in (ADV, FOLLOW):
    b[k] = cols(b[k], s, range(9, 15), 16, 24, dx=1); b[k] = at(at(b[k], 11, 23, 'k'), 12, 23, 'k')
b[STRIKE] = cols(b[STRIKE], b[STRIKE], range(0, 6), 18, 24, dx=-1)
b[STRIKE] = cols(b[STRIKE], s, range(9, 15), 15, 24)
b[WIND] = cols(b[WIND], b[WIND], range(7, 10), 17, 24, dx=1)
NEW[107] = b

# ---- 105 Death Knight: the gold hem in every pose, no stray pixel under the horse
b = B(105)
for k in (ADV, STRIKE, FOLLOW): b[k] = at(b[k], 22, 11, '..')
for k in range(6):
    for y in range(14, 18):                              # the trapper's hem: broken grey-gold bits -> one gold band
        if 'lyddlddk' in b[k][y]: b[k][y] = b[k][y].replace('lyddlddk', 'yyyyyyyk').replace('lklyyyy', 'lyyyyyy').replace('klkyyyy', 'klyyyyy')
b[RECOV] = at(b[RECOV], 16, 4, 'klyyyyyyyyyk')
NEW[105] = b

# ---- 106 Lich: one straight staff (it bent at the hip)
b = B(106)
for k in (WIND, RECOV): b[k] = cols(b[k], b[k], range(0, 7), 9, 16, dx=1)
for k in (STAND, WIND, RECOV):
    for y in range(11, 15):
        if b[k][y][13:] in ('kbk', ): b[k][y] = b[k][y][:11] + 'kkbkk'
NEW[106] = b

# ---- 97 Bastion: the shield stops under the chin (it covered the face with gold)
b = B(97)
b[STAND] = cols(b[STAND], b[ADV], range(8, 12), 0, 13)
b[WIND] = cols(cols(b[WIND], b[ADV], range(8, 10), 0, 12, dx=-1), b[ADV], range(10, 12), 0, 13)
NEW[97] = b

# ---- 91 Sword Saint: stray pixels by the boot
b = B(91)
for k in (STAND, WIND, ADV, RECOV): b[k] = at(b[k], 22, 19, '.')
NEW[91] = b

# ---- 109 Valkyrie: redrawn. The dragon had lost its head: the head of the ancestor boss 59 (crest, red eye, jaw) is
# back pixel for pixel, a brown membrane wing with white bones, a tail, two clawed legs; the rider's head is unchanged.
RIDER = ['........................', '.......kk..kk...........', '.......kwkkwk...........', '.......klwwlk...........',
         '......kkklllklwkkkk.....', '......kkdlksklkwckkkk...', '......kkysskkkdkuclkkk..', '......kkykcckkdcdkkldk..',
         '......kkykuckkkdlkrkllk.', '......kkykunkkdllwllwlk.', '......kkdknukdlldddkkkk.', '......kybkllklwlukkkkkk.']
WING_UP = ['...kkk.', '..kwwk.', '.kwblwk', 'kwbblwk', 'kbblbwk', 'klbbblk', 'kblbblk', '.kkblbk', '..kblbk', '..kkbdk', '...kldk', '...kkld']
WING_BACK = ['.......'] * 4 + ['.kkk...', 'kwwlkk.', 'kbbwwlk', 'kblbblk', '.kbblbk', '.kklbbk', '...kbdk', '...kkld']
BODY = ['.....kkklldddwlkkkkkkkkk', '...kkklldwlldddwldkk....', 'kkkdklldwlddkddlwlldk...', 'kldkddldddkkkkkkdlldk...',
        'klllddkklldk...kkkldk...', '.kkkkk.kkludk....kkwkwk.', '.........kkudkk...kkkkk.', '........kwkwkwk.........', '........kkkkkkk.........']
WING_DN = ['.....kkkkwlk', '...kkwwlblk.', '..kwlbbblbk.', '.kwlbblbbk..', 'kwlbblbbk...', 'klbbkklk....', 'klbk..kk....', 'klk.........', 'kk..........']
def valk(wing, tip, down=False):
    f = [fit(r) for r in RIDER]
    if wing: f = [g + r[7:] if y != 4 else g + r[7:] for y, (g, r) in enumerate(zip(wing, f))]
    butt = tip - 17                                       # an 18 px pike: gold butt, ash shaft, steel head
    p = ['.'] * 24
    for x in range(24):
        if butt <= x <= tip: p[x] = 'y' if x == butt else 'w' if x > tip - 2 else 'l' if x == tip - 2 else 'b'
        elif x in (butt - 1, tip + 1): p[x] = 'k'
    p[11] = p[12] = 's'
    body = [fit(r) for r in BODY]
    body[0] = body[0][:tip + 1].ljust(24, '.')            # the pike's lower outline ends with the pike
    if down: body = [''.join(a if a != '.' else c for a, c in zip(fit(d), r)) for d, r in zip(WING_DN, body)]
    return f + [''.join(p)] + body + ['.' * 24] * 2
NEW[109] = [valk(WING_UP, 20), valk(WING_BACK, 18), valk(WING_UP, 21), valk(None, 22, True), valk(None, 21, True), valk(WING_BACK, 20)]

# ---- 122 Drake: redrawn (the gold crest and beak read as a parrot): long snout, swept horns, S-neck, spade tail
D1 = ['.kkkkk..........', 'kwssbbk..kkk....', 'kbbsbsbkkyykk...', '.kbbsbsbkkyrrkk.', '..kkbbsbbkrrwkrk', '....kbbsbkrrrrrk',
      '.....krbkkrrkkkk', '.kk..krrkrrkyyk.', 'krrk.krrrrrykkk.', '.krk.krrrrryyk..', '.krrkrrbrrryyk..', '..krrrrkbrryk...',
      '...kkbbkkrrkk...', '.....kk.krkyyk..', '........kykyyk..', '.........kkkk...']
_W = ['kk.......', 'kwkkkk...', 'kswwsskkk', '.kbsbbssk', '.kbbsbbsk', '..kbkbbsk', '..kk.kbbk', '.kk..kkrr']
D1 = [w + r[9:] for w, r in zip(_W, D1)] + D1[8:]
D2 = ['................', '.........kkk....', '........kyykk...', '.........kyrrkk.', '....kkkkkkrrwkrk', '...kwwsrrkrrrrrk',
      '..kwsbbsrkrrkkkk', '.kwbsbbskrrkyyk.', 'kwbbsbsbkrrykkk.', 'kbsbksbkrrryyk..', 'ksbk.kskrrryyk..', 'kbk..krkbrryk...',
      '.k.kkrrkrrkk....', '.krrrrkkkryyk...', '..kkkk...kkkk...', '................']
D3 = D1[:3] + [w + r for w, r in zip(_W[3:], ('yrrrkk.', 'krwkrrk', 'krrrwkk', 'rrkkyyw', 'rrrkkyk'))] + ['krrk.krrrrkrrwk.', '.krk.krrrrykkkk.'] + D1[10:]
D122 = [[fit(r, 16) for r in f] for f in (D1, D2, D3)]

# ---- 108 Ash Wyrm: the flame of the advance is one tongue, not loose pieces
b = B(108)
b[ADV] = cols(b[ADV], b[STAND], range(3, 14), 19, 24, dx=1)
b[ADV] = at(at(at(b[ADV], 7, 19, 'yyrkk'), 8, 18, 'kyywyrk'[:6]), 9, 18, 'kryrkk')
b[ADV] = at(b[ADV], 2, 23, '.')
NEW[108] = b

for c, fs in NEW.items():
    assert len(fs) == 6
    MOT[str(c)]['battle'] = [num([fit(r, len(f[0])) for r in f]) for f in fs]
MOT['123']['walk'] = [num(f) for f in W123]
ART['122']['small'] = [num(D122[0]), num(D122[1])]; ART['122']['battle'][:2] = [num(D122[0]), num(D122[2])]
CHANGED = sorted(NEW) + [122]
NATIVE = {92: (0, 3, 1), 94: (0, 3, 1), 100: (0, 3, 1), 101: (0, 3, 1), 123: (0, 3, 1)}   # the ROM shows only these poses
ANCESTOR = {91: 7, 92: 8, 93: 16, 94: 9, 95: 16, 97: 19, 98: 22, 99: 23, 100: 27, 101: 28, 103: 32, 105: 38, 106: 54, 107: 52,
            108: 23, 109: 23, 111: 46, 122: 81, 123: 49}

def frames(c, mot, art):
    """the frames the player sees: walk + battle poses"""
    m = mot.get(str(c)); a = art[str(c)]
    if m: return m['walk'] + [m['battle'][k] for k in NATIVE.get(c, range(6))]
    return a['small'] + a['battle'][:2]

def sheet(classes, out, z=6):
    import orig
    from pixelart import RGB0
    from PIL import Image, ImageDraw, ImageFont
    font = ImageFont.load_default(18); strips = []
    for c in classes:
        for label, fs in (('orig %d' % ANCESTOR[c], orig.frames(orig.tiles(ANCESTOR[c]))), ('%d old' % c, frames(c, MOT0, ART0)),
                          ('%d NEW' % c, frames(c, MOT, ART))):
            im = Image.new('RGB', (90 + 6 * 24 * z + 2 * 16 * z + 64, max(map(len, fs)) * z + 10), (96, 128, 84))
            ImageDraw.Draw(im).text((4, 4), label, font=font, fill='white'); x = 90
            for f in fs:
                for j, r in enumerate(f):
                    for i, v in enumerate(r):
                        if v: im.paste(RGB0[v], (x + i * z, 5 + j * z, x + i * z + z, 5 + j * z + z))
                x += len(f[0]) * z + 8
            strips.append(im)
    big = Image.new('RGB', (strips[0].width, sum(s.height for s in strips))); y = 0
    for s in strips: big.paste(s, (0, y)); y += s.height
    big.save(out)

def dump(data, path, sep, nl='\n'):
    body = ',\n'.join('"%s":%s%s' % (k, sep, json.dumps(v, separators=(',', ':'))) for k, v in data.items())
    open(path, 'w', encoding='utf-8', newline=nl).write('{\n' + body + '\n}\n')

if __name__ == '__main__':
    if '--embed' in sys.argv:
        if MOT0['109'] == MOT['109']: raise SystemExit('already embedded')
        dump(MOT, 'saga/hero_motion.json', '', '\r\n'); dump(ART, 'saga/hero_art.json', ' ')
    for n, i in enumerate(range(0, len(CHANGED), 4), 1): sheet(CHANGED[i:i + 4], HERE + '/polish22_%d.png' % n)
