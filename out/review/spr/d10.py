import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.abspath(__file__ + '/../../../..').replace(os.sep, '/') + '/saga')
import look, orig, sprites5 as S5, sprites2_classes as SC
from sprites2 import colour, frames, P
INF = dict(frames=frames('''
................ ................ ................ ................ ................
................ ................ ................ ................ ................
................ ................ ................ ................ ................
................ ................ ................ ................ ................
................ ................ ................ ................ ................
................ ................ ................ ................ ................
................ ................ ................ ................ ................
.##AAa#CCc##a#.. .##AAa#CCc##a#.. .##AAa#CCc#a#... ................ ................
#AWa1#CXc#Aa#... #AWa1#CXc#Aa#... #AWa1#CXc#Aa##.. ................ ................
#Aa1#ACXc#a1#... #Aa1#ACXc#a1#... #Aa1#ACXc#Aaa1#. .##AAa#CCc#a#... ................
.#1#AACXcc##.... .#1#AACXcc##.... .#1#AACXcc####.. #AWa1#CXc#Aa#... ...#####........
.##AaCCXcc2#.... .##AaCCXcc2#.... .##AaCCXcc2#.... #Aa1#ACXc#a1#... ..#HHHhh####....
..#XxXXxXXx#.... ..#XxXXxXXx#.... ..#XxXXxXXx#.... .#XxXXxXXxx#.... .#HHh#SSs#AAa##.
..#a1#.#Aa1#.... ..#a1a#Aa1#..... .#a1#..#Aa1#.... .#a1##Aa#a1#.... .#Hh3#sE#Aa1#XC#
.#AW1#.#AW1#.... .#AW1##AW1#..... #AW1#..#AW1#.... #AW1#.#AW1##... ..###XxXXx1a1LLl
#LLLl#.#LLLl#... .#LLl##LLLl#.... #LLl#..#LLLl#... #LLl#.#LLLl#... ...############.
'''), head=[(2, 0), (2, 0), (2, 0), (2, 3), (1, 11)],
    hand=[(12, 6), (12, 6), (14, 9), (12, 10), None],
    pose=['up', 'up', 'raise', 'up', None],
    shield=[(2, 7), (2, 7), (2, 7), (2, 10), None])
H = {
 'hair': P('''
..######..
.#HHHHhh#.
#HHhHhhhh#
#Hhh#hhhh#
#h#SSSSs3#
#h#SE#SE##
.#3#SSs##.
..##sss#..''', 10, 8),
 'helm': P('''
...####...
..#HWHh#..
.#HHHhhh#.
#HHhhhhhh#
#H########
#h#SE#SE##
.##sSSs3#.
..##sss#..''', 10, 8),
}
cl = [91, 97, 110, 120, 94, 119]
rows = [('o1', orig.frames(orig.tiles(1))[:2] + orig.frames(orig.tiles(1))[3:5])]
for c in cl:
    base, head, weapon, shield, lk = SC.C[c]
    S5.HEADS.update(H)
    fr = S5.build(INF, head, weapon, shield)
    rows.append((str(c), [colour(f, lk) for f in fr]))
look.sheet(rows, sys.argv[1], Z=8)
