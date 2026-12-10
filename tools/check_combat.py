"""Compare the documented hit formula with the game's own roll routine ($ED54) run in the emulator."""
import sys
sys.path.insert(0, __file__.rsplit('\\', 1)[0].rsplit('/', 1)[0])
from emu import Emu


def formula(at, df, ev, lvl):
    base = 50 + 3 * lvl
    span = 100 - base
    ok = sum(1 for k in range(span) if at * (base + 10 + k) // 100 >= df)
    return (1 - ev / 100) * (1 / 36 + (35 / 36) ** 2 * ok / span)


rom = open(sys.argv[1] if len(sys.argv) > 1 else 'rom/Warsong (USA).gen', 'rb').read()
e = Emu(rom)
N = int(sys.argv[2]) if len(sys.argv) > 2 else 20000
cases = [  # (A at,df,ev,lvl), (B at,df,ev,lvl)
    ((23, 21, 10, 0), (20, 14, 10, 0)),   # Fighter vs Soldier on plains
    ((27, 24, 30, 5), (31, 20, 45, 2)),
    ((35, 35, 0, 9), (41, 34, 20, 9)),
    ((19, 40, 10, 0), (24, 18, 40, 3)),
]
print(f'{"A->B game":>10} {"formula":>8} | {"B->A game":>9} {"formula":>8}')
for A, B in cases:
    a = dict(zip(('at', 'df', 'ev', 'lvl'), A)); b = dict(zip(('at', 'df', 'ev', 'lvl'), B))
    ab, ba = e.combat_roll(a, b, N)
    fab, fba = formula(a['at'], b['df'], b['ev'], a['lvl']), formula(b['at'], a['df'], a['ev'], b['lvl'])
    print(f'{ab:10.3f} {fab:8.3f} | {ba:9.3f} {fba:8.3f}   A={A} B={B}')
