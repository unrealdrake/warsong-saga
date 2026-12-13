"""Death Knight 105 v2 - hand-drawn 24x24 stand frame (scythe). Layout follows the original riders (10, 13):
rider on the left, the horse's neck and head rise to the upper right, short legs; own pixels, not a recolour."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from draw import grid
S = [
'.....k....k...kkkkkk....',
'.....lk..kl..kwwwwwlkk..',
'......lkkkl..kdkkkkllldk',
'.....kdllldk.kdk....kkld',
'.....kllldkk.kd...kk..k.',
'.....kdkkkrk.kd..kddkk..',
'.....kndddnk.kd.kdlldk..',
'....krkkkkkkkkd.kdlrddk.',
'...krrkldlldnkkkdlldnddk',
'...krbkllddkkdlkdlddknnk',
'...krbkddddnkdllkdddkkkk',
'..krrbkkndnnkkkkldnk.kk.',
'..kbrbkrrbrrrkkldldnk...',
'.kdkbkrrrbrrrrkldldnk...',
'kdlkkrrrrbrrrrrkldnnk...',
'kdkdkyyyyyyyyyykdddnk...',
'kdkdllllldddddddddnnk...',
'kd.kdldddnnnnnnnddnk....',
'.k.kdlkknnkkkkkkdknk....',
'...kldknk.....kldknk....',
'...kldknk.....kldknk....',
'...kldknk.....kldknk....',
'..kkdnkkk....kkdnkkk....',
'........................',
]
NUM = grid(S, 24)

def _detail(S):
    g = [list(r) for r in S]
    for x, y, c in [
        (6, 3, 'w'), (7, 8, 'w'), (8, 9, 'd'), (9, 8, 'k'),            # helm and pauldron glints, pauldron plate line
        (14, 9, 'w'),                                                  # gauntlet knuckle glint
        (16, 8, 'n'), (16, 10, 'n'), (15, 12, 'n'), (16, 6, 'n'),      # mane strands down the neck
        (18, 6, 'w'), (17, 13, 'w'), (16, 15, 'l'), (17, 15, 'd'),     # brow and chest glints, shoulder muscle
        (4, 16, 'w'), (5, 15, 'l'), (8, 17, 'k'), (12, 16, 'n'),       # rump glint, haunch line, belly fold
        (4, 19, 'w'), (16, 19, 'w'), (5, 21, 'n'), (17, 21, 'n'),      # knee glints, fetlocks
        (9, 13, 'k'), (12, 12, 'b'), (7, 14, 'b'), (11, 14, 'b'),      # caparison folds
        (1, 15, 'n'), (2, 13, 'n'),                                    # tail strands
    ]:
        g[y][x] = c
    return [''.join(r) for r in g]
S = _detail(S)
NUM = grid(S, 24)
