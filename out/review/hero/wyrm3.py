"""Ash Wyrm 108 v3 - "still childish": small head on a long thin neck, spined back, big bat wing with finger
bones, thin jointed legs, long tail - the proportions of the original drakes 57/58 (head ~1/6 of the length),
dense scale texture like theirs. Ash hide l/d/n, smouldering belly plates b/r (muted, no bright yellow mass)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from draw import grid
S = [
'........................',
'......kk................',
'.....kllk.......kk......',
'....kldnlk.....kldkkk...',
'...kldnnnlk....kddllldk.',
'..kldnknnnlk..kdkrdddlkk',
'.kldnknnknnlk.kddkkkkkk.',
'kldnknnknnnnlkkdlk......',
'kdnknnknnnnnklkdk.......',
'knknnknnnnnkldkdlk......',
'kknnknnnnnkldkddk.......',
'..kknnnnkkldldlbk.......',
'....kkkkldldldlbrk......',
'......kldldldddbrbk.....',
'.....kldldddddbrbkk.....',
'....kldldddndbrbkkdk....',
'...kldddndnnbrbk.kdlk...',
'..kldkdnnnnbbbk..kdlk...',
'.kldk.kdkkkkkk..kdlk....',
'kldk..kdlk......kkldk...',
'kdk...kkdlk......kllk...',
'kk...kdlnk.........k....',
'....kldkld..............',
'........................',
]
NUM = grid(S, 24)
