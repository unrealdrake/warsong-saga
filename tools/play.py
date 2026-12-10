"""Step through the game with savestates.

python tools/play.py ROM STATE_IN|- STATE_OUT SHOT.png "tokens..."
tokens: START A B C UP DOWN LEFT RIGHT (press+release), wN (wait N frames), hBTN:N (hold N frames),
        xK:tok  (repeat tok K times)
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from retro import Retro

CORE = os.environ.get('WARSONG_CORE') or os.path.join(os.path.dirname(os.path.abspath(__file__)), 'bin', 'genesis_plus_gx_libretro.' + ('dll' if os.name == 'nt' else 'so'))
rom, sin, sout, shot, script = sys.argv[1:6]
r = Retro(CORE, rom)
if sin != '-':
    r.load(sin)


def do(tok):
    if tok.startswith('x'):
        k, t = tok[1:].split(':', 1)
        for _ in range(int(k)):
            do(t)
    elif tok.startswith('w'):
        r.run(int(tok[1:]))
    elif tok.startswith('h'):
        b, n = tok[1:].split(':')
        r.run(int(n), b)
    else:
        r.press(tok)


for tok in script.split():
    do(tok)
r.save(sout)
r.shot(shot)
