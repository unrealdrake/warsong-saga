"""Dark Bishop 111, new concept (user: the robed bishop reads as a girl / weak): a battle inquisitor-bishop.
Steel mitre-helm with a gold cross, stern face 3/4 with a black beard, broad steel pauldrons with gold trim,
steel breastplate with a gold cross over a red cassock, purple cope behind, brown belt with a chained black book,
flanged steel mace held upright in the near fist, armoured boots."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from draw import grid
W = 24
T = 'kbk..'
S = [
'..........kk.....'+'.......',
'.........kwlk....'+'..kyk..',
'........kwlydk...'+'.kwlldk',
'.......kwlyyydk..'+'kwlwldk',
'.......klllyddk..'+'.kwlddk',
'.......kyyyyyyk..'+'..kyk..',
'.......kbkssksk..'+'..kbk..',
'.......kbsssssk..'+'..kbk..',
'...kkkkkbkbbbkkkkk.'+T,
'..kwlllkkbsbbkkwllk'+T,
'.kwllldkkkbbkkdlldk'+T,
'.kyyyyykwlklwkyyyyk'+'kssk.',
'..kpnkkwllyldkknpk.'+'kssk.',
'..kpnkdwlyyyldkknpk'+T,
'.kssnkdlllylldkknpk'+T,
'kkkpnkbbbyrybbbknpk'+T,
'kwykpnkpppkpppknnpk'+T,
'kwnkpnkppnkppnknnpk'+T,
'kkkkpnkyyykyyyknnpk'+T,
'..kpnnkdlk.kldknnk.'+T,
'..kpnnkdlk.kldknnk.'+T,
'..kpnnkdlk.kldknnk.'+T,
'...kkkkddk.kddkkk..'+'kdk..',
'...______________.......',
]
for r in S: assert len(r) == W, (len(r), r)
NUM = grid(S, W)
FRAMES = [NUM]
