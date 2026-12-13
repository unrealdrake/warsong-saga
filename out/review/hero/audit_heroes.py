"""2026-12-13: run every approved new class through the sprite-sanity metrics (tools/sprite_lint.py) beside the
originals' ranges.  python out/review/hero/audit_heroes.py -> audit_heroes.txt, audit_heroes.png"""
import sys, os, json, statistics
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(HERE + '/../../..')
sys.path[:0] = [HERE, HERE + '/../spr', ROOT + '/tools', ROOT + '/saga']
import sprite_lint as SL
import orig
os.chdir(ROOT)
from PIL import Image, ImageDraw
from pixelart import RGB0

NAMES = {91: 'Sword Saint', 92: 'High King', 93: 'Rune Knight', 94: 'Star Ranger', 95: 'Cavalier Lord', 96: 'Spellblade',
         97: 'Bastion', 98: 'Tide Lord', 99: 'Dragon Lord', 100: 'Archsage', 101: 'Hierophant', 102: 'Songkeeper',
         103: 'Seraph', 104: 'Revenant', 109: 'Valkyrie'}
ha = {int(k): v for k, v in json.load(open(ROOT + '/saga/hero_art.json')).items()}

def frames_of(cid):
    h = ha[cid]; out = [('walk1', h['small'][0]), ('walk2', h['small'][1])]
    if 'big' in h: out += [(n, f) for n, f in zip(('stand24', 'strike24', 'rear24'), h['big'])]
    elif cid != 104: out += [(n, f) for n, f in zip(('stand', 'attack', 'fallen'), h['battle'])]
    out.append(('proj', h['proj']))
    return out

def m(g):
    rep, crumbs, slabs, _ = SL.lint(g)
    return rep, crumbs, slabs

# the originals' ranges per frame kind (91 classes, walk1 / stand 16 / stand 24)
ref = {'walk': [], 'stand16': [], 'stand24': []}
for c in range(1, 91):
    try: fr = orig.frames(orig.tiles(c))
    except Exception: continue
    if not any(any(r) for r in fr[0]): continue
    ref['walk'].append(m(fr[0])[0])
    if len(fr) > 5 and len(fr[3]) == 24: ref['stand24'].append(m(fr[3])[0])
    elif len(fr) > 3: ref['stand16'].append(m(fr[3])[0])
KEYS = ('black', 'crumbs/100px', 'mean_shape_px', 'slab_px')
def rng(kind, k):
    v = sorted(r[k] for r in ref[kind]); n = len(v)
    return v[n // 10], v[n * 9 // 10]          # the middle 80% of the originals
RANGE = {kind: {k: rng(kind, k) for k in KEYS} for kind in ref if ref[kind]}

def kind_of(name): return 'walk' if name.startswith('walk') else 'stand24' if name.endswith('24') else 'stand16'

lines = ['originals, middle 80%% (n=%s):' % {k: len(v) for k, v in ref.items()}]
for kind, d in RANGE.items(): lines.append('  %-8s ' % kind + '  '.join('%s %s..%s' % (k, a, b) for k, (a, b) in d.items()))
rows = []
for cid in sorted(ha):
    lines.append('')
    lines.append('%d %s' % (cid, NAMES.get(cid, '')))
    row = []
    for name, f in frames_of(cid):
        rep, crumbs, slabs = m(f)
        flags = []
        if name != 'proj':
            lo_hi = RANGE[kind_of(name)]
            for k in KEYS:
                a, b = lo_hi[k]
                if rep[k] < a or rep[k] > b: flags.append('%s %s (%s..%s)' % (k, rep[k], a, b))
        if rep['double_black']: flags.append('double_black %d' % len(rep['double_black']))
        if rep['spikes']: flags.append('spikes %s' % rep['spikes'][:6])
        acc = rep['accent_lines']
        if any(v > (6 if len(f) >= 24 else 4) for v in acc.values()): flags.append('accent %s' % acc)
        lines.append('  %-9s black %.2f crumbs %5.1f shape %.1f slab %3d acc %s%s' % (
            name, rep['black'], rep['crumbs/100px'], rep['mean_shape_px'], rep['slab_px'], acc,
            ('   <-- ' + '; '.join(flags)) if flags else ''))
        row.append((name, f, crumbs, slabs, bool(flags)))
    rows.append((cid, row))
open(HERE + '/audit_heroes.txt', 'w').write('\n'.join(lines) + '\n')
print('\n'.join(lines))

# sheet: per class, every frame x4 and its mark-up (magenta crumbs, cyan black 2x2 blocks / spikes)
Z = 4
W = 10 + 7 * (24 * Z * 2 + 12) + 10
H = len(rows) * (24 * Z + 22) + 10
im = Image.new('RGB', (W, H), (150, 120, 70)); d = ImageDraw.Draw(im)
for r, (cid, row) in enumerate(rows):
    y0 = 10 + r * (24 * Z + 22)
    d.text((10, y0), '%d %s' % (cid, NAMES.get(cid, '')), fill=(0, 0, 0))
    x0 = 10
    for name, f, crumbs, slabs, bad in row:
        for mark in (False, True):
            for y, line in enumerate(f):
                for x, v in enumerate(line):
                    col = RGB0[v] if v else None
                    if mark and (x, y) in crumbs: col = (255, 0, 255)
                    if mark and (x, y) in slabs: col = (0, 255, 255)
                    if col: d.rectangle([x0 + x * Z, y0 + 12 + y * Z, x0 + x * Z + Z - 1, y0 + 12 + y * Z + Z - 1], fill=col)
            d.text((x0, y0 + 12 + len(f) * Z), name + (' !' if bad and not mark else ''), fill=(120, 0, 0) if bad else (0, 0, 0))
            x0 += len(f[0]) * Z + 6
        x0 += 6
im.save(HERE + '/audit_heroes.png')
