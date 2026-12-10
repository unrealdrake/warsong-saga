import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.abspath(__file__ + '/../../../..').replace(os.sep, '/') + '/saga')
import look, orig
from sprites2 import frames, colour, stamp, P
BODY = frames('''
................ ................ ................ ................ ................
................ ................ ................ ................ ................
................ ................ ................ ................ ................
................ ................ ................ ................ ................
................ ................ ................ ................ ................
................ ................ ................ ................ ................
................ ................ ................ ................ ................
...##AA#ss#Aa#.. ...##AA#ss#Aa#.. ....##AA#ss#Aa#. ................ ................
..#AAAa1#XX#Aa#. ..#AAAa1#XX#Aa#. ...#AAAa1#XX#Aao ................ ................
..#Aa11#CXXc#a1# ..#Aa11#CXXc#a1# ...#Aa11#CXXc#a# ...##AA#ss#Aa#.. ................
..#a11#ACCcc#o#. ..#a11#ACCcc#o#. ...#a11#ACCcc##. ..#AAAa1#XX#Aa#. ...#####........
...##XxXXXxXx#.. ...##XxXXXxXx#.. ....##XxXXXxXx#. ..#Aa11#CXXc#a1# ..#HHHhh####....
...#CCc2#Cc22#.. ...#CCc2#Cc22#.. ...#CCc2##Cc22#. ..#a11#ACCcc#o#. .#HHh#SSs#AAa##.
...#Aa1#.#Aa1#.. ..#Aa1#..#Aa1#.. ..#Aa1#...#Aa1#. ..##XxXXXxXx##.. .#Hh3#sE#Aa1#CC#
..#LLl#...#LLl#. .#LLl#....#Ll#.. .#LLl#....#LLl#. .#Cc2#Aa1#Cc2#.. ..###XxXXxCc2LLl
..####....####.. .####.....####.. .####.....####.. #LLl####.#LLl#.. ...############.
''')
HEADS = {
 'helm': P('''
...####..
..#AAAa#.
.#AAAaaa#
.#Aa#####
.#Aa#SSE#
.#a1#Ss#.
..##1##..''', 9, 7),
 'sallet': P('''
..#####..
.#AAAAa#.
#AAAaaaa#
#Aa######
.#a#SS#E#
.#1#sSs#.
..####...''', 9, 7),
 'hair': P('''
..####...
.#HHHh##.
#HHhhhhh#
#Hh#SSS##
#h3#SSE#.
.#3#sSs#.
..#####..''', 9, 7),
 'crown': P('''
.X.X.X...
.#XxXx#..
#HhhhhH#.
#Hh#SSSS#
#h3#SSE#.
.#3#sSs#.
..#####..''', 9, 7),
 'hood': P('''
..#####..
.#HHHHh#.
#HHHhhhh#
#Hh#SSS#.
#Hh#SSE#.
#Hhh#ss#.
.######..''', 9, 7),
 'horns': P('''
X.......X
#X####.X#
.#AAAa#x.
#AAAaaa#.
#Aa#####.
#Aa#EEE#.
.#####...''', 9, 7),
}
def build(head, look_):
    out = []
    anc = [(3, 1), (3, 1), (4, 1), (3, 3)]
    for k, f in enumerate(BODY):
        f = [r[:] for r in f]
        if k < 4: stamp(f, HEADS[head], anc[k][0], anc[k][1], keep_outline=True)
        out.append(colour(f, look_))
    return out
rows = [('o1', orig.frames(orig.tiles(1))[:2] + orig.frames(orig.tiles(1))[3:6]),
        ('o7', orig.frames(orig.tiles(7))[:2] + orig.frames(orig.tiles(7))[3:6])]
for hd, lk in (('helm', dict(armor='steel', cloth='blue', accent='gold')), ('sallet', dict(armor='iron', cloth='red', accent='gold')),
               ('hair', dict(armor='steel', cloth='white', head='black', accent='gold')), ('crown', dict(armor='gold', cloth='red', head='brown', accent='gold')),
               ('hood', dict(armor='brown', cloth='green', head='green', accent='yellow')), ('horns', dict(armor='iron', cloth='crimson', accent='bone'))):
    rows.append((hd, build(hd, lk)))
look.sheet(rows, sys.argv[1], Z=6)
