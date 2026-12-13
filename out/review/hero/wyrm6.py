import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from draw import grid
S = [
'........................',
'................w.......',
'...............dn.......',
'...............ndl......',
'.....nl.......ndld......',
'....dkknw....dndwl......',
'.....kkknw...nndld......',
'....lknnkn...pddn.......',
'.....ndlnkd..nllnl......',
'.....nnnnnkl.ndddld.....',
'....ldddnkkndndllwl.....',
'.....nnnnkkknnnddlld....',
'......ndnnknnkdddndn....',
'....lldndkdndddknnnnl...',
'...dllnkknddlldkkkknn...',
'..wwddkldlndlwlnknknd...',
'..dld.dlldddllnkdk......',
'..dld..l..dddkkndd......',
'..nwd..wl.lddkndwl......',
'...dl..ww..llkd..dll....',
'...ndl......lw..........',
'....dnddddw.llw.........',
'.............w..........',
'........................',
]
NUM = grid(S, 24)
