"""Foot units of the new classes, drawn from scratch a sixth time (2026-12-09).

The user rejected sprites6/7 as childish and rejected using the originals as a base (no recolours, no redraws over
their anatomy). These are new drawings that only take the originals as the bar for quality: a three-quarter view to
the right, one-pixel limbs, black line work inside the figure, three tones per material, legs in a stride. Letters
as in sprites6; the other frames and the projectiles come from sprites6."""
import sprites6 as S6

# drawn from scratch 2026-12-09 (no original pixels): head rows 0-5, shoulders 6, torso 7-10, belt 11, legs 12-15
DRAW = {
# Templar: bucket helm (red glint in the slit), white surcoat with a red cross, mail arms, kite shield, longsword
120: '''
....kkkkk.....k.
...kwwllldk..kwk
...kwlllldk..kwk
...klkkkkrk..kwk
...kllklldk..kwk
...kkdlldkk..kwk
..kdlkkkkdkkkyyy
kwwwkllwwlkdkskk
kwrwklwwwlkdk...
krrrklwwwlkk....
kwrwklwwwlk.....
.kwkkkrrrkk.....
..kk.kdkkdk.....
....kdlk.kdlk...
...kdlk...kdlk..
..kddk....kdddk.
''',
# Star Ranger: hood with a peak, shadowed face, green cloak behind, jerkin, quiver, longbow
94: '''
....kkkk.....kk.
...kgggGk...lbbk
..kgggGGGk..l.bk
..kGgkkssk..l.bk
..kGkskksk..l.bk
..kGkssbbk..l.bk
.kGGkkkkkkkskksk
.kGgkbbbbk.kl.bk
kGGkbsbbbk..l.bk
kGgkbbbsbk..l.bk
kGkkbbbbbk..lbbk
.kk.kyyyyk...kk.
....kGkkGk......
...kGGk.kGGk....
..kbbk...kbbk...
.kbbbk...kbbbk..
''',
# Archsage: tall blue hat, white beard, starred robe, gold stole, crystal staff
100: '''
.....kkk.....kk.
....kvvBk...kuwk
...kvvvvBk..kuuk
..kkkkkkkkk..kk.
...kwkksskk..kbk
...kwwssbk...kbk
..kkwwwwkkk..kbk
.kvvkwwwkvvkkskk
.kvukkwkkvBk.kbk
kvukvvyvvkBk.kbk
kvukvuyvvvBk.kbk
kvkvvuyvyvBk.kbk
kkvvuvyvvvBk.kbk
.kvuvvyvvvvBkkbk
.kvuvvyvvvvBkkbk
.kkkkkkkkkkkk.kk
''',
# Warlord: horned iron helm, black beard, fur mantle, round shield with a gold boss, battle axe
110: '''
w.........kkkk..
lk.kkkkk.kwlllk.
.kkdlllldkwllllk
..klllllddkwlllk
..kkkkkkkk.kwk..
..kkskskk..kbk..
.kbbkkkkbk.kbk..
kbbbbbbbbbkkbk..
kkddkbbbbbkskk..
kdlldkbdbbkbk...
kdlylkbbbkkbk...
kdllkkyyykkbk...
.kkkkbkkbk.kk...
...kbbk.kbbk....
..kbbk...kbbk...
.kbbbk...kbbbk..
''',
# Sword Saint: topknot, red headband, white robe over black, long single-edged blade held up
91: '''
.....kk.......kk
....kbbk.....kwk
...kkbbkk...kwlk
..kbbbbbbk..kwlk
..krrrrssk.kwlk.
..kbbksksk.kwlk.
..kbbsssk.kwlk..
.kwwkksskkyyk...
kwllwkkkkkskk...
kwlkwwkwwlk.....
kwlkwwkwwlk.....
.kkkkrrrkkk.....
...kwlkwlk......
..kwlk.kwlk.....
.kddk...kddk....
kddk.....kddk...
''',
# High King: gold crown, white beard, ermine, blue cloak, gold breastplate, broadsword
92: '''
..y.y.y......k..
..kyyyyk....kwk.
.kbbbbbsk...kwk.
.kbbbkssk...kwk.
.kbbsksbk...kwk.
..kwwwwwk...kwk.
.kwkwwwkwk.kyyyk
kvvwkkkkwwkkskk.
kvkyyyyykkkk....
kvkyyyyyyk......
kvkyyrryyk......
kvkkyyyykk......
kvk.kddddk......
kkk.kdlkdlk.....
...kdlk..kdlk...
..kyyk....kyyk..
''',
# Bastion: closed helm with a crest, tower shield, heavy plate, war axe
97: '''
....kyk.....kkk.
...kkykk...kwllk
..kllllldkkwlllk
..klkkkkkk..kwlk
..kllllldk...kbk
..kkkdddkk...kbk
.kkkkkkkkkkk.kbk
kvvvvvvvkdlkkskk
kvuvvyvvkdlkkbk.
kvuvyyyvkldk.kbk
kvuvvyvvkdlk.kbk
kvuvvyvvkkkk....
kvuvvvvvkdlk....
kvvvvvvvklldk...
kkkkkkkkkdlk....
.....kdddk......
''',
# Hierophant: tall mitre, grey hair, white robe, gold stole with crosses, crozier
101: '''
....kkk.....kkk.
...kwywk...kyyyk
...kyyyk...kyk..
..kwwywwk..kyyk.
..kkkkkkk...kyk.
..kllkssk...kbk.
..kllssbk...kbk.
.kkkwwwkkk..kbk.
kwwwkyykwwkkskk.
kwlkwyywwlk.kbk.
kwlkwykywlk.kbk.
kwlkwyywwlk.kbk.
kwlkwwywwlk.kbk.
kwwlwwywwwlkkbk.
kwwlwwywwwlk.kbk
kkkkkkkkkkkk.kbk
''',
# Songkeeper: feathered cap, auburn hair, sky doublet, sash, golden lyre
102: '''
....kkkkk...w...
...kvvvvvk.wk...
..kvvvvvvvkk....
..kbbkkssk......
..kbkskssk......
..kbbssbk.......
.kkbkkskk..kkk..
.kuukuuuk.kyyyk.
kuvvkuuvkkyk.yk.
kuvkuuuukyk.wyk.
kuvkurruuyk.wyk.
kvkkuuuukkyyyyk.
.kk.kvkkvkkkkk..
...kvvk.kvvk....
..kbbk...kbbk...
.kbbbk...kbbbk..
''',
# Seraph: halo, golden hair, white robe, blue wings, golden spear
103: '''
...yyyy......kk.
..k....k....kwk.
uu.kyyyyk...kyk.
kuukyyysk...kbk.
.kukyksksk..kbk.
.kuukssssk..kbk.
.kuuukkkk..kkbk.
kuuukwwwwkkskk..
kuukwwyywwkbk...
.kukwlywwwkbk...
.kkkwlywwwkbk...
..kwwlywwwlbk...
..kwwlywwwlbk...
.kwwlwywwwwlbk..
.kwlwwywwwwlbk..
.kkkkkkkkkkkkk..
''',
# Revenant: dead king, iron crown, grey dead face with a glowing eye, purple tabard, black mail, greatsword
104: '''
..d.d.d......kk.
..kdddddk...kwlk
..klllllk..kwwlk
..klkkkuk..kwwlk
..klllllk..kwwlk
...kldlk...kwwlk
..kkkkkkkkkyyyyk
.kdlkpppkdkkdk..
kdlkpmpmpkdk....
kdkppmmppkk.....
kdkpppmppk......
.kkkyyyyykk.....
..kkdkkdkk......
...kdlkkdlk.....
..kdlk...kdlk...
.kddk.....kddk..
''',
# Lich: violet hood, skull, robe with green runes, long scythe
106: '''
.........kkkkkk.
....kkkk.kwllllk
...kpppppkkkkkk.
..kppwwwwk..kbk.
..kpwkkwwk..kbk.
..kpwgwwlk..kbk.
..kppkwkwk..kbk.
.kppppkkkkkkkbk.
kppkpppppkwkbk..
kpkppgpppkkbk...
kpkpgpgppk.kbk..
kpkppgpppk.kbk..
kpkpppgppk..kbk.
kpkppgppppk.kbk.
kppppgpppppkkbk.
kkkkkkkkkkkk.kk.
''',
# Herald: deep hood, white mask with a magenta eye, purple robe with bone buttons, glowing orb
107: '''
....kkkkk.......
...kppppppk.....
..kppppppppk....
..kpkkwwwwk.....
..kpkwwwmwk.kkk.
..kpkwwwwwkkmmmk
..kpkkwwkk.kmwmk
.kppppkkkpkkmmmk
kpmppppkppkskkk.
kpmpkpwppkkbk...
kmpkppppppk.....
kmpkppwpppk.....
kpmkpppppppk....
kmpkppwppppk....
kpmkppppppppk...
kkkkkkkkkkkkk...
''',
# Valkyrie: winged helm, golden braid, steel cuirass, round shield, spear
109: '''
.w..kkkkk.....k.
wwkkllllldk..kwk
.kklllllldk..kwk
..kllkkssk...kbk
.kykkskssk...kbk
.kyykssssk...kbk
.kyykkkkkkk..kbk
.kykdlwwlkdkkskk
.kkdlwllldkdkbk.
kllkdlllldkk.kbk
klyykkddkk...kbk
klyylkyykk...kbk
kllllkkkkk...kbk
.kkkkvk.kvk..kbk
...kvvk..kvvk.kk
..kbbk....kbbk..
''',
# Dark Bishop: black hood, red eyes, crimson robe with gold trim, staff with a red gem
111: '''
....kkkkk....kk.
...kdkkkdk..kyyk
..kddkkkkdk.kyrk
..kdkkkkkdk..kk.
..kdkkrkrkk..kbk
..kdkkkkkk...kbk
..kkdkkkkdkk.kbk
.krrrkkkkrrkkskk
krrbrkyykrrbkbk.
krrbkryrkbrbkbk.
kbrkrryrrkbkkbk.
krbkrryrrbkbkbk.
krbkbryrrbrkkbk.
kbrkbryrrrbkkbk.
kkbrrbyrrrbrbkbk
kkkkkkkkkkkkkkkk
''',
# Grave Lord: crowned skull, black-green robe with bone ribs, bone staff with a green flame
112: '''
..y.y.y......kk.
..kyyyyk....kggk
..kwwwwlk...kgGk
..kwkkwwk....kk.
..kwgkwlk....kwk
..kwwwwlk....kwk
...kwkwk....kkwk
..kkGkkkGkk.kskk
.kGGGkwwkGGkkwk.
kGGkkwkwkkGGkwk.
kGkGGkwkGGkGkwk.
kGkGGwkwGGGkkwk.
kGkGGGkGGGGkkwk.
kGkGGGGGGGGGkwk.
kkGGGGGGGGGGGkwk
kkkkkkkkkkkkkkkk
''',
# Bonebow: skeleton archer, skull with a red eye, ribcage, ragged dark-blue cloak, bow
114: '''
....kkkkk....kk.
...kwwwwlk..lbbk
...kwwkkrk..l.bk
...kwwwwwk..l.bk
....kwkwkk..l.bk
...kkkwkk...l.bk
..kBkwwwkkkkkksk
.kBBkwkwkkk.l.bk
kBBkwwwwwk..l.bk
kBkkwkwkwk..l.bk
kBkkkwwwk...lbbk
.kk..kwk.....kk.
....kwkwk.......
...kwk.kwk......
..kwk...kwk.....
.kwwk...kwwk....
''',
# Pikeman: kettle hat, orange padded coat with a gold belt, pike held up
117: '''
.............k..
....kkkkkk..kwk.
..kklllllldkkwk.
.kllllllllldklk.
..kkkkkkssk.kbk.
...kbsksbk..kbk.
...kbssssk..kbk.
..kkkksskkkkkbk.
.kyyykkkyyykskk.
kyybykyyybykbk..
kybykyybyykkbk..
kbykkkyyykk.kbk.
.kk.kkkkkk..kbk.
...kbbk.kbbk.kk.
..kbbk...kbbk...
.kbbbk...kbbbk..
''',
# Arbalest: sallet, padded green coat, heavy crossbow levelled
119: '''
................
....kkkkkk......
...kllllldk.....
..klllllllldk...
..kkkkkkkkkk....
...kdkdkssk.....
...kbssssk......
..kkkssskk..kk..
.kggkkkkgk.kwk..
kgGgkbbkbbbbbbbk
kgkgkkkkkkkkkkkk
kgkgggygk..kwk..
.kkggggggk..k...
...kbbk.kbbk....
..kbbk...kbbk...
.kbbbk...kbbbk..
''',
}


# troops: ghoul, wraith, drake
MORE = {
# Ghoul: hunched corpse-eater, green-grey skin, rags, long claws reaching forward
113: '''
................
.......kkkk.....
..kkk.kggggk....
.kGGGkgGgkrk....
.kGggGkggggkk...
kGgggGkgkwkwk...
kGggggGkkkkk....
kGgkdkgGkkkkk...
.kgdkdgGkgggkk..
.kGkdkgkk.kkggk.
..kGgggk...kwkwk
..kgGkgGk.......
.kggk.kgGk......
.kgk...kggk.....
kwkwk..kwkwk....
................
''',
# Wraith: floating hooded shade, red eyes in the hood, tattered pale robes, a reaching claw
116: '''
.....kkkk.......
....kvvvvk......
...kvuvvvBk.....
...kvkkkkBk.....
...kvkrkrkk.....
...kBkkkkk......
..kvBkkkkBk...k.
.kvuvBkvvBkkklk.
kvuvBvkvBvk.kl..
kvuBvBkvBvk.....
kvBvBvvkBk......
.kvBkvBkBk......
.kBk.kBkvBk.....
..kk.kBk.kBk....
.....kk...kk....
................
''',
# Drake: young dragon on its hind legs, wings up, red scales, gold belly, glinting eye
122: '''
...kk...........
..krrk..........
..krrrk.....kkk.
..kryrrk...krrrk
...krryrk.krrkwk
...kkrryrkkrrrrk
..kkkkrrrkrrkkk.
.krrrrkrrrrrk...
krrbbbrkrrrk....
krbyybbrkrrk....
.kbyyybbrkk.....
k.kbbbrrrk......
kk.krrk.krk.....
.kkrrk...krk....
..kwkk...kwkk...
................
''',
}

DRAW.update(MORE)

# from-scratch 16x16 map figures for the big classes (riders and beasts), 2026-12-09
RIDER = '''
....kkk....kk...
...kHHHk..kWk...
...kHkFk.kWk....
...kkFFkkWk.....
..kAAAAkbk...kk.
.kAaAAAsk...kNNk
.kAAAAkk...kMNek
.kSSAAkk..kMNNNk
.kSSSAkkkkMNNkNk
kNkSSAkNNNNNk.kk
kTkNNANNNNNNk...
kTkNNNNNNNnk....
kk.kNkkkkNk.....
...kNk..kNk.....
..kNk....kNk....
..kkk....kkk....
'''
WOLF = '''
................
................
................
..........k.k...
.........kNkNk..
........kNNNNk..
.......kMNeNNkk.
kk....kMNNNNNNNk
kTk..kMNNNNkwkwk
.kTkkMNNNNNNkk..
..kNNNNNNNNNk...
..kNNnNNNNnNk...
..kNkNkkkNkNk...
.kNk.kNk.kNkkNk.
.knk.knk.knk.knk
.kkk.kkk.kkk.kkk
'''
WYRM = '''
.....kk.........
....kWWk........
...kWwWWk.......
...kWWwWWk...kk.
..kWWWkWWWk.kNNk
..kWWk.kWWkkNNek
...kk..kkkNNNNNk
......kNNNNkkkwk
.kk..kNNYYNNk...
kNNkkNNYYYNNk...
kNkNNNYYYNNk....
.k.kNNNNNNNk....
...kNkkkkkNk....
..kNk...kNkk....
..kNk...kNk.....
..kkk...kkk.....
'''
SERP = '''
................
................
...........kkk..
..........kNNNk.
.........kNNeNNk
.........kNNkkwk
........kFNNk...
........kFNk....
.......kFNNk....
..kkk.kFNNk.....
.kNNNkkNNk......
kNYYNNNNNk..kk..
kNYYYNNNNNkkNNk.
.kNNNNNYYNNNNk..
..kkNNNYYYNNk...
....kkkkkkkk....
'''
HELM = {  # rows 0-3 of the rider, replacing the head
 'helm':  ['....kkk....kk...', '...kHHHk..kWk...', '...kHkFk.kWk....', '...kkFFkkWk.....'],
 'horns': ['.w.kkk.w...kk...', '.lkHHHkl..kWk...', '..kHkFk..kWk....', '...kkFFkkWk.....'],
 'crest': ['...kyyyk...kk...', '...kHHHk..kWk...', '...kHkFk.kWk....', '...kkFFkkWk.....'],
 'crown': ['...y.y.y...kk...', '...kyyyk..kWk...', '...kHFFk.kWk....', '...kkFFkkWk.....'],
 'hood':  ['....kkk....kk...', '...kHHHk..kWk...', '..kHHkFk.kWk....', '..kHkFFkkWk.....'],
}
B = {
 93:  ('rider', 'crest', dict(H='l', F='s', A='v', a='u', S='v', N='w', n='l', e='k', W='u', M='l', T='l', b='b')),   # Rune Knight
 95:  ('rider', 'crown', dict(H='y', F='s', A='y', a='w', S='r', N='b', n='k', e='k', W='w', M='k', T='k', b='b')),   # Cavalier Lord
 96:  ('rider', 'horns', dict(H='p', F='s', A='p', a='m', S='m', N='k', n='d', e='m', W='m', M='d', T='d', b='b')),   # Spellblade
 105: ('rider', 'horns', dict(H='d', F='u', A='p', a='m', S='p', N='k', n='d', e='r', W='l', M='d', T='d', b='d')),   # Death Knight
 115: ('rider', 'helm',  dict(H='d', F='r', A='d', a='l', S='r', N='d', n='k', e='r', W='l', M='k', T='k', b='b')),   # Reaver
 118: ('rider', 'helm',  dict(H='w', F='s', A='w', a='l', S='v', N='w', n='l', e='k', W='w', M='l', T='l', b='b')),   # Paladin
 123: ('wolf', None, dict(N='w', n='l', M='u', T='u', e='u', w='w')),                                                  # Moon Lord
 124: ('wolf', None, dict(N='d', n='k', M='k', T='k', e='y', w='w')),                                                  # Dire Wolf
 99:  ('wyrm', None, dict(N='r', W='b', w='r', Y='y', e='w')),                                                         # Dragon Lord
 108: ('wyrm', None, dict(N='d', W='r', w='d', Y='l', e='r')),                                                         # Ash Wyrm
 98:  ('serp', None, dict(N='v', F='u', Y='u', e='w')),                                                                 # Tide Lord
 121: ('serp', None, dict(N='g', F='y', Y='G', e='r')),                                                                 # Serpent
}
def beast(cid):
    kind, helm, m = B[cid]
    rows = [r for r in {'rider': RIDER, 'wolf': WOLF, 'wyrm': WYRM, 'serp': SERP}[kind].split('\n') if r]
    if helm: rows[0:4] = HELM[helm]
    out = []
    for r in rows:
        out.append(''.join(m.get(c, c) if c not in '.k' else c for c in r))
    return '\n'.join(out)

for _c in B: DRAW[_c] = beast(_c)

PIX = {cid: S6.frames_of(S6.F(s), cid) for cid, s in DRAW.items()}
