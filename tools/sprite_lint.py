"""Sprite sanity check: finds "каша" (mush) in a letter-grid or PNG sprite and renders a review sheet.

usage:
  python tools/sprite_lint.py SPRITE [--ref SPRITE] [--parts SPRITE] [--out sheet.png] [--flip]
SPRITE is either `path/to/module.py:VAR` (a list of letter rows, palette letters as in out/review/hero/draw.py)
or a PNG (mapped to the nearest colour of the game palette; transparent / the top-left colour = empty).
--parts gives a part map of the same size: one letter per body part (h head, a arm, t torso, ...), '.' empty.

The numbers DESCRIBE the sprite; they do not judge it. The original game sprites (the gold standard) are finely
detailed: crumbs ~17-27/100px, shapes ~20-32/100px, mean shape ~2 px, black ~0.45-0.55. "Каша" is a structure
problem (parts not separated, anatomy wrong), found with --parts (seams, proportions) and by eye next to --orig.
Report:
  crumbs   - islands of one colour of 1-2 px (not black): noise the eye cannot name. Target: ~0 per 100 px.
  slabs    - 2x2 black blocks inside the figure (black slabs instead of 1px separators).
  stripes  - rows that change colour on more than half of their pixels (zebra / layered mush).
  shapes   - colour shapes per 100 px and their mean size: many small shapes = fragmented, few big ones = clean masses.
  spikes   - lone black pixels sticking out of the silhouette (3 empty sides): stray dots, polygon corners.
  double_black - two full black rows (4+ px) between coloured rows: a slab instead of a 1px line.
  accent   - horizontal accent lines (blue / light blue / gold, 3+ px) per colour: many = zebra (each plate rimmed).
  black    - share of black among the figure's pixels (>45% reads as a dark mass with no shapes).
  seams    - (with --parts) pixels where two different parts touch colour-to-colour without a black line.
  parts    - (with --parts) each part's box and max width: check proportions (head vs shoulders vs torso).
  diff     - (with --ref) how many pixels changed against the approved version.
Sheet: 1x and 2x (game size, as the player sees it), silhouette, zoom x6 with crumbs (magenta), slabs (cyan),
seams (yellow) marked, and the part map in flat colours.
"""
import sys, os, importlib.util, argparse
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [ROOT + '/saga', ROOT + '/out/review/hero', ROOT + '/out/review/spr', ROOT + '/tools']
from PIL import Image, ImageDraw
from pixelart import RGB0
LET = {'.': 0, 'l': 1, 'd': 2, 's': 3, 'b': 4, 'c': 5, 'u': 6, 'y': 7, 'r': 8, 'g': 9, 'G': 10, 'm': 11, 'p': 12,
       'n': 13, 'k': 14, 'w': 15, '_': 0, '+': 5, '*': 15}
K = 14
ACCENT = {6: 'blue', 5: 'light-blue', 7: 'gold'}

def load(spec, outline=True):
    if spec.endswith('.png'):
        im = Image.open(spec).convert('RGBA'); w, h = im.size; bg = im.getpixel((0, 0))
        g = []
        for y in range(h):
            row = []
            for x in range(w):
                p = im.getpixel((x, y))
                if p[3] < 128 or p == bg: row.append(0); continue
                row.append(min(range(1, 16), key=lambda i: sum((a - b) ** 2 for a, b in zip(RGB0[i], p[:3]))))
            g.append(row)
        return g
    path, var = spec.rsplit(':', 1)
    sp = importlib.util.spec_from_file_location('m_' + os.path.basename(path)[:-3], path)
    sys.path.insert(0, os.path.dirname(os.path.abspath(path)))
    m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
    rows = getattr(m, var)
    if rows and isinstance(rows[0], list) and isinstance(rows[0][0], int): return [r[:] for r in rows]
    if not outline: return [list(r) for r in rows]
    from draw import grid
    w = max(len(r) for r in rows)
    return [[v if v >= 0 else 0 for v in r] for r in grid(rows, w)]

def comps(g, same):
    h, w = len(g), len(g[0]); seen = [[False] * w for _ in range(h)]; out = []
    for y in range(h):
        for x in range(w):
            if seen[y][x] or not same(g[y][x]): continue
            c = g[y][x]; st = [(x, y)]; seen[y][x] = True; cells = []
            while st:
                a, b = st.pop(); cells.append((a, b))
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    u, v = a + dx, b + dy
                    if 0 <= u < w and 0 <= v < h and not seen[v][u] and g[v][u] == c:
                        seen[v][u] = True; st.append((u, v))
            out.append((c, cells))
    return out

def lint(g, parts=None, ref=None):
    h, w = len(g), len(g[0])
    fill = [(x, y) for y in range(h) for x in range(w) if g[y][x]]
    n = len(fill) or 1
    allc = comps(g, lambda v: v not in (0, K))
    crumbs = [cells for c, cells in allc if len(cells) <= 2]
    crumb_px = [p for cs in crumbs for p in cs]
    slabs = set()
    for y in range(1, h - 2):
        for x in range(1, w - 2):
            blk = [(x, y), (x + 1, y), (x, y + 1), (x + 1, y + 1)]
            if all(g[b][a] == K for a, b in blk) and all(g[b][a] for a in range(x - 1, x + 3) for b in range(y - 1, y + 3)):
                slabs.update(blk)
    stripes = []
    for y in range(h):
        xs = [x for x in range(w) if g[y][x]]
        if len(xs) < 6: continue
        ch = sum(1 for x in range(xs[0], xs[-1]) if g[y][x] != g[y][x + 1])
        if ch > 0.5 * (xs[-1] - xs[0] + 1): stripes.append(y)
    black = sum(1 for x, y in fill if g[y][x] == K) / n
    accent = {}                                    # horizontal accent lines (blue 6, light blue 5, gold 7) of 3+ px
    for y in range(h):
        x = 0
        while x < w:
            c = g[y][x]
            if c in ACCENT:
                x1 = x
                while x1 + 1 < w and g[y][x1 + 1] == c: x1 += 1
                if x1 - x + 1 >= 3: accent.setdefault(c, []).append((y, x, x1))
                x = x1 + 1
            else: x += 1
    spikes = []                                    # lone black pixels sticking out of the silhouette (3+ empty sides)
    for y in range(h):
        for x in range(w):
            if g[y][x] == K:
                empty = sum(1 for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))
                            if not (0 <= x + dx < w and 0 <= y + dy < h) or g[y + dy][x + dx] == 0)
                if empty >= 3: spikes.append((x, y))
    dbl = []                                       # two black rows on top of each other inside the figure (a slab)
    for y in range(h - 1):
        for x in range(w - 3):
            if all(g[y][x + i] == K and g[y + 1][x + i] == K for i in range(4)) and \
                    all(y + 2 < h and g[y + 2][x + i] not in (0, K) for i in range(4)) and \
                    all(y > 0 and g[y - 1][x + i] not in (0, K) for i in range(4)):
                dbl.append((x, y))
    rep = {'pixels': n, 'crumbs': len(crumbs), 'crumbs/100px': round(100 * len(crumbs) / n, 2),
           'shapes/100px': round(100 * len(allc) / n, 2), 'mean_shape_px': round(sum(len(c) for _, c in allc) / max(1, len(allc)), 1), 'slab_px': len(slabs),
           'stripe_rows': stripes, 'black': round(black, 2),
           'spikes': spikes, 'double_black': dbl,
           'accent_lines': {ACCENT[c]: len(v) for c, v in accent.items()}}
    seams = set()
    if parts:
        for y in range(h):
            for x in range(w):
                for dx, dy in ((1, 0), (0, 1)):
                    u, v = x + dx, y + dy
                    if u < w and v < h and parts[y][x] not in '._' and parts[v][u] not in '._' and parts[y][x] != parts[v][u] \
                            and g[y][x] not in (0, K) and g[v][u] not in (0, K):
                        seams.update([(x, y), (u, v)])
        boxes = {}
        for y in range(h):
            for x in range(w):
                p = parts[y][x]
                if p in '._': continue
                b = boxes.setdefault(p, [x, y, x, y, {}])
                b[0], b[1], b[2], b[3] = min(b[0], x), min(b[1], y), max(b[2], x), max(b[3], y)
                b[4][y] = b[4].get(y, 0) + 1
        rep['seams'] = len(seams)
        rep['parts'] = {p: dict(box=(b[0], b[1], b[2], b[3]), max_width=max(b[4].values()), height=b[3] - b[1] + 1)
                        for p, b in sorted(boxes.items())}
    if ref:
        rep['diff_px'] = sum(1 for y in range(min(h, len(ref))) for x in range(min(w, len(ref[0]))) if g[y][x] != ref[y][x])
    return rep, set(crumb_px), slabs | set(spikes), seams

PCOL = [(230, 80, 80), (80, 200, 90), (80, 120, 240), (230, 200, 60), (200, 90, 220), (60, 210, 220), (240, 150, 60),
        (150, 150, 150), (120, 60, 30), (255, 255, 255), (40, 120, 60), (90, 40, 140)]

def shape(g, x0=0, x1=None):
    """silhouette numbers (bishop 111, 2026-12-16): widest row, rows below it that are wider (a triangle / flare),
    head height (rows from the top until the outline reaches 60% of the widest row), the vertical axis spread.
    x0..x1 = the body columns (leave the weapon out)."""
    h = len(g); x1 = len(g[0]) - 1 if x1 is None else x1
    naive = []
    for y in range(h):
        xs = [x for x in range(x0, x1 + 1) if g[y][x]]
        if xs: naive.append((min(xs) + max(xs)) / 2)
    c = sorted(naive)[len(naive) // 2] if naive else w // 2 if (w := len(g[0])) else 0
    rows = []                                      # per row: the run of filled pixels around the figure's middle
    for y in range(h):
        xs = [x for x in range(x0, x1 + 1) if g[y][x]]
        if not xs: rows.append(None); continue
        s0 = min(xs, key=lambda x: abs(x - c)); a = b = s0
        while a - 1 >= x0 and g[y][a - 1]: a -= 1
        while b + 1 <= x1 and g[y][b + 1]: b += 1
        rows.append((a, b))
    ws = [(r[1] - r[0] + 1) if r else 0 for r in rows]
    body = [y for y in range(h) if ws[y] >= 3][:-1] or [0]   # drop the last row (ground shadow)
    wmax = max(ws[y] for y in body); top = body[0]
    widest = [y for y in body if ws[y] == wmax]
    hgt = body[-1] - top + 1
    shoulders = max(ws[y] for y in body if y < top + hgt / 2)
    low = [y for y in body if y >= top + hgt * 3 / 4 and y != body[-1]]
    flare = [y for y in low if ws[y] > shoulders]           # the hem wider than the shoulders: a triangle
    sh_y = next((y for y in body if ws[y] >= 0.8 * shoulders), top)   # first shoulder-wide row
    head = sh_y - top
    head_w = max((ws[y] for y in body if y < sh_y), default=0)
    head_ratio = round(head_w / shoulders, 2) if shoulders else 0
    mids = [(rows[y][0] + rows[y][1]) / 2 for y in body if ws[y] >= 0.4 * wmax]
    spread = round(max(mids) - min(mids), 1) if mids else 0
    warn = []
    if flare: warn.append('flare: rows below the shoulders are wider (triangle)')
    if head > hgt * 0.42: warn.append('head: head + headwear taller than ~0.4 of the figure')
    if head >= 3 and head_ratio < 0.45: warn.append('head: a thin head on wide shoulders (pin head / triangle)')
    if spread > 2.5: warn.append('axis: the middle of the rows wanders (scoliosis)')
    return {'shoulders': shoulders, 'hem': max((ws[y] for y in low), default=0), 'flare_rows': flare, 'head_rows': head, 'head/shoulders': head_ratio,
            'height': body[-1] - top + 1, 'axis_spread': spread, 'WARN': warn}

def originals(ids):
    import orig
    out = []
    for cid in ids:
        f = orig.frames(orig.tiles(cid))[3]
        out.append(f)
    return out

def half(g):
    from collections import Counter
    return [[Counter([g[y][x], g[y][x + 1], g[y + 1][x], g[y + 1][x + 1]]).most_common(1)[0][0]
             for x in range(0, len(g[0]) - 1, 2)] for y in range(0, len(g) - 1, 2)]

def sheet(g, crumbs, slabs, seams, parts, ref, out, flip, origs=()):
    h, w = len(g), len(g[0])
    F = (lambda r: r[::-1]) if flip else (lambda r: r)
    def img(grid, z, col=lambda v: RGB0[v], bg=(150, 120, 70)):
        im = Image.new('RGB', (w * z, h * z), bg)
        for y, r in enumerate(grid):
            for x, v in enumerate(F(r)):
                if v: im.paste(col(v), (x * z, y * z, x * z + z, y * z + z))
        return im
    Z = 6
    big = img(g, Z); d = ImageDraw.Draw(big)
    for marks, c in ((crumbs, (255, 0, 255)), (slabs, (0, 255, 255)), (seams, (255, 255, 0))):
        for x, y in marks:
            xx = (w - 1 - x) if flip else x
            d.rectangle([xx * Z, y * Z, xx * Z + Z - 1, y * Z + Z - 1], outline=c, width=2)
    panels = [img(g, 1), img(g, 2), img(g, 2, col=lambda v: (20, 20, 20), bg=(220, 220, 220)), big]
    if ref: panels.insert(0, img(ref, 2))
    if parts:
        keys = sorted({c for r in parts for c in r if c not in '._'})
        pm = [[(keys.index(c) + 1) if c in keys else 0 for c in r] for r in parts]
        panels.append(img(pm, Z, col=lambda v: PCOL[(v - 1) % len(PCOL)]))
    for o in origs:                                # the gold standard: original classes, same pixel size
        ow, oh = len(o[0]), len(o)
        for z in (2, 2 * max(1, round(h / oh / 1.6))):
            im = Image.new('RGB', (ow * z, oh * z), (150, 120, 70))
            for y, r in enumerate(o):
                for x, v in enumerate(r):
                    if v: im.paste(RGB0[v], (x * z, y * z, x * z + z, y * z + z))
            panels.append(im)
    W = sum(p.width for p in panels) + 12 * len(panels); H = max(p.height for p in panels)
    s = Image.new('RGB', (W, H), (40, 40, 40)); x = 0
    for p in panels: s.paste(p, (x, H - p.height)); x += p.width + 12
    s.save(out)

if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('sprite'); ap.add_argument('--ref'); ap.add_argument('--parts')
    ap.add_argument('--out'); ap.add_argument('--flip', action='store_true')
    ap.add_argument('--orig', help='original class ids to put beside, e.g. 7,8,27 (frame 3, battle stance)')
    ap.add_argument('--body', help='body columns x0,x1 for the silhouette check (leave the weapon out), e.g. 0,18')
    a = ap.parse_args()
    g = load(a.sprite); ref = load(a.ref) if a.ref else None
    parts = [''.join(r) for r in load(a.parts, outline=False)] if a.parts else None
    rep, crumbs, slabs, seams = lint(g, parts, ref)
    for k, v in rep.items(): print(f'{k:14s} {v}')
    b0, b1 = (int(v) for v in a.body.split(',')) if a.body else (0, None)
    for k, v in shape(g, b0, b1).items(): print(f'{k:14s} {v}')
    if len(g) > 40:                                # big sprites: the same numbers at the originals' scale
        r2 = lint(half(g))[0]
        print('half-scale    ', {k: r2[k] for k in ('crumbs/100px', 'shapes/100px', 'mean_shape_px', 'black')})
    origs = originals([int(c) for c in a.orig.split(',')]) if a.orig else ()
    if a.out: sheet(g, crumbs, slabs, seams, parts, ref, a.out, a.flip, origs); print('sheet', a.out)
