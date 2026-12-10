"""Readable per-turn summary of an observe.py log.  python readlog.py LOG.jsonl [-v]"""
import sys, json
from collections import defaultdict, OrderedDict

ev = [json.loads(l) for l in open(sys.argv[1])]
V = '-v' in sys.argv
ROLE = {0: 'atk', 1: 'def', 2: 'esc'}
CMDN = {14: 'TREAT', 15: 'cmd15', 16: 'cmd16', 1: 'MagicArrows', 2: 'Fireball', 3: 'Blizzard', 4: 'Lightning', 5: 'Thunder',
        6: 'Earthquake', 7: 'Tornado', 8: 'Fireball2', 9: 'Heal1', 10: 'Heal2', 11: 'Heal3', 12: 'Sleep', 13: 'Confusion',
        17: 'Meteor', 18: 'FrostNova', 19: 'HolyLight', 20: 'Requiem', 21: 'ChainBolt', 22: 'Doom'}


def side(g, fac):
    return {0: 'P', 1: 'A', 2: 'E', 3: 'M'}.get(fac[g], '?')


fac = None
cur = None
for e in ev:
    t = e['t']
    if t in ('start', 'turn', 'end'):
        fac = e['fac']
        us = e['units']
        print('==== %s turn %s' % (t, e.get('n', e.get('turn'))))
        for u in us:
            if u['i'] == 0 and not u['fl'] & 6:
                tr = [x for x in us if x['g'] == u['g'] and x['i'] and not x['fl'] & 6]
                print('   %s g%-2d c%-3d cls%-3d lv%d hp%-2d mp%-2d mode%d fl%02x @%2d,%-2d  troops %d hp%d  @%s' % (
                    side(u['g'], fac), u['g'], u['ch'], u['cls'], u['lv'], u['hp'], u['mp'], u['mode'], u['fl'], u['x'], u['y'],
                    len(tr), sum(x['hp'] for x in tr), ' '.join('%d,%d' % (x['x'], x['y']) for x in tr[:8])))
        continue
    if t == 'target':
        print('  f%-6d T %s %-14s @%d,%d -> %s @%d,%d hp%s score %d' % (e['f'], ROLE.get(e['role'], e['role']), e['actor'], e['ax'], e['ay'],
                                                               e['tgt'], e['bx'], e['by'], e['thp'], e['score']))
    elif t == 'ground':
        if V or (e['px'], e['py']) != (e['cx'], e['cy']):
            print('  f%-6d G %-14s @%d,%d plan %d,%d -> %d,%d' % (e['f'], e['actor'], e['ax'], e['ay'], e['px'], e['py'], e['cx'], e['cy']))
    elif t == 'treat':
        print('  f%-6d REST(idle) %s @%d,%d' % (e['f'], e['actor'], e['x'], e['y']))
    elif t == 'cmd':
        print('  f%-6d CMD %s by %s @%d,%d mp%s -> %d,%d' % (e['f'], CMDN.get(e['code'], e['code']), e['actor'], e['ax'], e['ay'], e['amp'], e['tx'], e['ty']))
    elif t == 'move':
        if V: print('  f%-6d   mv %s %s->%s' % (e['f'], e['who'], e['fr'], e['to']))
    elif t == 'hp':
        if V or e['who'].startswith('C'): print('  f%-6d   hp %s %d->%d' % (e['f'], e['who'], e['fr'], e['to']))
    elif t == 'mp':
        print('  f%-6d   mp %s %d->%d' % (e['f'], e['who'], e['fr'], e['to']))
    elif t == 'flag':
        if V or e['to'] & 2: print('  f%-6d   flag %s %02x->%02x' % (e['f'], e['who'], e['fr'], e['to']))
    else:
        print('  f%-6d %s %s' % (e['f'], t, {k: v for k, v in e.items() if k not in ('t', 'f')}))
