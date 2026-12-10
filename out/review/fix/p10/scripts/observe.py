"""Observe the AI: run turns of a scenario on the instrumented ROM (log.gen), poll RAM every few frames,
write an event log (JSON lines) + readable text.

python observe.py ROM N TURNS OUTDIR [auto]
  auto: hand the player's units to the computer (flag $80) like saga/autoplay.py
"""
import sys, os, json, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fastram import harness

ROM, N, TURNS, OUT = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
AUTO = len(sys.argv) > 5 and sys.argv[5] == 'auto'
os.makedirs(OUT, exist_ok=True)
tag = 's%02d%s%s' % (N, '_auto' if AUTO else '', os.environ.get('TAG', ''))
h = harness.Harness(ROM)
w = lambda ram, a: (ram[a & 0xFFFF] << 8) | ram[(a + 1) & 0xFFFF]
sw = lambda v: v - 0x10000 if v & 0x8000 else v


def units(ram):
    out = {}
    for k in range(256):
        p = int.from_bytes(ram[0x517C + 4 * k:0x5180 + 4 * k], 'big') & 0xFFFF
        if p:
            out[k] = dict(k=k, g=k // 16, i=k % 16, cls=ram[p], ch=ram[p + 1], fl=ram[p + 2], hp=ram[p + 3],
                          item=ram[p + 4], mode=ram[p + 5], mp=ram[p + 6], lv=ram[p + 8], x=ram[p + 0xB], y=ram[p + 0xC])
    return out


def faction(ram):
    return [w(ram, 0x5E7C + 2 * g) for g in range(16)]


def at(us, x, y):
    for u in us.values():
        if u['x'] == x and u['y'] == y and not u['fl'] & 6: return u
    return None


def name(u):
    if u is None: return '-'
    return '%s%d.%d(c%d)' % ('C' if u['i'] == 0 else 't', u['g'], u['i'], u['ch'])


ev = []
F = [0]


def log(**kw):
    kw['f'] = F[0]; kw['turn'] = h.turn(); ev.append(kw)


AUTOFAC = int(os.environ.get('AUTOFAC', '1'))


def take_over():
    ram = h.ram()
    for g in range(8):
        if int.from_bytes(ram[0x517C + 64 * g:0x5180 + 64 * g], 'big') and w(ram, 0x5E7C + 2 * g) == 0:
            h.r.pokew(0xFF5E7C + 2 * g, AUTOFAC)
    for k, u in units(ram).items():
        if u['g'] < 8 and not u['fl'] & 0x80:
            p = int.from_bytes(ram[0x517C + 4 * k:0x5180 + 4 * k], 'big') & 0xFFFF
            h.r.poke(0xFF0000 + p + 2, bytes([u['fl'] | 0x80]))


t0 = time.time()
h.start_scenario(N); h.r.run(300); h.finish_dialogs()
if h.scenario() != N - 1:
    print('scenario index', h.scenario())
ram = h.ram()
prev = units(ram)
log(t='start', units=list(prev.values()), fac=faction(ram), turn0=h.turn())
ring = w(ram, 0x0A00)
last_cmd = None
state = None


def poll():
    global prev, ring, last_cmd
    ram = h.ram()
    us = units(ram)
    # decision records
    r2 = w(ram, 0x0A00)
    n_new = (r2 - ring) & 0xFFFF
    if n_new > 64: log(t='ring_overflow', n=n_new); n_new = 64
    for j in range(n_new):
        idx = (ring + j) & 63
        a = 0x0A10 + idx * 16
        v = [w(ram, a + 2 * q) for q in range(8)]
        tg = v[0]
        if tg >= 0x10:
            actor = us.get(v[1] * 16 + v[2])
            tu = at(us, v[5], v[6]) if v[5] != 0xFFFF else None
            log(t='target', role=tg - 0x10, g=v[1], i=v[2], ax=v[3], ay=v[4], bx=sw(v[5]), by=sw(v[6]), score=sw(v[7]),
                actor=name(actor), tgt=name(tu), thp=tu['hp'] if tu else None)
        elif tg == 2:
            log(t='ground', g=v[1], i=v[2], ax=v[3], ay=v[4], px=v[5], py=v[6], cx=v[7] >> 8, cy=v[7] & 255,
                actor=name(us.get(v[1] * 16 + v[2])))
        elif tg in (5, 6):
            log(t='aiend' if tg == 5 else 'aidec', v=v[1:], actor=name(at(us, v[1], v[2])))
        elif tg == 3:
            log(t='treat', g=v[1], i=v[2], x=v[3], y=v[4], actor=name(us.get(v[1] * 16 + v[2])))
    ring = r2
    fz = (w(ram, 0xE3BA), w(ram, 0xE3BC), w(ram, 0xE402), w(ram, 0xE404))
    if fz != getattr(poll, 'fz', None):
        poll.fz = fz
        log(t='fight', a=fz[:2], d=fz[2:], att=name(at(us, *fz[:2])), dfn=name(at(us, *fz[2:])))
    # command word
    cmd = (w(ram, 0xF120), w(ram, 0xF126), w(ram, 0xF128), ram[0xEF25] & 4)
    if cmd != last_cmd and cmd[3]:
        actor = at(us, w(ram, 0xF028), w(ram, 0xF02A))
        fac = faction(ram)
        around = [(name(u), fac[u['g']], u['hp'], abs(u['x'] - cmd[1]) + abs(u['y'] - cmd[2]))
                  for u in us.values() if not u['fl'] & 6 and abs(u['x'] - cmd[1]) + abs(u['y'] - cmd[2]) <= 3]
        log(t='cmd', code=cmd[0], tx=cmd[1], ty=cmd[2], actor=name(actor), amp=actor['mp'] if actor else None,
            ahp=actor['hp'] if actor else None, afac=fac[actor['g']] if actor else None,
            ax=w(ram, 0xF028), ay=w(ram, 0xF02A), around=around)
    last_cmd = cmd
    for k, u in us.items():
        o = prev.get(k)
        if o is None:
            log(t='new', u=u); continue
        if (o['x'], o['y']) != (u['x'], u['y']):
            log(t='move', k=k, who=name(u), fr=(o['x'], o['y']), to=(u['x'], u['y']))
        if o['hp'] != u['hp']:
            ax_, ay_ = w(ram, 0xF028), w(ram, 0xF02A)
            act = at(us, ax_, ay_)
            log(t='hp', k=k, who=name(u), fr=o['hp'], to=u['hp'], pos=(u['x'], u['y']), act=name(act), apos=(ax_, ay_),
                acls=act['cls'] if act else None, vcls=u['cls'])
        if o['mp'] != u['mp']:
            log(t='mp', k=k, who=name(u), fr=o['mp'], to=u['mp'])
        if (o['fl'] ^ u['fl']) & 0x16:
            log(t='flag', k=k, who=name(u), fr=o['fl'], to=u['fl'])
        if o['g'] != u['g'] or o['ch'] != u['ch'] or o['cls'] != u['cls']:
            log(t='change', k=k, fr=o, to=u)
    for k in prev:
        if k not in us: log(t='gone', u=prev[k])
    prev = us


PROT = os.environ.get('PROTECT', '')


def protect():
    ram = h.ram()
    if PROT == 'full':       # like Harness.protect: player commanders always at full HP
        for g in range(8):
            q = int.from_bytes(ram[0x517C + 64 * g:0x5180 + 64 * g], 'big') & 0xFFFF
            if q and ram[q + 1] < 10 and ram[q + 3] < 10 and not ram[q + 2] & 6 and g < 8:
                h.r.poke(0xFF0000 + q + 3, bytes([10]))
        return
    if PROT == 'floor':      # every player/ally commander keeps HP >= 5 (the battle goes on, AI decisions stay real)
        for g in range(8):
            q = int.from_bytes(ram[0x517C + 64 * g:0x5180 + 64 * g], 'big') & 0xFFFF
            if q and ram[q + 3] < 5 and not ram[q + 2] & 6:
                h.r.poke(0xFF0000 + q + 3, bytes([5]))
        return
    if PROT == 'all':        # every player commander (and Garett) stays alive: HP back to 6 when it drops below 4
        for g in range(8):
            q = int.from_bytes(ram[0x517C + 64 * g:0x5180 + 64 * g], 'big') & 0xFFFF
            if q and ram[q + 1] < 10 and (ram[q + 3] < 4 or ram[q + 2] & 6) and g < 8:
                h.r.poke(0xFF0000 + q + 2, bytes([ram[q + 2] & ~6 & 0xFF, 6]))
                log(t='protect', g=g)
        return
    p = int.from_bytes(ram[0x311A:0x311E], 'big') & 0xFFFF
    if p and ram[p + 1] == 0 and (ram[p + 3] < 3 or ram[p + 2] & 6):
        h.r.poke(0xFF0000 + p + 2, bytes([ram[p + 2] & ~6 & 0xFF, 3]))
        log(t='protect')


def phase():
    """end the player's phase and run allies/enemies with polling (like Harness.end_phase)"""
    tt = h.turn()
    h.tokens('B w40 B w40 START w60 C w60 C w60')
    f, last, same = 0, None, 0
    while f < 40000:
        h.r.run(4, 'C'); protect(); h.r.run(4); protect(); h.r.run(4); protect(); h.r.run(4); f += 16; F[0] += 16
        poll()
        protect()
        if h.turn() != tt:
            h.finish_dialogs(); poll()
            return True
        if f % 64 == 0:
            ram = h.ram()
            st = bytes(ram[0x8010:0x8014])
            same = same + 1 if st == last else 0
            last = st
            idle = st == bytes.fromhex('00006bea')
            if (same > 12 and w(ram, 0xAEB6) == 0 and not h.in_dialog()) or (idle and f > 600 and f % 1280 == 0)                     or (same > 30 and st == bytes.fromhex('0000ffcc')):
                h.tokens('B w40 B w40 B w40 START w60 C w60 C w60'); same = 0
    log(t='stall', state=bytes(h.ram()[0x8010:0x8014]).hex())
    return False


h.protect_heroes = False
POKE = os.environ.get('POKE', '')     # turn:group:x:y:hp - put a commander there at the start of that turn
for t in range(TURNS):
    if AUTO: take_over()
    for pk in filter(None, POKE.split(',')):
        pt, pg, px, py, ph = map(int, pk.split(':'))
        if h.turn() == pt:
            ram = h.ram()
            q = int.from_bytes(ram[0x517C + 64 * pg:0x5180 + 64 * pg], 'big') & 0xFFFF
            h.r.poke(0xFF0000 + q + 3, bytes([ph]))
            if px != 255: h.r.poke(0xFF0000 + q + 0xB, bytes([px, py]))
            log(t='poke', g=pg, x=px, y=py, hp=ph)
    if os.environ.get('NOMP') and h.turn() >= 5:
        ram = h.ram(); gq = int(os.environ['NOMP'])
        q = int.from_bytes(ram[0x517C + 64 * gq:0x5180 + 64 * gq], 'big') & 0xFFFF
        if q: h.r.poke(0xFF0000 + q + 6, bytes([0]))
    KILL = os.environ.get('KILL', '')       # turn:g,g - those groups die at the start of that turn
    if KILL and h.turn() == int(KILL.split(':')[0]):
        kg = set(map(int, KILL.split(':')[1].split(',')))
        ram = h.ram()
        for k in range(256):
            if k // 16 in kg:
                q = int.from_bytes(ram[0x517C + 4 * k:0x5180 + 4 * k], 'big') & 0xFFFF
                if q: h.r.poke(0xFF0000 + q + 2, bytes([ram[q + 2] | 2, 0]))
    HURT = int(os.environ.get('HURT', '0'))
    if HURT and h.turn() >= 2:
        ram = h.ram()
        for hg in range(8, 16):
            q = int.from_bytes(ram[0x517C + 64 * hg:0x5180 + 64 * hg], 'big') & 0xFFFF
            if q and not ram[q + 2] & 6 and ram[q + 3] > HURT: h.r.poke(0xFF0000 + q + 3, bytes([HURT]))
    HURTA = int(os.environ.get('HURTA', '0'))
    if HURTA and h.turn() >= 2:
        ram = h.ram()
        for hg in range(1, 8):
            q = int.from_bytes(ram[0x517C + 64 * hg:0x5180 + 64 * hg], 'big') & 0xFFFF
            if q and not ram[q + 2] & 6 and ram[q + 3] > HURTA: h.r.poke(0xFF0000 + q + 3, bytes([HURTA]))
    HURTT = int(os.environ.get('HURTT', '0'))
    if HURTT and h.turn() >= 2:
        ram = h.ram()
        for k in range(128, 256):
            if k % 16 == 0: continue
            q = int.from_bytes(ram[0x517C + 4 * k:0x5180 + 4 * k], 'big') & 0xFFFF
            if q and not ram[q + 2] & 6 and ram[q + 3] > HURTT: h.r.poke(0xFF0000 + q + 3, bytes([HURTT]))
    ram = h.ram()
    log(t='turn', n=h.turn(), units=list(units(ram).values()), fac=faction(ram), scen=h.scenario())
    ok = phase()
    if not ok: break
    if h.scenario() != N - 1:
        log(t='scenario_end', scen=h.scenario()); break
    ram = h.ram()
    if bytes(ram[0x8010:0x8014]).hex() in ('000139f8', '000130e2'):
        log(t='lost'); break
ram = h.ram()
log(t='end', units=list(units(ram).values()), fac=faction(ram))
h.shot(os.path.join(OUT, tag + '.png'))
with open(os.path.join(OUT, tag + '.jsonl'), 'w') as fo:
    for e in ev: fo.write(json.dumps(e) + '\n')
print(tag, 'events', len(ev), 'sec', round(time.time() - t0), 'turn', h.turn(), flush=True)
