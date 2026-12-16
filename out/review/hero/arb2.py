"""Arbalest 119 v2 (user: the v1 crossbowman 'не понравился'). On the ancestor 67's pose and density: a steel kettle
helm with a light dome over the ancestor's blue hood, a dark brigandine with gold rivets and red sleeves, a heavy
crossbow held level at the chest (brown stock, steel prod with white tips, string), grey hose, the ancestor's boots."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from draw import grid
ST = [
'...kkkkkk.......',
'..kdllwwlk......',
'.kdllllwllk.....',
'kdddddddddk.....',
'.kkulksskk..kk..',
'.kkkkkbskk.kwlk.',
'.krrkkkkkkk.klk.',
'.krsskbbbbbbsllk',
'.krskkkkkkdddlk.',
'..kbybybyk.klk..',
'..kkbbbbkk.kwk..',
'..kbkklwkk..k...',
'.kkbkkllkk......',
'.kllbkkkkblk....',
'kkwlkkkkklwkk...',
'klwlkkkkklwlk...',
]
W1 = list(ST)
W2 = list(ST)
W2[11] = '..kbkklwkkk.....'
W2[12] = '...kbkllkblk....'
W2[13] = '...klbkkblk.....'
W2[14] = '..kkwlkklwk.....'
W2[15] = '..klwlkklwlk....'
ATK = list(ST)
ATK[4] = '.kkulksskk...kk.'
ATK[5] = '.kkkkkbskk..kwlk'
ATK[6] = '.krrkkkkkkk..klk'
ATK[7] = '.krsskbbbbbbbslk'
ATK[8] = '.krskkkkkkkkdlk.'
ATK[9] = '..kbybybyk..klk.'
ATK[10] = '..kkbbbbkk..kwk.'
HIT = [
'....kkkkkk......',
'...kdllwwlk.....',
'..kdllllwllk....',
'.kdddddddddk....',
'kkkkulksskkkkk..',
'kyskkkkbskkrsk..',
'ksssskkkkkkrrk..',
'.kksbkykykkkkk..',
'...kkkkkkkkkkk..',
'....kkkkkkbbllk.',
'.....klwkkbbwlk.',
'.....kllwkkkkkk.',
'......kllwkk....',
'.......klk......',
'........k.......',
'................',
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
'................',
'.kkkk...........',
'kdllkkkkkk......',
'klwlkrrkkkkkkkkk',
'kdddkrskykykbbbl',
'kkulksskkkwbbllw',
'kkbkkkkkkklwkdkk',
'.kkkkkkkkkkkkkkk',
]
SMALL = [grid(W1, 16), grid(W2, 16)]
BATTLE = [grid(ST, 16), grid(ATK, 16), grid(FALL, 16)]
PROJ = grid([
'................',
'................',
'.kkkkkkkkkkkk...',
'.kdddbbbbbbllwk.',
'.kkkkkkkkkkkk...',
'................',
'................',
'................',
], 16)
NUM = BATTLE[0]
FRAMES = BATTLE + SMALL + [PROJ]
