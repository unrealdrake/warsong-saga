"""2026-12-22, eighth round ("работай только с серьёзными инструментами"): repairs chosen by the external linters (tools/extreview).
A pixel changes only when pxl flags it (low-contrast orphan or doubled corner), it is a body tone (not black, white, gold or a bright accent),
and a neighbour's colour lowers pxl's findings without raising Pixelize's. The silhouette never changes.
python3 tuned.py --search   writes tuned.json;   OUT.png 95,97 = sheet;   --embed [root]"""
import sys, os, json
import straight as T
from straight import W, B, A, P, ROOT
sys.path.insert(0, ROOT + '/tools/extreview')
from review import review
L = '.ldsbcuyrgGmpnkw'; BODY = {L.index(c) for c in 'ldsbnGp'}; HERE = os.path.dirname(os.path.abspath(__file__)); OUT = HERE + '/tuned.json'
IDS = list(range(91, 125))     # every new hero, enemy and troop: battle frames and map steps
def frames(mot, art, c):
    """all frames the ROM shows: hero_motion where the class has it (map steps + battle), hero_art otherwise"""
    c = str(c); t, d, ks = ('mot', mot[c], ('walk', 'battle')) if c in mot else ('art', art[c], ('small', 'big', 'battle'))
    return [(t, c, k, i) for k in ks if k in d for i, f in enumerate(d[k]) if f and len(f) >= 16]
def get(mot, art, key): t, c, k, i = key; return (mot if t == 'mot' else art)[c][k][i]
def head(key, h, x, y):
    """the ancestors' heads stay pixel for pixel; frame 5 of the small classes is the fallen body, the dragon's wing (108) is no head"""
    if key[1] == '108' and x < 11: return False
    return y < {24: 10, 80: 24}.get(h, 7)
def cost(r): return 2 * (len(r['orphan']) + len(r['jaggy'])), len(r['p_orphan']) + len(r['p_jaggy']) + len(r['p_banding'])
def search(limit=10):
    mot, art = A.tables(); cur = {}
    for c in IDS:
        for key in frames(mot, art, c): cur[key] = [list(r) for r in get(mot, art, key)]
    done = {k: [] for k in cur}; live = set(cur)
    base = {k: r[0] for k, r in zip(cur, review({i: [f] for i, f in enumerate(cur.values())}).values())}; first = dict(base)
    while live:
        cand = {}
        for key in live:
            f = cur[key]; h, w = len(f), len(f[0])
            for x, y in base[key]['orphan'] + base[key]['jaggy']:
                if f[y][x] not in BODY or head(key, h, x, y): continue
                near = {f[v][u] for v in (y-1, y, y+1) for u in (x-1, x, x+1) if 0 <= v < h and 0 <= u < w} & BODY - {f[y][x]}
                for n in near:
                    g = [r[:] for r in f]; g[y][x] = n; cand.setdefault(key, []).append(((x, y, n), g))
        flat = [(k, m, g) for k, v in cand.items() for m, g in v]
        if not flat: break
        res = review({'a': [g for _, _, g in flat]})['a'] if len({(len(g), len(g[0])) for _, _, g in flat}) else []
        best = {}
        for (k, m, g), r in zip(flat, res):
            a0, b0 = cost(base[k]); a, b = cost(r)
            if a < a0 and b <= b0 and (k not in best or a + b < best[k][0]): best[k] = (a + b, m, g, r)
        live = set()
        for k, (_, m, g, r) in best.items():
            cur[k] = g; base[k] = r; done[k].append(m)
            if len(done[k]) < limit: live.add(k)
    json.dump([[list(k), v] for k, v in done.items() if v], open(OUT, 'w'))
    for c in IDS:
        ks = [k for k in cur if k[1] == str(c)]; s = lambda d, q: sum(len(d[k][q]) for k in ks)
        print(c, 'pixels', sum(len(done[k]) for k in ks), ' '.join('%s %d>%d' % (q, s(first, q), s(base, q)) for q in ('orphan', 'jaggy', 'p_orphan', 'p_jaggy', 'p_banding')))
OUT2 = HERE + '/tuned2.json'; IDS2 = [96, 113, 116, 117, 118, 120, 121, 122]                # over the originals' 90% after the first pass
def search2(limit=14):
    """second pass: doubled outer corners of the black outline go (only where no colour gets bare), a band is broken by one pixel"""
    mot, art = first_pass(); done = []
    for c in IDS2:
        n0 = [0, 0]; n1 = [0, 0]
        for key in frames(mot, art, c):
            f = [list(r) for r in get(mot, art, key)]; h, w = len(f), len(f[0]); r = review({'a': [f]})['a'][0]; ch = []
            tot = lambda q: sum(cost(q)); at = lambda g, x, y: g[y][x] if 0 <= y < h and 0 <= x < w else 0
            n0[0] += len(r['p_jaggy']); n0[1] += len(r['p_banding'])
            while len(ch) < limit:
                cand = []
                for x, y in r['p_jaggy']:
                    n4 = [at(f, x - 1, y), at(f, x + 1, y), at(f, x, y - 1), at(f, x, y + 1)]
                    if f[y][x] == L.index('k') and sorted(n4) == [0, 0, 14, 14] and not head(key, h, x, y): cand.append((x, y, 0))
                for x, y in r['p_banding']:
                    if f[y][x] in BODY | {L.index('u')} and not head(key, h, x, y):
                        cand += [(x, y, v) for v in {at(f, x - 1, y), at(f, x + 1, y), at(f, x, y - 1), at(f, x, y + 1)} & (BODY | {L.index('u')}) - {f[y][x]}]
                if not cand: break
                G = []
                for x, y, v in cand: g = [q[:] for q in f]; g[y][x] = v; G.append(g)
                R = review({'a': G})['a']; best = min(range(len(G)), key=lambda i: tot(R[i]))
                if tot(R[best]) >= tot(r) or cost(R[best])[0] > cost(r)[0]: break
                f, r = G[best], R[best]; ch.append(cand[best])
            n1[0] += len(r['p_jaggy']); n1[1] += len(r['p_banding'])
            if ch: done.append([list(key), ch])
        print(c, 'pixels', sum(len(v) for k, v in done if k[1] == str(c)), 'corners %d>%d' % (n0[0], n1[0]), 'bands %d>%d' % (n0[1], n1[1]))
    json.dump(done, open(OUT2, 'w'))
plain = A.tables
def first_pass(files=(OUT,)):
    mot, art = plain()
    for p in files:
        for key, ch in json.load(open(p)) if os.path.exists(p) else []:
            if key[1] in ('94', '103'): continue                               # drawn anew in ranger.py
            f = get(mot, art, key)
            for x, y, n in ch: f[y][x] = n
    return mot, art
def tables():
    mot, art = first_pass((OUT, OUT2)); f = art['97']['proj']       # the hammer's speckled handle becomes one plain wooden line
    b = [y for y in range(8) if any(v == L.index('s') or v == L.index('b') for v in f[y])]
    for y in b:
        for x, v in enumerate(f[y]):
            if v in (L.index('s'), L.index('b')): f[y][x] = L.index('s')
    import ranger; n = lambda q: [[L.index(v) for v in r] for r in q]
    mot['94']['walk'] = [n(q) for q in ranger.WALK]; mot['94']['battle'] = [n(q) for q in ranger.BATTLE]
    import angel; mot['103']['walk'] = [n(q) for q in angel.WALK]; mot['103']['battle'] = [n(q) for q in angel.BATTLE]; mot['103']['socket'] = [21, 10]
    return mot, art
if __name__ == '__main__':
    if sys.argv[1] == '--search': search(); sys.exit()
    if sys.argv[1] == '--search2': search2(); sys.exit()
    A.tables = tables
    if sys.argv[1] == '--embed': A.embed(sys.argv[2] if len(sys.argv) > 2 else ROOT)
    else: A.view(sys.argv[1], [int(v) for v in sys.argv[2].split(',')])
elif os.path.exists(OUT): A.tables = tables
