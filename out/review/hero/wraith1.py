"""Wraith 116 (mercenary, small 16x16, ancestor 88): a hovering spirit in a tattered dark-navy shroud, deep hood, two
pale-cyan eyes, bony hands reaching forward, the hem dissolving into wisps (no legs). Facing right."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from draw import grid
ST = [
'................',
'......nnnn......',
'.....nddddn.....',
'....nddddddn....',
'....ndkcckdn....',
'....ndkkkkdn....',
'....nndkkdnn....',
'...nnuddddunn.w.',
'...nuudnnduu.lw.',
'..nuunddnduunwl.',
'..nuund..dnuun..',
'..nnund..dnunn..',
'...nund..dnun...',
'....nun..nun....',
'.....n.nn.n.....',
'......n....n....',
]
W2 = list(ST)
W2[13] = '....nun...nun...'
W2[14] = '.....n..nn.n....'
W2[15] = '..........n.....'
ATK = list(ST)
ATK[7] = '...nnuddddunwww.'
ATK[8] = '...nuudnnduwlww.'
ATK[9] = '..nuunddnduuwwwk'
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
'................',
'....nnnn........',
'..nnnuddunn.....',
'.nnuudkcckunn...',
'nnuuduuuuduunn..',
'.n.nnn.nn.n.n...',
]
SMALL = [grid(ST, 16), grid(W2, 16)]
BATTLE = [grid(ST, 16), grid(ATK, 16), grid(FALL, 16)]
PROJ = grid([
'................',
'................',
'..+..+..........',
'.+.+cccc+.......',
'..+cwwwwcc+.....',
'.+.+cccc+.......',
'..+..+..........',
'................',
], 16)
NUM = SMALL[0]
FRAMES = BATTLE + SMALL + [PROJ]
