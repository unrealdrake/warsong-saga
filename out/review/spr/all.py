import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.abspath(__file__ + '/../../../..').replace(os.sep, '/') + '/saga')
import look, sprites2_classes as SC
ids = [int(x) for x in sys.argv[2].split(',')]
look.sheet([(str(c), SC.pixels(c)) for c in ids], sys.argv[1], Z=6)
