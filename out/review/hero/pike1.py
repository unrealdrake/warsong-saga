"""Pikeman 117 (mercenary, small 16x16, ancestor 65): an iron cap helm with a red crest, brown leather jerkin with a
red tabard, a long ash pike held forward at the hip with a steel head. Side view facing right."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from draw import grid
ST = [
'................',
'.....rr.........',
'....lllld.......',
'...lllwldd......',
'...ldsskkd......',
'....dssssd......',
'....dbssbd...w..',
'...ddbbbbdd.wl..',
'..dsbrrrbbd.b...',
'..ssbrrrbbdb....',
'..sdbrrrbbb.....',
'...dbyyybd.b....',
'....dbbbd.b.....',
'....bb.bb.b.....',
'....bd.db.b.....',
'...bbb.bbb......',
]
W2 = list(ST)
W2[12] = '....dbbbd.b.....'
W2[13] = '...bb...bb.b....'
W2[14] = '...bd...db.b....'
W2[15] = '..bbb...bbb.....'
ATK = [
'................',
'.....rr.........',
'....lllld.......',
'...lllwldd......',
'...ldsskkd......',
'....dssssd......',
'....dbssbd......',
'...ddbbbbdd.....',
'..dsbrrrbbd.....',
'..ssbrrrbbbbbbbw',
'..sdbrrrbbd...ww',
'...dbyyybd......',
'....dbbbd.......',
'....bb.bb.......',
'....bd.db.......',
'...bbb.bbb......',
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
'................',
'................',
'.....lll.....b..',
'...llllldd.bbb..',
'..ssbrrrbbbbbw..',
'..dbbbrbbddb....',
'................',
]
SMALL = [grid(ST, 16), grid(W2, 16)]
BATTLE = [grid(ST, 16), grid(ATK, 16), grid(FALL, 16)]
PROJ = grid([
'................',
'................',
'................',
'................',
'dbbbbbbbbbbwww..',
'................',
'................',
'................',
], 16)
NUM = SMALL[0]
FRAMES = BATTLE + SMALL + [PROJ]
