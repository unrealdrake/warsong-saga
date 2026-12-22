"""2026-12-22, Star Ranger 94 drawn anew (user: "фигня, вообще перерисуй его").
Head = ancestor 9 pixel for pixel. The cloak is built as the game builds cloth (classes 7, 27, 50, 53): a black mass, a few lit folds
hanging from the shoulders, the red lining on the far side. A red scarf, a clean five-pointed burning star in the hand."""
import sys, os
sys.path.insert(0, os.path.abspath(__file__ + '/../../spr'))
import orig
L = '.ldsbcuyrgGmpnkw'
o9 = [[''.join(L[int(v)] for v in r) for r in f] for f in orig.frames(orig.tiles(9))]
def lay(w, h, *parts):
    """parts: (rows, x, y), the later over the earlier; '.' is clear, '_' erases"""
    g = [['.'] * w for _ in range(h)]
    for rows, x, y in parts:
        for j, r in enumerate(rows):
            for i, c in enumerate(r):
                if c != '.' and 0 <= x + i < w and 0 <= y + j < h: g[y + j][x + i] = '.' if c == '_' else c
    return [''.join(r) for r in g]
HEAD = o9[0][:5] + ['.kkkkbksykkk']                                      # bandana, shaded eyes, face
NECK = ['kkkbbrbkk']
# scarf with its tail in one piece, x from 0: the tail hangs (stand), lifts (wind-up), streams (throw)
SCARF = {'hang': ['......krrrrrrrk', '.kkkkkrrbbryrrbk', 'krrrrrrkkkbbrbk.', 'krbbbbkk..kkkk..', 'kbbkkk..........', '.kk.............'],
         'lift': ['kkkk..krrrrrrrk', 'krrrkkrrbbryrrbk', '.kbrrrrkkkbbrbk.', '..kkbbkk..kkkk..', '....kk..........'],
         'fly': ['kkkkkkrrrrrrrrk', 'rrrrrrrrbbryrrbk', 'kbbrrrbkkkbbrbk.', '.kkkkkkk..kkkk..']}
CLOAK = ['..kunnkkkknnk.', '.kuunkknkknnk.', '.kunnkknkkunk.', '.kunkkunkkunk.', '.kunkkunkkunk.', '.kunkkunkkurk.', '.kunkkunnkurk.', 'kuunkkunnkunrk',
         'kunnkuunnkunrk', 'kunnkunnnkunrk', 'kunnnunnnnunrk', 'kunnnunnnnunrk', 'knnnnnnnnnnnbk', '.kkkkkkkkkkkk.']                # the gaps close above the hem: one cloth
STAR = ['...k...', '..kyk..', 'kkywykk', 'kyywyyk', '.kyyyk.', 'kyrkryk', 'krk.krk', '.k...k.']
BLAZE = ['....k....', '...kyk...', '...kyk...', 'kkkywykkk', 'ryywwwyyr', 'kryywyyrk', '.kryyyrk.', '.kyyryyk.', 'kyrk.kryk', 'krk...krk', '.k.....k.']
ARM = ['kkkk...', 'uunkkk.', 'nnnysk.', 'kkkysk.', '..kkk..']                    # forearm, gold bracer, hand under the star
UP = ['.kssk', '.kssk', '.kyyk', 'kuunk', 'kunk.', 'nkk..']
OUT = ['kkkkkkk...', 'uuuuunyssk', 'nnnnnnysk.', 'kkkkkkkk..']
def body(dx, scarf, *more): return lay(24, 24, (CLOAK, 4 + dx, 10), (SCARF[scarf], dx, 7), (NECK, 6 + dx, 6), (HEAD, 4 + dx, 0), *more)
stand = body(0, 'hang', (ARM, 15, 9), (STAR, 16, 3), (['ss'], 18, 11))
wind = body(-1, 'lift', (BLAZE, 15, 0), (UP, 15, 8))
strike = body(1, 'fly', (OUT, 14, 10))
BATTLE = [stand, wind, strike, strike, strike, stand]
C16 = ['krrrrrrrryrk', 'kbkkunkkbbkk', '.kkunkkknnk.', '.kunnkukunk.', '.kunkkunkurk', '.kunkkunkurk', '.kunnkunnurk', '.knnnnnnnnbk', '..kkkkkkkkk.']
S16 = ['..k..', '.kyk.', 'kywyk', 'kyyyk', 'kryrk', '.k.k.']
def step(i): return lay(16, 16, (C16, 0, 7), (o9[0][:6], 0, 0), (['bbrb'], 6, 6), (['kssk', 'nkkk'], 11, 10 + i), (S16, 11, 4 + i))
WALK = [step(0), step(1)]
if __name__ == '__main__':
    from pixelart import RGB0
    from PIL import Image
    z = 12; im = Image.new('RGB', (3 * 25 * z + 2 * 17 * z, 25 * z), (96, 128, 84)); X = 6
    for f in (stand, wind, strike, *WALK):
        for y, r in enumerate(f):
            for x, c in enumerate(r):
                if c != '.': im.paste(RGB0[L.index(c)], (X + x*z, 6 + y*z, X + x*z + z, 6 + y*z + z))
        X += (len(f[0]) + 1) * z
    im.save(sys.argv[1])
