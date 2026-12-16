"""Enemy commanders 110-112, v4: redrawn by hand at the level of the approved big heroes (3/4 faces, slim adults,
3 tones, black separators). Stand frames 24x24.
110 Warlord (Geryon / Kord): horned steel helm with a gold band, bearded face 3/4, brown fur mantle, dark iron plate,
    red cloak behind, gold belt, bearded steel axe on a long haft gripped by the near fist.
111 Dark Bishop (Crane): tall purple mitre with gold edges and a cross, pale gaunt face 3/4 with a grey beard,
    purple chasuble over a black cassock, a gold stole hanging in front, an open black book in the far hand,
    gold crozier with a spiral hook and a red gem.
112 Grave Lord (Vorn, "I gather the dead for the Pale King"): bald gaunt grey head with sunken eyes and green glints,
    a mantle of bones (skull pauldron, rib collar), tattered black-and-grey shroud, a staff with a hanging censer
    burning green."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from draw import grid
W = 24
def canvas(rows):
    G = [list(r.ljust(W, '.')) for r in rows] + [list('.' * W) for _ in range(W - len(rows))]
    for r in G: assert len(r) == W, (len(r), ''.join(r))
    return G
def put(G, y, x, t):
    for i, c in enumerate(t):
        if c != ' ': G[y][x + i] = c
def rows(G): return [''.join(r) for r in G]

# ---------------- 110 Warlord ----------------
G = canvas([
'',
'..kk...........kk',
'.kwlk.........kwk',
'.kldk..kkkkk..kdk',
'..kdlkkwwlllkkdlk',
'...kddkwlllllddk',
'....kkdydddyddk',
'.....kdlskksk',
'.....kddsssssk',
'...kkkdkrsrrrkk',
'..kbsbbkrrrrbkbsk',
'.kbssbbbkbbbkbssbk',
'.krbbkbkllldkbbbk',
'.krrkkwllllddkkdk',
'.krrkdlwllldddkdlk',
'.krrkdllkkkdddkssk',
'.krrkkyyyrryyykssk',
'.krrkbbbkbkbbbkkk',
'.krrkbsbkbkbbbk',
'.krrkkdlk.kdldk',
'.krrk.kdlk.kddk',
'..krkkllk..kldk',
'..kkkdddk.kdddk',
'...______________',
])
# axe: haft col 18, bearded steel blade at the right, the near fist grips it
put(G, 1, 17, 'kyk')
put(G, 2, 17, 'kbkkk')
put(G, 3, 17, 'kbkwk')
put(G, 4, 17, 'kbkwlk')
put(G, 5, 17, 'kbkwldk')
put(G, 6, 17, 'kbklldk')
put(G, 7, 17, 'kbklldk')
put(G, 8, 17, 'kbkldk')
put(G, 9, 17, 'kbkdk')
put(G, 10, 17, 'kbkk')
for y in range(11, 22): put(G, y, 17, 'kbk')
put(G, 22, 17, 'kdk')
put(G, 14, 16, 'kssk'); put(G, 15, 16, 'kssk')
WARLORD = rows(G)

# ---------------- 111 Dark Bishop ----------------
G = canvas([
'.........kk',
'........kppk',
'.......kpypnk',
'.......kyyynk',
'......kppypnnk',
'......kppypnnk',
'......kyyyyyyk',
'......kpklssk',
'......kpklsksk',
'......kpklsssk',
'......kpkwlwlk',
'.....kkpkkwlkkk',
'....kpppkyykppk',
'...kppppkykkpnnk',
'...kpppkyyyknpnk',
'...kppnkyryknpnk',
'...kpnnkyyyknnnk',
'...kpnnkyyyknnnk',
'..kppnnkyyykpnnk',
'..kpnnnkynykpnnnk',
'..kpnnnkyyykpnnnk',
'..kyyyykdddkyyyyk',
'...kdddk...kdddk',
'..______________',
])
# far hand holds an open black book at the chest; near hand grips the crozier
put(G, 12, 0, 'kkkkkk')
put(G, 13, 0, 'kwlwlk')
put(G, 14, 0, 'kndndk')
put(G, 15, 1, 'kssk')
put(G, 12, 15, 'kpk')
put(G, 13, 16, 'kssk')
put(G, 0, 19, 'kkk')
put(G, 1, 18, 'kyyyk')
put(G, 2, 17, 'kyk kyk')
put(G, 3, 17, 'kyk kyk')
put(G, 4, 18, 'kk kyk')
put(G, 5, 20, 'kyk')
put(G, 6, 19, 'kryk')
put(G, 7, 19, 'kyk')
for y in range(8, 23): put(G, y, 19, 'kbk')
put(G, 13, 18, 'sk')
BISHOP = rows(G)

# ---------------- 112 Grave Lord ----------------
G = canvas([
'........w.w.w',
'.......kwkwkwk',
'......kdwwwwwk',
'.....kddkllllk',
'.....kddkwkglk',
'.....kddklllk',
'.....kdddkldk',
'....kdddddkkk',
'...kllddddkwwkk',
'..kldlddddkwkwkdk',
'..kldlddddwlkkdnnk',
'..kldlkddlwkddnnk',
'..klddkdlwkdddnkss',
'..klddkdwkddddnkss',
'..klddkwkdddddnk',
'..klddwkdkddddnk',
'..kldwkddkdddnnk',
'..klwkddkddddnnk',
'.klldddkdddkddnnk',
'.kldddkddddkdddnk',
'.kldddkdddkddddnk',
'.kldkdddkddkdkdnk',
'.kdk.kdk.kdk.kdk',
'...______________',
])
# censer swinging on a chain from the near fist (no staff: the Lich has one)
put(G, 13, 18, 'k')
put(G, 14, 18, 'dk')
put(G, 15, 19, 'k')
put(G, 16, 19, 'kyyk')
put(G, 17, 18, 'kyGgyk')
put(G, 18, 18, 'kgwggk')
put(G, 19, 18, 'kygGyk')
put(G, 20, 19, 'kyyk')
put(G, 15, 21, '+')
put(G, 14, 22, '+')
GRAVE = rows(G)

for n in 'WARLORD BISHOP GRAVE'.split():
    assert len(globals()[n]) == W and all(len(r) == W for r in globals()[n]), n
NUM = grid(WARLORD, W)
FRAMES = [grid(WARLORD, W), grid(BISHOP, W), grid(GRAVE, W)]

# ---- detail pass (crumbs ~7 -> target 14+): fur tufts, rivets, plate lines, folds, grip bands, embroidery ----
WARLORD = """
........................
..kk...........kkkyk....
.kwlk.........kwkkbkkk..
.kldk..kkkkk..kdkkdkwk..
..kdlkkwwlwlkkdlkkbkwlk.
...kddkwldlllddk.kbkwldk
....kkdydddyddk..kbkwldk
.....kdlskksk....kbklldk
.....kddsssbsk...kbkldk.
...kkkdkrsrrrkk..kdkdk..
..kbskbkrbrrbkbskkbkk...
.kbsksbbkrbrkbskbkbk....
.krrbkbkwlldkbkbkkbk....
.krrbkkwlwlddkkdkkdk....
.krrbkdlwlkdddkdkssk....
.krrbkdlkkkdkdkskssk....
.krrbkyyyrryyyksskbk....
.krrbkbsbkbsbbkkkkdk....
.krrbkbbbkbbbbk..kbk....
.krrbkkdlk.kdldk.kbk....
.krrbk.kwlk.kldk.kbk....
..krkkllk..kldk..kbk....
..kkkddwdk.kdwdk.kdk....
...______________.......
""".split()
BISHOP = """
.........kk........kkk..
........kppk......kyyyk.
.......kpypnk....kyk.kyk
.......kyyynk....kyk.kyk
......kppypnnk....kk.kyk
......kpwypnnk......kyk.
......kywyyyyk.....kryk.
......kpklssk......kwyk.
......kpklsksk.....kbk..
......kpkllsdk.....kbk..
......kpkwlwlk.....kbk..
.....kkpkkwlkkk....kdk..
kkkkkkppkyykppkkpk.kbk..
kwlwlkppkykkpnnkksskbk..
kndndkpkywyknpnk...kbk..
.ksskpnkyryknpnk...kbk..
...kpnnkywyknpnk...kdk..
...kpnnkyyyknpnk...kbk..
..kppnnkywykpnpk...kbk..
..kpnnnkynykpnpnk..kbk..
..kpnnnkywykpnpnk..kbk..
..kyryykdddkyyryk..kbk..
...kdddk...kdddk...kdk..
..______________........
""".split()
GRAVE = """
........w.w.w...........
.......kwkwkwk..........
......kdwywywk..........
.....kddkllllk..........
.....kddkwkglk..........
.....kldklldk...........
.....kdddkldk...........
....kldddkkkk...........
...kllddddkwwkk.........
..kldlddddkwkwkdk.......
..kldlddddwlkkdnnk......
..kldlkddlwkddnnk.......
..klddkdlwkdkdnkss......
..klddkdwkddddnkssk.....
..klddkwkdddkdnk..dk..+.
..kldkwlkdkddknk...k.+..
..kldwkddkdddnnk...kyyk.
..klwkddkddkdnnk..kyGgyk
.klldddkdddkddnnk.kgwggk
.kldkddkdddkdndnk.kygGyk
.kldddkdddkdddnnk..kyyk.
.kldkdddkddkdkdnk.......
.kdk.kdk.kdk.kdk........
...______________.......
""".split()
for n in 'WARLORD BISHOP GRAVE'.split():
    assert len(globals()[n]) == W and all(len(r) == W for r in globals()[n]), (n, [len(r) for r in globals()[n]])
NUM = grid(WARLORD, W)
FRAMES = [grid(WARLORD, W), grid(BISHOP, W), grid(GRAVE, W)]

# ---- v5 (user 2026-12-16): warlord horns were round "rabbit ears" and the head too big -> thin pointed bull horns,
# helm 1 px narrower; bishop was a triangle and an unserious old man -> dark take on the ancestor 46 archbishop:
# tall hood-mitre, shadowed stern face with a red eye, brown mantle with a gold trim, gold-and-brown front panel
# with a cross, straight robe, red under-robe, gold star-cross staff; grave lord was smeared grey -> dark navy shroud
# so the bone crown, face, vertebra sash and hands read.
WARLORD = """
........................
.................kyk....
...w...........w.kbkkk..
....l...kkkk..l..kdkwk..
.....l.kwwllkl...kbkwlk.
......dwlllldd...kbkwldk
......kdydydk....kbkwldk
......kdsskssk...kbklldk
......kdsssssk...kbkldk.
....kkkdrrsrrkk..kdkdk..
""".split() + WARLORD[10:]
BISHOP = """
..........kk.......k....
.........kwpk.....kwk...
.........kpyk....kkykk..
........kpyyyk..kywwwyk.
........kppynk...kkrkk..
.......kppkkknk...kyk...
.......kpkssksk...kbk...
.......kpkbsssk...kbk...
......kkppkbskkk..kbk...
.....kssbykkkysbk.kbk...
....ksbsbyrysbsbbkkyk...
....kybybkkkkkbybykssk..
.....kkpnyyynnkk..kssk..
.....kuunypynnnk..kbk...
.....kuunyyynnnk..kbk...
.....kuunypynnnk..kyk...
.....kuknypynnnk..kbk...
.....kuknypynnkk..kbk...
.....kuknyyynnkk..kbk...
.....kuunyrynnnk..kbk...
.....kuunyrynnnk..kyk...
.....kyyyyryyyyk..kbk...
......kdk...kdk...kdk...
...______________.......
""".split()
GRAVE = """
........w.w.w...........
.......kwkwkwk..........
......knwywywk..........
.....kddkllllk..........
.....kddkwkglk..........
.....kddklldk...........
.....knnnkldk...........
....kdnnnkkkk...........
...kddnnnnkwwknk........
..kdndnnnnkwkwkdnk......
..kdndnnnnwlkkkddnk.....
..kdndnnnlwknnkkdnnk....
..kdnnnnlwknnnk.kdnnk...
..kdnnnnwknnnnk..kkdnkk.
..kdnnkwkdnnnnk...kklwk.
..kdnkwlkdnnnnk....kdk..
..kdnwkkndnnnnk....kdk..
..kdwknkndnkndnk..kyyk..
.kddnnnkndnkndnk.kygGyk.
.kdnnnnkndnkndnk.kgwggk.
.kdnnnnkndnkddnk.kyGgyk.
.kdnnnnkndnkndnk..kyyk..
.kdk.kdk.kdk.kdk........
...______________.......
""".split()
for n in 'WARLORD BISHOP GRAVE'.split():
    assert len(globals()[n]) == W and all(len(r) == W for r in globals()[n]), (n, [len(r) for r in globals()[n]])
NUM = grid(WARLORD, W)
FRAMES = [grid(WARLORD, W), grid(BISHOP, W), grid(GRAVE, W)]
if __name__ == '__main__':
    for n in 'WARLORD BISHOP GRAVE'.split(): print('\n'.join(globals()[n])); print()
