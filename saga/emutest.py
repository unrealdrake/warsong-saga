"""Drive the real emulator from a savestate: poke RAM, press buttons, screenshot.
python saga/emutest.py ROM STATE_IN STATE_OUT SHOT "tokens"   tokens as tools/play.py plus  pAAAA=VVVV (poke word)
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'tools'))
from retro import Retro
core = os.environ.get('WARSONG_CORE') or os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'tools', 'bin', 'genesis_plus_gx_libretro.' + ('dll' if os.name == 'nt' else 'so'))
rom, sin, sout, shot, script = sys.argv[1:6]
r = Retro(core, rom)
if sin != '-': r.load(sin)
def do(tok):
    if tok.startswith('x'):
        k, t = tok[1:].split(':', 1)
        for _ in range(int(k)): do(t)
    elif tok.startswith('p'):
        a, v = tok[1:].split('=')
        r.pokew(int(a, 16), int(v, 16))
    elif tok.startswith('w'): r.run(int(tok[1:]))
    elif tok.startswith('h'):
        b, n = tok[1:].split(':'); r.run(int(n), b)
    elif tok == 'K':      # mark every enemy commander dead
        ram = r.ram()
        for g in range(8, 16):
            ptr = int.from_bytes(ram[0x517c + g * 64:0x517c + g * 64 + 4], 'big')
            if ptr:
                a = ptr & 0xFFFF
                r.poke(0xFF0000 + a + 2, bytes([ram[a + 2] | 2]))
    elif tok.startswith('s'):
        r.shot(tok[1:])
    else: r.press(tok)
for tok in script.split(): do(tok)
if sout != '-': r.save(sout)
r.shot(shot)
