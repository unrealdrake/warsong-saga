"""Verify an edited ROM by loading every scenario with the game's own code (see emu.py).

python tools/verify.py out/testA.gen out/testA.json
The JSON is the editor's expected model (maps, units, reinforcements, deploy slots, turns).
"""
import json, struct, sys
sys.path.insert(0, __file__.rsplit('\\', 1)[0].rsplit('/', 1)[0])
from emu import Emu

rom = open(sys.argv[1], 'rb').read()
X = json.load(open(sys.argv[2], encoding='utf-8'))
w = lambda a: struct.unpack('>H', rom[a:a + 2])[0]
l = lambda a: struct.unpack('>I', rom[a:a + 4])[0]
errors = []
err = lambda *m: errors.append(' '.join(map(str, m)))

# header checksum + ROM end
s = 0
for a in range(0x200, len(rom), 2):
    s = (s + w(a)) & 0xFFFF
if s != w(0x18E): err('checksum', hex(s), '!=', hex(w(0x18E)))
if l(0x1A4) != len(rom) - 1: err('ROM end', hex(l(0x1A4)))

init_lvl = [w(0x2AC62 + 4 * i + 2) for i in range(10)]


def check_group(units, g, rec, label):
    grp = [u for u in units if u['group'] == g]
    cmd = [u for u in grp if u['slot'] == 0]
    if not cmd: return err(label, 'no commander in group', g)
    c, ww = cmd[0], rec['w']
    exp = dict(char=ww[0], cls=rec['cls'], item=ww[3], x=ww[4], y=ww[5])
    if label.startswith('ally') and ww[0] < 10: pass               # game copies hero level from save/initial table
    else: exp['level'] = ww[2]
    for k, v in exp.items():
        if c[k] != (v & 0xFF): err(label, k, 'game', c[k], 'expected', v)
    mercs = [u for u in grp if u['slot'] > 0]
    if len(mercs) != ww[6]: err(label, 'mercs', len(mercs), 'expected', ww[6])
    if any(m['cls'] != (ww[7] & 0xFF) for m in mercs): err(label, 'merc class', {m['cls'] for m in mercs}, 'expected', ww[7])


for scen in range(20):
    e = Emu(rom)
    e.new_game_tables()
    W, H, grid = e.load_map(scen)
    m = X['maps'][scen]
    if (W, H) != (m['W'], m['H']): err('scen', scen, 'size', W, H)
    flat = [grid[y][x] for y in range(H) for x in range(W)]
    if flat != m['g']: err('scen', scen, 'map differs at', sum(a != b for a, b in zip(flat, m['g'])), 'tiles')
    units = e.load_units(scen)
    for k, rec in enumerate(X['enemies'][scen]):
        check_group(units, 8 + k, rec, f'enemy s{scen}#{k}')
    for k, rec in enumerate(X['allies'][scen]):
        check_group(units, k, rec, f'ally s{scen}#{k}')
    # deploy slots as the deploy screen reads them ($11058)
    p, n = l(0x312A2 + 4 * scen), w(0x3127A + 2 * scen)
    slots = [[w(p + 4 * k), w(p + 4 * k + 2)] for k in range(n)]
    if slots != X['deploy'][scen]: err('scen', scen, 'deploy', slots, 'expected', X['deploy'][scen])

# reinforcement groups: find which scenario triggers each group (event lists @ $33198), load that
# scenario with the game's code, then run the reinforcement loader $14448
notes = []
uses = []
for scen in range(20):
    p = l(0x33198 + 4 * scen)
    while l(p) != 0xFFFFFFFF:
        a = l(p + 4)
        for q in range(a, a + 0x40, 2):
            if w(q) == 0x31FC and w(q + 4) == 0xE8AA: uses.append((scen, w(q + 2))); break
            if w(q) == 0x4E75: break
        p += 8
for scen, g in sorted(set(uses)):
    recs = X['reinf'][g]
    e = Emu(rom); e.new_game_tables()
    e.load_map(scen); e.load_units(scen)
    before = {(u['group'], u['slot']) for u in e.units()}
    e.setw(0xFFE8AA, g)
    e.call(0x14448)
    new = [u for u in e.units() if (u['group'], u['slot']) not in before]
    cmds = [u for u in new if u['slot'] == 0]
    got = sorted((u['char'], u['cls']) for u in cmds)
    exp = sorted((r['w'][0], r['cls'] & 0xFF) for r in recs)
    if got != exp: err('reinf group', g, 'scen', scen, 'game', got, 'expected', exp); continue
    if len(new) - len(cmds) != sum(r['w'][6] for r in recs): err('reinf group', g, 'merc count', len(new) - len(cmds))
    for r in recs:
        if not any((u['char'], u['x'], u['y']) == (r['w'][0], r['w'][4], r['w'][5]) for u in cmds):
            notes.append(f'reinf group {g} (scen {scen}): char {r["w"][0]} placed by the game away from ({r["w"][4]},{r["w"][5]}) — tile occupied or impassable')

for a, v in X['turns'].items():
    if w(int(a)) != v: err('turn @', hex(int(a)), w(int(a)), 'expected', v)
if w(0x2C542 + 128 + 6) != X['classAT1']: err('class 1 AT')

print(f'{sys.argv[1]}: {len(rom) >> 10} KB, checked 20 scenarios + {len(set(uses))} reinforcement events')
for n in notes: print('note:', n)
print('OK' if not errors else f'{len(errors)} problem(s):\n  ' + '\n  '.join(errors))
