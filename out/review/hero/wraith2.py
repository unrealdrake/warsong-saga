"""Wraith 116 v2 (mercenary, small 16x16; the ancestor 88 is a winged beast, so the figure is its own at the originals'
density): a hovering spirit in a tattered navy shroud with fold lines, a deep black hood with two glowing cyan eyes,
a bony hand reaching forward, the hem torn into wisps (no legs)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from draw import grid
ST = [
'.....kkkkk......',
'....kdnnndk.....',
'...kdnuunndk....',
'...knukkkkndk...',
'...knkkcckknk...',
'...knkkkkkknk...',
'..kknnkkkknnkk..',
'.kdnunnkknundkk.',
'.knunkndnkunnkwk',
'kdnukndnnkunklwk',
'knnukdnnnknukkk.',
'knunkdnunknunk..',
'.kunkdnknkkunk..',
'.knkkdkknkknkk..',
'..kk.kk.kk.kk...',
'...k..k..k......',
]
W1 = list(ST)
W2 = list(ST)
W2[13] = '.knkkdkknkknk...'
W2[14] = '..kkk.kk.kkk....'
W2[15] = '....k..k...k....'
ATK = list(ST)
ATK[4] = '...knkkwwkknk...'
ATK[7] = '.kdnunnkknundkkk'
ATK[8] = '.knunkndnkunkwlw'
ATK[9] = 'kdnukndnnkunklww'
ATK[10] = 'knnukdnnnknukkwk'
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
'....kkkkk.......',
'..kkdnnndkk.....',
'.kdnukkcckndk...',
'kdnunkkkkknunkk.',
'knukndnnknunknwk',
'.kk.kk.kk.kk.kk.',
]
SMALL = [grid(W1, 16), grid(W2, 16)]
BATTLE = [grid(ST, 16), grid(ATK, 16), grid(FALL, 16)]
PROJ = grid([
'................',
'.....kkkkk......',
'..+.kdnnndk.....',
'.+.kdnkcckkk....',
'..+kdnkkkkk.....',
'.+..kdnnnk......',
'.....kkkk.......',
'................',
], 16)
NUM = BATTLE[0]
FRAMES = BATTLE + SMALL + [PROJ]
