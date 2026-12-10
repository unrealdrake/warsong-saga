"""Compact per-commander turn table + automatic suspicion flags for observe.py logs.
python analyze.py LOG.jsonl [LOG2 ...]"""
import sys, json
from collections import defaultdict

SIDE = {0: 'P', 1: 'A', 2: 'E', 3: 'M'}


def hostile(fa, fb):
    if fa in (0, 1): return fb not in (0, 1)
    return fa != fb


def md(a, b): return abs(a[0] - b[0]) + abs(a[1] - b[1])


def run(path):
    ev = [json.loads(l) for l in open(path)]
    snaps = [e for e in ev if e['t'] in ('turn', 'end')]
    if not snaps: print(path, 'no snapshots'); return
    # targets chosen per turn per group (last decision of that turn)
    tg = defaultdict(dict); ground = defaultdict(int); treats = defaultdict(list); cmds = defaultdict(list)
    turn_of = lambda e: e['turn']
    for e in ev:
        if e['t'] == 'target' and e['i'] == 0:
            tg[e['turn']][e['g']] = (e['tgt'], e['bx'], e['by'], e['score'], e['role'])
        elif e['t'] == 'ground' and (e['px'], e['py']) != (e['cx'], e['cy']):
            ground[e['turn']] += 1
        elif e['t'] == 'treat':
            treats[e['turn']].append(e['actor'])
        elif e['t'] == 'cmd':
            cmds[e['turn']].append(e)
    print('#' * 100); print(path)
    others = [e for e in ev if e['t'] in ('stall', 'ring_overflow', 'lost', 'scenario_end', 'protect', 'change')]
    for e in others: print('  !!', e['t'], 'turn', e['turn'], {k: v for k, v in e.items() if k in ('state', 'n', 'scen')})
    # commander rows
    rows = defaultdict(list)
    for s in snaps:
        fac = s['fac']; us = s['units']
        cmd = {u['g']: u for u in us if u['i'] == 0}
        for g, u in cmd.items():
            alive = not u['fl'] & 6
            tr = [x for x in us if x['g'] == g and x['i'] and not x['fl'] & 6]
            near = [md((u['x'], u['y']), (v['x'], v['y'])) for h, v in cmd.items() if not v['fl'] & 6 and hostile(fac[g], fac[h])]
            spread = max([md((u['x'], u['y']), (x['x'], x['y'])) for x in tr], default=0)
            rows[(g, u['ch'])].append(dict(turn=s.get('n', 'end'), alive=alive, pos=(u['x'], u['y']), hp=u['hp'], mp=u['mp'],
                                            tr=len(tr), trhp=sum(x['hp'] for x in tr), near=min(near, default=99), spread=spread,
                                            side=SIDE.get(fac[g], '?'), fl=u['fl'], mode=u['mode']))
    turns = [s.get('n', 'end') for s in snaps]
    for (g, ch), rr in sorted(rows.items()):
        line = []
        flags = []
        for j, r in enumerate(rr):
            t = r['turn']
            if not r['alive']: line.append('  dead'); continue
            tgt = tg.get(t, {}).get(g) if t != 'end' else None
            ts = ''
            if tgt: ts = '>' + (tgt[0].split('(')[0] if tgt[0] != '-' else 'none')
            line.append('%2d,%-2d h%d/%d%s n%d' % (r['pos'][0], r['pos'][1], r['hp'], r['trhp'], ts, r['near']))
        # flags
        ps = [r['pos'] for r in rr if r['alive']]
        for j in range(2, len(ps)):
            if ps[j] == ps[j - 2] and ps[j] != ps[j - 1]: flags.append('OSC@%d' % j)
        still = 0
        for j in range(1, len(rr)):
            if rr[j]['alive'] and rr[j - 1]['alive'] and rr[j]['pos'] == rr[j - 1]['pos'] and rr[j - 1]['near'] <= 12: still += 1
        if still >= 2: flags.append('STILL%d(near<=12)' % still)
        if any(r['spread'] > 6 for r in rr if r['alive']): flags.append('SPREAD%d' % max(r['spread'] for r in rr if r['alive']))
        print('  %s g%-2d c%-3d m%d %s  %s' % (rr[0]['side'], g, ch, rr[0]['mode'], ' | '.join(line), ' '.join(flags)))
    for t in sorted(set(list(treats) + list(cmds))):
        c = ['%s:%s@%d,%d mp%s' % (e['actor'].split('(')[0], e['code'], e['tx'], e['ty'], e['amp']) for e in cmds.get(t, [])]
        print('   turn %s cmds: %s  idle-rest: %s' % (t, ' '.join(c), treats.get(t, [])))
    print('   ground swaps per turn:', dict(ground))


for p in sys.argv[1:]:
    run(p)
