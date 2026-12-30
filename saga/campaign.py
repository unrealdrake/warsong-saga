"""Assemble the 40-scenario campaign into the ROM (called from build.py)."""
import os, sys, struct
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'tools'))
from dlg import scripts as find_scripts
import text as T
import content
import story1
import story2
from events import (C_TURN, C_CHAR_DEAD, C_ALL_ENEMIES_DEAD, C_HERO_DEAD, C_HERO_IN_RECT, C_CHAR_IN_RECT, C_ENEMIES_LEFT, C_ENEMY_IN_RECT, C_TURN_GE,
                    C_TURN_ALIVE, SPK_PRESENT, gate)

ORIG_N = 20
SCRIPT_LINES = {}


def rec(char, cls, lvl, x, y, n, merc, item=0):
    return [char, cls, lvl, item, x, y, n, merc] + [merc] * 7


def pack_recs(rs):
    return b''.join(struct.pack('>15H', *[v & 0xFFFF for v in r]) for r in rs)


# ---------------------------------------------------------------- map helpers
class MapInfo:
    def __init__(self, rom, scen):
        p = rom.o32(0x23E96 + 4 * scen)
        o, W, H = rom.o16(p), rom.o16(p + 2), rom.o16(p + 4)
        p += 6
        seq = []
        while len(seq) < W * H:
            v = rom.orig[p]; p += 1
            if v == 0xFE:
                seq += [rom.orig[p + 1]] * rom.orig[p]; p += 2
            else:
                seq.append(v)
        g = [0] * (W * H)
        for i in range(W * H):
            if o == 1: g[i] = seq[i]
            else: g[(i % H) * W + i // H] = seq[i]
        self.W, self.H, self.g = W, H, g
        tid = rom.o16(0x23EE6 + 2 * scen)
        d = 0x23F10
        while rom.o16(d) != tid: d += 18
        tp = rom.o32(d + 10)
        self.terr = list(rom.orig[tp:tp + 50])

    def terrain(self, x, y):
        return self.terr[self.g[y * self.W + x] & 0x7F]


# the engine puts a group's troops on these tiles around the commander, in this order ($31B92: 24 dx, then 24 dy)
OFFS = [(1, 0), (0, -1), (-1, 0), (0, 1), (2, 0), (1, 1), (0, 2), (-1, 1), (-2, 0), (-1, -1), (0, -2), (1, -1),
        (3, 0), (2, 1), (1, 2), (0, 3), (-1, 2), (-2, 1), (-3, 0), (-2, -1), (-1, -2), (0, -3), (1, -2), (2, -1)]
WATER = (6, 7)            # shallow, deep: walkable (slowly) for most classes, but no place to start a battle in


class Placer:
    def __init__(self, b, mi):
        self.b, self.mi, self.used = b, mi, set()
        self.troops = set()            # tiles the engine will give to the troops of groups placed so far
        self.room = set()              # tiles kept free for a reinforcement's troops (add_waves)

    def cost(self, cls, x, y):
        t = self.mi.terrain(x, y)
        return struct.unpack('>h', bytes(self.b.CLASS_REC[cls][0x28 + 2 * t:0x2A + 2 * t]))[0]

    def dry(self, cls, x, y):
        """UI-01: a land unit does not start in water (flyers and swimmers may)"""
        return self.mi.terrain(x, y) not in WATER or struct.unpack('>H', bytes(self.b.CLASS_REC[cls][0:2]))[0] in (3, 4)

    def troop_tiles(self, x, y, mc, nm):
        """the tiles the engine gives to nm troops of class mc around a commander at (x, y)"""
        out = []
        for dx, dy in OFFS:
            if len(out) == nm: break
            X, Y = x + dx, y + dy
            if (0 <= X < self.mi.W and 0 <= Y < self.mi.H and (X, Y) not in self.used and (X, Y) not in self.troops
                    and self.cost(mc, X, Y) > 0):
                out.append((X, Y))
        return out

    def place(self, cls, x, y, mc=None, nm=0):
        """the nearest free tile the commander can stand on; with troops (mc, nm): UI-01, within 6 tiles prefer a
        spot where the commander and all his troops stand on dry land"""
        W, H = self.mi.W, self.mi.H
        x, y = min(max(x, 0), W - 1), min(max(y, 0), H - 1)
        ok = lambda px, py: (0 <= px < W and 0 <= py < H and (px, py) not in self.used and (px, py) not in self.room
                             and self.cost(cls, px, py) > 0)
        rings = lambda rr: [(x + dx, y + dy) for r in rr for dx in range(-r, r + 1) for dy in range(-r, r + 1)
                            if max(abs(dx), abs(dy)) == r]
        spot = None
        if nm and mc is not None:
            for (px, py) in rings(range(0, 7)):
                if ok(px, py) and self.dry(cls, px, py):
                    tt = self.troop_tiles(px, py, mc, nm + 3)     # +3: commanders placed later may take a tile or two
                    if len(tt) >= nm and all(self.dry(mc, *q) for q in tt):
                        spot = (px, py); break
        if spot is None:
            spot = next(((px, py) for (px, py) in rings(range(0, 40)) if ok(px, py)), None)
        if spot is None: raise ValueError('no room')
        self.used.add(spot)
        if nm and mc is not None: self.troops.update(self.troop_tiles(spot[0], spot[1], mc, nm))
        return spot


TERRAIN = dict(pave=0, meadow=1, plain=2, road=3, forest=4, highmnt=5, shallow=6, deep=7, fort=8, wall=9,
               castle=10, bridge=11, floor=12, rubble=13)


def encode_map(W, H, g):
    out = bytearray([0, 1, W >> 8, W & 255, H >> 8, H & 255])
    i, n = 0, W * H
    while i < n:
        v = g[i]; run = 1
        while i + run < n and g[i + run] == v and run < 255: run += 1
        if run >= 4 or v == 0xFE: out += bytes([0xFE, run, v])
        else: out += bytes([v]) * run
        i += run
    if len(out) & 1: out.append(0xFF)
    return bytes(out)


def edited_grid(mi, edits):
    g = list(mi.g)
    for (x0, y0, x1, y1, kind) in edits:
        t = TERRAIN[kind]
        cand = [v for v in range(50) if mi.terr[v] == t]
        assert cand, kind
        freq = {v: sum(1 for q in g if q & 0x7F == v) for v in cand}
        tile = max(cand, key=lambda v: (freq[v], -v))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                g[y * mi.W + x] = (g[y * mi.W + x] & 0x80) | tile
    return g


def edited_map(r, src, edits):
    mi = MapInfo(r, src)
    return r.add(encode_map(mi.W, mi.H, edited_grid(mi, edits)))


COND = {'turn': C_TURN, 'dead': C_CHAR_DEAD, 'alldead': C_ALL_ENEMIES_DEAD, 'herodead': C_HERO_DEAD,
        'rect': C_HERO_IN_RECT, 'charrect': C_CHAR_IN_RECT, 'left': C_ENEMIES_LEFT, 'enemyrect': C_ENEMY_IN_RECT,
        'turnge': C_TURN_GE, 'turnalive': C_TURN_ALIVE}

# story heroes whose death loses the game (global hero-death events), by scenario number
FATAL = {
    1: list(range(2, 6)) + list(range(34, 41)),                        # Baldarov: dies in S5, returns in S33
    2: list(range(7, 29)),                                              # Calais: in the party S7..S29 (the Herald)
    3: list(range(4, 30)) + [31] + list(range(33, 41)),                 # Mina (S2, S3, S30, S32 have their own events)
    9: list(range(14, 19)) + list(range(22, 39)),                       # Lance
}
# guests (S13 Lance, S29 Calais, S39 Lance): the engine shows no hero-death line for a guest, so these scenarios
# have their own ('herodead', char) event with the last words and the defeat instead of the global one
HEROES = range(1, 10)


def n_betray(spec):
    """betrayals take an enemy group slot each"""
    return sum(1 for _, acts in spec['events'] for a in acts if a[0] == 'betray')


def present(cond, acts):
    """Part II: a hero's line is said only if he is alive and with the army (speaker 0x100+char), except in the
    event that takes him away or reports his death; a betrayal only happens (and is talked about) if the traitor is still alive"""
    gone = {a[1] for a in acts if a[0] == 'remove'}
    if cond[0] in ('dead', 'herodead'): gone.add(cond[1])          # his own last words
    acts = [('say', [((SPK_PRESENT + c - 0x50) if 0x50 < c < 0x5A and c - 0x50 in HEROES and c - 0x50 not in gone
                      else c, t) for c, t in a[1]]) if a[0] == 'say' else a for a in acts]
    traitor = [a[1] for a in acts if a[0] == 'betray']
    if traitor and cond[0] == 'turn':
        cond = ('turnalive', cond[1], traitor[0])
    return cond, acts


def build_events(b, events, groups, new_script, scripts, tr=None, part2=False):
    pairs = []
    assert len(events) <= 16
    once = {}
    for bit, (cond, acts) in enumerate(events):
        if part2: cond, acts = present(cond, acts)
        # pseudo-actions (2026-12-30): ('alive', char) / ('fallen', char) - the event needs him so;
        # ('once', key) - of the events with the same key only the first one happens
        who = [a for a in acts if a[0] in ('alive', 'fallen')]
        keys = [a[1] for a in acts if a[0] == 'once']
        acts = [a for a in acts if a[0] not in ('alive', 'fallen', 'once')]
        assert len(who) <= 1 and len(keys) <= 1
        if keys: bit = once.setdefault(keys[0], bit)
        ctype = COND[cond[0]] + (gate(who[0][1], who[0][0] == 'fallen') if who else 0)
        c = b.ev.cond(ctype, bit, *cond[1:])
        ops, said = [], []
        for a in acts:
            if a[0] == 'say': said += a[1]
            elif a[0] == 'script': said += [((tr(c) if tr else c), txt) for c, txt in scripts[a[1]]]
            elif a[0] == 'reinf': ops.append(('reinf', groups[a[1]]))
            else: ops.append(a)
        if said: ops.append(('dialog', new_script(said)))
        pairs.append((c, b.ev.action(ops)))
    return pairs


def apply(b):
    r = b.rom
    content.apply(b)
    import terrain_art
    terrain_art.apply(b)                        # Part II: new kinds of ground (tilesets 10..13)
    import mappal
    if not os.environ.get('SAGA_NOPAL'): mappal.apply(b)                             # own map palette for each tileset (default: the original one)
    import gear
    gear.apply(b)
    import mechanics
    mechanics.apply(b)
    import ending
    ending.apply(b)
    import events
    events.patch_engine(r)
    b.CLASS_REC = [bytes(r.b[b.CLASS_ADDR + 128 * c: b.CLASS_ADDR + 128 * c + 128]) for c in range(content.N_CLASS)]
    init_class = [r.o16(0x2ABC6 + 2 * c) for c in range(77)]
    script_refs = find_scripts(r.orig)

    def new_script(lines):
        return r.add(T.dialog_script(lines))

    # ================= PART I =================
    done = {}
    for addr, lines in list(story1.SCRIPTS.items()) + list(story1.HERO_DEATH.items()):
        done[addr] = new_script(lines)
    global SCRIPT_LINES
    SCRIPT_LINES = dict(story1.SCRIPTS)
    SCRIPT_LINES[0x38AF0] = SCRIPT_LINES[0x38A1A]
    alias = {0x38AF0: 0x38A1A}
    for a, src in alias.items():
        done[a] = done[src]
    for addr, refs in script_refs.items():
        if addr in done:
            for ref in refs:
                r.repoint([ref + 2], addr, done[addr], 'dialogue')
        else:
            print('warning: script %x not rewritten' % addr)

    import story1c, mapsP1, mapsP2
    enemies, allies, ev_lists, titles, narrs, objs = [None] * 20, [None] * 20, [None] * 20, [None] * 20, [None] * 20, [None] * 20
    rd = lambda p, n: [list(struct.unpack('>15H', r.orig[p + 30 * k:p + 30 * k + 30])) for k in range(n)]
    reinf = []
    t = b.t
    for k in t: t[k] = list(t[k])
    for k in b.tm: b.tm[k] = list(b.tm[k])
    no_waypts = r.add(bytes([0xFE, 0xFF]) * 4).to_bytes(4, 'big')
    no_ai16 = bytes([0xFF]) * 16

    def translator(s, spec):
        """speaker codes of an original script -> codes valid for the rebuilt scenario"""
        if s is None: return None
        oen = [e[0] for e in rd(r.o32(0x31BF2 + 4 * s), r.o16(0x31C42 + 2 * s))]
        for g in used_groups_ordered(r, s):
            oen += [e[0] for e in rd(r.o32(0x32A3E + 4 * g), r.o16(0x32A8E + 2 * g))]
        oal = [e[0] for e in rd(r.o32(0x32D86 + 4 * s), r.o16(0x32DD6 + 2 * s))]
        nen = [u[0] for u in spec['enemies']]
        def tr(code):
            if code & 0x2000: return code & 0xFF                 # story1.NE(k): enemy group k of the new scenario
            assert code not in (0x8A, 0x8B), 'Part I: portraits of Oswin/Kestrel (58/59), use NE(k) or 0x5B/0x5C'
            assert not 0xA1 <= code <= 0xAF, 'Part I: guest codes are resolved by the original ally lists, use 0x50+char'
            if code == 0 or code >= 0x50 and code < 0xA0 or code == 0x1F4: return code
            if 1 <= code <= 7: return 0x51 if spec['n'] <= 5 else 0x5B
            if 8 <= code <= 15:
                k = code - 8
                if k < len(oen):
                    ch = oen[k]
                    return 8 + nen.index(ch) if ch in nen else 0x50 + ch
                return 0x5B
            if 0xA1 <= code <= 0xAF:
                k = len(oal) - (code - 0xA0)
                return 0x50 + oal[k] if 0 <= k < len(oal) else 0x5B
            return code
        return tr

    def build_full(spec, idx, part1):
        n = spec['n']
        if spec.get('newmap') or n >= 21:            # Part II: brand-new maps (mapsP2), no original map pieces
            import skymaps, snow_art, desert_art, ember_art, harbour_art, crystal_art, marble_art, chaos_art, stone_art, cinder_art, deadwood_art, crypt_art, autumn_art, summer_art
            ts, grid, _ = (skymaps if n in skymaps.BUILD else mapsP1 if n <= 20 else mapsP2).build(r, n)
            mi = GridInfo(r, ts, grid)
            import passages                # 2026-12-26: no room a rider or a unit cannot leave
            units = [(u[3], u[4]) for u in list(spec['enemies']) + list(spec.get('allies', []))
                     + [u for g in spec.get('reinf', {}).values() for u in g]]
            passages.open_ways(b.CLASS_REC, mi, spec['deploy'], units)
            t['map'][idx] = r.add(encode_map(mi.W, mi.H, mi.g)).to_bytes(4, 'big')
            t['tileset'][idx] = struct.pack('>H', skymaps.THEME[n] if n in skymaps.THEME else snow_art.THEME[n] if n in snow_art.THEME else desert_art.THEME[n] if n in desert_art.THEME else ember_art.THEME[n] if n in ember_art.THEME else harbour_art.THEME[n] if n in harbour_art.THEME else crystal_art.THEME[n] if n in crystal_art.THEME else marble_art.THEME[n] if n in marble_art.THEME else chaos_art.THEME[n] if n in chaos_art.THEME else stone_art.THEME[n] if n in stone_art.THEME else cinder_art.THEME[n] if n in cinder_art.THEME else deadwood_art.THEME[n] if n in deadwood_art.THEME else crypt_art.THEME[n] if n in crypt_art.THEME else autumn_art.THEME[n] if n in autumn_art.THEME else summer_art.THEME[n] if n in summer_art.THEME else mapsP2.THEME.get(n, ts) if n > 20 else ts)
            t['ai16'][idx] = no_ai16
            t['waypts'][idx] = no_waypts
        else:
            src = spec['map']; mi = MapInfo(r, src)
            for key in ('map', 'tileset', 'ai16', 'waypts', 'pos2p'):
                t[key][idx] = orig_t[key][src]       # the original map, not Part I's rebuilt one
            if spec.get('edits'):                    # UI-18: repainted areas of an original map
                t['map'][idx] = edited_map(r, src, spec['edits']).to_bytes(4, 'big')
                mi = MapInfo(r, src); mi.g = edited_grid(mi, spec['edits'])
        pl = Placer(b, mi)
        t['cfg288'][idx] = struct.pack('>H', spec.get('cfg', 2))
        t['music'][idx] = struct.pack('>HH', *spec['music'])
        dep = [pl.place(1, x, y) for (x, y) in spec['deploy']]
        allies_n = len(spec.get('allies', []))
        maxdep = min(spec['maxdep'], 8 - allies_n, len(dep))
        al = []
        for u in spec.get('allies', []):
            ch, cl, lv, x, y, nm, mc = u[:7]
            x, y = pl.place(cl, x, y, mc, nm); al.append(rec(ch, cl, lv, x, y, nm, mc))
        en, ai = [], []
        near = os.environ.get('SAGA_NEAR', '')          # test builds: n:k puts enemy group k beside the first deploy slot
        if near and int(near.split(':')[0]) == n:
            v = list(map(int, near.split(':'))); k, nx, ny = v[1:4]; u = list(spec['enemies'][k]); u[3], u[4] = nx, ny
            if len(v) > 4: u[5] = v[4]
            if len(v) > 5: u[1] = v[5]                  # n:k:x:y:size:class - look at a class in combat
            if len(v) > 6: u[6] = v[6]                  # ...:class:merc - and its troops' (mercenary) class
            spec = dict(spec, enemies=spec['enemies'][:k] + [tuple(u)] + spec['enemies'][k + 1:])
        for u in spec['enemies']:
            ch, cl, lv, x, y, nm, mc = u[:7]
            x, y = pl.place(cl, x, y, mc, nm); en.append(rec(ch, cl, lv, x, y, nm, mc)); ai.append(u[7] if len(u) > 7 else 0)
        groups = {}
        if not part1:
            spec = dict(spec, reinf=dict(spec.get('reinf', {})), events=list(spec['events']))
            veteran = lambda u: (u[0], P2_CMD.get(u[1], u[1]), u[2], u[3], u[4], u[5], P2_MERC.get(u[6], u[6])) + tuple(u[7:])
            spec['enemies'] = [veteran(u) for u in spec['enemies']]
            spec['reinf'] = {k: [veteran(u) if u[0] >= 15 else u for u in g] for k, g in spec['reinf'].items()}
            if not os.environ.get('SAGA_NOWAVES'): add_waves(spec, mi, dep, pl)
        for name, units in spec.get('reinf', {}).items():
            grp = []
            for u in units:
                ch, cl, lv, x, y, nm, mc = u[:7]
                x, y = pl.place(cl, x, y, mc, nm); grp.append(rec(ch, cl, lv, x, y, nm, mc))
            reinf.append(grp); groups[name] = len(reinf) - 1
        n_enemy_groups = len(en) + sum(len(g) for g in spec.get('reinf', {}).values() if g[0][0] >= 15) + n_betray(spec)
        assert n_enemy_groups <= 8, (n, n_enemy_groups)
        enemies[idx] = en; allies[idx] = al
        dep = fit_deploy(pl, mi, dep, en + al, maxdep)
        t['deployP'][idx] = r.add(b''.join(struct.pack('>HH', x, y) for x, y in dep)).to_bytes(4, 'big')
        t['pos2p'][idx] = t['deployP'][idx]
        t['deployN'][idx] = struct.pack('>H', len(dep))
        t['maxdep'][idx] = bytes([maxdep])
        t['aimode'][idx] = r.add(bytes([0] * allies_n + ai + [0] * 8)).to_bytes(4, 'big')
        tr = translator(idx if part1 else None, spec)
        ev_lists[idx] = build_events(b, spec['events'], groups, new_script, SCRIPT_LINES, tr, part2=not part1)
        title = story1.TITLES[idx] if part1 else spec['title']
        narr = story1.NARRATION[idx] if part1 else spec['narr']
        titles[idx] = r.add(T.title(n, title))
        narrs[idx] = r.add(T.narration(narr))
        objs[idx] = r.add(T.objective(*spec['obj']))
        b.tm['money'][n - 1] = struct.pack('>H', spec['money'])
        if not part1: b.tm['join'][n - 1] = bytes(4)
        for ch in spec.get('guests', ()):      # a hero who must be on the field: parked after the previous victory
            assert b.tm['join'][n - 2] == bytes(4), n
            b.tm['join'][n - 2] = struct.pack('>HH', ch, 0xFFFE)
        b.SCEN_INFO.append(dict(n=n, mi=mi, dep=dep, maxdep=maxdep, allies=al, enemies=en, groups=groups, spec=spec,
                                rgroups=[(nm, reinf[i], spec['reinf'][nm]) for nm, i in groups.items()]))

    for k in t:
        t[k] = t[k] + [t[k][0]] * (40 - len(t[k]))
    for k in b.tm:
        b.tm[k] = b.tm[k] + [bytes(1) * len(b.tm[k][0])] * (40 - len(b.tm[k]))
    enemies += [None] * 20; allies += [None] * 20; ev_lists += [None] * 20
    titles += [None] * 20; narrs += [None] * 20; objs += [None] * 20
    orig_t = {k: list(v) for k, v in t.items()}
    import portrait_fix      # 2026-12-20: a monster commander keeps the portrait of his own class
    for spec in story1c.P1:
        build_full(portrait_fix.fix(spec), spec['n'] - 1, True)
    for spec in story2.SCEN:
        build_full(portrait_fix.fix(spec), spec['n'] - 1, False)

    # ---- difficulty: tune enemy levels / troop counts to the target curve ----
    import balance
    su = {}
    for info in b.SCEN_INFO:
        spec, n = info['spec'], info['n']
        when = {}                    # reinforcement -> arrival turn (None: on a condition)
        ev = []
        for c, acts in spec['events']:
            tn = c[1] if c[0] in ('turn', 'turnalive') else None
            for a in acts:
                if a[0] == 'reinf': when.setdefault(a[1], tn)
                elif a[0] == 'transform': ev.append(('transform', tn or 6, (a[1], a[2])))
                elif a[0] == 'revive': ev.append(('revive', tn or 6, None))
                elif a[0] == 'betray': ev.append(('betray', tn or 6, [u for u in info['allies'] if u[0] == a[1]]))
        rg = [(reinf[g], when.get(name)) for name, g in info['groups'].items()]
        # level bands: Part I -3/+2, Part II -1/+1 (B12), story-fixed characters (spec 'fixed') keep their level
        dn, up = spec.get('band', (3, 2) if n <= 20 else (1, 1))
        for u in info['enemies'] + [x for g, _ in rg for x in g]:
            if len(u) == 15:
                u.append((u[2], u[2]) if u[0] in spec.get('fixed', ()) else (max(1, u[2] - dn), min(9, u[2] + up)))
        # heroes / guests besides Garett whose death loses this battle (p1): every one makes the battle harder
        fatal = {k for k, ns in FATAL.items() if n in ns} | set(spec.get('guests', ()))
        for c, acts in spec['events']:
            if c[0] in ('dead', 'herodead') and c[1] and any(a[0] in ('lose', 'losein') for a in acts): fatal.add(c[1])
        su[n] = dict(en=info['enemies'], rg=rg, ev=ev, fatal=len(fatal), press=spec.get('press', 1.0),
                     pinned=set(spec.get('pinned', ())))
    b.BALANCE = balance.tune(b, r, b.CLASS_REC, su)
    # 2026-12-25 (after the tuning): every boss of Part II leads 8 troops, every other enemy commander one troop
    # more; both one level up.  b.GENERALS: the battle bonus of those other commanders (saga/veteran.py)
    b.GENERALS = {}
    for info in b.SCEN_INFO:
        n = info['n']
        if n <= 20: continue
        for u in info['enemies'] + info['allies'] + [x for g in info['groups'].values() for x in reinf[g]]:
            if u[0] >= 10: u[1] = P2_LEADER.get(u[1], u[1])      # 2026-12-26: no commander with a feeble aura
        for u in info['enemies'] + [x for g in info['groups'].values() if reinf[g][0][0] >= 15 for x in reinf[g]]:
            boss = (n, u[0]) in story2.BOSS_HP
            u[2] = min(9, u[2] + 1)
            if boss: u[6] = 8
            else:
                if u[6]: u[6] = min(8, u[6] + 1)
                b.GENERALS[n, u[0]] = (2, 1) if n <= 35 else (1, 1)
    for info in b.SCEN_INFO:
        for u in info['enemies'] + [x for g in info['groups'].values() for x in reinf[g]]:
            del u[15:]

    # money table: index n-1 = bonus for clearing scenario n
    # (tm lists already hold 20 originals; Part II appended in order 21..40)

    # write unit tables
    t['enemyP'] = [r.add(pack_recs(l) or b'\0\0').to_bytes(4, 'big') for l in enemies]
    t['enemyN'] = [struct.pack('>H', len(l)) for l in enemies]
    t['allyP'] = [r.add(pack_recs(l) or b'\0\0').to_bytes(4, 'big') for l in allies]
    t['allyN'] = [struct.pack('>H', len(l)) for l in allies]
    b.REINF_LISTS = reinf
    b.reinf_ptr = [r.add(pack_recs(l) or b'\0\0') for l in reinf]
    b.reinf_cnt = [len(l) for l in reinf]
    t['events'] = [r.add(b''.join(struct.pack('>II', c, a) for c, a in pairs) + b'\xff\xff\xff\xff').to_bytes(4, 'big') for pairs in ev_lists]
    t['title'] = [a.to_bytes(4, 'big') for a in titles]
    t['narration'] = [a.to_bytes(4, 'big') for a in narrs]
    t['objective'] = [a.to_bytes(4, 'big') for a in objs]
    # keep original deploy data for Part I (already in t), check sizes
    for k in t: assert len(t[k]) == 40, (k, len(t[k]))

    # global hero-death list: generic conditions that ignore stale unit pointers
    gl = bytearray()
    for k in range(10):
        act = r.o32(0x335B8 + 8 * k + 4)
        if k in FATAL:      # the original action only shows the line: same line, then defeat in those scenarios
            act = b.ev.action([('dialog', r.u32(act + 12)), ('losein', FATAL[k])])
        c = b.ev.cond(C_HERO_DEAD, 16 + k, k)
        gl += struct.pack('>II', c, act)
    gl += b'\xff\xff\xff\xff'
    assert len(gl) == 84
    r.patch(0x335B8, bytes(gl), None, 'global hero-death events')
    import tactics
    tactics.apply(b)


# Part II: the enemy is a veteran army
P2_CMD = {34: 42, 36: 110}
# Part II: the officers of the original classes with a feeble aura are led by a stronger class of their kind
# (Fighter -> Grand Knight, Wizard -> Bishop, Necromancer -> Grave Lord, Sorcerer -> Dark Bishop, Shaman -> Warlord)
P2_LEADER = {34: 42, 44: 46, 50: 112, 52: 111, 61: 110}
P2_MERC = {88: 122, 78: 121, 83: 113, 89: 77, 75: 79}
WAVE_LINES = ["Enemy reinforcements from the {d}!", "More of them, coming from the {d}!",
              "Scouts report a fresh column in the {d}!", "Banners in the {d}! They're not finished with us!"]


def fit_deploy(pl, mi, dep, units, maxdep, troops=8, merc=65):
    """move deploy slots so a full party fits: the engine puts a group's troops on the 24 tiles around the
    commander ($31B92) and gives up (formerly: hung) when they are taken"""
    occ = set()

    def fill(cx, cy, cls, cnt, commit):
        taken = {(cx, cy)}
        for _ in range(cnt):
            for dx, dy in OFFS:
                x, y = cx + dx, cy + dy
                if 0 <= x < mi.W and 0 <= y < mi.H and (x, y) not in occ and (x, y) not in taken and pl.cost(cls, x, y) > 0:
                    taken.add((x, y)); break
            else:
                return None
        if commit: occ.update(taken)
        return taken
    for u in units:
        u = list(map(int, u)); fill(u[4], u[5], u[7] if u[6] else u[1], u[6], True)
    out = []
    for k, (x0, y0) in enumerate(dep):
        if k >= maxdep:
            out.append((x0, y0)); continue
        best = None
        for r_ in range(0, 7):
            for x in range(x0 - r_, x0 + r_ + 1):
                for y in range(y0 - r_, y0 + r_ + 1):
                    if max(abs(x - x0), abs(y - y0)) != r_ or not (0 <= x < mi.W and 0 <= y < mi.H): continue
                    if (x, y) in occ or pl.cost(1, x, y) <= 0: continue
                    if fill(x, y, merc, troops, False): best = (x, y); break
                if best: break
            if best: break
        best = best or (x0, y0)
        fill(best[0], best[1], merc, troops, True)
        out.append(best)
    return out


def add_waves(spec, mi, dep, pl):
    """fill a Part II scenario up to 8 enemy groups with waves from the far edges of the map"""
    from story2 import CMD, H, SOLDIER
    used = len(spec['enemies']) + sum(len(g) for g in spec['reinf'].values() if g[0][0] >= 15) + n_betray(spec)
    free = 8 - used
    if free <= 0 or len(spec['events']) >= 15: return
    # the wave copies the most common commander + troop PAIR of the scenario (taking the commonest class and the
    # commonest troop separately gave a Basilisk leading Ghouls in S32)
    pair_count = {}
    for u in spec['enemies']:
        if u[5]: pair_count[(u[1], u[6])] = pair_count.get((u[1], u[6]), 0) + 1
    cmd_cls, merc = max(pair_count, key=lambda k: (pair_count[k], -list(pair_count).index(k)))
    lvl = max(u[2] for u in spec['enemies'])
    taken = {u[0] for u in spec['enemies']}
    chars = [c for c in CMD if c not in taken]
    cx = sum(x for x, y in dep) / len(dep); cy = sum(y for x, y in dep) / len(dep)
    corners = sorted([(1, 1, 'north-west'), (mi.W - 2, 1, 'north-east'), (1, mi.H - 2, 'south-west'),
                      (mi.W - 2, mi.H - 2, 'south-east'), (mi.W // 2, 1, 'north'), (mi.W // 2, mi.H - 2, 'south')],
                     key=lambda c: -((c[0] - cx) ** 2 + (c[1] - cy) ** 2))
    def open_spot(x0, y0, cls, m):
        """nearest point to (x0, y0), 3+ tiles from the edges, with room for the whole troop around it
        (UI-01: a dry room is preferred when it is at most ~10 tiles further away)"""
        best, best_dry = None, None
        for y in range(3, mi.H - 3):
            for x in range(3, mi.W - 3):
                tiles_ = [(x + dx, y + dy) for dx in range(-2, 3) for dy in range(-2, 3)
                          if pl.cost(cls, x + dx, y + dy) > 0 and pl.cost(m, x + dx, y + dy) > 0
                          and (x + dx, y + dy) not in pl.used and (x + dx, y + dy) not in pl.room]
                if len(tiles_) < 20: continue
                dd = (x - x0) ** 2 + (y - y0) ** 2
                if best is None or dd < best[0]: best = (dd, x, y)
                if pl.dry(cls, x, y) and sum(1 for q in tiles_ if pl.dry(m, *q)) >= 20 and (best_dry is None or dd < best_dry[0]):
                    best_dry = (dd, x, y)
        if best_dry and best_dry[0] ** 0.5 <= best[0] ** 0.5 + 10: return best_dry[1:] + (True,)
        return best[1:] + (False,) if best else (x0, y0, False)
    lines = spec.get('wave_lines', WAVE_LINES)
    # ST-09: a wave never comes on a turn that already brings a story reinforcement (or a betrayal)
    busy = {c[1] for c, acts in spec['events'] if c[0] in ('turn', 'turnalive') and any(a[0] in ('reinf', 'betray') for a in acts)}
    for k in range(min(free, 3, 15 - len(spec['events']))):
        turn = 3 + 2 * k
        while turn in busy: turn += 1
        busy.add(turn)
        for j in range(len(corners)):      # UI-01: the next corner when this one is all water (S26 south-east)
            cx_, cy_, d = corners[(k + j) % len(corners)]
            x, y, dry = open_spot(cx_, cy_, cmd_cls, merc)
            if dry: break
        else:
            cx_, cy_, d = corners[k % len(corners)]
            x, y, dry = open_spot(cx_, cy_, cmd_cls, merc)
        for dx in range(-2, 3):
            for dy in range(-2, 3):
                if dx or dy: pl.room.add((x + dx, y + dy))     # keep the troop's room free; the centre is placed later
        name = 'wave%d' % k
        while name in spec['reinf']: name = '_' + name      # S27 has a story reinforcement called 'wave2'
        spec['reinf'][name] = [(chars[k % len(chars)], cmd_cls, lvl, x, y, 6, merc)]
        spec['events'].append((('turn', turn), [('reinf', name), ('sound', 0x39),        # p5 A6: a wave is heard
                                               ('say', [(H(SOLDIER), lines[k % len(lines)].format(d=d))])]))


class GridInfo:
    def __init__(self, rom, tileset, grid):
        self.H, self.W = len(grid), len(grid[0])
        self.g = [v for row in grid for v in row]
        d = 0x23F10
        while rom.o16(d) != tileset: d += 18
        tp = rom.o32(d + 10)
        self.terr = list(rom.orig[tp:tp + 50])

    def terrain(self, x, y):
        return self.terr[self.g[y * self.W + x] & 0x7F]


def used_groups_ordered(r, s):
    out = []
    p = r.o32(0x33198 + 4 * s)
    while r.o32(p) != 0xFFFFFFFF:
        a = r.o32(p + 4)
        for q in range(a, a + 0x40, 2):
            if r.o16(q) == 0x31FC and r.o16(q + 4) == 0xE8AA:
                g = r.o16(q + 2)
                if g not in out: out.append(g)
                break
            if r.o16(q) == 0x4E75: break
        p += 8
    return out


def used_groups(r, s):
    """reinforcement groups referenced by the original events of scenario s"""
    out = set()
    p = r.o32(0x33198 + 4 * s)
    while r.o32(p) != 0xFFFFFFFF:
        a = r.o32(p + 4)
        for q in range(a, a + 0x40, 2):
            if r.o16(q) == 0x31FC and r.o16(q + 4) == 0xE8AA:
                out.add(r.o16(q + 2)); break
            if r.o16(q) == 0x4E75: break
        p += 8
    return out
