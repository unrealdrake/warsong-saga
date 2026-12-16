"""Enemy commanders 110 Warlord, 111 Dark Bishop, 112 Grave Lord - stand frames, 24x24, hand-drawn letter grids.
Concepts from the story: Warlord = Geryon/Momus/Kord, heavy iron barbarian commander (horned helm, great axe);
Dark Bishop = Crane, a bishop in dark purple (mitre with a gold cross, hooked crozier); Grave Lord = Vorn, "I gather the
dead for the Pale King" (ragged shroud, bone pauldrons, a censer on a chain burning green)."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from draw import grid
def fit(rows):
    out = []
    for r in rows:
        while len(r) > 24 and '..' in r.rstrip('.'):     # a long gap between the figure and the prop: shrink it
            i = r.index('..', len(r) - len(r.lstrip('.')) + 1 if r.startswith('.') else 0)
            r = r[:i] + r[i + 1:]
        assert len(r) <= 24, (len(r), r)
        out.append(r + '.' * (24 - len(r)))
    return out + ['.' * 24] * (24 - len(out))
WARLORD = fit([
'',
'..l...........yy',
'..ll.....lll..yyyy',
'...ld.llllddk.yyyyy',
'...ldlddddddk.ykyyy',
'....kdkssskkd..yyy',
'.....dksskkwd...kb',
'....kddkssssdk..kb',
'..bbbdddddddkdk.kb',
'.bbbbbllldddddk.kb',
'bbbbblllddddnrk.kbk',
'bbbbbllldddddrkkkbk',
'.bbbbdlldddnkrkssbk',
'..bbbddldddnkrkssbk',
'..kbbyyyyyyyyyk.kb',
'....kdddllddnrk.kb',
'....kdddllddnnk.kb',
'....kdddk.kdnnk.kb',
'....kddk...kddk.kb',
'....kddk...kddk.kb',
'...kllddk..kllddk',
'..kbbbbbk..kbbbbbk',
'..______________',
])
BISHOP = fit([
'..........y',
'.........yyy',
'........pppppp',
'.......ppyyyppp',
'.......pppyppp.....yy',
'......kppyyypk....yyyy',
'.......ksssssk....y..y',
'.......kwrkwrk.....y',
'.......ksssssk.....y',
'......kkpsssk.pp...b',
'.....kpppyyypppk...b',
'....kpppyppypppk...b',
'...kppppyppypppks..b',
'...kppnpyppypnppkss.b',
'...kppnpyyyypnpk...b',
'...kpnnpppppnnpk...b',
'..kppnnpppppnnppk..b',
'..kpnnnpppppnnnpk..b',
'..kpnnnppyypnnnpk..b',
'..kpnnnnppppnnnpk..b',
'.kppnnnnnppnnnnppk.b',
'.kyyyyyyyyyyyyyyyk.b',
'..______________..',
])
GRAVE = fit([
'.........kkkk',
'........kddddk',
'.......kddnndk',
'.......kdnwwnk',
'.......kdwkkwk',
'.......kdwwlk',
'........kwkwk',
'.....kk..kwwk..........k',
'....kwlk.kddkk.........k',
'...kwllwkddddwk........k',
'...klwwlddwlddk........k',
'....kdkdkwlwddk........k',
'....kddddkwlwdkss......k',
'....kddddkwlwdksk......k',
'....kdnddkwlwdnk.......k',
'....kdnddddddddk......kk',
'....kddndddddddk.....kyyk',
'....kdnddndddddk....kygggk',
'....kddnddnddddk....kgwggk',
'....kdddndddnddk.....kggk',
'....kdddnddddndk......kk',
'...kddkddkddkddk',
'...kkdkkdkkdkkdk',
'....______________',
])
for n in 'WARLORD BISHOP GRAVE'.split(): assert len(globals()[n]) == 24
NUM = grid(WARLORD, 24)
FRAMES = [grid(WARLORD, 24), grid(BISHOP, 24), grid(GRAVE, 24)]
