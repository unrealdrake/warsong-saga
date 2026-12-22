"""2026-12-22, Seraph 103 drawn anew (user: "перерисуй полностью, она сейчас никакая").
Head = ancestor 32 pixel for pixel. A winged guardian: two raised wings with spread flight feathers, gold cuirass and pauldrons,
long white gown to the ground, a long spear whose blade catches fire in the attack."""
import sys, os
sys.path.insert(0, os.path.abspath(__file__ + '/../../spr'))
import orig
from ranger import lay, L
o = [''.join(L[int(v)] for v in r) for r in orig.frames(orig.tiles(32))[0]]
HEAD = ['...kkkk...'] + [o[0][2:11], o[1][2:12], o[2][2:12], o[3][2:12], o[4][2:11], o[5][2:11]]
# near wing, tips to the left; the bone runs along the top right edge down to the shoulder
WING = ['.kkkk.....', 'kwwwwkk...', '.kkllwwk..', 'kkkkkwwwk.', 'kwwwwkwwwk', '.kkllwkwwk', 'kkkkkwklwk', 'kwwwwkwklk', '.kkllwkwkk', '...kkckwlk', '..kwwkkcck', '...kklwkck', '.....kkkk.']
WUP = ['kkkk......', 'kwwwkkk...', '.kklwwwkk.', 'kkkkkwwwwk', 'kwwwwkwwwk', '.kkllwkwwk', 'kkkkkwklwk', 'kwwwwkwklk', '.kkllwkwkk', '..kkkckwlk', '..kwwkkcck', '...kklwkck', '.....kkkk.']
WBACK = ['.kkkkk....', 'kwwwwwkkk.', '.kkkllwwwk', 'kkkkkkkwwk', 'kwwwwwwkwk', '.kkkllwwkk', '..kkkkkwlk', '..kwwwwkck', '...kkllwkk', '.....kkkk.']
FAR = ['...k', '..klk', '.kllk', '.klkk', 'klldk', 'kldkk', 'klldk', 'kldkk', 'kldk', 'kkkk.', 'kkk..']   # the far wing lies in shade, so the blade stands out
BODY = ['..kkkbbkkk..', '.kyykwwkyyk.', 'kywyykkyyybk', 'kyybkywykybk', 'kwwkyywybkk.', 'klwkbyybkk..', 'kyykkyykk...', 'ksskywyyk...', '.kkkwyblck..', '..kwwyblck..',
        '.kwwwybwlck.', '.kwwlybwlck.', '.kwwcybwwck.', 'kwwwcybwwlck', 'kwwlcybwwlck', 'kyyyyyyyyybk', '.kkkkkkkkkk.']
FREE = BODY[:4] + ['..kkyywybkk.', '...kbyybkk..', '...kkyykk...', '..kkywyyk...', '..kwwyblck..'] + BODY[9:]       # both hands are on the spear
ARM = ['kkkk..', 'wwwkkk', 'clwyss', 'kkkyss', '..kkkk']
def spear(n, a='w', m='w', z='c'):
    """a long spear: broad leaf blade, gold guard, wooden shaft, gold butt (user: the trident read as a fork)"""
    w = '.k%s%s%sk.' % (a, m, z); return ['...k...', '..k%sk..' % m, w, w, w, w, '..k%sk..' % m, 'kyyyyyk', '.kkykk.'] + ['..kbk..'] * n + ['..kyk..', '..kkk..']
def level(g): return [''.join(r[x] for r in reversed(g)) for x in range(len(g[0]))]                      # the same trident, tines to the right
SHADOW = ['dddddddddd']
def pose(dx, wing, wy, arm, *arms, body=BODY): return lay(24, 24, (SHADOW, 6 + dx, 23), (wing, 0, wy), (FAR, 14 + dx, 1), (body, 5 + dx, 7), (HEAD, 6 + dx, 0), arm, *arms)
rest, fire = spear(12), spear(12, 'y', 'w', 'y')                                                        # steel at rest, burning in the attack
def thrust(wing, wy, *c): return pose(-2, wing, wy, (level(spear(9, *c)), 4, 7), ([BODY[2]], 3, 9), (['kkkk.', 'wwkk.', 'lwyss', 'kkkss', '..kkk'], 11, 8), (['ss'], 5, 10), body=FREE)
stand = pose(0, WING, 0, (rest, 17, 0), (ARM, 14, 9))
wind = pose(0, WUP, 0, (fire, 17, 0), (ARM, 14, 8))
beat = pose(0, WBACK, 3, (fire, 17, 0), (ARM, 14, 8))
strike = thrust(WBACK, 4, 'y', 'w', 'y')
follow = thrust(WING, 1)
low = pose(0, WBACK, 3, (rest, 17, 0), (ARM, 14, 9))
BATTLE = [stand, wind, beat, strike, follow, low]
B16 = ['kykwwkyk', 'kykyykyk', '.kkywykk', '.kwyybk.', '.kwwyck.', '.kwwylck', 'kwwlywck', 'kwwlywlk', 'kyyyyybk', '.kkkkkk.']
T16 = ['..k..', '.kwk.', '.kwk.', '.kwk.', '.kck.', 'yyyyy', 'kkykk'] + ['.kbk.'] * 6 + ['.kyk.', '.kkk.']
W16 = ['kk..', 'wwk.', 'kwwk', 'wkwk', 'wwkk', 'kwwk', 'wkwk', 'wwkk', 'kwck', '.kkk']
V16 = ['....', 'kk..', 'wwk.', 'kwwk', 'wkwk', 'wwkk', 'kwwk', 'wkwk', 'wwkk', 'kwck', '.kkk']
def step(w, y): return lay(16, 16, (w, 0, 1), (B16, 3, 6), (HEAD[1:], 1, 0), (T16, 11, y), (['kkkk', 'wwss', 'kkss'], 9, 7 + y))
WALK = [step(W16, 0), step(V16, 1)]
ALL = [stand, wind, beat, strike, follow, low] + WALK
if __name__ == '__main__':
    from pixelart import RGB0
    from PIL import Image
    fs = globals().get('ALL') or [stand]; z = 12 if len(fs) > 2 else 20
    im = Image.new('RGB', (sum(len(f[0]) + 1 for f in fs) * z + 30 * 2, 25 * z), (96, 128, 84)); X = 6
    for f, q in [(f, z) for f in fs] + [(fs[0], 2)]:
        for y, r in enumerate(f):
            for x, c in enumerate(r):
                if c != '.': im.paste(RGB0[L.index(c)], (X + x*q, 6 + y*q, X + x*q + q, 6 + y*q + q))
        X += (len(f[0]) + 1) * q
    im.save(sys.argv[1])
