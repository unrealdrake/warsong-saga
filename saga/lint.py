import struct
"""Static checks of the assembled campaign (run from build.py after campaign.apply)."""
from campaign import MapInfo, Placer


def check(b):
    r, problems = b.rom, []
    P = lambda n, m: problems.append(f'scenario {n}: {m}')
    reinf_units = lambda g: [list(map(int, x)) for x in b.REINF_LISTS[g]]
    for info in b.SCEN_INFO:
        n, spec = info['n'], info['spec']
        mi = info['mi']; pl = Placer(b, mi)
        enemies, allies = info['enemies'], info['allies']
        groups = info['groups']
        chars_enemy = {e[0] for e in enemies}
        chars_all = chars_enemy | {a[0] for a in allies}
        for name, g in groups.items():
            for u in b.REINF_LISTS[g]:
                chars_all.add(u[0])
                if u[0] >= 15: chars_enemy.add(u[0])
        wins = [c for c, a in spec['events'] if any(x[0] == 'win' for x in a)]
        if not wins: P(n, 'no victory event')
        for cond, acts in spec['events']:
            k = cond[0]
            if k == 'dead' and cond[1] not in chars_all: P(n, f'dead-condition on char {cond[1]} not on the map')
            if k == 'charrect' and cond[1] != 0 and cond[1] not in chars_all: P(n, f'char {cond[1]} not on the map')
            if k in ('rect', 'charrect', 'enemyrect'):
                x0, y0, x1, y1 = cond[-4:]
                if not (0 <= x0 <= x1 < mi.W and 0 <= y0 <= y1 < mi.H): P(n, f'rect {cond[-4:]} outside {mi.W}x{mi.H}')
                elif not any(pl.cost(1, x, y) > 0 for x in range(x0, x1 + 1) for y in range(y0, y1 + 1)):
                    P(n, f'rect {cond[-4:]} has no walkable tile')
            for a in acts:
                if a[0] == 'reinf' and a[1] not in groups: P(n, f'unknown reinforcement {a[1]}')
                if a[0] in ('say',):
                    for spk, _ in a[1]:
                        if 0x08 <= spk < 0x10 and spk - 8 >= len(enemies) + sum(len(b.REINF_LISTS[g]) for g in groups.values()):
                            P(n, f'speaker group {spk:#x} does not exist')
                        if 0x50 <= spk < 0xA0 and spk - 0x50 >= 77: P(n, f'bad portrait speaker {spk:#x}')
        for u in enemies + allies:
            if not (0 <= u[4] < mi.W and 0 <= u[5] < mi.H): P(n, f'unit {u[0]} outside map')
            elif pl.cost(u[1], u[4], u[5]) <= 0: P(n, f'unit {u[0]} (class {u[1]}) on a tile it cannot stand on at {u[4]},{u[5]}')
            if u[1] >= 128 or u[7] >= 128: P(n, f'class out of range {u[1]}/{u[7]}')
            if 0 < u[6] and u[7] < 65: P(n, f'mercenary class {u[7]} of char {u[0]} is a commander class')
        for x, y in info['dep']:
            if pl.cost(1, x, y) <= 0: P(n, f'deploy slot {x},{y} not walkable')
        pos = [(u[4], u[5]) for u in enemies + allies] + list(info['dep'])
        if len(pos) != len(set(pos)): P(n, 'two units/slots on one tile')
    return problems


def reach(pl, mi, starts, cls=1):
    seen, stack = set(starts), list(starts)
    while stack:
        x, y = stack.pop()
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            X, Y = x + dx, y + dy
            if 0 <= X < mi.W and 0 <= Y < mi.H and (X, Y) not in seen and pl.cost(cls, X, Y) > 0:
                seen.add((X, Y)); stack.append((X, Y))
    return seen


def check_reach(b):
    from campaign import Placer
    out = []
    for info in b.SCEN_INFO:
        n, spec, mi = info['n'], info['spec'], info['mi']
        pl = Placer(b, mi)
        area = reach(pl, mi, info['dep'], 1)
        near = lambda x, y: any((x + dx, y + dy) in area for dx in (-1, 0, 1) for dy in (-1, 0, 1))
        for e in info['enemies']:
            if struct.unpack('>H', bytes(b.CLASS_REC[e[1]][0:2]))[0] in (3, 4): continue   # flyers / swimmers come to you
            if not near(e[4], e[5]): out.append(f'scenario {n}: enemy {e[0]} at {e[4]},{e[5]} unreachable on foot')
        for cond, acts in spec['events']:
            if cond[0] == 'rect':
                x0, y0, x1, y1 = cond[1:]
                if not any((x, y) in area for x in range(x0, x1 + 1) for y in range(y0, y1 + 1)):
                    out.append(f'scenario {n}: goal {cond} unreachable')
            if cond[0] == 'charrect':
                ch = cond[1]; x0, y0, x1, y1 = cond[2:]
                if ch == 0 and not any((x, y) in area for x in range(x0, x1 + 1) for y in range(y0, y1 + 1)):
                    out.append(f'scenario {n}: {ch} cannot reach {cond}')
                for a in info['allies']:
                    if a[0] == ch:
                        ar = reach(pl, mi, [(a[4], a[5])], a[1])
                        if not any((x, y) in ar for x in range(x0, x1 + 1) for y in range(y0, y1 + 1)):
                            out.append(f'scenario {n}: {ch} cannot reach {cond}')
    return out


from campaign import OFFS


def check_deploy(b, troops=8, merc=65):
    """the engine places a group's troops on the 24 tiles around its commander ($31B92); simulate a full party
    (every slot used, 8 soldiers each) after the enemies and allies, and report soldiers that find no tile"""
    from campaign import Placer
    out = []
    for info in b.SCEN_INFO:
        n, mi = info['n'], info['mi']
        pl = Placer(b, mi)
        occ = set()
        def place_group(cx, cy, cls, cnt):
            occ.add((cx, cy)); miss = 0
            for _ in range(cnt):
                for dx, dy in OFFS:
                    x, y = cx + dx, cy + dy
                    if 0 <= x < mi.W and 0 <= y < mi.H and (x, y) not in occ and pl.cost(cls, x, y) > 0:
                        occ.add((x, y)); break
                else:
                    miss += 1
            return miss
        for u in info['enemies'] + info['allies']:
            place_group(u[4], u[5], u[7] if u[6] else u[1], u[6])
        slots = list(info['dep'])[:info['maxdep']]
        short = [(x, y, place_group(x, y, merc, troops)) for x, y in slots]
        short = [s for s in short if s[2]]
        if short: out.append(f'scenario {n}: soldiers without a tile at deploy slots {short}')
    return out


def check_enemy_terrain(b):
    """UI-01: commanders and troops of the AI groups (and reinforcements) that start in water although they are
    land units (the engine scatters the troops over the $31B92 tiles around the commander, water is walkable)"""
    from campaign import Placer
    out = []
    for info in b.SCEN_INFO:
        n, mi = info['n'], info['mi']
        pl = Placer(b, mi)
        pl.used = set(info['dep'])
        units = [list(map(int, u)) for u in info['enemies'] + info['allies']]
        pl.used.update((u[4], u[5]) for u in units)
        groups = [('', u) for u in units] + [(nm, list(map(int, u))) for nm, recs, _ in info.get('rgroups', []) for u in recs]
        for nm, u in groups:
            wet = [] if pl.dry(u[1], u[4], u[5]) else [(u[4], u[5])]
            if u[6]:
                tt = pl.troop_tiles(u[4], u[5], u[7], u[6])
                if not nm: pl.troops.update(tt)
                wet += [q for q in tt if not pl.dry(u[7], *q)]
            if wet: out.append(f'scenario {n}: {"reinforcement " + nm if nm else "group"} of char {u[0]} starts in water at {wet}')
    return out


def check_text(b):
    """dialogue texts whose last box is a single line that does not start a sentence (hanging 1-2 word box)"""
    import campaign, story1, text as T
    out = []
    for info in b.SCEN_INFO:
        for cond, acts in info['spec']['events']:
            for a in acts:
                lines = a[1] if a[0] == 'say' else campaign.SCRIPT_LINES.get(a[1], []) if a[0] == 'script' else []
                for _, t in lines:
                    if T.hanging(t): out.append(f'scenario {info["n"]}: hanging last box: {t!r}')
    for addr, lines in story1.HERO_DEATH.items():
        for _, t in lines:
            if T.hanging(t): out.append(f'hero death {addr:#x}: hanging last box: {t!r}')
    return out
