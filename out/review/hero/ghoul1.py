"""Ghoul 113 (mercenary, small 16x16, ancestor 83 skeleton). A hunched grave-eater facing right: bald grey-green head
thrust forward with a pointed ear, yellow eye, open fanged mouth, a humped back, long arms with white claws, a rag
loincloth, thin bent legs. Skin 3 tones l (light) G (mid, dark green) d (shade)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from draw import grid
ST = [
'................',
'.......llk......',
'......lGGGk.....',
'......lyGGwk....',
'...l..lGGwwk....',
'...lG..GGdk.....',
'....lGGGGGk.....',
'...lGGdGGGGk....',
'..lGGdGGdGGGw...',
'..GGdlGGdGGGGw..',
'..GG.dGGdGGGww..',
'..Gd.GbbbG.ww...',
'.....GbsbG......',
'....GG..GG......',
'....Gl..Gl......',
'...lww.lww......',
]
W2 = list(ST)
W2[12] = '.....GbsbG......'
W2[13] = '...GG....GG.....'
W2[14] = '...Gl.....Gl....'
W2[15] = '..lww....lww....'
ATK = list(ST)
ATK[7] = '...lGGdGGGGk.w..'
ATK[8] = '..lGGdGGdGGGGww.'
ATK[9] = '..GGdlGGdGGGGGww'
ATK[10] = '..GG.dGGdGGGGww.'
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
'................',
'.....ll.........',
'..l..lGGyk......',
'.lGGGGGdGGGww...',
'.GGbbGGdGGGGww..',
'..GGbbbGGGww....',
'................',
]
SMALL = [grid(ST, 16), grid(W2, 16)]
BATTLE = [grid(ST, 16), grid(ATK, 16), grid(FALL, 16)]
PROJ = grid([
'................',
'................',
'.....kk..kk.....',
'....kwwkkwwk....',
'...kwwlkkwwwk...',
'....kkkkkkkk....',
'................',
'................',
], 16)
NUM = SMALL[0]
FRAMES = BATTLE + SMALL + [PROJ]
