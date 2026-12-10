"""commander-turns not in contact (nearest hostile cmd >= 3) with zero movement; enemies/allies only"""
import sys, json
def hostile(fa, fb):
    if fa in (0, 1): return fb not in (0, 1)
    return fa != fb
tot = [0, 0, 0]
for path in sys.argv[1:]:
    ev = [json.loads(l) for l in open(path)]
    snaps = [e for e in ev if e['t'] in ('turn', 'end')]
    for a, b in zip(snaps, snaps[1:]):
        fac = a['fac']
        ca = {u['g']: u for u in a['units'] if u['i'] == 0 and not u['fl'] & 6}
        cb = {u['g']: u for u in b['units'] if u['i'] == 0 and not u['fl'] & 6}
        for g, u in ca.items():
            if fac[g] == 0 or g not in cb: continue
            near = min([abs(u['x'] - v['x']) + abs(u['y'] - v['y']) for h, v in ca.items() if hostile(fac[g], fac[h])], default=99)
            if near < 3 or near == 99: continue
            tot[0] += 1
            m = abs(u['x'] - cb[g]['x']) + abs(u['y'] - cb[g]['y'])
            if m == 0: tot[1] += 1
            if m <= 1: tot[2] += 1
print('commander-turns not in contact', tot[0], 'no move', tot[1], '<=1 tile', tot[2], '%.0f%%' % (100 * tot[1] / max(1, tot[0])))
