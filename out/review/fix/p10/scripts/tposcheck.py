import sys, json, glob
from collections import Counter
c = Counter()
ex = []
for path in sys.argv[1:]:
    ev = [json.loads(l) for l in open(path)]
    # last G record per (turn, g, i) and the last move destination of that unit after it within the same turn
    lastG = {}
    for j, e in enumerate(ev):
        if e['t'] == 'ground':
            lastG[(e['turn'], e['g'], e['i'])] = (j, e)
    for (t, g, i), (j, e) in lastG.items():
        k = g * 16 + i
        dest = None
        for f in ev[j + 1:]:
            if f['turn'] != t: break
            if f['t'] == 'ground' and f['g'] == g and f['i'] == i: break
            if f['t'] == 'move' and f['k'] == k: dest = tuple(f['to'])
        plan, ch = (e['px'], e['py']), (e['cx'], e['cy'])
        if dest is None: c['nomove'] += 1; continue
        if plan == ch: c['same', dest == plan] += 1
        else:
            key = 'swap->chosen' if dest == ch else 'swap->plan' if dest == plan else 'swap->other'
            c[key] += 1
            if len(ex) < 8 and key != 'swap->chosen': ex.append((path[-10:], t, e['actor'], plan, ch, dest))
print(c); print(*ex, sep='\n')
