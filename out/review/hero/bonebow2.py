"""Bonebow 114 v2 (mercenary archer, small 16x16). User 2026-12-16: 'bad and not detailed' -> redrawn on the pose and
the density of the ancestor 67 (hooded archer): a skeleton in a torn navy hood, skull with a black eye socket and
teeth, bone hands drawing the bow, ribs under the cloak, bare leg bones. Own pixels on the ancestor's pose."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from draw import grid
ST = [
'...kkkkkk.......',
'..kknnulnk......',
'..knunullk......',
'..knukkkkkkk....',
'..knukwkkllbk...',
'.kkkkklwkkblk...',
'.knlkkkkkkksk...',
'.kwlwlddddllk...',
'.knkwkwkkkksk...',
'..kkkwkwkkbsk...',
'..kknkwkkssbk...',
'..kdkklwkkkk....',
'.kkndkwkkkk.....',
'.klwkkkkkwlk....',
'kkwlkk..klwkk...',
'klwlk...klwlk...',
]
W1 = [
'...kkkkkk.......',
'..kknnulnk......',
'..knunullk......',
'..knukkkkslk....',
'..knukwkkkblk...',
'.kkkkklwkkklk...',
'.knlkkkkkkkskkk.',
'.knnnlkkkkkkllk.',
'.kknnkwkwkkskkk.',
'..kkkwkwkkksk...',
'..kknkwkkkbsk...',
'..kdkklwkssk....',
'.kkndkwkkkk.....',
'.klwkkkkkwlk....',
'kkwlkk..klwkk...',
'klwlk...klwlk...',
]
W2 = [
'...kkkkkk.......',
'..kknnulnkk.....',
'..knunullklk....',
'..knukkkkkklk...',
'..knukwkkksk....',
'kkkkkklwkksk....',
'knlkkkkkkksk....',
'kwlnkkwkwkbsbk..',
'.knnkkwkwkbsbk..',
'..kkkwkwkkksk...',
'..kknkwkkksk....',
'..kdkklwkksbk...',
'..kkndwkkbk.....',
'...klwkkblk.....',
'...kwlk.kwk.....',
'..klwlk.klwk....',
]
ATK = [
'....kkkkkk......',
'...kknnulnk.....',
'...knunullk.....',
'...knukkkkk.....',
'kkkknukwkkkkkk..',
'klwkkkklwkkbsk..',
'klwlwkkkkkkbbk..',
'.kknwkwkwkkkkk..',
'...kkwkwkkkkkk..',
'....kkkkkkslwwk.',
'.....knwnnlwllk.',
'.....kwlwkkkkkk.',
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
'knnkkkkkkk......',
'kunknwkllkkkkkkk',
'knnkkwkwkkllblll',
'knuklwkwkkwbblww',
'kkkklwlwkklwkbbb',
'.kkkkkkkkkkkkkkk',
]
SMALL = [grid(W1, 16), grid(W2, 16)]
BATTLE = [grid(ST, 16), grid(ATK, 16), grid(FALL, 16)]
PROJ = grid([
'................',
'.kkk............',
'.kdlkkkkkkkkkk..',
'..kdbbbbbbbwwlk.',
'.kdlkkkkkkkkkk..',
'.kkk............',
'................',
'................',
], 16)
NUM = BATTLE[0]
FRAMES = BATTLE + SMALL + [PROJ]
