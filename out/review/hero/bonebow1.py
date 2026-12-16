"""Bonebow 114 (mercenary archer, small 16x16, ancestor 67 hooded archer): a skeleton in a ragged navy hood, skull
face with black eye sockets, bare ribs under a tattered cloak, a brown bow. Side view facing right."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from draw import grid
ST = [
'................',
'.....nnnn.......',
'....nnnunn......',
'...nnnlwwwn.....',
'...nunkkwwk.....',
'...nddwwwwn.....',
'....nnnwkw......',
'...nndwwnn.b....',
'..nnuuwlwnnbd...'.replace('uu','nu'),
'..nunnwlwnwbd...',
'..nunn.wl.nbd...',
'..nnnn.dl..bd...',
'...nn..ll...b...',
'....w..lw.......',
'....w..lw.......',
'...ww..lww......',
]
W2 = list(ST)
W2[12] = '...nn.ll....b...'
W2[13] = '..w....lw.......'
W2[14] = '..w....lw.......'
W2[15] = '.ww....lww......'
ATK = list(ST)
ATK[7] = '...nnuwwnn..b..'.ljust(16, '.')
ATK[8] = '..nnuuwlwnnwbd..'
ATK[9] = '..nuunwlwllllllw'
ATK[10] = '..nuun.wl.nwbd..'
ATK[11] = '..nnnn.dl..bd...'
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
'....nnnn........',
'...nnuuwwn..b...',
'..nnuunkwwn.bd..',
'.nnuwlwlwwlwbd..',
'.nnnwlwlwwwlwb..',
'..nnnndnnwwwlw..',
'................',
]
SMALL = [grid(ST, 16), grid(W2, 16)]
BATTLE = [grid(ST, 16), grid(ATK, 16), grid(FALL, 16)]
PROJ = grid([
'................',
'................',
'................',
'.dd.............',
'ddsbbbbbbbbwww..',
'.dd.........w...',
'................',
'................',
], 16)
NUM = SMALL[0]
FRAMES = BATTLE + SMALL + [PROJ]
