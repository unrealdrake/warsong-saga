"""commander turns with no move, no command, no attack: python wasted.py LOG.jsonl..."""
import sys, json
def hostile(fa, fb):
    if fa in (0, 1): return fb not in (0, 1)
    return fa != fb
SIDE = {0: 'P', 1: 'A', 2: 'E', 3: 'M'}
for path in [a for a in sys.argv[1:] if not a.startswith('-')]:
    ev = [json.loads(l) for l in open(path)]
    idx = [k for k, e in enumerate(ev) if e['t'] == 'turn']   # the last (cut) turn is left out
    for a, b in zip(idx, idx[1:]):
        st, en = ev[a], ev[b]
        fac = st['fac']
        seg = ev[a:b]
        cur = {(u['g']): u for u in st['units'] if u['i'] == 0 and not u['fl'] & 6}
        for g, u in sorted(cur.items()):
            if fac[g] == 0: continue
            nm = 'C%d.0(c%d)' % (g, u['ch'])
            moved = any(e['t'] == 'move' and e['who'] == nm for e in seg)
            cmd = [e for e in seg if (e['t'] == 'cmd' and e['actor'] == nm) or (e['t'] == 'treat' and e['g'] == g and e['i'] == 0)]
            spots = [[u['x'], u['y']]] + [e['to'] for e in seg if e['t'] == 'move' and e['who'] == nm]
            att = any(e['t'] == 'hp' and (e.get('act') == nm or (e.get('act') == '-' and e.get('apos') in spots)) and e['to'] < e['fr']
                      and not e['who'].startswith(('C%d.' % g, 't%d.' % g)) for e in seg)
            tg = [e for e in seg if e['t'] == 'target' and e['g'] == g and e['i'] == 0]
            hpl = [e for e in seg if e['t'] == 'hp' and e['who'] == nm]
            alive = not any(e['t'] == 'flag' and e['who'] == nm and e['to'] & 2 for e in seg)
            troops = sum(1 for v in st['units'] if v['g'] == g and v['i'] and not v['fl'] & 6)
            near = sorted((abs(u['x'] - v['x']) + abs(u['y'] - v['y']), 'g%d.%d' % (v['g'], v['i']))
                          for v in st['units'] if not v['fl'] & 6 and hostile(fac[g], fac[v['g']]))[:3]
            if not alive: continue
            if moved and not (cmd or att) and u['hp'] <= 8 and '-m' in sys.argv:
                print('%s t%-2d MOVED-NO-ACTION %s hp%d @%d,%d' % (path[-14:], st['n'], nm, u['hp'], u['x'], u['y']))
            if not (moved or cmd or att):
                print('%s t%-2d %s %-11s hp%-2d tr%d @%d,%d near %s  T:%s' % (path[-14:], st['n'], SIDE[fac[g]], nm, u['hp'], troops, u['x'], u['y'],
                      near, ' '.join('%s>%s' % ({0:'atk',1:'def',2:'esc',3:'fol',4:'goto',5:'hold',6:'RET'}.get(t['role'],t['role']), t['tgt']) for t in tg[:2]) or '-'))
