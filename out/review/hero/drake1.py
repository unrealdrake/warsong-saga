"""Drake 122 (flying mercenary, small 16x16, ancestor 70): a small wyvern in side view facing right, dark grey scales
(l light, d mid, k lines), pale belly, brown membrane wings raised, a horned head with a green eye, a curled tail."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from draw import grid
ST = [
'..kk............',
'.kbbk.....kk....',
'.kbsbk...kdlk...',
'..kbsbk.kdllkk..',
'..kbbsbkkdlkglk.',
'...kbbskdllldlwk',
'....kbkdldkkkkwk',
'.kk.kkdldldk.kk.',
'kddkkdldlsdk....',
'kdlkdldlsssk....',
'.kddldlsssdk....',
'..kkkdlsssdk....',
'....kdkkddlk....',
'....kwk.kdlk....',
'...kwk..kwlk....',
'...kk...kkk.....',
]
W1 = list(ST)
W1[0] = '................'
W1[1] = '..kk.......kk...'
W1[2] = '.kbbk.....kdlk..'
W1[3] = '.kbsbkk..kdllkk.'
W2 = [
'................',
'................',
'..........kk....',
'.kkkkk...kdlk...',
'kbbsbbkkkdllkk..',
'kbsbbbbkdlkglk..',
'.kkbbkkdllldlwk.',
'....kkdldkkkkwk.',
'.kk.kdldldk.kk..',
'kddkkdlsssk.....',
'kdlkdlsssdk.....',
'.kddldsssdk.....',
'..kkkdkkddlk....',
'....kwk.kdlk....',
'...kwk..kwlk....',
'...kk...kkk.....',
]
ATK = [
'..kk............',
'.kbbk...........',
'.kbsbk..........',
'..kbsbk.....kk..',
'..kbbsbk...kdlkk',
'...kbbskkkkdllgk',
'....kbkdlllldkkk',
'.kk.kkdldldkkwwk',
'kddkkdldlsdkkrrk',
'kdlkdldlsssk.kk.',
'.kddldlsssdk....',
'..kkkdlsssdk....',
'....kdkkddlk....',
'....kwk.kdlk....',
'...kwk..kwlk....',
'...kk...kkk.....',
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
'.....kkk........',
'..kkkbbsbk......',
'.kbbsbbbbbkkkkk.',
'kddkkdlddlkdlkgk',
'kdlkdlsssdkdllwk',
'.kkdlsssddkkkkk.',
'..kkkkkkkkk.....',
]
SMALL = [grid(W1, 16), grid(W2, 16)]
BATTLE = [grid(ST, 16), grid(ATK, 16), grid(FALL, 16)]
PROJ = grid([
'................',
'.....k.k........',
'...kkrykrk......',
'..krryyywyk.....',
'.krryywwwyk.....',
'..krryyyyk......',
'...kkrkrk.......',
'................',
], 16)
NUM = BATTLE[0]
FRAMES = BATTLE + SMALL + [PROJ]
