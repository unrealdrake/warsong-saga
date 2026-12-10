import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.abspath(__file__ + '/../../../..').replace(os.sep, '/') + '/saga')
import look, orig, sprites5 as S5, sprites2_classes as SC
from sprites2 import colour, frames
RIDER = dict(frames=frames('''
................ ................ ................ ................ ................
................ ................ ................ ................ ................
...........###.. ...........###.. ...........###.. ...........###.. ................
..........#BBb#. ..........#BBb#. ..........#BBb#. ..........#BBb#. ................
.........#BBbbM# .........#BBbbM# .........#BBbbM# .........#BBbbM# ................
.........#Bb#E## .........#Bb#E## .........#Bb#E## .........#Bb#E## ................
........#BBb#bb# ........#BBb#bb# ........#BBb#bb# ........#BBb#bb# ................
.##AA#ss#BBb###. .##AA#ss#BBb###. .##AA#ss#BBb###. .##AA#ss#BBb###. ...........###..
#AWAa1#a#Bbb#... #AWAa1#a#Bbb#... #AWAa1#a#Bbb#... #AWAa1#a#Bbb#... ..#######.#BBb#.
#Aa11#Cc#Bbbb#.. #Aa11#Cc#Bbbb#.. #Aa11#Cc#Bbbb#.. #Aa11#Cc#Bbbb#.. .#HHh#SAa#BBbbM#
#MXXxLlXXBBbbb#. #MXXxLlXXBBbbb#. #MXXxLlXXBBbbb#. #MXXxLlXXBBbbb#. .#Hh3#Aa1#Bb#E#.
#MBBBLlBBBBBbb#. #MBBBLlBBBBBbb#. #MBBBLlBBBBBbb#. #MBBBLlBBBBBbb#. #MBBB#Cc#BBbbb#.
#M#bBbbbbbbBb4#. #M#bBbbbbbbBb4#. #M#bBbbbbbbBb4#. #M#bBbbbbbbBb4#. #MBbbbbbbbbbbB4#
.#.#bb4##bbb4#.. .#.#bb4##bbb4#.. .#.#bb4##bbb4#.. .#.#bb4##bbb4#.. #M#bbbbbbbbbb4#.
...#b4#..#b#4#.. ..#b#4#...#b4#.. .#b#..4#..#b#4#. ...#b4#..#b#4#.. .###############
...#1#1#..#1#1#. .#1#.#1#..#1#1#. #1#...#1#.#1#1#. ...#1#1#..#1#1#. ................
'''), head=[(0, 0), (0, 0), (0, 0), (0, 0), None],
    hand=[(7, 8), (7, 8), (7, 7), (7, 8), None],
    pose=['up', 'up', 'raise', 'low', None],
    shield=[(0, 7), (0, 7), (0, 7), (0, 7), None])
cl = [93, 95, 96, 105, 115, 118]
rows = [('o12', orig.frames(orig.tiles(12))[:2]), ('o15', orig.frames(orig.tiles(15))[:2])]
for c in cl:
    base, head, weapon, shield, lk = SC.C[c]
    fr = S5.build(RIDER, head, weapon, shield)
    old = orig.frames(SC.resource(c))
    rows.append((str(c), [colour(f, lk) for f in fr] + [[[0]]] + old[:2]))
look.sheet(rows, sys.argv[1], Z=6)
