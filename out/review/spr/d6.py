import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.abspath(__file__ + '/../../../..').replace(os.sep, '/') + '/saga')
import look, orig, d5, heads
from sprites2 import colour
d5.HEADS.update(heads.HEADS)
L = [('hair', dict(armor='steel', cloth='white', head='black', accent='gold'), 'greatsword', None),
     ('crown', dict(armor='gold', cloth='red', head='black', accent='gold'), 'greatsword', 'kite'),
     ('halo', dict(armor='steel', cloth='white', head='orange', accent='gold'), 'spear', None),
     ('helm', dict(armor='iron', cloth='blue', head='iron', accent='gold'), 'axe', 'tower'),
     ('sallet', dict(armor='steel', cloth='orange', head='steel', accent='yellow'), 'pike', None),
     ('feather', dict(armor='steel', cloth='blue', head='steel', accent='yellow', mane='white'), 'spear', 'round'),
     ('horns', dict(armor='iron', cloth='crimson', head='iron', accent='bone', eye='red'), 'axe', 'round'),
     ('hood', dict(armor='brown', cloth='green', head='green', accent='yellow'), 'bow', None),
     ('skull', dict(armor='bone', cloth='black', head='bone', accent='grey', eye='red'), 'bow', None),
     ('mask', dict(armor='purple', cloth='purple', head='steel', accent='white', eye='magenta'), 'sword', None)]
rows = [('o1', orig.frames(orig.tiles(1))[:2] + orig.frames(orig.tiles(1))[3:5])]
for hd, lk, w, sh in L: rows.append((hd, d5.build(hd, dict(lk, eye=lk.get('eye', 'black')), w, sh)))
look.sheet(rows, sys.argv[1], Z=5)
