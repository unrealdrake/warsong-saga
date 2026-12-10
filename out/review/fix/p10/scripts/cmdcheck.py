import sys, json
from collections import Counter
C = Counter(); ex = []
HEAL = {9, 10, 11, 19}; STAT = {12, 13, 20}
def hostile(fa, fb):
    if fa in (0, 1): return fb not in (0, 1)
    return fa != fb
for p in sys.argv[1:]:
    for l in open(p):
        e = json.loads(l)
        if e['t'] == 'hp' and 'apos' in e and e['to'] < e['fr']:
            d = abs(e['pos'][0] - e['apos'][0]) + abs(e['pos'][1] - e['apos'][1])
            C['hit dist %d' % min(d, 5)] += 1
        if e['t'] != 'cmd' or 'around' not in e: continue
        c = e['code']; fa = e['afac']
        if c == 14:
            C['treat'] += 1
            if e['ahp'] == 10: C['treat at full hp'] += 1; ex.append(('treat10', p[-14:], e['turn'], e['actor']))
            continue
        foes = [a for a in e['around'] if hostile(fa, a[1])]
        friends = [a for a in e['around'] if not hostile(fa, a[1])]
        if c in HEAL:
            C['heal'] += 1
            if not any(a[2] < 10 for a in friends): C['heal no wounded'] += 1; ex.append(('heal-nowound', p[-14:], e['turn'], e['actor'], e['around']))
        else:
            C['offensive %d' % c] += 1
            if not foes: C['offensive on nothing'] += 1; ex.append(('nofoe', p[-14:], e['turn'], e['actor'], c, e['around']))
            if friends: C['offensive hits friends'] += 1; ex.append(('friendly', p[-14:], e['turn'], e['actor'], c, e['around']))
print(C)
for x in ex[:25]: print(x)
