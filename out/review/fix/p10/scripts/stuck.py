"""commanders that have a target, are not in contact (nearest hostile >= 3) and do not move at all during their turn"""
import sys, json
from collections import defaultdict
SIDE = {0: 'P', 1: 'A', 2: 'E', 3: 'M'}
def hostile(fa, fb):
    if fa in (0, 1): return fb not in (0, 1)
    return fa != fb
tot = defaultdict(int); out = []
for path in sys.argv[1:]:
    ev = [json.loads(l) for l in open(path)]
    snaps = [e for e in ev if e['t'] in ('turn', 'end')]
    tg = defaultdict(dict)
    for e in ev:
        if e['t'] == 'target' and e['i'] == 0: tg[e['turn']][e['g']] = e
    for a, b in zip(snaps, snaps[1:]):
        t = a['n']; fac = a['fac']
        ca = {u['g']: u for u in a['units'] if u['i'] == 0 and not u['fl'] & 6}
        cb = {u['g']: u for u in b['units'] if u['i'] == 0 and not u['fl'] & 6}
        for g, u in ca.items():
            if fac[g] == 0 or g not in cb: continue
            e = tg[t].get(g)
            if not e or e['bx'] < 0: continue
            near = min([abs(u['x'] - v['x']) + abs(u['y'] - v['y']) for h, v in ca.items() if hostile(fac[g], fac[h])], default=99)
            tot['decisions'] += 1
            if near < 3: tot['in contact'] += 1; continue
            moved = abs(u['x'] - cb[g]['x']) + abs(u['y'] - cb[g]['y'])
            dist_t = abs(u['x'] - e['bx']) + abs(u['y'] - e['by'])
            if moved == 0:
                tot['stuck'] += 1; out.append('%s t%d %s g%d c%d @%d,%d -> target %s @%d,%d dist %d' % (path[-11:-6], t, SIDE[fac[g]], g, u['ch'], u['x'], u['y'], e['tgt'], e['bx'], e['by'], dist_t))
            elif moved <= 1: tot['crawl1'] += 1
            else: tot['moved'] += 1
print(dict(tot)); print('\n'.join(out))
