"""render the new class sprites from the sources: python new.py OUT.png [classes]"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import orig
import sprites2_classes as SC
cl = [int(c) for c in sys.argv[2].split(',')] if len(sys.argv) > 2 else sorted(SC.C)
rows = [(c, orig.frames(SC.resource(c))) for c in cl]
orig.render(rows, sys.argv[1])
