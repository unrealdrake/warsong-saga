"""Load every scenario of the built ROM with the game's own loaders (Unicorn) and sanity-check data."""
import os, sys, struct
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'tools'))
from emu import Emu
from dlg import parse
from ru_font import CODE

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

# Russian ROMs share visually identical glyphs with ASCII. Prefer Е over Ё.
glyphs = {v: k for k, v in CODE.items() if k not in 'Ёё'}


def label(addr, limit):
    raw = rom[addr:addr + limit].split(b'\xff')[0]
    return ''.join(glyphs.get(c, chr(c)) for c in raw).strip()


rom = open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', 'out', 'Warsong Saga.gen'), 'rb').read()
w = lambda a: struct.unpack('>H', rom[a:a + 2])[0]
l = lambda a: struct.unpack('>I', rom[a:a + 4])[0]
errors = []
# tables are found through the patched code operands
T = dict(enemyP=l(0x14768), enemyN=l(0x1476E), allyP=l(0x148A2), allyN=l(0x148A8), events=l(0x33156),
         title=l(0x18E20), narr=l(0x18E4A), obj=l(0x10CBE), cls=l(0xB620), cnames=l(0xC4CA))
cname = lambda c: label(T['cnames'] + 16 * c, 15)
chname = lambda c: label(0x2B33A + 16 * c, 15)
s_ = 0
for a in range(0x200, len(rom), 2): s_ = (s_ + w(a)) & 0xFFFF
if s_ != w(0x18E): errors.append('checksum')
for scen in range(40):
    e = Emu(rom); e.new_game_tables()
    W, H, g = e.load_map(scen)
    us = e.load_units(scen)
    cmd = [u for u in us if u['slot'] == 0]
    for u in us:
        if not (0 <= u['x'] < W and 0 <= u['y'] < H): errors.append(f'scen {scen+1}: unit out of map {u}')
    # dialogue scripts referenced by event actions
    p = l(T['events'] + 4 * scen); nev = 0
    while l(p) != 0xFFFFFFFF:
        a = l(p + 4); nev += 1
        # generic action descriptor: stub = pea desc.l
        if w(a) == 0x4879:
            d = l(a + 2)
            while w(d):
                op = w(d); d += 2
                if op == 1:
                    sc = l(d); d += 4
                    try:
                        lines, end = parse(rom, sc)
                        assert lines
                    except Exception as ex:
                        errors.append(f'scen {scen+1}: bad script {sc:x} {ex}')
                elif op in (2, 6, 7, 11, 13, 14, 15): d += 2
                elif op in (5, 10, 16): d += 4
                elif op == 12: d += 6
                elif op not in (3, 4, 8, 9):
                    raise ValueError(f'unknown event op {op} at {d-2:x}')
        p += 8
    title = label(l(T['title'] + 4 * scen), 34)
    print(f'{scen+1:2d} {title:32s} map {W}x{H} events {nev:2d} units {len(us):3d} | ' +
          ', '.join(f"{chname(u['char'])}:{cname(u['cls'])}" for u in cmd[:9]))
print('OK' if not errors else '\n'.join(errors))
if errors: sys.exit(1)
