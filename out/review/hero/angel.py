"""2026-12-22, Seraph 103 drawn anew (user: "перерисуй полностью, она сейчас никакая").
Head = ancestor 32 pixel for pixel. A winged guardian: two raised wings with spread flight feathers, gold cuirass and pauldrons,
long white gown to the ground, a gold trident that catches fire in the attack."""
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
FAR = ['...k', '..kwk', '.kwwk', '.kwkk', 'kwwwk', 'kwwkk', 'kwwlk', 'klwkk', 'klclk', 'kckk.', 'kkk..']
BODY = ['..kkkbbkkk..', '.kyykwwkyyk.', 'kywyykkyyybk', 'kyybkywykybk', '.kkkyywybkk.', '.kwkbyybkk..', '.ksskyykk...', '..kkywyyk...', '..kwwyblck..', '..kwwyblck..',
        '.kwwwybwlck.', '.kwwlybwlck.', '.kwwcybwwck.', 'kwwwcybwwlck', 'kwwlcybwwlck', 'kyyyyyyyyybk', '.kkkkkkkkkk.']
ARM = ['kkkk..', 'wwwkkk', 'clwyss', 'kkkyss', '..kkkk']
def trident(n, c='y'): return [r.replace('y', c) for r in ('.k.k.k.', 'kykykyk', 'kykykyk', 'kykykyk', 'kyyyyyk', '.kkykk.', '..kbk..')] + ['..kbk..'] * n + ['..kyk..', '..kkk..']
def level(g): return [''.join(r[x] for r in reversed(g)) for x in range(len(g[0]))]                      # the same trident, tines to the right
SHADOW = ['dddddddddd']
def pose(dx, wing, wy, spear, *arms): return lay(24, 24, (SHADOW, 6 + dx, 23), (wing, 0, wy), (FAR, 14 + dx, 1), (BODY, 5 + dx, 7), (HEAD, 6 + dx, 0), spear, *arms)
lit = trident(14); lit[1] = 'kwkwkwk'; lit[2] = 'kwkwkwk'; lit[3] = 'kykwkyk'
stand = pose(0, WING, 0, (trident(14), 17, 0), (ARM, 14, 9))
wind = pose(0, WUP, 0, (lit, 17, 0), (ARM, 14, 8))
strike = pose(-1, WBACK, 4, (level(trident(10, 'w')), 5, 7), ([BODY[2]], 4, 9), (['kkkk..', 'wwkk..', 'lwyssb', 'kkkssk', '..kkkk'], 13, 8), (['ss'], 7, 10))
follow = pose(-1, WING, 1, (level(trident(10)), 5, 7), ([BODY[2]], 4, 9), (['kkkk..', 'wwkk..', 'lwyssb', 'kkkssk', '..kkkk'], 13, 8), (['ss'], 7, 10))
low = pose(0, WBACK, 3, (trident(14), 17, 0), (ARM, 14, 9))
beat = pose(0, WBACK, 3, (lit, 17, 0), (ARM, 14, 8))
BATTLE = [stand, wind, beat, strike, follow, low]
B16 = ['kykwwkyk', 'kykyykyk', '.kkywykk', '.kwyybk.', '.kwwyck.', '.kwwylck', 'kwwlywck', 'kwwlywlk', 'kyyyyybk', '.kkkkkk.']
T16 = ['ykyky', 'ykyky', 'yyyyy', 'kkykk', '.kbk.', '.kbk.', '.kbk.', '.kbk.', '.kbk.', '.kbk.', '.kbk.', '.kbk.', '.kbk.', '.kyk.', '.kkk.']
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
