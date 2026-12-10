"""Foot units, round 8 (2026-12-09): poses and proportions taken from Battle for Wesnoth units (GPL), redrawn by hand
in the originals' manner: figure fills the 16x16 frame, flat two-tone colours, visible faces, dense black lines.
The user approved Templar, Pikeman and Hierophant as the standard. Troops and big classes still come from sprites9."""
import sprites6 as S6, sprites9 as S9
S = {
# templar after the Wesnoth swordsman pose: kettle helm with nasal, face, mail, white surcoat with cross, heater shield, raised sword
'templar': '''
..kkkkkk....kkk.
.kwwlllldk..klk.
.klkkkkkkk.kkwk.
..kkskkssk.kwdk.
..kbsksssk.kwk..
..kkbsssbkkwdk..
.kdlkkkkkdkdk...
kwrwkllwlkyyk...
krrrkwrwlkdsk...
kwrwkrrrlkkk....
kwrwkwrwwlk.....
.kwkkwrwwlk.....
..kkkkyykkkk....
..kdlkkkkdlk....
.kdlkk..kkdlk...
.kkkk....kkkkk..
''',
# pikeman after the Wesnoth spearman: open sallet, beard, padded orange coat, pike held diagonally
'pikeman': '''
....krk.....kwk.
...kkrkk....kwk.
..kllllldk..kwk.
..klwllllk..klk.
..kkkkkkkk..kbk.
..kbskssk...kbk.
..kbssssk...kbk.
.kkkbsskkk.kkbk.
krrkllwwlkkrsbk.
krrkllwwlkrrkbk.
krrkdlllkkrkkbk.
kskkdllldkk.kbk.
.kkkyyyyykk.kbk.
..kbbkkbbk..kbk.
.kbbk..kbbk.kbk.
kkkkk..kkkkkkkk.
''',
# hierophant after the Wesnoth white mage: hooded, grey beard, white robe with gold trim, staff with a sun disc
'hierophant': '''
....kkkk....kkk.
...kwwwlk..kyyyk
..kwwllldk.kywyk
..kwkkkkdk..kyk.
..kwksksdk..kbk.
..kwkssssk..kbk.
.kwlkwwwlk..kbk.
kwlkkkwkkk.kssk.
kwlkyywwlkkwkbk.
kwlkwyywlkk.kbk.
.kkkwyywlk..kbk.
..kwlyylwk..kbk.
..kwlyylwlk.kbk.
.kwlwyylwlk.kbk.
.kwlwyylwwlkkbk.
.kkkkkkkkkkkkkk.
''',
}
ROBE = S['hierophant']
def remap(t, head={}, body={}, staff={}, rows={}):
    r = [x for x in t.split('\n') if x]
    out = []
    for y, line in enumerate(r):
        if y in rows: out.append(rows[y]); continue
        s = ''
        for x, c in enumerate(line):
            m = staff if x >= 11 else head if y <= 6 else body
            s += m.get(c, c)
        out.append(s)
    return '\n'.join(out)
D = {}
D[120] = S['templar']; D[117] = S['pikeman']; D[101] = ROBE
D[92] = '''
..y.y.y.....kkk.
..kyyyyyk...klk.
..kyyvyyk..kkwk.
..klskssk..kwdk.
..klsssslk.kwk..
..kwwwwwlkkwdk..
.kdlkwwwkdkdk...
kvyvkvvyvkyyk...
kyyykvyyvkdsk...
kvyvkvyyvkkk....
kvyvkvvyvvk.....
.kvkkvvyvvk.....
..kkkkyykkkk....
..kdlkkkkdlk....
.kdlkk..kkdlk...
.kkkk....kkkkk..
'''
D[109] = '''
w..kkkkk....kwk.
lwkwwllldk..kwk.
.kkllkkkkk..klk.
..kykskssk..kbk.
..kyksssk...kbk.
..kyyksssk..kbk.
.kyykkkkkk.kkbk.
kllkdwwlldkkssk.
klyylkwlldkwkbk.
kyyylkdwldk.kbk.
klyylkddddk.kbk.
.kllkkvvvvk.kbk.
..kkkvvvvvkkkbk.
..kdlkkkkdlkkbk.
.kdlkk..kkdlkbk.
.kkkk....kkkkkk.
'''
D[104] = '''
..kkkkkk....kkk.
.kdddddddk..klk.
.kdkkkkkkk.kkwk.
..kkrkkrkk.kwdk.
..kdllllldkkwk..
..kkdlllkkkwdk..
.kdlkkkkkdkdk...
kddkkppmpkyyk...
kdldkpmmpkdlk...
kddkkmmmpkkk....
kdkkppmppdk.....
.kkkkppmpdk.....
..kkkkddkkkk....
..kdlkkkkdlk....
.kdlkk..kkdlk...
.kkkk....kkkkk..
'''
D[97] = '''
..kkkkkk...kkk..
.kllllllk.kwllk.
.klkkkkkk.kwlllk
..klllllk..kwlk.
..kkdkdkk...kbk.
..kdllldk...kbk.
kkkkkkkkkk..kbk.
kvvvvkwwwlkkssk.
kvyvvklwwlkkkbk.
kyyyvkkkkkk.kbk.
kvyvvkwwwlk.kbk.
kvyvvkkkkkk.kbk.
kvvvvkdddk..kbk.
.kkkkdlkdlk.kbk.
..kdlkk.kdlkkbk.
..kkkk...kkkkkk.
'''
D[110] = '''
w..kkkkk...kkk..
lkkdllllk.kwllk.
.kdllllllkkwlllk
..kkkkkkk..kwlk.
..kbskskk...kbk.
..kbssssk...kbk.
..kbbbbbk...kbk.
kddkkbbkkkkkssk.
kdlykllwlkdk.bk.
kdyykllwlkk.kbk.
kdlykdlldk..kbk.
.kkkkyyyyk..kbk.
..kbbbkbbbk.kbk.
..kbbk.kbbk.kbk.
.kddk...kddkkbk.
.kkkk...kkkkkkk.
'''
D[91] = '''
...kkkkk...kwk..
..kdddddk..kwlk.
..kddddddk.kwlk.
..kdkskskk.kwlk.
..kdssssk..kwlk.
..kkbssbk..kwlk.
.kkrkkkkrkkyyyyk
krrrkwwlkrrkssk.
krrkkwwlkrrkbk..
kskkkwllkkrk....
.kk.kyyyyk.k....
...krrkrrk......
..krrk.krrk.....
..kdlk.kkdlk....
.kdlk...kkdlk...
.kkkk....kkkkk..
'''
D[94] = '''
...kkkkk....kk..
..kgggggk..kbk..
.kgggGGGGk.kwbk.
.kgkkskssk.kw.bk
.kGkssssk..kw.bk
..kGkbsk...kw.bk
.kGGkkkkkkkkw.bk
kGgkbbbbksskw.bk
kGgkbbybbkkkw.bk
kGkkbbybbk.kw.bk
.kkkbbybbk.kwbk.
..kkyyyyyk..kk..
..kbbkkbbk......
.kbbk..kbbk.....
kbbk....kbbk....
kkkk....kkkkk...
'''
D[119] = '''
...kkkkk.kkkkkkk
..kllllldklllllk
..klwllllklkbklk
..kkkkkkkkwkbkwk
..kdskssk..kbk..
..kdssssk..kbk..
..kkbssk..kkbk..
.kkgkkkkkkssbk..
kgGgkllwlkkkbk..
kgGgkllwlk.kbk..
kgGkkdlldk.kyk..
kskkkyyyyk.kbk..
.kk.kGGGGk.kkk..
..kbbkkbbk......
.kbbk..kbbk.....
kkkk...kkkkk....
'''
D[114] = remap(D[94], head={'g':'B','G':'B','s':'w','b':'d'}, body={'g':'B','G':'B','b':'w','y':'d','s':'w'},
               rows={3:'.kBkkwkwrk.kw.bk', 4:'.kBkwwwwk..kw.bk', 5:'..kBkwkwk..kw.bk',
                     8:'kBBkwkwkwkkkw.bk', 9:'kBkkkwwwkk.kw.bk', 10:'.kkkwkwkwk.kwbk.', 11:'..kkkwwwkk..kk..',
                     12:'..kwwkkwwk......', 13:'.kwwk..kwwk.....', 14:'kwwk....kwwk....'})
D[100] = '''
.....kk.....kkk.
....kvvk...kuwuk
.kkvvvvvvkk.kuk.
..kkkkkkkk..kbk.
...kksksk...kbk.
...kwssswk..kbk.
.kvkwwwwwk..kbk.
kvBkkwwwkk.kssk.
kvBkyvvvBkkvkbk.
kvBkvyvvBkk.kbk.
.kkkvyvvBk..kbk.
..kvBvyvBk..kbk.
..kvBvyvBvk.kbk.
.kvBvvyvBvk.kbk.
.kvBvvyvBvvkkbk.
.kkkkkkkkkkkkkk.
'''
D[111] = remap(ROBE, head={'w':'d','l':'k','s':'w'}, body={'w':'r','l':'b','y':'y'}, staff={'y':'r','w':'y'},
               rows={4:'..kdkrkrdk..kbk.', 6:'.kdkkwwwkk..kbk.'})
D[106] = remap(ROBE, head={'w':'p','l':'p','s':'w','d':'p'}, body={'w':'p','l':'k','y':'g'}, staff={'y':'g','w':'w'},
               rows={3:'..kpkwwwwk..kgk.', 4:'..kpwkwkwk..kbk.', 5:'..kpwwwwwk..kbk.', 6:'.kpmkwkwkk..kbk.'})
D[107] = remap(ROBE, head={'w':'p','l':'p','s':'w','d':'p'}, body={'w':'p','l':'k','y':'m'}, staff={'y':'m','w':'w'},
               rows={3:'..kpkwwwkk..kmk.', 4:'..kpwmwmwk..kbk.', 5:'..kpwwwwwk..kbk.', 6:'.kpmkwwwkk..kbk.'})
D[112] = remap(ROBE, head={'s':'w'}, body={'w':'G','l':'g','y':'l'}, staff={'y':'g','w':'G','b':'w'},
               rows={0:'..y.y.y.....kkk.', 1:'..kyyyyk...kgggk', 2:'..kwwwwlk..kgGgk', 3:'..kwkkwlk...kkk.',
                     4:'..kwgkwgk...kwk.', 5:'..kwwwwlk...kwk.', 6:'.kGkwkwkk...kwk.'})
D[103] = remap(ROBE, head={'w':'y','l':'y','d':'y'}, body={'y':'u'}, staff={'y':'w','w':'y'},
               rows={0:'..kyyyyk....kwk.', 1:'.k......k...kwk.', 2:'..kyyyyyk...kwk.', 3:'.ukyyyyyk...kyk.',
                     7:'uukkkwkkk..kssk.', 8:'kuukyywwlkkwkbk.'})
D[102] = '''
....kkkkk..w....
...kvvvvvkw.....
..kvvvvvvvk.....
..kkbskssk......
..kbbssssk......
...kbsssk.......
..kkkkkkkkk.....
.kuukuvukbbk....
kuvvkuvukbybkkkk
kuvkkuvukbbbbbbk
kskkkuvukbybkkkk
.kk.kyyykbbk....
..kvvkkvvkk.....
.kvvk..kvvk.....
.kbbk..kbbk.....
kkkk...kkkkk....
'''
_old102 = remap(ROBE, head={'w':'v','l':'v','d':'v'}, body={'w':'u','l':'v','y':'r'}, staff={'y':'y','w':'.', 'b':'y'},
               rows={0:'..kkkk..w.......', 1:'.kvvvvkw....kkk.', 2:'kvvvvvvk...kyyyk', 3:'.kkkbskk...kywyk',
                     4:'..kbsksk...kywyk', 5:'..kbsssk...kyyyk', 6:'.kukkssk.....k..'})

PIX = dict(S9.PIX)
PIX.update({cid: S6.frames_of(S6.F(s), cid) for cid, s in D.items()})


# 2026-12-09: a real guard frame like the original Lord's: the figure kneels behind its shield / weapon
KNEEL = ['..kLLkkLLLLk....',
         '.kLLk..kkLlk....',
         'kkkkk...kkkkk...']
def guard_pose(px):
    from collections import Counter
    c = Counter(v for r in px[13:16] for v in r if v not in (0, 14))
    top = [v for v, _ in c.most_common(2)] or [2]
    L, l = (top + top)[:2]
    out = [[0] * 16 for _ in range(16)]
    for y in range(0, 11): out[y + 2] = px[y][:]
    for i, row in enumerate(KNEEL):
        out[13 + i] = [{'.': 0, 'k': 14, 'L': L, 'l': l}[ch] for ch in row]
    out[12] = [v if v else (14 if out[13][x] else 0) for x, v in enumerate(out[12])]
    return out
ROBED = {100, 101, 103, 106, 107, 111, 112}             # robes look wrong kneeling: they keep the old guard frame
for _c in D:
    if _c in ROBED: continue
    PIX[_c][3] = guard_pose(PIX[_c][0])


# 2026-12-09: troops and the map figures of riders and beasts in the same style (drafts in out/review/spr11)
remap_ = remap
S10 = type('S10', (), {'remap': staticmethod(remap), 'ROBE': ROBE})
T = {}
T[113] = '''
................
...kkkk.........
..kgggGkk.......
.kgGgggGGkkkk...
.kgGkgggGkgggk..
kgGkbbkgkgkrkgk.
kgGkbbkkgggggGk.
kgkbbbbkkgkwkwk.
kGkbbdbkkkkkkk..
kgkkbbbkgGggkwk.
.kgGkkkgGkkkgkwk
..kgkbbkkk..kwk.
..kbbkkbbk......
.kgGk..kgGk.....
.kgk...kgGk.....
kwkwk..kwkwk....
'''
T[116] = S10.remap(S10.ROBE, head={'w':'v','l':'B','d':'B','s':'k'}, body={'w':'u','l':'v','y':'v'}, staff={'y':'l','w':'w','b':'l','s':'u'},
    rows={3:'..kvkkkkBk..klk.', 4:'..kvkrkrBk..klk.', 5:'..kvkkkkBk..klk.', 6:'.kvBkkkkkk..klk.',
          14:'..kvukvkuvkkklk.', 15:'...kk.kk.kk..kk.'})
T[122] = '''
kk..............
krk.....kkkk....
krrk...krrrrk...
krbrk.krrkwrkk..
krbbrkkrrrrrrrk.
krbbbrkkrrkkkkk.
kbrbbbrkyrk.....
.kbrbbkyyrrk.kk.
..kkbkyyyrrrkrk.
...kkyyyyrrkkk..
..krkyyyyrk.....
.krrkkyyrrk.....
krrk.krrkrrk....
kk..krrk.krrk...
....krk...krk...
...kwkw...kwkw..
'''

RIDER = '''
....kkk.........
...kHHHk...kwk..
...kHkkk..kwk...
...kkssk.kwk....
..kAAksskyk.....
.kAAAAkskk..kk..
.kAyAAkkk..kNNk.
.kAAAkTTk.kMNkNk
..kkkkTTkkMNNNNk
kkkNNkbbkMNNNNnk
kMkNNNkbkNNkkkk.
kMNNNNNNNNNk....
.kNnNNNNNnNk....
.kNkNk..kNkNk...
.kNkNk..kNkNk...
.kkkkk..kkkkk...
'''
HELM = {
 'helm':  ['....kkk.........', '...kHHHk...kwk..', '...kHkkk..kwk...'],
 'crest': ['...kyyk.........', '...kHHHk...kwk..', '...kHkkk..kwk...'],
 'crown': ['...y.y.y........', '...kyyyk...kwk..', '...kHkkk..kwk...'],
 'horns': ['.w.kkk.w........', '.lkHHHkl...kwk..', '...kHkkk..kwk...'],
}
B = {
 93:  ('crest', dict(H='l', A='v', y='y', T='l', t='u', N='w', n='l', M='l', b='v')),   # Rune Knight
 95:  ('crown', dict(H='y', A='r', y='y', T='y', t='b', N='b', n='k', M='k', b='r')),   # Cavalier Lord
 96:  ('horns', dict(H='p', A='m', y='y', T='p', t='m', N='k', n='d', M='d', b='p')),   # Spellblade
 105: ('horns', dict(H='d', A='p', y='l', T='d', t='k', N='k', n='d', M='d', b='p')),   # Death Knight
 115: ('helm',  dict(H='d', A='r', y='l', T='d', t='k', N='d', n='k', M='k', b='r')),   # Reaver
 118: ('helm',  dict(H='w', A='v', y='y', T='w', t='l', N='w', n='l', M='l', b='v')),   # Paladin
}
def rider(cid):
    helm, m = B[cid]
    rows = [r for r in RIDER.split('\n') if r]
    rows[0:3] = HELM[helm]
    return chr(10).join(''.join(c if c in '.ksw' else m.get(c, c) for c in r) for r in rows)

WOLF = '''
................
.........k...k..
........kNk.kNk.
........kNNkNNk.
.......kNNNNNNk.
.......kNeNNNNNk
......kMNNNNkkkk
kk...kMMNNNkwkwk
kNk.kMMNNNNNkk..
.kNkMMNNNNNNNk..
..kNNNNNNNNNNk..
..kNnNNNNNNnNk..
..kNNkkkkkkNNk..
..kNkNk...kNkNk.
.kNk.kNk.kNk.kNk
.kkk.kkk.kkk.kkk
'''
WYRM = '''
.kk.............
kWWk......kk.k..
kWwWk....kNNkNk.
kWWwWk..kNNNNNk.
.kWWwWk.kNeNNNNk
..kWWwWkNNNNkkkk
...kWWkNNNNkwkw.
..kkkkNNNkkk....
.kNNNNNYYNk.....
kNNNNNYYYNNk....
kNkNNNYYYNNk....
.k.kNNNNNNNk....
..kNNkkkkNNk....
..kNk.kNkkNk....
.kNk..kNk.kNk...
.kkkk.kkkk.kkkk.
'''
SERP = '''
................
..........kkk...
.........kNNNk..
........kNNeNNk.
........kNNNkkwk
.......kFNNk....
.......kFNk.....
......kFNNk.....
..kkk.kFNk......
.kNNNkkNNk......
kNYYNNNNNk..kk..
kNYYYNNNNNkkNNk.
.kNNNNNYYNNNNk..
..kkNNNYYYNNk...
....kkNNNNNk....
......kkkkk.....
'''
Z = {
 124: (WOLF, dict(N='d', n='k', M='k', e='y')),
 123: (WOLF, dict(N='w', n='l', M='u', e='u')),
 99:  (WYRM, dict(N='r', W='b', w='r', Y='y', e='w')),
 108: (WYRM, dict(N='d', W='r', w='d', Y='l', e='r')),
 98:  (SERP, dict(N='v', F='u', Y='u', e='w')),
 121: (SERP, dict(N='g', F='y', Y='G', e='r')),
}
def beast(cid):
    t, m = Z[cid]
    return ''.join(c if c in '.kw\n' and c not in m else m.get(c, c) for c in t)

for _c, _s in T.items(): PIX[_c] = S6.frames_of(S6.F(_s), _c)
for _c in B: PIX[_c] = S6.frames_of(S6.F(rider(_c)), _c)
for _c in Z: PIX[_c] = S6.frames_of(S6.F(beast(_c)), _c)


# 2026-12-09: riders side-on, each with its own weapon and horse; beasts each with its own look (approved riders)
HORSE = '''
................
................
..........k.k...
.........kNkNk..
.........kNNNNk.
........kMNNNNk.
........kMNkNNNk
..kkkkkkMNNNknnk
.kMNNNNNNNNNkkk.
kMkNNNNNNNNNNk..
kMkNnNNNNNNNnk..
...kNNNkkkNNNk..
...kNkNk..kNkNk.
...kNkNk..kNkNk.
...kNkNk..kNkNk.
...kkkkk..kkkkk.
'''
# caparison: cloth over the body down to the knees, with a badge
CAPA = {8: '.kMNkCCCCCCCkkk.', 9: 'kMkkCCCXCCCCCk..', 10: 'kMkCCCXXXCCCCk..', 11: '...kCCCCCCCCCk..'}
# skeletal horse: bare ribs, a skull with a burning eye
BONE = {3: '.........kwkwk..', 4: '.........kwwwwk.', 5: '........kdwwwwk.', 6: '........kdwkwwrk', 7: '..kkkkkkdwkwkkwk',
        8: '.kdkwkwkwkwkkkk.', 9: 'kdkwkwkwkwkwwk..', 10: 'kdkkwwwwwwwkwk..', 11: '...kwwwkkkwwwk..', 12: '...kwkwk..kwkwk.', 13: '...kwkwk..kwkwk.', 14: '...kwkwk..kwkwk.'}
# spiked barding on the head
SPIKE = {2: '..........k.k.l.', 3: '.........kNkNkl.', 4: '.........kllllk.', 5: '........kMlNNlk.'}
R = {
'lance': '''
.k..............
kwk.............
kwkrr.kkk.......
klkrrkHHHk......
klk..kHkkk......
klk.kkkssk......
kskkAAkTTk......
klkkAyATTk......
klk..kkbbk......
klk...kbbk......
klk...kbk.......
kkk...kkk.......
................
................
................
................
''',
'sword': '''
.kk.............
.kWk..kkk.......
..kWkkHHHk......
...kWkHkkk......
....kykssk......
...ksskssk......
.kCCkAATTk......
kCCCkATTTk......
.kk..kbbk.......
.....kbbk.......
......kbk.......
......kkk.......
................
................
................
................
''',
'scythe': '''
kwwwwk..........
.kkkwlk.........
....kbkkkk......
....kbkHHHk.....
....kbkHkrk.....
....kbkkHHk.....
...kskAATTk.....
...kbkAATTk.....
...kbk.kbbk.....
...kbk..kbk.....
...kbk..kbk.....
...kkk..kkk.....
................
................
................
................
''',
'axe': '''
.kkk............
kllwk...........
klllkk.kkk......
.kwkbkkHHHk.....
..kkbkkHkkk.....
....kbkkssk.....
....ksAATTk.....
....kAAATTk.....
.....kkbbk......
......kbbk......
......kbk.......
......kkk.......
................
................
................
................
''',
}
HELM = {'helm': ['..kkk...', '.kHHHk..'], 'crown': ['.y.y.y..', '.kyyyk..'], 'horns': ['w.kkk.w.', 'lkHHHkl.'], 'crest': ['..kyk...', '.kHHHk..'], 'hood': ['..kkk...', '.kHHHk..']}
RC = {
 # cid: (rider, helm, horse parts, colours)
 93:  ('lance', 'crest', [CAPA], dict(H='l', A='v', y='u', T='l', N='d', n='k', M='k', b='v', C='v', X='u', r='u')),       # Rune Knight
 95:  ('sword', 'crown', [], dict(H='y', A='y', y='r', T='y', N='b', n='k', M='k', b='r', C='r', W='w')),                     # Cavalier Lord
 96:  ('sword', 'hood', [], dict(H='p', A='p', y='m', T='p', N='B', n='k', M='p', b='p', C='m', W='m')),                     # Spellblade
 105: ('scythe', 'horns', [BONE], dict(H='d', A='p', y='m', T='d', N='w', n='l', M='d', b='p')),                             # Death Knight
 115: ('axe', 'horns', [SPIKE], dict(H='d', A='r', y='l', T='d', N='d', n='k', M='k', b='r')),                               # Reaver
 118: ('lance', 'helm', [CAPA], dict(H='w', A='w', y='r', T='l', N='w', n='l', M='l', b='v', C='w', X='r', r='r')),        # Paladin
}
def rider13(cid):
    rk, helm, parts, m = RC[cid]
    h = [r for r in HORSE.split(chr(10)) if r]
    for p in parts:
        for y, row in p.items(): h[y] = row
    r_ = [r for r in R[rk].split(chr(10)) if r]
    if rk in ('sword', 'axe'):
        x0 = 5 if rk == 'sword' else 6
        for i in range(2): r_[1+i] = r_[1+i][:x0] + HELM[helm][i] + r_[1+i][x0+8:] if False else r_[1+i]
    mp = lambda c: c if c in '.ksw' else m.get(c, c)
    return chr(10).join(''.join(mp(y) if y != '.' else mp(x) for x, y in zip(a, b)) for a, b in zip(h, r_))

LEGS = ['..kNNkkkkkNNk...', '..kNkNk..kNkNk..', '..kNkNk..kNkNk..', '..kNkNk..kNkNk..', '..kkkkk..kkkkk..']
T13 = {}
W2 = ['................'] * 4 + [
 '..........kk.k..',
 '.........kNkkNk.',
 '.kk.....kMNNNNk.',
 'kMMk..kkMMNeNNNk',
 'kMNMkkMMMNNNNNNk',
 '.kMNNNNNNNNNkwkk',
 '..kNNNNNNNNNk...',
 '..kNnNNNNNNnk...',
 '..kNNkkkkkNNk...',
 '..kNkNk..kNkNk..',
 '..kNkNk..kNkNk..',
 '..kkkkk..kkkkk..']
T13['direwolf'] = W2
T13['moonwolf'] = W2[:4] + [
 '..........kk.k..',
 '.........kXkkNk.',
 'kkk.....kMXNNNk.',
 'kMMk.kkkMMMeNNNk',
 'kMNMkMMMMMNNNNNk',
 '.kMMMMNNNNNNkwkk',
 '..kNNNXNNXNNk...'] + W2[11:]
T13['dragon'] = [
 '.k..............',
 'kWk......k.k....',
 'kWWk....kNkNk...',
 'kWwWk...kNNNNk..',
 'kWWwWk.kNNeNNNk.',
 '.kWWwWkNNNNNNNNk',
 '..kWWwkNNNkkkwkw',
 '...kWkNNNk.kk...',
 '..kkkNNNNYk.....',
 '.kNNNNNNYYYk....',
 'kNNNNNNNYYYNk...',
 'kNkNnNNNNNNNk...',
 'kk.kNNkkkkNNk...',
 '...kNkNk.kNkNk..',
 '..kNk.kNkNk.kNk.',
 '..kkk.kkkkk.kkk.']
T13['seaserp'] = [
 '..........kkk...',
 '.........kFFFk..',
 '........kNNNNNk.',
 '........kNeNNNNk',
 '........kNNNkkkk',
 '.......kFNNk.kwk',
 '.......kFNk.....',
 '......kFNNk.....',
 '......kFNk......',
 '..kk.kFNNk......',
 '.kNNkkNNk.......',
 'kNYYNNNNk..kk...',
 'kNYYYNNNNkkNNk..',
 '.kNNNNYYNNNNk...',
 '..kkNNYYYNNk....',
 '....kkkkkkk.....']
T13['cobra'] = [
 '................',
 '........kkkk....',
 '.......kHNNNk...',
 '......kHHNeNNk..',
 '......kHHNNNNNk.',
 '......kHHNNkkkrk',
 '.......kHNk..kr.',
 '.......kHNk.....',
 '......kYNNk.....',
 '..kk.kYNNk......',
 '.kNNkkNNk.......',
 'kNYYNNNNk..kk...',
 'kNYYYNNNNkkNNk..',
 '.kNNNNYYNNNNk...',
 '..kkNNYYYNNk....',
 '....kkkkkkk.....']
Z13 = {
 124: ('direwolf', dict(N='d', n='k', M='k', e='y')),                       # Dire Wolf
 123: ('moonwolf', dict(N='w', n='l', M='u', e='v', X='u')),                # Moon Lord
 99:  ('dragon', dict(N='r', n='b', W='b', w='r', Y='y', e='y')),           # Dragon Lord
 108: ('dragon', dict(N='d', n='k', W='l', w='k', Y='r', e='r')),           # Ash Wyrm
 98:  ('seaserp', dict(N='v', F='u', Y='u', e='w')),                         # Tide Lord
 121: ('cobra', dict(N='g', H='G', Y='y', e='r')),                           # Serpent
}
def beast13(cid):
    t, m = Z13[cid]
    rows = T13[t]
    assert len(rows) == 16 and all(len(r) == 16 for r in rows), (t, [(i, len(r)) for i, r in enumerate(rows) if len(r) != 16])
    return chr(10).join(''.join(c if c in '.kswr' and c not in m else m.get(c, c) for c in r) for r in rows)

for _c in RC: PIX[_c] = S6.frames_of(S6.F(rider13(_c)), _c)
for _c in Z13: PIX[_c] = S6.frames_of(S6.F(beast13(_c)), _c)

# 2026-12-09 round 10: beasts redrawn dense and full-frame, in the manner of the original monsters (b15)
import importlib.util as _iu, os as _os
_sp = _iu.spec_from_file_location('b15', _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), 'beasts15.py'))
_b15 = _iu.module_from_spec(_sp); _sp.loader.exec_module(_b15)
for _c, _s in _b15.B.items(): PIX[_c] = S6.frames_of(S6.F(_s), _c)

# 2026-12-09 round 17: the user's own redrawn atlas (made with ChatGPT), read into the game palette (gpt_atlas.json)
import json as _json
_GA = _json.load(open(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), 'gpt_atlas.json')))
for _k, _v in _GA.items():
    _c = int(_k)
    if _c in PIX:
        for _i in range(4): PIX[_c][_i] = [r[:] for r in _v['small'][_i]]
