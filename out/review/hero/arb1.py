"""Arbalest 119 (mercenary crossbowman, small 16x16, ancestor 67 archer pose and density): an iron kettle hat with a
wide brim, a brown padded gambeson, a gold belt, a heavy crossbow held level at the chest (steel prod, brown stock),
grey hose and boots."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from draw import grid
ST = [
'................',
'....kkkkkk......',
'...kdllwlwk.....',
'.kdllllllldk....',
'..kkkkssskk.....',
'...kkkbsskk.kk..',
'..kGGkkkkk.kllk.',
'.kGsGkbbbbbbblbk',
'.kGsskssGkkklk..',
'.kGGGkGGGGk.kk..',
'..kyykyyyk......',
'..kGGkGGGk......',
'..kGdkkGdk......',
'..kldk.kldk.....',
'..kldk.kldk.....',
'.kkllk.kkllk....',
]
W1 = list(ST)
W1[12] = '..kGdk.kGdk.....'
W1[13] = '.kldk...kldk....'
W1[14] = '.kldk...kldk....'
W1[15] = 'kkllk..kkllk....'
W2 = list(ST)
W2[12] = '...kGdkGdk......'
W2[13] = '...kldkldk......'
W2[14] = '...kldklk.......'
W2[15] = '..kkllkllk......'
ATK = list(ST)
ATK[5] = '...kkkbsskk..kk.'
ATK[6] = '..kGGkkkkk..klk.'
ATK[7] = '.kGsGkbbbbbbbwwk'
ATK[8] = '.kGsskssGkkklk..'
FALL = [
'................',
'................',
'................',
'................',
'................',
'................',
'................',
'................',
'................',
'.kkkk...........',
'kdllkkkkkk......',
'klwlksGkGGkkkkkk',
'kkkkkbbkbkbbbblk',
'kGskkyykGkldklk.',
'kssGkGGGkklldkk.',
'.kkkkkkkkkkkkkk.',
]
SMALL = [grid(W1, 16), grid(W2, 16)]
BATTLE = [grid(ST, 16), grid(ATK, 16), grid(FALL, 16)]
PROJ = grid([
'................',
'................',
'..kk............',
'.kdlkkkkkkkkk...',
'..kdbbbbbbblwk..',
'.kdlkkkkkkkkk...',
'..kk............',
'................',
], 16)
NUM = BATTLE[0]
FRAMES = BATTLE + SMALL + [PROJ]
