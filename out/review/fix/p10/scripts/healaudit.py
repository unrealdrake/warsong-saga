"""classify every AI commander turn with HP<10: python healaudit.py DIR... [-v]"""
import sys, json, glob, os, collections
def hostile(fa, fb):
    if fa in (0, 1): return fb not in (0, 1)
    return fa != fb
V = '-v' in sys.argv
TROOPS = '-t' in sys.argv
tot = collections.Counter(); byhp = collections.defaultdict(collections.Counter)
cases = []
for d in [a for a in sys.argv[1:] if not a.startswith('-')]:
    for path in sorted(glob.glob(os.path.join(d, '*.jsonl'))):
        ev = [json.loads(l) for l in open(path)]
        idx = [k for k, e in enumerate(ev) if e['t'] == 'turn']
        for a, b in zip(idx, idx[1:]):
            st = ev[a]; seg = ev[a:b]; fac = st['fac']
            for u in st['units']:
                if (u['i'] != 0) != TROOPS or u['fl'] & 6 or fac[u['g']] == 0: continue
                if u['hp'] >= 10: continue
                g = u['g']; nm = ('t%d.%d(c%d)' % (g, u['i'], u['ch'])) if TROOPS else ('C%d.0(c%d)' % (g, u['ch']))
                moves = [e for e in seg if e['t'] == 'move' and e['who'] == nm]
                treat = any(e['t'] == 'cmd' and e['code'] == 0xE and [e['tx'], e['ty']] == [u['x'], u['y']] for e in seg) or any(e['t'] == 'cmd' and e['actor'] == nm and e['code'] == 0xE for e in seg) or \
                        any(e['t'] == 'treat' and e['g'] == g and e['i'] == 0 for e in seg)
                spell = [e['code'] for e in seg if e['t'] == 'cmd' and e['actor'] == nm and e['code'] != 0xE]
                spots = [[u['x'], u['y']]] + [e['to'] for e in moves]
                att = any(e['t'] == 'hp' and (e.get('act') == nm or (e.get('act') == '-' and e.get('apos') in spots)) and e['to'] < e['fr']
                          and not e['who'].startswith(('C%d.' % g, 't%d.' % g)) for e in seg)
                att = att or any(e['t'] == 'fight' and (e['att'] == nm or e['a'] in spots) and e['dfn'] != '-' for e in seg)
                dead = any(e['t'] == 'flag' and e['who'] == nm and e['to'] & 2 for e in seg)
                if dead: continue
                troops = sum(1 for v in st['units'] if v['g'] == g and v['i'] and not v['fl'] & 6)
                adj = min([abs(u['x'] - v['x']) + abs(u['y'] - v['y']) for v in st['units'] if not v['fl'] & 6 and hostile(fac[g], fac[v['g']])] or [99])
                ran = any(e['t'] == 'aidec' and e['v'][:2] == [u['x'], u['y']] for e in seg)
                k = 'treat' if treat else 'spell' if spell else 'attack' if att else 'move' if moves else 'NOTHING'
                if u['fl'] & 0x10: k += '(sleep)'
                tot[k] += 1; byhp[u['hp']][k] += 1
                if k in ('NOTHING', 'move'):
                    tg = [e for e in seg if e['t'] == 'target' and e['g'] == g and e['i'] == 0]
                    cases.append('%s %s t%d fac%d %s hp%d mode%d tr%d @%d,%d enemy@%d moves%d ai%d T:%s' % (k, path[-20:], st['n'], fac[g], nm, u['hp'], u['mode'], troops, u['x'], u['y'], adj, len(moves), ran,
                                 ' '.join('%d>%s' % (t['role'], t['tgt']) for t in tg[:2]) or '-'))
print('total', dict(tot))
for hp in sorted(byhp): print(' hp', hp, dict(byhp[hp]))
for c in cases:
    if V or c.startswith('NOTHING'): print(c)
