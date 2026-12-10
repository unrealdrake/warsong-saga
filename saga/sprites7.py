"""Foot units of the new classes, fifth drawing (2026-12-09): side view like the originals.

The user: sprites6 looked childish and "as if not turned sideways like the originals". The originals stand in a
three-quarter view turned to the right: the back of the head / hair / helm fills the left of the head and the face is
a small patch on the right (one eye, a nose at the edge), the shield is carried in front of the body, the weapon is up
at the right, the body is mostly black line work with small patches of colour, and the legs stand apart with both
boots pointing right. These are new drawings in that manner (not recolours). Letters as in sprites6."""
import sprites6 as S6

DRAW = {
    # Templar: great helm with a slit (red glint), white kite shield with a red cross, mail, sword up
    120: '''
...kkkkkk....k..
..kwwlllldk.kwk.
..kwllllllk.klk.
..klllkkkrk.kwk.
..kllldllldkklk.
...kkdlldkkkkwk.
..kdlkkkkkkkyyyk
.kdlkwwrwwkkdsk.
.klkwwwrwwwkdk..
.kdkrrrrrrrkdk..
.kkkwwwrwwwkkk..
..kkwwwrwwwkdk..
..kkkwwrwwklk...
...kkkwwkkldk...
.kklbkkkkkdlbk..
kkbbbkkkkbbbbk..
''',
    # Star Ranger: green hood over the head, face in profile, leather, longbow held up in front
    94: '''
...kkkkk.....kk.
..kgggggkk..kbbk
.kgGGgggggk.kw.k
.kGGGgkkssk.kw.k
.kGGgkskssbkkw.k
..kGgkssbbk.kw.k
.kGGkkkkkksskw.k
kGggkbbbbkbbkw.k
kGgkbdbbdbkk.kbk
kGkkbbbbbbk..kbk
.kkkyyyyyyk..kbk
..kkbbbsbbk..kbk
..kkbbbkbbk...kk
..kbbkkkkbbk....
.kkbskkkkbbsk...
.kbbbkkkkkbbbk..
''',
    # Archsage: blue hood, grey beard in profile, long robe with a gold stole, staff with a gem
    100: '''
....kkkkk....kk.
...kvvvvvk..kuuk
..kvvuvvvvk.kuvk
..kvukkkssk..kk.
..kvkkskssbk.kyk
..kvkswwwsk..kbk
..kpkkwwwk...kbk
.kvvvkkwkvvkkkbk
kvuvvkyykvvkksbk
kvuvkvyyvkvpkbk.
kuvkvuyvvkvpkbk.
kuvkvuyvvvpkkbk.
kvukuvyvvvpkkbk.
kuvkuvyvvvvpkbk.
kkuvvuyvvvvpkkbk
kkkkkkkkkkkkkkbk
''',
    # Warlord: horned iron helm, beard, fur and mail, round shield with a gold boss, big axe up
    110: '''
.w.......kkkk...
.lk.kkkk.kwllk..
..kkllllkkwlllk.
..klllllldkwllk.
..kllkkkkkkkbk..
..kldkskskk.kbk.
...kbbbbbk..kbk.
.kkkkbbbkkkkkbk.
kddddkkbbbksbk..
kdlllldkbbkbk...
kdlwyldkbbkbk...
kdlyyldkbbkk....
kkdlldkbbbbk....
.kkddkkkkbbk....
.kkbbkkkkbbbk...
kkbbbkkkkkbbbk..
''',
    # Sword Saint: topknot, red headband, white coat over dark mail, long blade up
    91: '''
...kkk.......k..
..kbbbk.....kwk.
..kbbbbkk..kwwlk
..kbrrrrssk.kwlk
..kbbbsksbk.kwlk
...kbbsssk..kwlk
...kkkssk..kkwlk
..kwlkkkkkkyyyyk
.kwllwwkwwkskk..
.kwlkwwkwwkkk...
.kwkkwwkwwlk....
..kkkwwkwwlk....
..kkwwlkwwwlk...
..kkwlkkkwwlk...
.kkddkkkkddkk...
kkbbbkkkkbbbbk..
''',
    # High King: gold crown, grey hair and beard, red cloak, gold armour, kite shield with a red lion, sword up
    92: '''
..k.y.y.y....k..
..kyyyyyyk..kwk.
..klbbbbsk..kwlk
..kllbksssk.kwlk
..kllsssssk.kwlk
...klwwwwk..kwlk
.krkkwwwkk.kkwlk
krrkkkkkkkkyyyyk
krkyyyyyykksk...
krkyyryyyykk....
krkyrrryyyk.....
krkyyryyyykk....
.kkkyyyyykdk....
..kkkyyykkdk....
.kkyykkkkyyk....
kkbbbkkkkbbbbk..
''',
    # Bastion: closed helm with a gold crest, tall blue tower shield in front, plate, axe
    97: '''
...kyyyk.....kk.
..kkkkkkk...kwlk
..kllllldk.kwllk
..kllkkkkdkkwllk
..klldllldk.kkk.
...kdldddk..kbk.
.kkkkkkkkkkkkbk.
kvvvvvvvkdlksbk.
kvuvvyvvkldkbk..
kvuyyyyvkdlkbk..
kvuvvyvvkldk....
kvuvvyvvkdlk....
kvuvvvvvkldk....
kvvvvvvvkdk.....
kkkkkkkkkldk....
..kkbbkkkbbbk...
''',
    # Hierophant: tall mitre, face in profile, white robe with a gold stole, crozier
    101: '''
....kkk......kk.
...kwywk....kyyk
...kyyyk....kykk
..kwwywwk...kyk.
..kkkkkkk....kyk
..kwkkssk....kbk
..kwksksbk...kbk
..kkwsssk....kbk
.kwwkksskwwkkkbk
kwlwwkyykwwlksk.
kwlwkwywkwlkbk..
klwkwwywwklkbk..
kwlkwwywwlkkbk..
klwkwwywwwlkbk..
kkwlwwywwwlwkbk.
kkkkkkkkkkkkkkk.
''',
    # Songkeeper: red hair under a blue cap with a white feather, sky coat, golden harp in front
    102: '''
...kkkkk..w.....
..kvvvvvkw......
.kvvvvvvvk......
.kbbbkkssk......
.kbbkskssbk.....
..kbbssssk......
..kkbkssk.......
.kuukkkkkkk.kkk.
kuvvkuuuukkkyyyk
kuvkuuyukkyk.wyk
kuvkuuyukyk.w.yk
kvkuuuyukyk.w.yk
kkkuuuyuukyywwyk
.kkuuuuuukkkkkk.
.kkbbkkkbbk.....
kkbbbkkkkbbbk...
''',
    # Seraph: halo, golden hair, white robe, sky wings on the back, spear up
    103: '''
...kyyyyk....k..
..k.....k...kwk.
uu.kyyyyyk..kwk.
kuukyyyssk..klk.
.kukyysksbk.kbk.
.kuukyssssk.kbk.
.kuuukkssk.kkbk.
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
    # Revenant: dead king, iron crown, grey skin, glowing eye, purple tabard over mail, greatsword
    104: '''
...d.d.d.....k..
..kdddddk...kwk.
..klllllk..kwwlk
..klkkkuuk.kwwlk
..kllllllk.kwwlk
...kkldlk..kwwlk
.kkdlkkkkkkyyyyk
kdllkppkllkkdk..
kdlkppmppkldk...
kdkpppmpppkk....
.kkpmmmmppk.....
..kppmpppkk.....
..kdkpppkdk.....
..kldkkkkldk....
.kkddkkkkddkk...
kkdddkkkkdddk...
''',
    # Lich: skull in profile under a violet hood, robe with green runes, scythe
    106: '''
.........kkkkk..
....kkkk.kwlllwk
...kpppppkkkkkk.
..kppwwwwk..kbk.
..kpwkkwlk..kbk.
..kpwwwgwk..kbk.
..kpkwkwk...kbk.
..kkpkkkpk.kkbk.
.kppppgppppkwbk.
.kppkpgpppkkbk..
.kppkpgpppkkbk..
.kpkppgppppkbk..
.kpkppgpppppkbk.
.kpkppgppppppkbk
kkpppppgpppppkbk
kkkkkkkkkkkkkkkk
''',
    # Herald: hood, white mask in profile with a magenta eye slit, purple robe, glowing orb held out
    107: '''
....kkkkk.......
...kppppppk.....
..kppppppppk....
..kppkkwwwk.....
..kpkwwwmwk.kkk.
..kpkwwwwwk.kmmk
..kkpkkwwkkkmwmk
.kppppkkkpkkkkmk
kpmpppwwkpkskk..
kpmppkwkppkbk...
kmpkpppwppkk....
kmpkppwpppk.....
kpmkpppwpppk....
kmpkppwpppppk...
kkpmpppwpppppk..
kkkkkkkkkkkkkkk.
''',
    # Valkyrie: winged helm, golden braid, steel breastplate, round shield in front, spear up
    109: '''
.w...kkkkk...k..
.wkkkllllk..kwk.
..kkllllllk.kwk.
...kllkkssk.klk.
..kykksksbk.kbk.
..kyykssssk.kbk.
.kyykkssk.kkkbk.
.kyklkkkkkwlksbk
..kkkkkkllkbk...
.klllyllkdlkbk..
klyyyyyllkdkbk..
klyywwyylkkkbk..
kllyyyylkvvk....
.kkkkkkkvvk.....
.kkbbkkkbbk.....
kkbbbkkkkbbbk...
''',
    # Dark Bishop: black hood, red eye in the shadow, crimson robe with gold trim, staff with a red gem
    111: '''
....kkkkk....kk.
...kdkkkdk..kyyk
..kddkkkkdk.kyrk
..kdkkkkkdk..kk.
..kdkkkkrkk..kbk
..kdkkkkkk...kbk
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
    # Grave Lord: crowned skull in profile, teal-green robe, bone staff with a green flame
    112: '''
..k.y.y.y....kk.
..kyyyyyk...kggk
..kwwwwwlk..kgGk
..kwwkkwwk...kk.
..kwwgkwlk...kwk
..kwwwwwlk...kwk
...kwkwkk...kkwk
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
    # Bonebow: skeleton archer, bare skull in profile with a red eye, ragged cloak, bow
    114: '''
...kkkkk.....kk.
..kwwwwwk...kbbk
..kwwwwwwk..kw.k
..kwwwkkrk..kw.k
..kwwwwwwk..kw.k
...kwkwkk...kw.k
..kkkwkkkkkkkw.k
.kBBwkwkkwwk.w.k
kBBkwwwkkBk..kbk
kBkwkwkwkBk..kbk
kkBkwwwkBkk..kbk
.kBkdkdkBk...kbk
.kBkwkwkBk....kk
..kkwkkwk.......
.kkwwkkwwk......
kkwwwkkkwwk.....
''',
    # Pikeman: kettle hat, face in profile, orange padded coat, long pike up
    117: '''
.............k..
....kkkkkk..kwk.
..kkllllldk.klk.
.klllllllldkkwk.
..kkkkkkssk.kbk.
...kbbsksbk.kbk.
...kbssssk..kbk.
..kkkbskkkkkkbk.
.kyykbbkyykksbk.
kybykbbkybykbk..
kyykybbkyyykbk..
kybkkyykkybkbk..
.kkyybbyyykkbk..
..kkdkkkkdk.kbk.
.kkbbkkkkbbk.kk.
kkbbbkkkkbbbk...
''',
    # Arbalest: sallet with a visor slit, face below, leather, green tabard, crossbow held level
    119: '''
................
....kkkkkk......
...kllllldk.....
..klllllllldk...
..kkkkkkkkkk....
...kbkkskk......
...kbssssk......
..kkkssskkk.k...
.kbbkgggkbbkwk..
kbsbkgygkkkkkkkk
kbbkggggsbbbbbbk
kbkkggygkkkkkkkk
.kkkgggggk..kwk.
..kkdkkkdk...k..
.kkbbkkkbbk.....
kkbbbkkkkbbbk...
''',
}

PIX = {cid: S6.frames_of(S6.F(s), cid) for cid, s in DRAW.items()}
