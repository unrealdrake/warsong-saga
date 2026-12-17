"""Templar 120 (mercenary, small 16x16, ancestor 79 knight pose and density): a white great helm with a black eye
slit, a white surcoat with a red cross over mail, a kite shield at the back, a raised sword."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from draw import grid
ST = [
'.....kkkkk....kk',
'...kkllwwwk..kwk',
'..klllwwwwk.kwlk',
'.kllkkkkkkkkwlk.',
'.kklllwlwkykkk..',
'.kkkkkllkksyk...',
'.kllkkkkkkkkk...',
'.kldkwwrwwkk....',
'.kdlkwrrrwk.....',
'.kldkwwrwwk.....',
'.kdlkwwrwwk.....',
'..kkkyyyykk.....',
'...kkdlldk......',
'...kldkkdlk.....',
'...kdlkkldk.....',
'..kkllkkkllk....',
]
W1 = list(ST)
W1[12] = '...kdlkkldk.....'
W1[13] = '..kldk..kdlk....'
W1[14] = '..kdlk..kldk....'
W1[15] = '.kkllk..kkllk...'
W2 = list(ST)
W2[12] = '....kdlldk......'
W2[13] = '....kldldk......'
W2[14] = '....kldlk.......'
W2[15] = '...kkllllk......'
ATK = [
'.....kkkkk......',
'...kkllwwwk.....',
'..klllwwwwk.....',
'.kllkkkkkkk.....',
'.kklllwlwkk.....',
'.kkkkkllkkkk....',
'.kllkkkkkllkkkkk',
'.kldkwwrwkkydllw',
'.kdlkwrrrwkkkkkk',
'.kldkwwrwwk.....',
'.kdlkwwrwwk.....',
'..kkkyyyykk.....',
'...kkdlldk......',
'...kldkkldk.....',
'..kldk..kldk....',
'.kkllk..kkllk...',
]
FALL = [
'................',
'................',
'................',
'................',
'................',
'................',
'................',
'................',
'.kkkk...........',
'kllwwk..........',
'kkkkkkkkkkk.....',
'kllkwwrwwkkkkkkk',
'klwkwrrrwkdllllw',
'kldkwwrwwkkldkkk',
'kkkkwwwwkkkkdlk.',
'.kkkkkkkkkkkkkk.',
]
SMALL = [grid(W1, 16), grid(W2, 16)]
BATTLE = [grid(ST, 16), grid(ATK, 16), grid(FALL, 16)]
PROJ = grid([
'................',
'................',
'.kkkkkkkkkkkkk..',
'.kyrrrdllllwwlk.',
'.kkkkkkkkkkkkk..',
'................',
'................',
'................',
], 16)
NUM = BATTLE[0]
FRAMES = BATTLE + SMALL + [PROJ]
