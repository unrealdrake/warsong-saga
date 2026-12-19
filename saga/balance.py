"""Difficulty model and automatic tuning.

Power of a group = commander + mercenaries, each unit valued by AT/DF (mercenaries with their commander's
bonuses), the commander's level narrowing the damage spread (see docs/damage_formula.md), plus (p3, B15):
  * magic: the attack spell the AI really casts (the LAST attack spell of the class list, $1B98C),
    casts = MP / cost, damage = popcount(mask) + (L >= 5) + 1, area = diamond radius rec[9] + L/5
    (measured in the emulator), worth MAGIC_W * casts * damage * radius^2 / 10;
  * regeneration: undead units (type 5) regain a soldier every turn, x REGEN;
  * reinforcements weigh by their arrival turn (early ones are almost a second army);
  * events: transform (the survivors become the new class), revive (fallen troops rise again),
    betray (an allied group joins the enemy).
Part I is tuned against the original game's own curve (same hero roster at the same point), Part II
continues that curve.  Targets are capped by what the engine can field (8 groups x 8 troops x L9) and lowered
a little for every extra hero whose death loses the battle (p1).  Tuning changes troop counts (3..8) first,
then enemy levels inside a band (Part I: -3/+2, Part II: -1/+1, B12: Part II difficulty comes from classes,
casters and reinforcement timing in the scenario data, not from levels).
"""
import struct

MAGIC_W = 1.0           # magic: one soldier killed ~ one point of power
REGEN = 1.15            # undead regeneration
TRANSFORM_W = 1.0       # value of the class upgrade of the survivors
REVIVE_W = 0.5          # fallen troops that rise again
BETRAY_W = 1.0
FATAL_STEP = 0.03       # target -3% for every hero / guest besides Garett whose death is a defeat
TIER3_P2 = 1.08         # enemy target x this in Part II (ramps in over S17-20) for the stronger tier-3 auras
CEIL = 0.97             # a target never goes above 97% of the engine ceiling


def W(rec, o): return struct.unpack('>h', bytes(rec[o:o + 2]))[0]


def reinf_weight(turn):
    """reinforcements arriving on turn t (None = on a condition, typically mid-battle)"""
    if turn is None: return 0.6
    return max(0.55, min(0.9, 0.95 - 0.035 * turn))


def survival(turn):
    """share of the enemy army still standing on turn t"""
    return max(0.3, 1.0 - 0.07 * turn)


def unit_power(at, df, lvl):
    return (max(at, 1) ** 1.6) * (max(df, 1) ** 1.0) * (1 + 0.04 * lvl) / 1000.0


class Model:
    def __init__(self, crec, spells=None, vet=(0, 0)):
        """crec: 128-byte class records; spells: (mp list, 14-byte records, categories) or None;
        vet: (AT, DF) veterancy of every enemy unit (saga/veteran.py; not used by the tuning, only reported)"""
        self.crec, self.spells, self.vet = crec, spells, vet

    def magic(self, cls, lvl):
        if not self.spells or cls >= len(self.crec): return 0.0
        mp_tab, rec, cat = self.spells
        c = self.crec[cls]
        mp = W(c, 4)
        best = None
        for k in range(4):
            s = W(c, 0x68 + 2 * k)
            if s < 0: break
            if 0 < s < len(cat) and cat[s] == 0 and mp_tab[s] > 0: best = s    # the AI keeps the last one
        if best is None or mp <= 0: return 0.0
        casts = mp // mp_tab[best]
        r = rec[best][9] + lvl // 5
        dmg = bin(rec[best][12]).count('1') / 2 + (1 if lvl >= 5 else 0) + 1
        return MAGIC_W * casts * dmg * r * r / 10

    def group(self, cls, lvl, n, merc):
        c = self.crec
        reg = lambda k: REGEN if W(c[k], 0) == 5 else 1.0
        va, vd = self.vet
        p = unit_power(W(c[cls], 6) + va, W(c[cls], 8) + vd, lvl) * 1.5 * reg(cls)
        if n:
            p += n * unit_power(W(c[merc], 6) + W(c[cls], 0x78) + va, W(c[merc], 8) + W(c[cls], 0x7A) + vd, lvl) * reg(merc)
        return p + self.magic(cls, lvl)

    def side(self, units):
        return sum(self.group(u[1], u[2], u[6], u[7]) for u in units)

    def scenario(self, en, rg, ev=()):
        """en: initial enemy units, rg: [(units, arrival turn)], ev: [(kind, turn, args)]; returns (total, parts)"""
        base = self.side(en)
        reinf = sum(reinf_weight(t) * self.side(g) for g, t in rg if g and g[0][0] >= 15)
        parts = dict(base=base, reinf=reinf, magic=sum(self.magic(u[1], u[2]) for u in en), events=0.0)
        allu = list(en) + [u for g, t in rg if g and g[0][0] >= 15 for u in g]
        for kind, turn, args in ev:
            if kind == 'transform':
                a, b = args
                d = 0.0
                for u in allu:
                    cl, merc = (b if u[1] == a else u[1]), (b if u[7] == a else u[7])
                    if (cl, merc) != (u[1], u[7]): d += self.group(cl, u[2], u[6], merc) - self.group(u[1], u[2], u[6], u[7])
                parts['events'] += TRANSFORM_W * survival(turn) * max(0.0, d)
            elif kind == 'revive':
                troops = sum(self.group(u[1], u[2], u[6], u[7]) - self.group(u[1], u[2], 0, u[7]) for u in allu)
                parts['events'] += REVIVE_W * (1 - survival(turn)) * troops
            elif kind == 'betray':
                parts['events'] += BETRAY_W * reinf_weight(turn) * self.side(args)
        return base + reinf + parts['events'], parts

    def ceiling(self, en, rg, ev=()):
        full = lambda us: [u[:2] + [9] + u[3:6] + [8 if u[6] else 0] + u[7:] for u in us]
        return self.scenario(full(en), [(full(g), t) for g, t in rg], ev)[0]


def original_curve(rom, model):
    """enemy power of the original 20 scenarios (enemy classes come from the character table there)"""
    rd = lambda p, n: [list(struct.unpack('>15H', rom.orig[p + 30 * k:p + 30 * k + 30])) for k in range(n)]
    init = [rom.o16(0x2ABC6 + 2 * c) for c in range(77)]
    from campaign import used_groups_ordered
    out = []
    for s in range(20):
        en = rd(rom.o32(0x31BF2 + 4 * s), rom.o16(0x31C42 + 2 * s))
        for e in en: e[1] = init[e[0]]
        gs = []
        for g in used_groups_ordered(rom, s):
            lst = rd(rom.o32(0x32A3E + 4 * g), rom.o16(0x32A8E + 2 * g))
            if lst and lst[0][0] >= 15:
                for e in lst: e[1] = init[e[0]]
            gs.append((lst, None))
        out.append(model.scenario(en, gs)[0])
    return out


def target_curve(orig):
    """Part I: 10-25% above the original (the player now has items with powers and a third class tier),
    Part II: grows from the end of Part I by ~2% per scenario (engine limits: 8 groups, 8 troops, level 9)."""
    t = [p * (1.10 + 0.15 * i / 19) for i, p in enumerate(orig)]
    base = sum(orig[15:20]) / 5 * 1.25
    # 2026-12-18: the last seven scenarios climb faster (+1.5% a scenario on top), the bosses carry the rest
    t += [base * (0.90 + 0.02 * k + 0.015 * max(0, k - 12)) for k in range(20)]
    # stronger tier-3 troop bonuses (+2 over tier 2, ~+15% for a tier-3 group): the first heroes reach tier 3 late
    # in Part I, most of the party in Part II
    return [v * (TIER3_P2 if i >= 20 else 1 + (TIER3_P2 - 1) * max(0, i - 15) / 5) for i, v in enumerate(t)]


def tune(b, rom, crec, scen):
    """scen: {n: dict(en=units, rg=[(units, turn)], ev=[...], fatal=k)} with mutable unit lists; every unit
    carries its level band (lo, hi) as the last element -> report rows"""
    orig_crec = [bytes(rom.orig[0x2C542 + 128 * c:0x2C542 + 128 * c + 128]) for c in range(91)]
    sp = (b.SPELL_MP, b.SPELL_REC, b.SPELL_CAT)
    orig = original_curve(rom, Model(orig_crec, (b.SPELL_MP[:17], b.SPELL_REC[:17], b.SPELL_CAT[:17])))
    target = target_curve(orig)
    m = Model(crec, sp)
    rows = []
    for n in sorted(scen):
        d = scen[n]
        en, rg, ev = d['en'], d['rg'], d['ev']
        P = lambda: m.scenario(en, rg, ev)[0]
        before = P()
        ceil = m.ceiling(en, rg, ev)
        goal = min(target[n - 1] * (1 - FATAL_STEP * d['fatal']) * d.get('press', 1.0), CEIL * ceil)   # press: dips (S4, S15)
        units = [u for u in en + [u for g, t in rg if g and g[0][0] >= 15 for u in g]
                 if u[0] not in d.get('pinned', ())]          # pinned: bosses the tuning must not touch
        for it in range(40):
            p = P()
            if abs(p - goal) / goal < 0.06: break
            up = p < goal
            changed = False
            for u in units:                                   # mercenaries first, then levels
                if u[6] and (u[6] < 8 if up else u[6] > 3):
                    u[6] += 1 if up else -1; changed = True
                    if P() > goal if up else P() < goal: break
            if not changed:
                for u in units:
                    lo, hi = u[-1]
                    if (u[2] < hi if up else u[2] > lo):
                        u[2] += 1 if up else -1; changed = True
                        if P() > goal if up else P() < goal: break
            if not changed: break
        after, parts = m.scenario(en, rg, ev)
        import veteran
        vet = Model(crec, sp, veteran.bonus(n)).scenario(en, rg, ev)[0]
        rows.append((n, round(orig[n - 1], 1) if n <= 20 else None, round(goal, 1), round(before, 1), round(after, 1),
                     round(ceil, 1), round(parts['magic'], 1), round(parts['events'], 1), d['fatal'], round(vet, 1)))
    return rows
