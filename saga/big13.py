import os
"""24x24 combat frames of the riders, drawn like their map figures (2026-12-09): side-on horse, own weapon per class."""
import sys; pass
from sprites6 import M


E = '.' * 24
HORSE = [E]*4 + [
 '................k..k....',
 '...............kNkkNk...',
 '...............kNNNNk...',
 '..............kMNNNNNk..',
 '..............kMNNkNNNk.',
 '.............kMMNNNNNNNk',
 '.............kMNNNNNNnnk',
 '............kMMNNNk.kkk.',
 '...kkkkkkkkkMMNNNk......',
 '..kMNNNNNNNNNNNNNk......',
 '.kMkNNNNNNNNNNNNNk......',
 'kMkkNNNNNNNNNNNNNk......',
 'kMk.kNnNNNNNNNNnNk......',
 'kk..kNNNkkkkkkNNNk......',
 '....kNNkk....kNNkk......',
 '....kNkNk....kNkNk......',
 '....kNkNk....kNkNk......',
 '....kNkNk....kNkNk......',
 '....kNkNk....kNkNk......',
 '....kkkkk....kkkkk......']
STRIDE = {18: '...kNNk.k....kNNk.k.....', 19: '..kNNk..kNk..kNk..kNk...', 20: '..kNk....kNk.kNk...kNk..',
          21: '.kNk.....kNkkNk.....kNk.', 22: '.kNk......kNkNk......kNk', 23: '.kkk......kkkkk......kkk'}
CAPA = {13: '..kMNkCCCCCCCCCCCNk.....', 14: '.kMkCCCCCCXCCCCCCNk.....', 15: 'kMkkCCCCCXXXCCCCCNk.....',
        16: 'kMk.kCCCCCXCCCCCCk......', 17: 'kk..kCCCCCCCCCCCCk......'}
BONE = {13: '..kdwkwkwkwkwkwkwk......', 14: '.kdkkwkwkwkwkwkwwk......', 15: 'kdkkwwwwwwwwwwwwwk......',
        16: 'kdk.kwkkkkkkkkkwwk......', 8: '..............kdwwkwwrk.', 9: '.............kddwwwwwwwk',
        10: '.............kdwwwkwkwwk', 5: '...............kwkkwk...', 6: '...............kwwwwk...', 7: '..............kdwwwwwk..'}
SPIKE = {3: '................l..l....', 4: '...............klkklk...', 6: '...............kllllk...', 13: '..klNlNlNlNlNlNlNk......'}
# riders: weapon raised (stand) and swung forward (strike)
RIDER = {
'sword': ([
 '..kk....................', '..kWk.....kkkk..........', '...kWk...kHHHHk.........', '....kWk.kHHHHHHk........',
 '.....kWkkHkkkkHk........', '......kWkHksskk.........', '.......kyksssk..........', '......ksskkkk...........',
 '.......kAAkTTTk.........', '......kAAAkTTTTk........', '......kAyAkTTTTk........', '......kAAAkTTTk.........',
 '.......kAkkTTbk.........', '..........kbbbk.........', '..........kbbk..........', '..........kbbk..........',
 '..........kbk...........', '..........kkk...........'], [
 '........................', '..........kkkk..........', '.........kHHHHk.........', '........kHHHHHHk........',
 '........kHkkkkHk........', '........kHksskk.........', '.........ksssk...kkkkkkk', '.......kkkkkkkkkkWWWWWWk',
 '.......kAAkTTsskyykkkkk.', '......kAAAkTTTkkk.......', '......kAyAkTTTTk........', '......kAAAkTTTk.........',
 '.......kAkkTTbk.........', '..........kbbbk.........', '..........kbbk..........', '..........kbbk..........',
 '..........kbk...........', '..........kkk...........']),
'lance': ([
 '.kk.....................', 'kWWk.....kkkk...........', 'kWWkrr..kHHHHk..........', '.kWkrrrkHHHHHHk.........',
 '.klk...kHkkkkHk.........', '.klk...kHksskk..........', '.klk....ksssk...........', '.kskk.kkkkkk............',
 '.klkkAAkTTTk............', '.klkAAAkTTTTk...........', '.klkAyAkTTTTk...........', '.klkAAAkTTTk............',
 '.klkkAkkTTbk............', '.klk...kbbbk............', '.klk...kbbk.............', '.kkk...kbbk.............',
 '.......kbk..............', '.......kkk..............'], [
 '........................', '.........kkkk...........', '........kHHHHk..........', '.......kHHHHHHk.........',
 '.......kHkkkkHk.........', '.......kHksskk..........', '........ksssk...........', '.......kkkkkk...........',
 '.....kAAkTTTkkkkkkkkkkkk', '....kAAAkTTsslllllllWWWk', '....kAyAkTTTkkkkkkkkkkkk', '....kAAAkTTTk...........',
 '.....kAkkTTbk...........', '.......kbbbk............', '.......kbbk.............', '.......kbbk.............',
 '.......kbk..............', '.......kkk..............']),
'scythe': ([
 'kWWWWWk.................', '.kkkkWWk.................', '.....kbk..kkkk...........', '.....kbk.kHHHHk..........',
 '.....kbkkHkrkrHk.........', '.....kbk.kHHHHk..........', '.....kbk..kkkk...........', '....kssk.kkkkk...........',
 '.....kbkAAkTTTk..........', '.....kbkAAAkTTTk.........', '.....kbkAyAkTTTk.........', '.....kbkAAAkTTk..........',
 '.....kbk.kkTTbk..........', '.....kbk...kbbk..........', '.....kbk...kbbk..........', '.....kkk...kbk...........',
 '...........kbk...........', '...........kkk...........'], [
 '........................', '..........kkkk...........', '.........kHHHHk..........', '........kHkrkrHk.........',
 '.........kHHHHk.......kk.', '..........kkkk.......kWWk', '.........kkkkk......kWWk.', '........kAAkTTk....kWk...',
 '.......kAAAkTTsskkkbk....', '.......kAyAkTTTkbbbk.....', '.......kAAAkTTkkkkk......', '........kkkTTbk..........',
 '...........kbbk..........', '...........kbbk..........', '...........kbk...........', '...........kkk...........',
 E, E]),
'axe': ([
 '.kkkk...................', 'kllllk..................', 'kllwlkk..................'[:24], '.kllkbk..kkkk............',
 '..kkkbk.kHHHHk...........', '.....kbkHkkkkHk..........', '.....kbkHksskk...........', '.....kssksssk............',
 '......kAAkTTTk...........', '.....kAAAkTTTTk..........', '.....kAyAkTTTTk..........', '.....kAAAkTTTk...........',
 '......kAkkTTbk...........', '.........kbbbk...........', '.........kbbk............', '.........kbbk............',
 '.........kbk.............', '.........kkk.............'], [
 '........................', '..........kkkk...........', '.........kHHHHk..........', '........kHkkkkHk.........',
 '........kHksskk....kkkk..', '.........ksssk....kllllk.', '........kkkkkk...klwllk.', '.......kAAkTTTkkkkbkllk..',
 '......kAAAkTTsskbbbkkk...', '......kAyAkTTTkkkkk......', '......kAAAkTTTk..........', '.......kAkkTTbk..........',
 '..........kbbbk..........', '..........kbbk...........', '..........kbbk...........', '..........kbk............',
 '..........kkk............', E]),
}
HELM = {'helm': None, 'crown': ['.y.y.y', 'kyyyyk'], 'horns': ['w....w', 'lkkkkl'], 'crest': ['..kk..', '.kyyk.'], 'hood': None}
RC = {
 93:  ('lance', 'crest', [CAPA], dict(H='l', A='v', y='u', T='l', N='d', n='k', M='k', b='v', C='v', X='u', r='u', W='w')),
 95:  ('sword', 'crown', [], dict(H='y', A='y', y='r', T='y', N='b', n='k', M='k', b='r', W='w')),
 96:  ('sword', 'hood', [], dict(H='p', A='p', y='m', T='p', N='B', n='k', M='p', b='p', W='m')),
 105: ('scythe', 'horns', [BONE], dict(H='d', A='p', y='m', T='d', N='w', n='l', M='d', b='p', W='w')),
 115: ('axe', 'horns', [SPIKE], dict(H='d', A='r', y='l', T='d', N='d', n='k', M='k', b='r')),
 118: ('lance', 'helm', [CAPA], dict(H='w', A='w', y='r', T='l', N='w', n='l', M='l', b='v', C='w', X='r', r='r', W='w')),
}
def compose(horse, rider, m):
    out = []
    for y in range(24):
        a = horse[y]; b = rider[y] if y < len(rider) else E
        b = (b + E)[:24]
        mp = lambda c: c if c in '.ksw' and c not in m else m.get(c, c)
        out.append(''.join(mp(q) if q != '.' else mp(p) for p, q in zip(a, b)))
    return out
def frames(cid):
    rk, helm, parts, m = RC[cid]
    h = list(HORSE)
    for p in parts:
        for y, row in p.items(): h[y] = row
    stand, strike = RIDER[rk]
    hs = list(h)
    for y, row in STRIDE.items(): hs[y] = row
    f = [compose(h, stand, m), compose(h, strike, m), compose(hs, stand, m)]
    return f
def to_px(rows):
    assert len(rows) == 24 and all(len(r) == 24 for r in rows), [(i, len(r)) for i, r in enumerate(rows) if len(r) != 24]
    return [[M[c] for c in r] for r in rows]
def img(px, s):
    im = Image.new('RGB', (s, s), (72, 112, 56))
    for y, r in enumerate(px):
        for x, v in enumerate(r):
            if v: im.putpixel((x, y), tuple(RGB0[v]))
    return im
if __name__ == "__main__":
    from pixelart import RGB0; from PIL import Image
    sh = Image.new('RGB', (3*28+4, len(RC)*28+4), (72, 112, 56))
    for j, c in enumerate(RC):
        for i, f in enumerate(frames(c)): sh.paste(img(to_px(f), 24), (4+i*28, 4+j*28))
    sh.resize((sh.width*5, sh.height*5), Image.NEAREST).save(os.path.abspath(__file__ + '/../..').replace(os.sep, '/') + '/out/review/spr13/big13.png')
