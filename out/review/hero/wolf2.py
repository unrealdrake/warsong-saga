"""Dire Wolf 124 v2 (mercenary, big 24x24): about to pounce - head high on the right with the jaws open (red mouth,
white fangs), gold eye, ears laid back, bristling mane on the neck, the body sloping down-left to crouched hind legs,
near foreleg planted, far foreleg raised; charcoal fur with a silver top light. User: v1 'the weakest, ugly,
do it some other way'."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from draw import grid
S = [
'........................',  # 0
'........................',  # 1
'........................',  # 2
'........................',  # 3
'...........k.k.k........',  # 4
'.........kkdkdkdkk......',  # 5
'.......kkdllllllldk.....',  # 6
'....kkkdllllllllllldk...',  # 7
'..kkdllllldddddlllk..k..',  # 8
'.kdlllddddddddddddkkkdk.',  # 9
'kdlkdddddddddddddkdlldk.',  # 10
'kdlkdddddddddddddkdlylkk',  # 11
'kdlkddnnnddddnndkdllllwk',  # 12
'kdkkdnnkknnddnndkdkkkkkk',  # 13
'kdk.kdnk.kddnnkkkwkwk...',  # 14
'.kk.kdnk.kddkk..kdddk...',  # 15
'....kdnk.kdlk..kdlk.....',  # 16
'...kdnk..kdlk..kdlk.....',  # 17
'...kdnk..kdlk..kdlk.....',  # 18
'....kdnk.kdlk..kdlk.....',  # 19
'....kdnk.kdlk..kdlk.....',  # 20
'...kwkwk.kwkwk.kwkwk....',  # 21
'........................',  # 22
'........................',  # 23
]
NUM = grid(S, 24)
if __name__ == '__main__':
    for i, r in enumerate(S): print('%2d %s' % (i, r))
