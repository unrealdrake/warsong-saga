"""Foot units of the new classes, drawn a fourth time (2026-12-09), pixel by pixel in the palette of the originals.

The user rejected sprites4 and sprites5 as childish (big round heads, flat colour, weak silhouettes) and refused
recolours or edits of the original sprites. These are new drawings at the density of the original unit sprites:
a head of about 6 rows, a black line around and inside every part, three tones per material, a white glint on
metal, the weapon held up at the right and the shield (if any) in front of the body. The user picked the first,
bright draft (Templar, Ranger, Archsage, Berserker) over a darker one, so the colours stay as bright as the game's.

Each class is drawn once (the standing / walking pose). The other frames are made from it: walk2 bobs the body one
row down, attack leans it forward, guard crouches it, and the fallen frame is a lying figure painted in the
colours of the class's head, body and boots. Letters (fixed palette line 0 indices, not materials):
k black  w white  l light grey  d dark grey  s tan / skin  b brown  y gold  r red  g green  G dark green
u light blue  v blue  B dark blue  p purple  m magenta  . transparent."""

M = dict(zip('.kgGswlbydrBuvpm', [0, 14, 9, 10, 3, 15, 1, 4, 7, 2, 8, 13, 5, 6, 12, 11]))


def F(s):
    rows = [r for r in s.split() if r]
    bad = [(i, len(r)) for i, r in enumerate(rows) if len(r) != 16]
    assert len(rows) == 16 and not bad, (len(rows), bad)
    return [[M[c] for c in r] for r in rows]


DRAW = {
    # Templar: bucket helm with an eye slit, white surcoat, kite shield with the red cross, sword up
    120: '''
...kkkkkkk...k..
..kwwlllldk.kwk.
..kwllllddkkwwlk
..klkkkkrkkkwwlk
..klklklddkkwwlk
.klllldddddkwwlk
kdlkkkkkklkyyyyy
klwkkkkkkkwkkdk.
kdlkwwrwwkrwlk..
.klkrrrrrkwrk...
.kkkwwrwwkwrk...
..kklwrldkwrwk..
...kkklrkkwrwk..
....kldkkdkldk..
...kdldk.kdldk..
..kbbsk..kbbsk..
''',
    # Star Ranger: green hood, leather jerkin, belt, longbow held up in front
    94: '''
....kkkkk...kk..
...kgggggk.kbsk.
..kggGGGGgkw.kbk
..kgGksssbkw.kbk
..kgksskssbw.kbk
..kGksssskbw.kbk
.kGGkksbbkssksbk
kGggGkkkbbbkw.kb
kGgGkbsbbskdw.kb
kGkGkbbsbbkdw.kb
.kkGkyybyykkw.kb
..kGkbbsbbk.wkbk
..kGkbbkbbk..kbk
...kkbbkdbbk.kk.
...kbsk.kbsk....
..kbbbk.kbbbk...
''',
    # Archsage: deep hood, long blue robe with folds and a gold stole, staff with a gem
    100: '''
.....kkkk....kk.
....kpvvpk..kuwk
...kpvvvvpk.kvuk
...kvkkkkvpkkvvk
...kvksskpk..kbk
...kpssksk...kbk
..kkpksskpkk.kbk
.kvvvkkkkvvpkkbk
kvuvvkyykvvpksbk
kvuvkvyvkpvpkbk.
kuvkvuyvvkpkkbk.
kuvkvuyvvpkpkbk.
kvukuvyvvpvkkbk.
kuvkuvyvvvpkkbk.
kkuvvuyvvvpvpkbk
kkkkkkkkkkkkkkkk
''',
    # Warlord: horned iron helm, fur over mail, round shield with a gold boss, axe
    110: '''
.w........w.kkkk
.lk.kkkk.klkbwwl
..lkllldkl.kbwll
..klllddk.kkbwll
..kdkkkkdk.kbkwl
..kkskskk...bkkk
.kbkssssk..kbk..
kbbkbbbbkbkkbk..
kbkddkkbbbksbk..
kkddlldkbbkbk...
kdlwyldkbkkbk...
kdlyyldkbbkbk...
kkddldkbbbkk....
.kkkkkdkbbk.....
..kbsk.kbbsk....
.kbbbk.kbbbbk...
''',
    # Sword Saint: topknot, headband, white coat over steel, a long blade raised
    91: '''
.....kk......k..
....kbbk....kwk.
...kkbbkk..kwwlk
..kbbbbbbk.kwwlk
..kbrrrrrk.kwwlk
..kbkssksk.kwwlk
...ksssssk.kwwlk
..kkkssskkkyyyyy
.kwlkkkkwlkkskk.
kwllwwywwlkdk...
kwlkwwywwkkdk...
.kkkwwywwlk.....
..kwwwkwwwlk....
..kldk.kldlk....
..kbbk..kbbk....
.kbbbk.kbbbbk...
''',
    # High King: gold crown, grey beard, red cloak, gold armour, kite shield with a lion, greatsword
    92: '''
...y.y.y.....k..
..kyyyyyyk..kwk.
..kbbbbbbk.kwwlk
..kbkssksk.kwwlk
..kbsssssk.kwwlk
...klllllk.kwwlk
.krkllllkkkyyyyy
krrkkkkkkyykkskk
krkyyyyyykyyk...
krkyyryyyykyk...
krkyrrryyykyk...
krkyyryyyykk....
.kkkyyyyykbk....
..kkkyyykdbk....
...kdyk.kdbk....
..kbbbk.kbbbk...
''',
    # Bastion: great helm with a crest, plate, tall blue tower shield, axe
    97: '''
.....kkk...kkkkk
....kyyyk..wlbwl
...kkkkkkk.wlbwl
..kllllldk.wlbwl
..kkkkkkkk.kkbkk
..kldlddddk.kbk.
.kllkkkkkkkkkbk.
kkkkkkkkkdlksbk.
kvvvvvvvkdlkbk..
kvuvvyvvkldkbk..
kvuyyyyvkdlkbk..
kvuvvyvvkldk....
kvuvvvvvkdk.....
kvvvvvvvkdk.....
kkkkkkkkldlk....
..kbbk.kbbbk....
''',
    # Hierophant: tall mitre with a gold cross, white robe with a gold stole, crozier
    101: '''
.....kkk....kk..
....kwywk..kyyk.
....kyyyk..kykk.
...kwwywwk.kyk..
...kkkkkkk..kyk.
...ksssssk..kbk.
...ksksksk..kbk.
..kksssssk..kbk.
.kwwkksskwwkkbk.
kwlwwkyykwwlksk.
kwlwkwywkwlkbk..
klwkwwywwklkbk..
kwlkwwywwlkkbk..
klwkwwywwwlkbk..
kkwlwwywwwlwkbk.
kkkkkkkkkkkkkkkk
''',
    # Songkeeper: red hair, feathered cap, sky-blue coat, harp
    102: '''
....kkkkk.......
...kvvvvvk.w....
..kbbbbbbbkw....
..kbbkssskw.....
..kbksksskk.....
..kbbssssk...kk.
...kbksssk..kyyk
..kkkkskkkkkyk.k
.kuukuuuukyyk.wk
kuvvkuyuvkyk.wk.
kuvkuuyuvkyk.wk.
kvkuuuyuuvkyywk.
kkkuuuyuuvkkkk..
..kuvvkuvvk.....
..kbbk.kbbk.....
.kbbbk.kbbbk....
''',
    # Seraph: halo, golden hair, white robe, sky-blue wings, spear
    103: '''
....yyyyy....k..
....kkkkk...kwk.
uu.kyyyyyk.kwwlk
kuukysssyk.kwllk
.kuksksksk..kbk.
.kuukssssk..kbk.
.kuuukssk..kkbk.
kuuuwkkkkwkksbk.
kuukwlwwwwlkbk..
.kukwlywwwkkbk..
.kkkwwywwwlkbk..
..kwlwywwwlkbk..
..kwwwywwwlkbk..
.kwlwwywwwwlkbk.
.kwwlwywwwlwkbk.
.kkkkkkkkkkkkkk.
''',
    # Revenant: dead king, pale face with glowing eyes, iron crown, purple tabard over mail, greatsword
    104: '''
...d.d.d.....k..
..kdddddk...kwk.
..klllllk..kwwlk
..klkukuk..kwwlk
..klllllk..kwwlk
..kkldlk...kwwlk
.kdlkkkkdkkyyyyy
kdllkppkllkkldk.
kdlkppmppkldk...
kdkpppmpppkk....
.kkpmmmmppk.....
..kppmpppk......
..kdkpppkdk.....
..kldk.kldk.....
..kddk.kddk.....
.kdddk.kdddk....
''',
    # Lich: skull, violet robe with green runes, scythe
    106: '''
........kklllwk.
.....kkkkkwwwlk.
....kwwwwlk.kk..
....kwkkwlk.kbk.
....kgkgkwk.kbk.
....kwwwwlk.kbk.
.....kwkwk..kbk.
...kkpkkkpkkkbk.
..kpppgppppkwbk.
.kpppkgpppkkbk..
.kppkpgpppkkbk..
.kppkpgppppkbk..
.kpkppgpppppkbk.
.kpkppgppppppkbk
kkpppppgpppppkbk
kkkkkkkkkkkkkkkk
''',
    # Herald: white mask with slits, purple hood and robe, glowing orb
    107: '''
.....kkkk.......
....kppppk......
...kppppppk.....
...kpkwwwwk.kkk.
...kpkmkmwkkmmwk
...kpkwwwwkkmmmk
..kkpkkwwkkkmmmk
.kppppkkkpkkkmk.
kpmpppwwkpkskk..
kpmppkwkppkbk...
kmpkpppwppkk....
kmpkppwpppk.....
kpmkpppwpppk....
kmpkppwpppppk...
kkpmpppwpppppk..
kkkkkkkkkkkkkkk.
''',
    # Valkyrie: winged helm, golden braid, steel breastplate, round shield, spear
    109: '''
.w.....w.....k..
.wkkkkkw....kwk.
..kllllk...kwwlk
.kllddddk..kwllk
.kykkssk....kbk.
.kyksksk....kbk.
.kyykssk..kkkbk.
.kyklllkkwlksbk.
..kkkkkkllkbk...
.kllyllkdlkbk...
klyyyyllkdkbk...
klyywyylkkkbk...
kllyyylkvvk.....
.kkkkkkkvvk.....
..kbsk.kbsk.....
.kbbbk.kbbbk....
''',
    # Dark Bishop: black hood, red eyes in the shadow, crimson robe with gold trim, staff
    111: '''
.....kkkk....kk.
....kdkkdk..kyyk
...kddkkkdk.kyrk
...kdkkkkdk..kk.
...kkkrkrkk..kbk
...kdkkkkdk..kbk
..kkdkkkkdkk.kbk
.krrrkkkkrrbkkbk
krrbrkyykrrbksbk
krrbkryrkbrbkbk.
kbrkrryrrkbkkbk.
krbkrryrrbkbkbk.
krbkbryrrbrkkbk.
kbrkbryrrrbkkbk.
kkbrrbyrrrbrbkbk
kkkkkkkkkkkkkkkk
''',
    # Grave Lord: crowned skull, teal robe, bone staff with a green flame
    112: '''
...y.y.y.....kk.
...kyyyyk...kggk
...kwwwlk...kgGk
...kwkkwlk..kGGk
...kgkgkwk...kwk
...kwwwwlk...kwk
....kwkwk...kkwk
..kkuGkkkGukkskk
.kuuGukwwkuGkwk.
kuGGkkwlwkGGkwk.
kuGkGGwlGGkGkwk.
kuGkGGwlGGGkkwk.
kuGkGGwlGGGGkwk.
kuGkGGwlGGGGkwk.
kkuGGGwlGGGGGkwk
kkkkkkkkkkkkkkkk
''',
    # Bonebow: skeleton archer, bare skull, ribs, ragged black cloak, bow
    114: '''
....kkkkk...kk..
...kwwwwlk.kbsk.
...kwkkwlkkw.kbk
...krkkrlkkw.kbk
...kwwwwlkkw.kbk
....kwkwkk.w.kbk
...kkkwkkkkkkwbk
..kBBwkwkBBkw.kb
.kBBkwwwkBBkw.kb
.kBkwkwkwkBkw.kb
.kkBkwwwkBkkw.kb
..kBkdkdkBk.wkbk
..kBkwkwkBk..kbk
...kkwkkwk...kk.
...kwk..kwk.....
..kwwk..kwwk....
''',
    # Pikeman: kettle hat, orange padded coat, long pike
    117: '''
.............k..
....kkkkk...kwk.
..kkllllldkkwwlk
.klllllllldkwllk
..kkksssskk.kbk.
...ksksksk..kbk.
...kssssk...kbk.
..kkkskkkkkkkbk.
.kyykbbkyykksbk.
kybykbbkybykbk..
kyykybbkyyykbk..
kybkkyykkybkbk..
.kkyybbyyykkbk..
..kldk.kldk.kbk.
..kbbk.kbbk.kbk.
.kbbbk.kbbbk.kk.
''',
    # Arbalest: sallet with a visor slit, brown leather, green tabard, crossbow held level
    119: '''
................
....kkkkkk......
...kllllldk.....
..klllllllldk...
..kkkkkkkkkk....
...kdkdkdk......
...ksssssk...k..
..kkkssskkk.kwk.
.kbbkgggkbbkwk..
kbsbkgygkkkkkkkk
kbbkggggsbbbbbbk
kbkkggygkkkkkkkk
.kkkgggggk..kwk.
..kldkkldk..kwk.
..kbbk.kbbk..k..
.kbbbk.kbbbk....
''',
}


# attack frames: the raised weapon (x >= x0, rows up to y1, and for hafted weapons the haft below the hand) is taken
# away and drawn again brought down in front, as the originals do; mages flare the staff head, archers loose an arrow
BLOW = {
    'sword': ['..kkk..',
              '.kyyyk.',
              '..kwlk.',
              '..kwlk.',
              '...kwlk',
              '...kwlk',
              '....kwl',
              '....kwl',
              '.....kw',
              '......k'],
    'axe':   ['.kk....',
              '.kbk...',
              '..kbk..',
              '...kbk.',
              '..kkkbk',
              '.kwllbk',
              '.kwlllk',
              '..kwllk',
              '...kkk.'],
    'spear': ['.......',
              '.....kk',
              'kkkkkkw',
              'sbbbbwl',
              'kkkkkkw',
              '.....kk'],
}
SWING = {120: ('sword', 11, 6, 9, 6), 104: ('sword', 11, 6, 9, 6), 92: ('sword', 11, 6, 9, 6),
         91: ('sword', 11, 7, 9, 7), 110: ('axe', 11, 7, 9, 7), 97: ('axe', 11, 6, 9, 6),
         103: ('spear', 11, 15, 9, 5), 109: ('spear', 11, 15, 9, 5), 117: ('spear', 11, 15, 9, 6)}
CAST = {100: (13, 1), 101: (12, 1), 111: (13, 1), 112: (13, 1), 106: (12, 1), 107: (13, 5), 102: (12, 7)}
SHOOT = {94: 7, 114: 7, 119: 10}


def swing(px, kind, x0, y1, ox, oy):
    out = [r[:] for r in px]
    for y in range(0, y1 + 1):
        for x in range(x0, 16): out[y][x] = 0
    if kind == 'axe':
        for y in range(y1 + 1, 14):
            for x in range(12, 16): out[y][x] = 0
    for j, row in enumerate(BLOW[kind]):
        for i, ch in enumerate(row):
            if ch != '.' and 0 <= ox + i < 16 and 0 <= oy + j < 16: out[oy + j][ox + i] = M[ch]
    return out


def cast(px, x, y):
    out = [r[:] for r in px]
    for dx, dy, v in ((0, -1, 15), (-1, 0, 15), (1, 0, 15), (0, 1, 15), (-2, -2, 7), (2, -2, 7), (-2, 2, 7), (2, 2, 7)):
        if 0 <= x + dx < 16 and 0 <= y + dy < 16 and (out[y + dy][x + dx] in (0, 14)): out[y + dy][x + dx] = v
    return out


def shoot(px, y):
    out = [r[:] for r in px]
    for x in range(9, 16): out[y][x] = 15 if x == 15 else 1
    out[y - 1][15] = out[y + 1][15] = 14
    return out


# 2026-12-09: every class has its own blow (the user: "каждому своё"). An entry: (boxes to clear (x0, y0, x1, y1),
# [(pattern, x, y), ...]); a pattern writes palette letters, '.' keeps the pixel, '_' clears it.
P = {
    'thrust':  ['kk.....', 'yykkkkk', 'yywwwwl', 'yylllll', 'yykkkkk', 'kk.....'],
    'rising':  ['......k', '.....kw', '....kwl', '...kwlk', '..kwlk.', '.kyyk..', '.kyk...'],
    'sweep':   ['....kkk', '...kwlk', 'bbbbwlk', '...kwlk', '....kkk'],
    'stab':    ['.kk....', '.kbk...', '..kbk..', '...kbk.', '....kwk', '....kwl', '.....kw', '......k'],
    'scythe':  ['..kkkk', '..kbwk', '...kwl', '...kwl', '....kw', '....kw', '.....k'],
    'mburst':  ['m.w.m', '.mwm.', 'wwmww', '.mwm.', 'm.w.m'],
    'arrow':   ['.......', 'GGlllll', '......k'],
    'bonearr': ['.......', 'rrwwwww', '......k'],
    'bolt':    ['....y.y', 'kkkkllw', '....y.y'],
    'ice':     ['.u.w.u', '..uwu.', 'wwwuww', '..uwu.', '.u.w.u'],
    'holy':    ['..y..', '.ywy.', 'ywwwy', '.ywy.', '..y..'],
    'notes':   ['...wwk', '..w.wk', '.ww.w.', 'www.w.', '.w.ww.', '...www'],
    'soul':    ['.k.k', 'kmwm', 'kmmk', '.km.'],
    'fire':    ['.r..', 'ryr.', 'ryyr', '.rr.'],
    'gflame':  ['.g..', 'gwg.', 'gwGg', '.gg.'],
    'dark':    ['p...p', '.p.p.', '..m..'],
    'spark':   ['y.y', '.w.', 'y.y'],
}
ATK = {
    120: ([(11, 0, 15, 6)], [('thrust', 9, 5)]),                      # Templar: straight thrust
    91:  ([(11, 0, 15, 7)], [('rising', 9, 2)]),                      # Sword Saint: rising cut
    92:  ([(11, 0, 15, 6)], [(BLOW['sword'], 9, 6)]),                 # High King: overhead chop
    104: ([(11, 0, 15, 6)], [(BLOW['sword'], 9, 6), ('dark', 11, 2)]),  # Revenant: cursed blade
    110: ([(11, 0, 15, 7), (12, 8, 15, 13)], [(BLOW['axe'], 9, 7)]),  # Warlord: shoulder chop
    97:  ([(11, 0, 15, 6), (12, 7, 15, 13)], [('sweep', 9, 5)]),      # Bastion: level sweep
    117: ([(11, 0, 15, 15)], [(BLOW['spear'], 9, 6)]),                # Pikeman: long thrust
    103: ([(11, 0, 15, 15)], [(BLOW['spear'], 9, 5), ('spark', 13, 4)]),  # Seraph: holy thrust
    109: ([(11, 0, 15, 15)], [('stab', 9, 6)]),                       # Valkyrie: downward stab
    94:  ([], [('arrow', 9, 6)]),                                     # Ranger: arrow
    114: ([], [('bonearr', 9, 6)]),                                   # Bonebow: bone arrow
    119: ([], [('bolt', 9, 8)]),                                      # Arbalest: bolt
    100: ([], [('ice', 10, 0)]),                                      # Archsage: frost burst
    101: ([], [('holy', 10, 0)]),                                     # Hierophant: holy light
    102: ([], [('notes', 10, 0)]),                                    # Songkeeper: song
    106: ([(8, 0, 15, 2)], [('scythe', 10, 2), ('soul', 1, 1)]),      # Lich: scythe reap and a soul
    107: ([], [('mburst', 11, 2)]),                                     # Herald: orb flare
    111: ([], [('fire', 12, 0)]),                                     # Dark Bishop: fire
    112: ([], [('gflame', 12, 0)]),                                   # Grave Lord: grave flame
}


def blow(px, cid):
    out = [r[:] for r in px]
    boxes, pastes = ATK[cid]
    for x0, y0, x1, y1 in boxes:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1): out[y][x] = 0
    for pat, ox, oy in pastes:
        rows = P[pat] if isinstance(pat, str) else pat
        for j, row in enumerate(rows):
            for i, ch in enumerate(row):
                x, y = ox + i, oy + j
                if ch == '.' or not (0 <= x < 16 and 0 <= y < 16): continue
                out[y][x] = 0 if ch == '_' else M[ch]
    return out


def frames_of(px, cid=None):
    """walk1, walk2 (bob), attack (the class's own blow), guard (crouch), fallen (lying), from one standing drawing"""
    empty = [0] * 16
    walk2 = [empty[:]] + [r[:] for r in px[0:13]] + [px[14][:], px[15][:]]
    if cid in ATK: attack = blow(px, cid)
    else: attack = [empty[:]] + [[0] + r[:15] for r in px[0:12]] + [px[13][:], px[14][:], px[15][:]]
    guard = [empty[:], empty[:]] + [r[:] for r in px[0:12]] + [px[14][:], px[15][:]]
    return [px, walk2, attack, guard, fallen(px)]


def _main_colours(rows):
    from collections import Counter
    c = Counter(v for r in rows for v in r if v not in (0, 14))
    top = [v for v, _ in c.most_common(2)]
    return (top + top + [1, 2])[:2]


def fallen(px):
    """a lying figure, head to the right, in the class's own head / body / boots colours"""
    H, h = _main_colours(px[0:5])
    B, b = _main_colours(px[7:12])
    L, _ = _main_colours(px[14:16])
    T = ['................'] * 10 + [
        '............kkk.',
        '..kkkkkkkk.kHHHk',
        '.kLLkBBBBBkkHHhk',
        '.kLLkBbBBbBkhhk.',
        '.kkLkbbbbbbkkk..',
        '..kkkkkkkkkk....']
    m = {'.': 0, 'k': 14, 'H': H, 'h': h, 'B': B, 'b': b, 'L': L}
    return [[m[c] for c in r] for r in T]


PIX = {cid: frames_of(F(s), cid) for cid, s in DRAW.items()}


# ---------------------------------------------------------------- projectiles (2026-12-09)
# The 16x8 'weapon' tile of a class is what its commander throws in the combat scene (the Lord's fire, the Knight's
# spears). The user asked for a different one for every new class: thunder from a staff, a beam, volleys and so on.
# Drawn flying to the right, letters as above; rows shorter than 16 are padded with '.'.
PROJ = {
    91:  ['......ll', '.......wwl', '...u....wwl', 'uuuu.....wwl', 'uuuu.....wwl', '...u....wwl', '.......wwl', '......ll'],      # wind blade
    92:  ['.....kyy', '......kwyy', '..y.....wyy', 'yyy......wyk', 'yyy......wyk', '..y.....wyy', '......kwyy', '.....kyy'],      # royal sword wave
    104: ['......kp', '.......kpp', '.........mpp', 'pp.......mmpk', 'pp.......mmpk', '.........mpp', '.......kpp', '......kp'],  # cursed crescent
    96:  ['......pm', '.......mmw', '..p.....mmw', 'pppp.....mmw', 'pppp.....mmw', '..p.....mmw', '.......mmw', '......pm'],      # spell blade wave
    94:  ['', '............k.k', 'g..........kywk', 'wgbbbbbbbbbywwyy', 'g..........kywk', '............k.k'],                       # star arrow
    114: ['', '', 'r..........kk', 'rrwwwwwwwwwwwwwl', 'r..........kk'],                                                             # bone arrow
    119: ['', '', '.....l....kkk', 'wl.dddddddkwwk', 'wl.dddddddkwwwl', '.....l....kkk'],                                           # heavy bolt
    117: ['', '', '............kk', 'bbbbbbbbbbbbwwwl', '............kk'],                                                            # javelin
    109: ['', '', 'ww...........k', 'wwbbbbbbbbbbkwk', 'ww.........kwwwl', '.............k'],                                        # winged spear
    95:  ['', '', '..y', 'yybbbbbbbbbbwwwl', '..y'],                                                                                 # golden lance
    118: ['', '.uu', 'uvvu', 'uvvwwwwwwwwwkwk', '...........kwwwl', '.............k'],                                             # paladin lance with a pennant
    105: ['', '', 'p..p.........kk', '.p.pddddddddmmmw', 'p..p.........kk'],                                                     # dark lance
    97:  ['....kkk', '...kwllk', '..kwllbbk', 'l.kwlkbbbbk', '.l.kk..kbbbk', '........kbbk', '.........kk'],                          # thrown axe
    110: ['....kkk', 'r..kyrrk', 'yr.kyrrbk', 'ryrkyrkbbbk', '.r..kk.kbbbk', '........kbbk', '.........kk'],                          # red-hot axe
    100: ['......u', '.....uwu.....u', 'u...uwuwu...uwu', 'wu.uwu.uwu.uwu.w', '.uwwu...uwwwu..u', '..uu.....uuu'],                     # lightning
    101: ['........kyk', '........ywy', '..l.l.kkywykk', 'l.l.l.ywwwwwyy', '..l.l.kkywykk', '........ywy', '........ywy', '........kyk'],  # holy cross
    102: ['..u....u....w', '...u....u....w', '...u....u....w', '....u....u....w', '....u....u....w', '...u....u....w', '...u....u....w', '..u....u....w'],  # song waves
    103: ['', '..y.....y....y', 'yyyyyyyyyyyyyyy', 'wwwwwwwwwwwwwwww', 'wwwwwwwwwwwwwwww', 'yyyyyyyyyyyyyyy', '.....y....y'],      # light beam
    106: ['', '..........kkkk', 'g.g......kwwwwk', '.g.g.g..kwwwwwwk', 'g.g.g.g.kgkwgkwk', '.g.g.g..kwwwwwwk', '.........kwkwk'],   # flying skull
    107: ['', '...........kmmk', 'p.p......kmmwwmk', '.p.pmm..kmmmwwmk', 'p.p.mm..kmmmmmmk', '.........kmmmmk', '...........kk'],   # void orb
    111: ['', '.........p.r', 'p.p....prmrpr', '.p.p..prmyympr', 'p.p.p.prmyympr', '.......prmmrp', '........ppp'],                     # dark fire
    112: ['', '.........G.g', 'G.G....GgwgGg', '.G.G..GgwwwgG', 'G.G.G.GgwwwgG', '.......GgggG', '........GGG'],                    # grave flame
    99:  ['', '.........r.y', 'r.r....ryryr', '.r.r..rywwwyr', 'r.r.r.rywwwyr', '.......ryyyr', '........rrr'],                     # dragon fire
    122: ['', '', '..........ry', 'r.r.....rywyr', '.r.r....rywyr', '..........ry'],                                                # drake spark
    108: ['', '.........d.l', 'd.d....dlrld', '.d.d..dlrrrld', 'd.d.d.dlrrrld', '.......dlllld', '........ddd'],                    # ash ember
    120: ['', '.........kkkk', '..l.....kwwrwwk', '.l.l...kwrrrrrwk', '..l.l..kwwwrwwwk', '........kwwrwwk', '.........kkkk'],      # crusader light
    93:  ['', '.........vvvvv', 'u.u.....v.u.u.v', '.u.u....vuwwwuv', 'u.u.u...vuwwwuv', '........v.u.u.v', '.........vvvvv'],    # rune
    98:  ['..........uuw', '........uuvvuw', '.......uvvvvvuw', 'u.u...uvvvBvvvuw', '.u.u.uvvvBBBvvvu', 'uvuvuvvvBBBBBvvv', '.BBBBBBBBBBBBBBB'],  # tide wave
    121: ['', '', 'g...g..GgG', '.g.g..GgwgG', 'g...g..GgG.....g', '.............gGg', '..............g'],                        # venom
    116: ['', '..........uuu', 'l.l......uwwwu', '.l.l.l..uwwkwku', 'l.l.l...uwwwwwu', '.........uwuwu', '..........u.u'],         # wisp
    123: ['.........wwl', '..........uwl', '...........uwl', 'u.u........uwl', '.u.u.......uwl', '...........uwl', '..........uwl', '.........wwl'],  # moon crescent
    113: ['...g.....g', '....g.....g', '.....g.....g', '......g.....g', '.......g.....g', '........g.....g', '.........g.....g', '..........g'],    # ghoul claws
    124: ['...l.....l', '....w.....w', '.....w.....w', '......w.....w', '.......w.....w', '........w.....w', '.........l.....l', ''],     # wolf claws
    115: ['', '.......k.k', '.l....kdwdk', 'l.l..kdwrwdk', '.l....kdwdk', '.......k.k'],                                                  # reaver's spinning blade
}


def proj(cid):
    rows = PROJ.get(cid)
    if rows is None: return None
    rows = (list(rows) + [''] * 8)[:8]
    for r in rows: assert len(r) <= 16, (cid, r)
    return [[M[c] for c in r.ljust(16, '.')] for r in rows]
