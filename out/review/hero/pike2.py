"""Pikeman 117 v2 (mercenary, small 16x16, ancestor 65 spearman). User 2026-12-16: 'not detailed' -> redrawn at the
ancestor's density: the ancestor's head (blue cap, face) pixel for pixel with a red plume added, a steel pauldron, a
red tabard with a gold belt over dark mail, steel greaves, a long ash pike with a steel head held up and forward."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from draw import grid
ST = [
'...krrkkk.....kk',
'..kkuulwlk...kwk',
'..kuluwwlk..kwlk',
'..kulkkkkk.kwlk.',
'..kklksskk.kbk..',
'.kkkkkbskkkbk...',
'.klwkkkkkkbskk..',
'.kldkrrrkkssbk..',
'.kkdkryrkbbkk...',
'.kskkrrrkbk.....',
'.kssbyyykk......',
'..kbkldlkk......',
'..kkkllklk......',
'...klwkklk......',
'...klwkkwk......',
'..kkllkkllk.....',
]
W1 = [
'...krrkkk.......',
'..kkuulwlk...kkk',
'..kuluwwlk..kwlk',
'..kulkkkkk.kwlk.',
'..kklksskkkbkk..',
'.kkkkkbskkbkk...',
'.klwkkkkkbskk...',
'.kldkrrrkssbk...',
'.kkdkryrbbkk....',
'.kskkrrkbk......',
'.kssbyykk.......',
'..kbklldlk......',
'..kllkkllk......',
'.klwkk.klwk.....',
'.klwk...kwk.....',
'kkllk...kllk....',
]
W2 = [
'...krrkkk.......',
'..kkuulwlk...kkk',
'..kuluwwlk..kwlk',
'..kulkkkkk.kwlk.',
'..kklksskkkbkk..',
'.kkkkkbskkbkk...',
'.klwkkkkkbskk...',
'.kldkrrrkssbk...',
'.kkdkryrbbkk....',
'.kskkrrkbk......',
'.kssbyykk.......',
'..kbklldk.......',
'...kllkk........',
'...klwlk........',
'...kllwk........',
'..kkllkk........',
]
ATK = [
'....krrkkk......',
'...kkuulwlk.....',
'...kuluwwlk.....',
'...kulkkkkk.....',
'..kkklksskk.....',
'.kkkkkkbskkkk...',
'.klwkkrrrkssk...',
'.kldkkryrkssk...',
'kbbbbbbbbbbbbbkw',
'.kskkrrrkkkklwlk',
'.kssbyyykk...kk.',
'..kbkldlkk......',
'..kkkllklk......',
'...klwkkllk.....',
'..klwk..kwk.....',
'.kkllk..kllk....',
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
'.kkkkk..........',
'krrkukkkkk......',
'kuluwlkrrkkkkkkk',
'kukssbkryrkbbbbw',
'kklsbkkrrkkllklw',
'kkkkyykkklwkkllk',
'.kkkkkkkkkkkkkkk',
]
SMALL = [grid(W1, 16), grid(W2, 16)]
BATTLE = [grid(ST, 16), grid(ATK, 16), grid(FALL, 16)]
PROJ = grid([
'................',
'................',
'.kkkkkkkkkkkkk..',
'.kbsbbbbbbbklwk.',
'.kkkkkkkkkkkkk..',
'................',
'................',
'................',
], 16)
NUM = BATTLE[0]
FRAMES = BATTLE + SMALL + [PROJ]
