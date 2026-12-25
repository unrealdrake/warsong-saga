"""Stat sheets: out/stats/heroes.png (class tree, mercenaries), out/stats/enemies.png (enemies, bosses).

    python tools/stats_dump.py && python tools/stats_chart.py
"""
import os, pickle, struct, sys, collections
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
os.chdir(ROOT)
sys.path.insert(0, 'saga')
from PIL import Image, ImageDraw, ImageFont
import content, story2
d = pickle.load(open('out/stats/dump.pkl', 'rb'))
W = lambda rec, o: struct.unpack('>h', bytes(rec[o:o + 2]))[0]
C, NM = d['cls'], d['names']
MP, REC, CAT, SN = d['spells']
F = '/usr/share/fonts/truetype/dejavu/'
f_b = ImageFont.truetype(F + 'DejaVuSans-Bold.ttf', 15)
f_r = ImageFont.truetype(F + 'DejaVuSans.ttf', 13)
f_s = ImageFont.truetype(F + 'DejaVuSans.ttf', 12)
f_t = ImageFont.truetype(F + 'DejaVuSans-Bold.ttf', 26)
f_h = ImageFont.truetype(F + 'DejaVuSans-Bold.ttf', 18)
TYPE = ['пехота', 'стрелки', 'кавалерия', 'летает', 'водный', 'нежить', 'слизень', 'монстр']
TCOL = [(70, 90, 140), (70, 120, 70), (140, 90, 40), (60, 130, 150), (40, 90, 160), (110, 60, 130), (90, 120, 60), (130, 60, 60)]
BG, FG, DIM, GOLD = (24, 26, 34), (235, 235, 235), (160, 165, 180), (240, 190, 60)

def st(c):
    r = C[c]
    sp = [SN[s] for s in (W(r, 0x68 + 2 * k) for k in range(4)) if 0 < s < len(SN)]
    return dict(t=W(r, 0), at=W(r, 6), df=W(r, 8), mv=W(r, 10), mp=W(r, 4), cmd=W(r, 0x70), cat=W(r, 0x78),
                cdf=W(r, 0x7a), xp=W(r, 0x66), lv=W(r, 0x7c) * 8, cost=W(r, 0x62), sp=sp)

# ---------------------------------------------------------------- 1. hero class tree
orig = open('rom/Warsong (USA).gen', 'rb').read()
ch = {c: [k for k in struct.unpack('>hh', orig[0x2C404 + 4 * c:0x2C408 + 4 * c]) if k > 0] for c in range(1, 34)}
for c, v in content.CLASS_CHANGE.items(): ch[c] = [k for k in v if k > 0]
nodes = set(ch) | {k for v in ch.values() for k in v}
nodes = {n for n in nodes if ch.get(n) or any(n in v for v in ch.values())}
depth = {}
import collections as _c
q = _c.deque((r_, 1) for r_ in [1, 2, 3, 7, 21, 23, 25])
while q:
    n, k = q.popleft()
    if n in depth: continue
    depth[n] = k
    for c_ in ch.get(n, []): q.append((c_, k + 1))
for n in nodes:
    if n >= 91: depth[n] = 5
cols = collections.defaultdict(list)
for n in sorted(nodes): cols[depth[n]].append(n)
cols[1] = [1, 2, 3, 21, 23, 7, 25]
pos = {n: i for c in cols.values() for i, n in enumerate(c)}
par = lambda n: [p for p, v in ch.items() if n in v]
for _ in range(8):           # barycenter sweeps
    for c in range(2, 6):
        cols[c].sort(key=lambda n: sum(pos[p] / max(1, len(cols[depth[p]])) for p in par(n)) / max(1, len(par(n))))
        for i, n in enumerate(cols[c]): pos[n] = i
HERO = {1: 'Гаретт', 2: 'Торн, Карлеон', 3: 'Сабра, Баярд', 7: 'Балдаров', 21: 'Тиберон', 23: 'Ланс', 25: 'Калаис',
        29: 'Мина'}
BW, BH, GX, GY = 300, 92, 90, 14
X0, Y0 = 30, 130
H = max(len(v) for v in cols.values()) * (BH + GY)
TREE_H = Y0 + H + 20
merc = [65, 66, 67, 68, 69, 70, 71, 117, 118, 119, 120, 121, 122]
img = Image.new('RGB', (X0 * 2 + 5 * BW + 4 * GX, TREE_H + 70 + 26 * (len(merc) + 2) + 40), BG)
g = ImageDraw.Draw(img)
g.text((X0, 22), 'Warsong Saga — классы героев и их развитие (сборка 2026-12-18)', font=f_t, fill=FG)
g.text((X0, 60), 'AT/DF, MV ход, MP; аура отряду +AT/+DF и радиус; опыт на уровень; заклинания. '
       'Смена класса — на 10-м уровне. Золотая рамка — последняя ступень.', font=f_r, fill=DIM)
g.text((X0, 80), 'Слева направо: ступени. Имена — кто начинает с этого класса.', font=f_r, fill=DIM)
for c in range(1, 6):
    g.text((X0 + (c - 1) * (BW + GX), Y0 - 26), ['', '1-я ступень', '2-я', '3-я', '4-я', 'ПОСЛЕДНЯЯ'][c], font=f_h, fill=GOLD if c == 5 else DIM)
box = {}
for c, lst in cols.items():
    top = Y0 + (H - len(lst) * (BH + GY)) // 2
    for i, n in enumerate(lst):
        x, y = X0 + (c - 1) * (BW + GX), top + i * (BH + GY)
        box[n] = (x, y)
for p, v in ch.items():
    for k in v:
        if p in box and k in box:
            (x1, y1), (x2, y2) = box[p], box[k]
            g.line([(x1 + BW, y1 + BH // 2), (x1 + BW + GX // 2, y1 + BH // 2), (x2 - GX // 2, y2 + BH // 2), (x2, y2 + BH // 2)],
                   fill=(110, 115, 130), width=2)
for n, (x, y) in box.items():
    s = st(n)
    last = n >= 91
    g.rectangle([x, y, x + BW, y + BH], fill=(38, 40, 52), outline=GOLD if last else TCOL[s['t']], width=3 if last else 2)
    g.rectangle([x, y, x + 6, y + BH], fill=TCOL[s['t']])
    g.text((x + 12, y + 5), '%d %s' % (n, NM[n]), font=f_b, fill=GOLD if last else FG)
    if n in HERO: g.text((x + BW - 8 - g.textlength(HERO[n], font=f_s), y + 7), HERO[n], font=f_s, fill=(140, 220, 140))
    g.text((x + 12, y + 26), 'AT %d  DF %d  MV %d  MP %d   %s' % (s['at'], s['df'], s['mv'], s['mp'], TYPE[s['t']]), font=f_r, fill=FG)
    g.text((x + 12, y + 45), 'аура +%d/+%d  r%d   опыт/ур. %d' % (s['cat'], s['cdf'], s['cmd'], s['lv']), font=f_r, fill=DIM)
    g.text((x + 12, y + 64), ', '.join(s['sp']) or '—', font=f_s, fill=(170, 200, 250))
# mercenaries
y = TREE_H + 20
g.text((X0, y), 'Наёмники игрока (стоимость, ступени 1–3: старые; последняя ступень нанимает 117–122)', font=f_h, fill=FG)
y += 34
hdr = ['класс', 'тип', 'AT', 'DF', 'MV', 'цена', 'особое']
xs = [X0, X0 + 260, X0 + 380, X0 + 440, X0 + 500, X0 + 560, X0 + 640]
for h_, x in zip(hdr, xs): g.text((x, y), h_, font=f_b, fill=DIM)
VS = {117: '+8/+6 против кавалерии', 118: 'против нежити +6/+4, против кав. +3/+2', 119: 'против летающих +6/+2',
      120: 'против нежити +6/+6, против кав. +3/+2', 121: 'водный', 122: 'летает', 69: 'водный', 70: 'летает'}
for m in merc:
    y += 26
    s = st(m)
    row = ['%d %s' % (m, NM[m]), TYPE[s['t']], s['at'], s['df'], s['mv'], s['cost'], VS.get(m, '')]
    for v, x in zip(row, xs): g.text((x, y), str(v), font=f_r, fill=GOLD if m >= 117 and v == row[0] else FG)
img.save('out/stats/heroes.png')

# ---------------------------------------------------------------- 2. enemies
use = collections.defaultdict(lambda: [0, 0, set()])
for s in d['scen']:
    for u in s['en'] + [u for g_ in s['groups'].values() for u in g_ if g_ and g_[0][0] >= 15]:
        part = 0 if s['n'] <= 20 else 1
        use[u[1]][part] += 1; use[u[1]][2].add(s['n'])
        if u[6]: use[(u[7], 'm')][part] += u[6]; use[(u[7], 'm')][2].add(s['n'])
cmds = sorted(c for c in use if isinstance(c, int))
troops = sorted(c[0] for c in use if isinstance(c, tuple))
def rng(ns):
    ns = sorted(ns); return 'S%d–%d' % (ns[0], ns[-1]) if len(ns) > 1 else 'S%d' % ns[0]
rows_c = [c for c in cmds]
RH = 24
img2 = Image.new('RGB', (1500, 200 + RH * (len(rows_c) + len(troops) + 6) + 420), BG)
g = ImageDraw.Draw(img2)
g.text((30, 22), 'Warsong Saga — враги (сборка 2026-12-18)', font=f_t, fill=FG)
g.text((30, 60), 'Значения класса. В бою врагам Части II добавляется ветеранство: S21–25 +1/0, S26–30 +1/+1, S31–35 +2/+1, '
       'S36–40 +3/+2 (AT/DF).', font=f_r, fill=DIM)
g.text((30, 80), 'Уровень врагов: Часть I 2–9, Часть II 4–9 (к S36–40 почти все 8–9). Отряды: до 8 групп × 8 отрядов.', font=f_r, fill=DIM)
y = 120
def table(title, lst, troop):
    global y
    g.text((30, y), title, font=f_h, fill=FG); y += 30
    hdr = ['класс', 'тип', 'AT', 'DF', 'MV', 'MP', 'аура', 'опыт', 'заклинания' if not troop else '', 'где (групп/отрядов I | II)']
    xs = [30, 260, 370, 425, 480, 530, 590, 680, 750, 1140]
    for h_, x in zip(hdr, xs): g.text((x, y), h_, font=f_b, fill=DIM)
    for c in lst:
        y += RH
        s = st(c); u = use[(c, 'm') if troop else c]
        boss = c >= 104 or c == 63
        if (y // RH) % 2: g.rectangle([25, y - 2, 1475, y + RH - 4], fill=(32, 34, 44))
        row = ['%d %s' % (c, NM[c]), TYPE[s['t']], s['at'], s['df'], s['mv'], s['mp'] or '', '+%d/+%d' % (s['cat'], s['cdf']) if not troop else '',
               s['xp'], ', '.join(s['sp']) if not troop else '', '%d | %d   %s' % (u[0], u[1], rng(u[2]))]
        for v, x in zip(row, xs): g.text((x, y), str(v), font=f_r, fill=GOLD if boss and v == row[0] else FG)
    y += 44
table('Командиры', rows_c, False)
table('Отряды врагов', troops, True)
g.text((30, y), 'Боссы Части II: HP на старте (событие sethp), пассивное лечение +2 HP за ход; 8 отрядов, +AT/+DF всему отряду', font=f_h, fill=FG); y += 30
regen = set(content.BOSS_REGEN)
names = dict(content.CHAR_NAMES); names.update({1: 'Baldarov', 2: 'Calais', 23: 'Pale King', 67: 'Chaos'})
items = sorted(story2.BOSS_HP.items())
for i, ((n, c), hp) in enumerate(items):
    x = 30 + (i % 3) * 480; yy = y + (i // 3) * RH
    cls = [u[1] for s in d['scen'] if s['n'] == n for u in s['en'] + [u for g_ in s['groups'].values() for u in g_] if u[0] == c]
    cn = NM[cls[0]] if cls else ''
    g.text((x, yy), 'S%d %s (%s): %d HP, бой +%d/+%d%s' % (n, names.get(c, c), cn, hp, *story2.BOSS_STAT[n, c], '  +2/ход' if (n, c) in regen else ''), font=f_r, fill=FG)
y += RH * ((len(items) + 2) // 3) + 20
g.text((30, y), 'Хаос S20 — класс 60: 35/35, MP 24 (Earthquake). Хаос S40 — класс 63: 47/44, MP 48 (2× Starfall), аура +8/+8, 44 HP.', font=f_r, fill=DIM)
img2 = img2.crop((0, 0, 1500, y + 40))
img2.save('out/stats/enemies.png')
print(img.size, img2.size)
