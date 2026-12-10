import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.abspath(__file__ + '/../../../..').replace(os.sep, '/') + '/saga')
import look, orig
from sprites2 import frames, colour, stamp, P, WEAPONS, find
BODY = frames('''
................ ................ ................ ................
................ ................ ................ ................
................ ................ ................ ................
................ ................ ................ ................
..............#. ..............#. ................ ................
.............#o# .............#o# ................ ................
............#a#. ............#a#. ................ ................
...##AA#ss##a1#. ...##AA#ss##a1#. ...##AA#ss#a##.. ................
..#AAAa1#X#Aa#.. ..#AAAa1#X#Aa#.. ..#AAAa1#X#Aaa#. ................
..#Aa11#CXc#a#.. ..#Aa11#CXc#a#.. ..#Aa11#CXc##aao ...##AA#ss#a##..
..#a11#ACXcc#... ..#a11#ACXcc#... ..#a11#ACXcc#... ..#AAAa1#X#Aa#..
..##1#CCXcc2#... ..##1#CCXcc2#... ..##1#CCXcc2#... ..#Aa11#CXc#ao#.
..##XxXXxXXx#... ..##XxXXxXXx#... ..##XxXXxXXx#... ..##XxXXxXXx##..
...#1a#1#a1#.... ...#1a#1a1#..... ..#1a1#.#a1#.... .#1a1#Aa1#1a#...
..#Aa1#.#Aa1#... .#Aa1#.#Aa1#.... .#Aa1#..#Aa1#... #Aa1##..#Aa1#...
.#LLLl#.#LLl#... #LLLl#..#LLl#... #LLLl#..#LLl#... #LLl#...#LLl#...
''', n=4)
HEADS = {
 'hair': P('''
...#####..
..#HHHHh#.
.#HHhHhhh#
#HHh##SSS#
#Hh#SSSSE#
#Hh#SSSs##
#h3#sSs#..
.#3##ss#..''', 10, 8),
 'helm': P('''
...####...
..#HHHh#..
.#HHHhhh#.
#HHhhhhhh#
#Hh######.
#Hh#SSSE#.
#h3#SSs#..
.#3##ss#..''', 10, 8),
 'crown': P('''
..X.X.X...
..#XxXx#..
.#HhhhhH#.
#HHh##SSS#
#Hh#SSSSE#
#Hh#SSSs##
#h3#sSs#..
.#3##ss#..''', 10, 8),
}
def build(head, look_, weapon, shield=None):
    out = []
    anc = [(1, 0), (1, 0), (1, 0), (1, 2)]
    hands = [(14, 5), (14, 5), (15, 9), (13, 11)]
    poses = ['up', 'up', 'raise', 'low']
    for k, f in enumerate(BODY):
        f = [r[:] for r in f]
        stamp(f, HEADS[head], anc[k][0], anc[k][1], keep_outline=True)
        w = WEAPONS[weapon]; art = w[poses[k]] if poses[k] in w else w[list(w)[0]]
        ax, ay = find(art, 'o'); stamp(f, art, hands[k][0] - ax, hands[k][1] - ay); f[hands[k][1]][min(15,hands[k][0])] = 'o'
        if shield:
            import sprites5; stamp(f, sprites5.SHIELDS[shield], 1, 8 if k < 3 else 9)
        out.append(colour(f, look_))
    return out
rows = [('o1', orig.frames(orig.tiles(1))[:2] + orig.frames(orig.tiles(1))[3:5]),
        ('o28', orig.frames(orig.tiles(28))[:2] + orig.frames(orig.tiles(28))[3:5])]
rows.append(('hair', build('hair', dict(armor='steel', cloth='white', head='black', accent='gold'), 'greatsword')))
rows.append(('helm', build('helm', dict(armor='iron', cloth='blue', head='iron', accent='gold'), 'axe', 'tower')))
rows.append(('crown', build('crown', dict(armor='gold', cloth='red', head='black', accent='gold'), 'greatsword', 'kite')))
look.sheet(rows, sys.argv[1], Z=8)
