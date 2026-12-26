"""New classes, class-change branches, hire lists, characters and portraits for Warsong Saga."""
import struct, os

N_CLASS_OLD, N_CLASS = 91, 128
T_INF, T_ARCH, T_CAV, T_FLY, T_WATER, T_UNDEAD, T_SLIME, T_MONSTER = range(8)

# field offsets in the 128-byte class record
F = dict(type=0, hp=2, mp=4, at=6, df=8, mv=0x0A, cost=0x62, xp=0x66, cmd=0x70, gender=0x72, cmd_at=0x78, cmd_df=0x7A, lvexp=0x7C)

# ---- new classes: id -> (name, base class to clone, overrides, spells, vs-type bonuses {type: (at, df)}) ----
NEW_CLASSES = {
    # tier 3 for heroes (class change at level 10 from the last tier)
    # 2026-12-18 balance pass (docs/balance.md): the last tier is clearly stronger than the one before it,
    # about +5 AT / +5 DF over the best class that changes into it, more MP for the new spells (gear.NEW_SPELLS 23..27)
    91:  ('Sword Saint',   7,  dict(at=34, df=29, mp=16, cmd=5, cmd_at=5, cmd_df=3, lvexp=6), [4], {T_UNDEAD: (4, 2)}),   # B17: lvexp 3 -> 6
    92:  ('High King',     8,  dict(at=37, df=34, mp=28, cmd=6, cmd_at=6, cmd_df=5), [10, 5, 1], {}),
    93:  ('Rune Knight',   16, dict(at=37, df=32, mp=24, mv=8, cmd=5, cmd_at=4, cmd_df=4), [3, 4, 9], {}),
    94:  ('Star Ranger',   9,  dict(at=46, df=33, mp=30, mv=9, cmd=5, cmd_at=2, cmd_df=2), [6, 10, 13], {}),
    95:  ('Cavalier Lord', 13, dict(at=40, df=30, mp=8, mv=9, cmd=5, cmd_at=5, cmd_df=3), [4], {T_INF: (3, 0)}),
    96:  ('Spellblade',    16, dict(at=37, df=30, mp=28, mv=8, cmd=5), [5, 7, 10], {}),
    97:  ('Bastion',       19, dict(at=37, df=34, mv=6, cmd=5, cmd_at=3, cmd_df=5), [], {T_CAV: (2, 3)}),      # B5: was df 34, cmd_df 7, cav (2, 6); 2026-12-18 df 34 again
    98:  ('Tide Lord',     22, dict(at=38, df=30, mv=8, mp=12, cmd=5, cmd_at=4, cmd_df=3), [3], {}),
    99:  ('Dragon Lord',   23, dict(at=41, df=31, mp=20, mv=10, cmd=5, cmd_at=4, cmd_df=3), [2, 3], {}),
    100: ('Archsage',      27, dict(at=35, df=23, mp=56, cmd=6, cmd_at=4, cmd_df=2), [6, 7, 13], {}),
    101: ('Hierophant',    28, dict(at=34, df=28, mp=40, cmd=6, cmd_at=3, cmd_df=6), [11, 12, 5], {T_UNDEAD: (6, 4)}),
    102: ('Songkeeper',    31, dict(at=31, df=35, mp=56, cmd=6, cmd_at=4, cmd_df=8), [11, 12, 13], {T_UNDEAD: (6, 6)}),   # B6 df 34 -> 31; B1; 2026-12-18 31/35
    103: ('Seraph',        32, dict(type=T_FLY, at=35, df=34, mp=40, mv=8, cmd=5, cmd_at=5, cmd_df=4), [5, 10, 11], {}),
    # enemies of Part II
    # enemies: the bosses grow (2026-12-18); the rank and file get the veterancy of Part II (saga/veteran.py)
    104: ('Revenant',      60, dict(type=T_UNDEAD, at=42, df=40, mp=36, mv=6, cmd=6, cmd_at=7, cmd_df=7, xp=60), [5, 6, 13], {}),
    105: ('Death Knight',  10, dict(type=T_UNDEAD, at=36, df=30, mp=8, mv=7, cmd=4, cmd_at=5, cmd_df=5, xp=18), [4], {}),
    106: ('Lich',          54, dict(type=T_UNDEAD, at=33, df=33, mp=16, mv=5, cmd=4, cmd_at=4, cmd_df=6, xp=22), [3, 7, 12], {}),
    107: ('Herald',        52, dict(at=36, df=29, mp=24, mv=7, cmd=5, cmd_at=5, cmd_df=5, xp=40), [13, 12, 2], {}),
    108: ('Ash Wyrm',      59, dict(at=40, df=37, mp=8, mv=6, xp=30), [6, 2], {}),
    109: ('Valkyrie',      23, dict(at=33, df=26, mp=16, mv=9, cmd=5, cmd_at=5, cmd_df=5, gender=1, xp=20), [9, 4], {}),
    110: ('Warlord',       37, dict(at=31, df=22, mp=0, cmd=5, cmd_at=5, cmd_df=3, xp=20), [], {}),     # 2026-12-20: was 34/30 - heroes (AT 23-25) could not break DF 30 (max hit factor 1.09) in S1/S6/S7
    111: ('Dark Bishop',   46, dict(at=29, df=26, mp=32, cmd=5, cmd_at=3, cmd_df=6, xp=22), [10, 13, 5], {}),
    112: ('Grave Lord',    50, dict(type=T_UNDEAD, at=30, df=28, mp=16, cmd=5, cmd_at=5, cmd_df=5, xp=24), [1, 3, 12], {}),
    # mercenaries
    113: ('Ghoul',         83, dict(at=27, df=20, mv=5, cost=10, xp=3), [], {}),
    114: ('Bonebow',   67, dict(type=T_ARCH, at=25, df=17, cost=15, xp=3), [], {T_FLY: (4, 0)}),
    115: ('Reaver',   76, dict(type=T_CAV, at=30, df=21, cost=20, xp=4), [], {}),
    116: ('Wraith',        88, dict(type=T_UNDEAD, at=28, df=18, mv=8, cost=20, xp=4), [], {}),
    117: ('Pikeman',       65, dict(at=24, df=21, cost=60, xp=3), [], {T_CAV: (8, 6)}),
    118: ('Paladin',   66, dict(at=29, df=22, cost=90, xp=4), [], {T_UNDEAD: (6, 4), T_CAV: (3, 2)}),     # B1/B8: vs Reaver
    119: ('Arbalest',   67, dict(at=27, df=17, cost=70, xp=4), [], {T_FLY: (6, 2)}),
    120: ('Templar',       79, dict(at=27, df=25, cost=80, xp=4), [], {T_UNDEAD: (6, 6), T_CAV: (3, 2)}),   # B8: vs Reaver
    121: ('Serpent',   87, dict(at=29, df=18, cost=40, xp=4), [], {}),
    122: ('Drake',         70, dict(at=31, df=20, mv=8, cost=100, xp=5), [], {}),
    123: ('Moon Lord',     49, dict(at=36, df=27, mv=8, cmd=5, cmd_at=6, cmd_df=4, xp=24), [], {T_INF: (3, 0)}),
    124: ('Chimera',       82, dict(at=30, df=20, mv=8, xp=5), [], {}),
}

# B9/B3: changes to original classes {class: {field: value}}
OLD_CLASS_TWEAKS = {
    47: dict(cmd_at=4, cmd_df=3), 55: dict(cmd_at=4, cmd_df=4), 56: dict(cmd_at=5, cmd_df=4),   # 2026-12-26: monster
    57: dict(cmd_at=5, cmd_df=4), 58: dict(cmd_at=5, cmd_df=4),                                # leaders' auras
    86: dict(df=34),        # Golem: DF 40 was nearly invulnerable under a Living Armor
    60: dict(mp=24),        # Chaos of S20: one Earthquake per battle instead of two
}

# 2026-12-13: Chaos comes back in S40 much stronger than in S20 (the party is ~20 levels and a class tier further).
# Classes 63 and 64 are empty in the original and lie in the commander range (< 65), so a copy of a boss class
# there needs no change to the engine's 'class >= 65 is a mercenary' checks.  id -> (base, overrides)
CLONE_CLASSES = {
    63: (60, dict(at=47, df=44, mp=48, mv=8, cmd=6, cmd_at=8, cmd_df=8, xp=80)),   # Chaos (S40): two Starfalls (gear.CLASS_SPELLS)
}

TIER3_AURA, AURA_CAP = 3, 11     # tier-3 troop bonus step over the previous class, and its ceiling (2026-12-18: 2, 10)
# 2026-12-18 balance pass: XP per level (class field lvexp, x8) of the classes before the last tier is at most
# LVEXP_T3, of the last tier LVEXP_T4, so that every hero reaches the last tier around S27..S32 (docs/balance.md)
LVEXP_T3 = (5, [7, 8, 9, 13, 14, 15, 16, 17, 18, 19, 20, 22, 23, 24, 27, 28, 31, 32])
LVEXP_T4 = 5

MERC_FIRST = 113
N_MERC_LAST = 124

# class change: class -> (option 1, option 2); new tier-3 branches from the old final classes
CLASS_CHANGE = {
    7: (91, -1), 8: (92, 93), 9: (94, -1),
    13: (95, -1), 14: (95, -1), 15: (95, -1),
    16: (96, 93), 17: (96, 93),
    19: (97, -1), 20: (97, -1), 22: (98, -1),
    23: (99, -1), 24: (99, -1),
    27: (100, -1), 28: (101, -1), 31: (102, 103), 32: (103, 101),
}

# hire options for the new hero classes (first list = menu, second = automatic selection, 8 words)
HIRE = {   # the hiring window shows at most 3 kinds of troops
    91: [118, 117, 120], 92: [118, 120, 122], 93: [66, 118, 119], 94: [119, 117, 122], 95: [66, 118, 117],
    96: [118, 119, 66], 97: [117, 120, 66], 98: [69, 121, 117], 99: [117, 122, 118], 100: [119, 120, 117],
    101: [120, 118, 68], 102: [120, 118, 119], 103: [68, 122, 120],     # B7: no Gryphon (Drake is better), no Guardman
}


# ---- characters: renames and portraits for Part II ----
CHAR_NAMES = {
    10: 'Odren', 23: 'Pale King', 24: 'Vesna', 28: 'Masked Herald', 29: 'Vorn',
    33: 'Hadrian', 34: 'Abbot Crane', 35: 'Kord', 38: 'Hollow Guard', 44: 'Bone Captain',
    45: 'Grave Knight', 46: 'Ash Wyrm', 49: 'Leviathan', 52: 'Dread Knight', 53: 'Dread Knight',
    54: 'Dread Knight', 60: 'Lich', 36: 'Seraphine', 58: 'Brother Oswin', 59: 'Kestrel',
}


def pal(*rgb):
    """16 colors (r,g,b) 0..7 -> Mega Drive palette words"""
    return b''.join(struct.pack('>H', (b << 9) | (g << 5) | (r << 1)) for r, g, b in rgb)


def shift_palette(raw, f):
    out = bytearray(raw)
    for k in range(1, 16):
        v = struct.unpack('>H', raw[2 * k:2 * k + 2])[0]
        r, g, b = (v >> 1) & 7, (v >> 5) & 7, (v >> 9) & 7
        r, g, b = f(r, g, b)
        out[2 * k:2 * k + 2] = struct.pack('>H', (min(7, max(0, b)) << 9) | (min(7, max(0, g)) << 5) | (min(7, max(0, r)) << 1))
    return bytes(out)


ghost = lambda r, g, b: ((r + g + b) // 3 + 1, (r + g + b) // 3 + 2, (r + g + b) // 3 + 3)       # pale blue-grey
blonde = lambda r, g, b: (r + 1, g + 1, b - 1) if r >= g else (b, g, r + 2)                        # gold & blue
dark = lambda r, g, b: (max(r - 1, 0), max(g - 2, 0), min(b + 1, 7))                               # UI-03: shadowed, still readable
ember = lambda r, g, b: (r + 2, g, b // 2)
_lum = lambda r, g, b: (r + g + b) // 3
dusk = lambda r, g, b: ((_lum(r, g, b) + r) // 2 + 1, _lum(r, g, b) // 2 + 1, (_lum(r, g, b) + b) // 2 + 2)   # UI-03: violet dusk
silver = lambda r, g, b: ((_lum(r, g, b) + 1, _lum(r, g, b) + 1, _lum(r, g, b) + 2) if _lum(r, g, b) >= 3       # UI-03/11: white mask
                          else (_lum(r, g, b) + 1, _lum(r, g, b) // 2, _lum(r, g, b) + 2))                     # on purple
pale_gold = lambda r, g, b: (r, g, b) if b == 0 and r >= 6 else ghost(r, g, b)                    # UI-04: ghost, gold circlet kept
grave = lambda r, g, b: (_lum(r, g, b) - 1, _lum(r, g, b) + 1, _lum(r, g, b))                     # UI-04: corpse green


# char -> (portrait source char, palette transform or None)
PORTRAITS = {
    23: (13, pale_gold),    # Pale King = Alfador's face, drained of colour (the gold circlet stays)
    24: (3, blonde),        # Vesna
    28: (75, silver),       # Masked Herald (Malvese's mask, white/silver as the story says)
    29: (60, None),         # Vorn
    33: (9, ember),         # Hadrian (scarred captain of Pythion's guard)
    34: (57, dark),         # Abbot Crane
    35: (18, ember),        # Kord
    36: (4, blonde),        # Seraphine
    60: (62, grave),        # Lich (green: not the Pale King's twin)
    46: (66, ember),        # Ash Wyrm
    49: (71, None),
    59: (18, dusk),         # Kestrel, Momus' old comrade
}


DK_BALDAROV = (26, 33)

# 2026-12-17 (user: passive healing for the five strongest bosses and their troops, every turn, no action spent):
# (scenario, character of the boss commander); the boss and every living unit of his group regain BOSS_HEAL HP
# (of 10) at the start of every new turn while the boss lives
BOSS_REGEN = [(24, 29), (25, 49), (26, 1), (28, 45), (30, 34), (34, 33),     # 2026-12-25: every boss of Part II
              (31, 2),      # 2026-12-18: the Herald in Sulras
              (33, 1),      # Baldarov, Death Knight of the Pale King
              (35, 46),     # 2026-12-18: the Ash Wyrm
              (36, 60),     # 2026-12-18: the Lich of the labyrinth
              (37, 2),      # Calais as the Herald
              (38, 23),     # the Pale King (Baltia)
              (39, 45),     # the Grave Knight, Lance's father
              (40, 23),     # the Pale King on his throne
              (40, 67)]     # Chaos
BOSS_HEAL = 2
BOSS_HURT = 3            # bosses above 10 HP: scaled HP 1..3 = badly hurt (rest, retreat); 4+ = fight as if full
EHPV = 0xFF7FE0          # scratch RAM (free, $FF6400-$FF7FFF): a commander's HP scaled to 0..10 of his maximum
EHP_PTR = 0xFF7FE4       # the record EHP is reading
EHP_RAW = 0xFF7FE8       # nonzero for one EHP call: scaled HP without the 'bosses fight as if full' clamp (EHR0)


def sethp_list():
    """(scenario, character, HP) of every 'sethp' event: the bosses that have more than 10 HP"""
    import story2
    out = {}
    for s in story2.SCEN:
        for _, acts in s.get('events', []):
            for a in acts:
                if a[0] == 'sethp': out[(s['n'], a[1])] = max(out.get((s['n'], a[1]), 10), a[2])
    return [(n, c, hp) for (n, c), hp in sorted(out.items())]


def boss_max_hp(n, c):
    """a boss's maximum HP: 10, or the HP a 'sethp' event of his scenario gives him (main, 2026-12-17: bosses
    above 10 HP); the passive healing never lowers HP and never lifts it above this"""
    import story2
    hp = 10
    for s in story2.SCEN:
        if s['n'] == n:
            for _, acts in s.get('events', []):
                for a in acts:
                    if a[0] == 'sethp' and a[1] == c: hp = max(hp, a[2])
    return hp      # scenarios where Baldarov (char 1) fights for the Pale King


def apply(b):
    r = b.rom
    # ---- class table, names, sprites, change table, hire table: relocate to 128 entries ----
    cls = [bytearray(r.orig[0x2C542 + 128 * c: 0x2C542 + 128 * c + 128]) for c in range(N_CLASS_OLD)]
    names = [bytes(r.orig[0x2B80A + 16 * c: 0x2B80A + 16 * c + 16]) for c in range(N_CLASS_OLD)]
    sprite = [r.o16(0x2C48C + 2 * c) for c in range(N_CLASS_OLD)]
    change = [bytes(r.orig[0x2C404 + 4 * c: 0x2C404 + 4 * c + 4]) for c in range(34)]   # 34 entries; $2C48C on is the sprite table
    hire = [bytes(r.orig[0x2BFC4 + 32 * c: 0x2BFC4 + 32 * c + 32]) for c in range(34)]
    while len(cls) < N_CLASS: cls.append(bytearray(cls[65]))
    while len(names) < N_CLASS: names.append(b' ' * 15 + b'\xff')
    while len(sprite) < N_CLASS: sprite.append(sprite[65])
    while len(change) < N_CLASS: change.append(b'\xff\xff\xff\xff')
    while len(hire) < N_CLASS: hire.append(b'\xff\xff' * 16)

    def setw(rec, off, v): rec[off:off + 2] = struct.pack('>h', v)
    for cid, (name, base, ov, spells, vs) in NEW_CLASSES.items():
        rec = bytearray(r.orig[0x2C542 + 128 * base: 0x2C542 + 128 * base + 128])
        for k, v in ov.items(): setw(rec, F[k], v)
        import gear
        spells = gear.CLASS_SPELLS.get(cid, spells)
        assert len(spells) <= 3, cid      # the list needs a -1 end mark inside the 4 slots
        sp = (spells + [-1, -1, -1, -1])[:4]
        if not spells: sp = [-1, 0, 0, -1]
        for k in range(4): setw(rec, 0x68 + 2 * k, sp[k])
        for t, (a, d) in vs.items():
            assert 0 <= t < 7, (cid, t)        # B1: the vs table has 7 entries, type 7 would overwrite the move costs (+$28)
            setw(rec, 0x0C + 4 * t, a); setw(rec, 0x0E + 4 * t, d)
        cls[cid] = rec
        names[cid] = name.ljust(15).encode()[:15] + b'\xff'
        sprite[cid] = r.o16(0x2C48C + 2 * base)
    for cid, ov in OLD_CLASS_TWEAKS.items():
        for k, v in ov.items(): setw(cls[cid], F[k], v)
    for cid, (base, ov) in CLONE_CLASSES.items():
        assert cid not in NEW_CLASSES and not names[cid].strip(b' \xff'), cid     # a free slot of the original
        rec = bytearray(r.orig[0x2C542 + 128 * base: 0x2C542 + 128 * base + 128])
        for k, v in ov.items(): setw(rec, F[k], v)
        if cid in gear.CLASS_SPELLS:
            sp = (gear.CLASS_SPELLS[cid] + [-1] * 4)[:4]
            for k in range(4): setw(rec, 0x68 + 2 * k, sp[k])
        cls[cid], names[cid], sprite[cid] = rec, names[base], sprite[base]
    # new sprites drawn for every new class (saga/sprites.py)
    import pixelart
    from gfxenc import Resources, encode2
    b.RES = Resources(r)
    for cid in sorted(pixelart.DESIGNS):
        sprite[cid] = b.RES.add(encode2(pixelart.resource(cid)))
    for c, (o1, o2) in CLASS_CHANGE.items():
        change[c] = struct.pack('>hh', o1, o2)
    # a class change never lowers anything (the user's rule): every class gets at least the AT, DF, move, MP,
    # command range and command bonuses of each class that changes into it (original pairs too)
    MONO = [F[k] for k in ('at', 'df', 'mv', 'mp', 'cmd', 'cmd_at', 'cmd_df')]
    edges = [(p, ch) for p, e in enumerate(change) for ch in struct.unpack('>hh', e)
             if 0 < p < N_CLASS and 0 < ch < N_CLASS and ch != p]
    for _ in range(len(edges) + 1):
        moved = False
        for p, ch in edges:
            for off in MONO:
                pv = struct.unpack('>h', cls[p][off:off + 2])[0]
                if struct.unpack('>h', cls[ch][off:off + 2])[0] < pv:
                    setw(cls[ch], off, pv); moved = True
        if not moved: break
    else:
        raise AssertionError('class change graph has a cycle')
    # 2026-12-18: faster levels before / in the last tier
    for c in LVEXP_T3[1]:
        setw(cls[c], F['lvexp'], min(LVEXP_T3[0], struct.unpack('>h', cls[c][F['lvexp']:F['lvexp'] + 2])[0]))
    for c in range(91, 104):
        setw(cls[c], F['lvexp'], LVEXP_T4)
    # tier 3 (level-10 change into 91..103): the troop bonuses grow by at least TIER3_AURA over the previous class
    for p, ch in edges:
        if 91 <= ch <= 103:
            for off in (F['cmd_at'], F['cmd_df']):
                pv = struct.unpack('>h', cls[p][off:off + 2])[0]
                cv = struct.unpack('>h', cls[ch][off:off + 2])[0]
                setw(cls[ch], off, max(cv, min(AURA_CAP, pv + TIER3_AURA)))
    for c, lst in HIRE.items():
        assert len(lst) <= 3, c
        menu = (lst + [-1] * 8)[:8]
        auto = [lst[k % len(lst)] for k in range(8)]
        hire[c] = struct.pack('>8h', *menu) + struct.pack('>8h', *auto)
    b.CLASS_NAMES = [n.split(b'\xff')[0].decode().strip() for n in names]

    a_cls = r.add(b''.join(cls))
    b.CLASS_ADDR = a_cls
    a_names = r.add(b''.join(names))
    b.A_CLASS_NAMES, b.N_CLASS_NAMES = a_names, len(names)
    a_spr = r.add(b''.join(struct.pack('>H', s) for s in sprite))
    import promotion      # only Garett becomes the High King: the other Kings read the entry promotion.ALT
    assert change[promotion.ALT] == b'\xff\xff\xff\xff' and promotion.ALT not in NEW_CLASSES
    change[promotion.ALT] = struct.pack('>hh', *promotion.OTHERS)
    a_chg = r.add(b''.join(change))
    a_hire = r.add(b''.join(hire))
    r.repoint([0xB620], 0x2C542, a_cls, 'class table')
    r.repoint([0xC4CA, 0x12332, 0x12492, 0x1265A, 0x126FA, 0x127BE, 0x12B10, 0x136F4, 0x1530E, 0x1537C, 0x20D96], 0x2B80A, a_names, 'class names')
    r.repoint([0xB7DA, 0xB83E, 0xB89A, 0xB93E, 0x20CE6], 0x2C48C, a_spr, 'class sprites')
    r.repoint([0xB764, 0xB794], 0x2C48E, a_spr + 2, 'class sprites+2')
    r.repoint([0xD422, 0xF12C, 0x14EAA, 0x14F16, 0x150D4, 0x15172, 0x152EE, 0x15362], 0x2C404, a_chg, 'class change')
    r.repoint([0x13D8E, 0x13E86], 0x2BFC4, a_hire, 'hire lists')
    promotion.patch(r)

    # ---- prep-screen sprites: only classes 1..90 are preloaded in VRAM, map new ones to their base ----
    from asm68k import assemble
    # the prep screen preloads class sprites 1..N at tile $400+4*class: extend it to all classes
    r.patch(0xB7A4, bytes.fromhex('3a3c') + (N_MERC_LAST - 1).to_bytes(2, 'big'), bytes.fromhex('3a3c0059'), 'prep preload all classes')
    disp = b''.join(struct.pack('>H', c) for c in range(N_CLASS_OLD, N_CLASS))
    a_disp = r.add(disp)
    a = r.alloc(0x30)
    code, _ = assemble(f'''
REMAP:  cmpi.w  #{N_CLASS_OLD},d0
        blt.w   rm_ok
        move.l  a0,-(sp)
        subi.w  #{N_CLASS_OLD},d0
        add.w   d0,d0
        lea     ${a_disp:x}.l,a0
        move.w  (a0,d0.w),d0
        move.l  (sp)+,a0
rm_ok:  lsl.w   #2,d0
        addi.w  #$8400,d0
        rts''', a)
    r.put(a, code)
    jsr = bytes.fromhex('4eb9') + a.to_bytes(4, 'big')
    r.patch(0x1988C, bytes.fromhex('30290002') + jsr, bytes.fromhex('30290002e5480640') , 'prep ally sprite')
    r.patch(0x1990C, bytes.fromhex('30290002') + jsr, None, 'prep enemy sprite')
    r.patch(0x19936, bytes.fromhex('3029000e') + jsr, bytes.fromhex('3029000ee548'), 'prep merc sprite')

    # ---- "class >= 65 means mercenary": new commander classes (91..112) must count as commanders,
    #      new mercenaries (113..) use the preloaded sprite of a related old mercenary ----
    # new mercenaries get their own preloaded slots 26.. ("virtual class" 91..) at VRAM $9500/$B500
    mb = b''.join(struct.pack('>H', 91 + c - MERC_FIRST if c <= N_MERC_LAST else 65) for c in range(MERC_FIRST, N_CLASS))
    a_mb = r.add(mb)
    a = r.alloc(0x100)
    code, L = assemble(f'''
EFF:    cmpi.w  #{N_CLASS_OLD},d0       ; d0 class -> class as seen by the 'mercenary?' checks
        blt.w   ef_x
        cmpi.w  #{MERC_FIRST},d0
        bge.w   EFF2
        moveq   #0,d0
ef_x:   rts
EFF2:   cmpi.w  #{MERC_FIRST},d0        ; d0 class -> class whose mercenary sprite is preloaded
        blt.w   ef2_x
        movem.l a0,-(sp)
        subi.w  #{MERC_FIRST},d0
        add.w   d0,d0
        lea     ${a_mb:x}.l,a0
        move.w  (a0,d0.w),d0
        movem.l (sp)+,a0
ef2_x:  rts
CKA0B:  movem.l d0,-(sp)
        moveq   #0,d0
        move.b  (a0),d0
        bsr.w   EFF
        cmpi.w  #$41,d0
        movem.l (sp)+,d0
        rts
CKD1:   movem.l d0,-(sp)
        move.w  d1,d0
        bsr.w   EFF
        cmpi.w  #$41,d0
        movem.l (sp)+,d0
        rts
SBD1:   movem.l d0,-(sp)
        move.w  d1,d0
        bsr.w   EFF2
        subi.w  #$41,d0
        move.w  d0,d1
        movem.l (sp)+,d0
        rts
SBD0:   bsr.w   EFF2
        subi.w  #$41,d0
        rts
SBD2:   movem.l d0,-(sp)
        move.w  d2,d0
        bsr.w   EFF2
        subi.w  #$41,d0
        move.w  d0,d2
        movem.l (sp)+,d0
        rts
''', a)
    r.put(a, code)
    a2 = r.alloc(0x20)
    code2, L2 = assemble(f'''
SPRRES: movem.l a0,-(sp)                ; d1 = class -> d1 = its sprite resource
        add.w   d1,d1
        lea     ${a_spr:x}.l,a0
        move.w  (a0,d1.w),d1
        movem.l (sp)+,a0
        rts''', a2)
    r.put(a2, code2); L.update(L2)
    tramp = {}
    for k, lab in enumerate(('CKA0B', 'CKD1', 'SBD1', 'SBD0', 'SBD2', 'SPRRES')):
        t = 0x30 + 6 * k
        r.put(t, bytes.fromhex('4ef9') + L[lab].to_bytes(4, 'big'))      # jmp abs.l in reserved vectors
        tramp[lab] = bytes.fromhex('4eb8') + t.to_bytes(2, 'big')         # jsr abs.w
    for site in (0x985A, 0x9CFC):
        r.patch(site, tramp['CKA0B'] + bytes.fromhex('4e71'), bytes.fromhex('0c2800410000'), 'merc check')
    for site in (0xB6D6, 0xB6F4):
        r.patch(site, tramp['CKD1'], bytes.fromhex('0c410041'), 'merc check')
    for site in (0x9850, 0x9CF2):
        r.patch(site, tramp['SBD1'], bytes.fromhex('04410041'), 'merc sprite')
    for site in (0xB6E8, 0xB706, 0x14310, 0x143B8):
        r.patch(site, tramp['SBD0'], bytes.fromhex('04400041'), 'merc sprite')
    r.patch(0x14280, tramp['SBD2'], bytes.fromhex('04420041'), 'merc sprite')
    # new mechanic: at every new turn undead units (troop type 5) regain one soldier / hit point
    boss_tab = r.add(b''.join((n - 1).to_bytes(2, 'big') + c.to_bytes(2, 'big') + boss_max_hp(n, c).to_bytes(2, 'big')
                              for n, c in BOSS_REGEN) + b'\xff\xff')
    # 2026-12-26 (user: "the golem stepped onto Thorne and he vanished"): at every new turn each living unit is put
    # back into the occupancy grid ($FF317C: group, index); of two units on one tile the one the grid does not hold
    # steps to the nearest free tile its class can stand on
    ring = sorted(((dx, dy) for dx in range(-3, 4) for dy in range(-3, 4) if dx or dy),
                  key=lambda c: (abs(c[0]) + abs(c[1]), c))
    a_ring = r.add(bytes(v & 0xFF for c in ring for v in c))
    a_occ = r.alloc(0x180)
    code_occ, _ = assemble(f'''
        movem.l d0-d7/a0-a4,-(sp)
        moveq   #0,d6                   ; group * 256 + index
oc_lp:  move.w  d6,d0
        lsr.w   #2,d0
        andi.w  #$3c0,d0                ; group * 64
        move.w  d6,d1
        andi.w  #15,d1
        lsl.w   #2,d1
        add.w   d1,d0
        lea     $ff517c.l,a1
        move.l  (a1,d0.w),d0
        beq.w   oc_nx
        movea.l d0,a2
        btst.b  #1,2(a2)
        bne.w   oc_nx
        tst.b   3(a2)
        beq.w   oc_nx
        moveq   #0,d1
        move.b  $b(a2),d1
        moveq   #0,d2
        move.b  $c(a2),d2
        bsr.w   oc_cell
        cmp.w   (a3),d6
        beq.w   oc_nx
        move.w  (a3),d0
        cmpi.w  #$ffff,d0
        beq.w   oc_put
        move.w  d0,d3                   ; the tile holds another: is that one alive and really here?
        lsr.w   #2,d0
        andi.w  #$3c0,d0
        andi.w  #15,d3
        lsl.w   #2,d3
        add.w   d3,d0
        move.l  (a1,d0.w),d0
        beq.w   oc_put
        movea.l d0,a4
        btst.b  #1,2(a4)
        bne.w   oc_put
        cmp.b   $b(a4),d1
        bne.w   oc_put
        cmp.b   $c(a4),d2
        bne.w   oc_put
        lea     ${a_ring:x}.l,a4
        moveq   #{len(ring) - 1},d7
oc_rg:  move.b  (a4)+,d0
        ext.w   d0
        moveq   #0,d1
        move.b  $b(a2),d1
        add.w   d0,d1
        move.b  (a4)+,d0
        ext.w   d0
        moveq   #0,d2
        move.b  $c(a2),d2
        add.w   d0,d2
        movem.l d1-d2/d6-d7/a2/a4,-(sp)
        jsr     $14e2e.l                ; on the map and free: d0 >= 0
        movem.l (sp)+,d1-d2/d6-d7/a2/a4
        tst.w   d0
        bmi.w   oc_no
        movem.l d1-d2/d6-d7/a2/a4,-(sp)
        jsr     $8ed8.l                 ; terrain -> the class's move cost
        move.w  d0,d3
        add.w   d3,d3
        moveq   #0,d1
        move.b  (a2),d1
        jsr     $b61e.l
        move.w  $28(a0,d3.w),d3
        movem.l (sp)+,d1-d2/d6-d7/a2/a4
        tst.w   d3
        bmi.w   oc_no
        move.b  d1,$b(a2)
        move.b  d2,$c(a2)
        bsr.w   oc_cell
        bra.w   oc_put
oc_no:  dbra    d7,oc_rg
        bra.w   oc_nx
oc_put: move.w  d6,(a3)
oc_nx:  addq.w  #1,d6
        move.w  d6,d0
        andi.w  #$f0,d0
        beq.w   oc_c
        andi.w  #$ff00,d6               ; past index 15: the next group
        addi.w  #$100,d6
oc_c:   cmpi.w  #$1000,d6
        bcs.w   oc_lp
        movem.l (sp)+,d0-d7/a0-a4
        rts
oc_cell:move.w  d2,d0
        lsl.w   #6,d0
        add.w   d1,d0
        add.w   d0,d0
        lea     $ff317c.l,a3
        adda.w  d0,a3
        rts''', a_occ)
    assert len(code_occ) <= 0x180, len(code_occ)
    r.put(a_occ, code_occ)
    a3 = r.alloc(0x100)
    code3, _ = assemble(f'''
        addq.w  #1,$ffffaeb2.w
        movem.l d0-d5/a0-a3,-(sp)
        lea     $ff517c.l,a1
        move.w  #255,d2
rg_lp:  move.l  (a1)+,d0
        beq.w   rg_nx
        movea.l d0,a2
        move.b  2(a2),d0
        andi.b  #6,d0
        bne.w   rg_nx
        cmpi.b  #10,3(a2)
        bcc.w   rg_nx
        moveq   #0,d1
        move.b  (a2),d1
        add.w   d1,d1
        add.w   d1,d1
        lsl.w   #5,d1                    ; class * 128
        lea     ${a_cls:x}.l,a0
        cmpi.w  #5,(a0,d1.w)
        bne.w   rg_nx
        addq.b  #1,3(a2)
rg_nx:  dbra    d2,rg_lp
; 2026-12-17: the five great bosses and every living unit of their groups regain BOSS_HEAL HP at every new turn,
; on their own (no action spent); a dead boss stops it. Table: scenario index, character; -1 ends.
        move.w  $ffffaeac.l,d0
        lea     ${boss_tab:x}.l,a0
bs_t:   move.w  (a0)+,d1
        bmi.w   bs_end
        move.w  (a0)+,d2
        move.w  (a0)+,d5                 ; the boss's own maximum HP (10, or more after a 'sethp' event)
        cmp.w   d1,d0
        bne.w   bs_t
        lea     $ff537c.l,a1             ; group 8 (first enemy group)
        moveq   #7,d3
bs_g:   move.l  (a1),d1
        beq.w   bs_ng
        movea.l d1,a2
        move.b  1(a2),d1
        cmp.b   d2,d1
        bne.w   bs_ng
        move.b  2(a2),d1
        andi.b  #6,d1
        bne.w   bs_ng
        movea.l a1,a3
        moveq   #15,d4
bs_s:   move.l  (a3)+,d1
        beq.w   bs_sn
        movea.l d1,a2
        move.b  2(a2),d1
        andi.b  #6,d1
        bne.w   bs_sn
        moveq   #0,d1
        move.b  3(a2),d1
        cmp.w   d5,d1                    ; already at (or above) the cap: leave it alone, never lower it
        bcc.w   bs_sn
        addq.w  #{BOSS_HEAL},d1
        cmp.w   d5,d1
        bls.w   bs_ok
        move.w  d5,d1
bs_ok:  move.b  d1,3(a2)
bs_sn:  moveq   #10,d5                   ; the troops after the commander: up to 10
        dbra    d4,bs_s
        bra.w   bs_t                     ; one group per boss
bs_ng:  lea     64(a1),a1
        dbra    d3,bs_g
        bra.w   bs_t
bs_end: movem.l (sp)+,d0-d5/a0-a3
        jsr     ${a_occ:x}.l
        rts''', a3)
    r.put(a3, code3)
    t = 0x30 + 6 * 6
    r.put(t, bytes.fromhex('4ef9') + a3.to_bytes(4, 'big'))
    r.patch(0xCEEA, bytes.fromhex('4eb8') + t.to_bytes(2, 'big'), bytes.fromhex('5278aeb2'), 'undead regeneration')
    # 2026-12-17: bosses can have more than 10 HP ('sethp'). The engine took "HP == 10" for "full": its healing spells
    # ($1C5A2, $1C5F8, $1C68C) then cut a 15-HP boss in their area down to 10, and the AI ($1A15E) made such a boss
    # rest every turn. HP >= 10 now counts as full (beq -> bcc).
    # 2026-12-17 (user: "10 HP of Chaos is not full: the AI rules for 10-HP units should work the same for bosses
    # with more HP"): every AI rule reads a commander's HP through EHP: HP scaled to 0..10 of his own maximum
    # (boss_max_hp: 'sethp' of the scenario, else 10), so 10 means full, 5 half, 3 badly hurt for a 30-HP boss too.
    # Healing (rest, healing spells) fills up to that maximum instead of 10.
    hp_tab = r.add(b''.join((n - 1).to_bytes(2, 'big') + c.to_bytes(2, 'big') + hp.to_bytes(2, 'big')
                            for n, c, hp in sethp_list()) + b'\xff\xff')
    a4 = r.alloc(0x180)
    ehp_entries = ''.join(f"EHP{k}:  move.l  a{k},{EHP_PTR:#x}.l\n        bra.w   EHPC\n".replace('0x', '$') for k in range(5))
    # EHR0: the same scaling without the 'boss counts as full above a third' rule: for "he has nothing to do" decisions
    # (a boss at 8/18 who stands idle must treat himself, not pretend to be healthy)
    ehp_entries += f"EHR0:  move.w  #1,${EHP_RAW:x}.l\n        move.l  a0,${EHP_PTR:x}.l\n        bra.w   EHPC\n"
    code4, L4 = assemble(f'''
{ehp_entries}
; HP of the record at (EHP_PTR) scaled to 0..10 of its maximum -> EHPV, flags = cmp(EHPV, 10)
EHPC:   movem.l d0-d1/a0,-(sp)
        movea.l ${EHP_PTR:x}.l,a0
        bsr.w   MAXHP
        moveq   #0,d0
        move.b  3(a0),d0
        cmpi.w  #10,d1
        beq.w   eh_w
        mulu.w  #10,d0
        divu.w  d1,d0
        andi.l  #$ffff,d0
        tst.w   ${EHP_RAW:x}.l
        bne.w   eh_w
        cmpi.w  #{BOSS_HURT},d0          ; 2026-12-17 (user: "make them aggressive"): a boss above 10 HP counts as
        bls.w   eh_w                     ; hurt only at a third of his HP or less; above that he fights as if full
        moveq   #10,d0
eh_w:   move.w  d0,${EHPV:x}.l
        clr.w   ${EHP_RAW:x}.l
        movem.l (sp)+,d0-d1/a0
        cmpi.w  #10,${EHPV:x}.l
        rts
; record a0 -> d1 = its maximum HP (10 unless it is the commander of its group with a 'sethp' in this scenario)
MAXHP:  movem.l d0/d2/a1,-(sp)
        moveq   #10,d1
        moveq   #0,d0
        move.b  9(a0),d0
        cmpi.w  #16,d0
        bcc.w   mx_x
        lsl.w   #6,d0
        lea     $ff517c.l,a1
        move.l  (a1,d0.w),d0
        andi.l  #$ffffff,d0
        move.l  a0,d2
        andi.l  #$ffffff,d2
        cmp.l   d0,d2
        bne.w   mx_x
        lea     ${hp_tab:x}.l,a1
mx_l:   move.w  (a1)+,d0
        bmi.w   mx_x
        move.w  (a1)+,d2
        cmp.w   $ffffaeac.l,d0
        bne.w   mx_n
        cmp.b   1(a0),d2
        bne.w   mx_n
        move.w  (a1),d1
        bra.w   mx_x
mx_n:   addq.l  #2,a1
        bra.w   mx_l
mx_x:   movem.l (sp)+,d0/d2/a1
        rts
; engine healing (rest / healing spells), record a2, amount d1: NE = already full; else HP = min(HP + d1, max)
HCAP:   movem.l d1/a0,-(sp)
        move.w  d1,d5
        movea.l a2,a0
        bsr.w   MAXHP
        moveq   #0,d0
        move.b  3(a2),d0
        cmp.w   d1,d0
        bcc.w   hc_full
        add.w   d5,d0
        cmp.w   d1,d0
        bls.w   hc_w
        move.w  d1,d0
hc_w:   move.b  d0,3(a2)
        movem.l (sp)+,d1/a0
        moveq   #0,d5
        rts
hc_full:movem.l (sp)+,d1/a0
        moveq   #1,d5
        rts''', a4)
    assert len(code4) <= 0x180, len(code4)
    r.put(a4, code4)
    b.EHP = {k: L4[f'EHP{k}'] for k in range(5)}
    b.EHR0 = L4['EHR0']
    b.EHPV = EHPV
    r.patch(0x1A15E, bytes.fromhex('4eb9') + L4['EHP3'].to_bytes(4, 'big'), bytes.fromhex('0c2b000a0003'),
            'AI rest decision: HP scaled to the commander\'s own maximum')
    r.patch(0x1A164, b'\x64', b'\x67', 'AI rest decision: full = scaled HP 10')
    # the healing blocks: 'cmpi.b #10,3(a2) / beq full / ... / add.b d1,3(a2)' -> jsr HCAP / bne full
    # (d0 is free there: every block restores d0-d7 on exit; HCAP leaves d6/d7)
    for blk, end, full in ((0x1C5A2, 0x1C5C4, 0x1C5CE), (0x1C5F8, 0x1C61A, 0x1C61E), (0x1C68C, 0x1C6AE, 0x1C6B2)):
        c = bytes.fromhex('4eb9') + L4['HCAP'].to_bytes(4, 'big') + bytes.fromhex('6600') + (full - (blk + 8)).to_bytes(2, 'big', signed=True)
        r.patch(blk, c + bytes.fromhex('4e71') * ((end - blk - len(c)) // 2), r.orig[blk:end], 'healing up to the own maximum HP')
    # bug fix: reinforcement placement ($145A4) walks a 24-step offset table without an end check and runs away
    # (endless loop) when every tile around the entry point is taken; walk a 7x7 spiral instead and fall back
    # to the entry tile itself
    cells = sorted(((dx, dy) for dx in range(-3, 4) for dy in range(-3, 4) if dx or dy),
                   key=lambda c: (max(abs(c[0]), abs(c[1])), abs(c[0]) + abs(c[1])))
    steps, px, py = [], 0, 0
    for cx, cy in cells:
        steps.append((cx - px, cy - py)); px, py = cx, cy
    a_sp = r.add(b''.join(struct.pack('>h', d[0]) for d in steps) + b''.join(struct.pack('>h', d[1]) for d in steps))
    nb = 2 * len(steps)
    a4 = r.alloc(0x40)
    code4, _ = assemble(f'''
        cmpi.w  #{nb},d6
        bcc.w   sp_end
        movem.l a0,-(sp)
        lea     ${a_sp:x}.l,a0
        add.w   (a0,d6.w),d1
        add.w   {nb}(a0,d6.w),d2
        movem.l (sp)+,a0
        addq.w  #2,d6
        moveq   #1,d0                    ; Z=0: try this tile
        rts
sp_end: subi.w  #{px},d1                 ; back to the entry tile
        subi.w  #{py},d2
        moveq   #0,d0                    ; Z=1: give up and use it
        rts''', a4)
    r.put(a4, code4)
    assert nb < 128
    new = bytes.fromhex('4cdf0006') + bytes.fromhex('4eb9') + a4.to_bytes(4, 'big')
    new += bytes([0x66, (0x145a4 - (0x145d8 + len(new) + 2)) & 0xFF])          # bne.b retry
    new += bytes.fromhex('17410' + '00b') + bytes.fromhex('1742000c')            # move.b d1,$b(a3); move.b d2,$c(a3)
    new += bytes([0x60, (0x145f2 - (0x145d8 + len(new) + 2)) & 0xFF])          # bra.b placed
    new += bytes.fromhex('4e71') * ((26 - len(new)) // 2)
    assert len(new) == 26
    r.patch(0x145d8, new, bytes.fromhex('4cdf0006 41f9 00031b92 3630 6000 3830 6030 d243 d444 5446 60b2'.replace(' ', '')),
            'reinforcement placement spiral')
    # same runaway in the troop placement around a reinforcement commander ($146EE): after the 24 offsets
    # a soldier that does not fit stays out (marked fallen) instead of looping forever
    a5 = r.alloc(0x50)
    code5, _ = assemble('''
        addq.w  #2,d7
        cmpi.w  #48,d7
        bcc.w   tp_out
        move.l  (sp)+,d2
        jmp     $146ee.l
tp_out: movea.l (a1),a3
        bset    #1,2(a3)
        move.b  #0,3(a3)
        move.b  d3,$b(a3)
        move.b  d4,$c(a3)
        adda.w  #4,a1
        clr.w   d7
        move.l  (sp)+,d2
        dbra    d2,tp_nx
        jmp     $14754.l
tp_nx:  jmp     $146ee.l''', a5)
    r.put(a5, code5)
    r.patch(0x1475a, bytes.fromhex('4ef9') + a5.to_bytes(4, 'big') + bytes.fromhex('4e71'),
            bytes.fromhex('5447241f6000ff8e'), 'reinforcement troop placement bound')
    # the character -> unit table at $FF311A has 16 entries; guest allies with character ids >= 16 (Momus,
    # Vesna, Hadrian, Seraphine...) were written past its end, over the group troop counts at $FF3158
    for site, reg in ((0x1451C, 'a0'), (0x1498A, 'a5')):
        at = r.alloc(0x30)
        code_t, _ = assemble(f'''
        lea     $ff311a.l,{reg}
        clr.w   d2
        move.b  1(a3),d2
        cmpi.w  #16,d2
        bcc.w   ct_skip
        lsl.w   #2,d2
        move.l  a3,({reg},d2.w)
        rts
ct_skip: lsl.w  #2,d2
        rts''', at)
        r.put(at, code_t)
        old = bytes.fromhex('41f900ff311a4242142b0001e54a218b2000' if reg == 'a0' else '4bf900ff311a4242142b0001e54a2b8b2000')
        r.patch(site, bytes.fromhex('4eb9') + at.to_bytes(4, 'big') + bytes.fromhex('4e71') * 6, old,
                'character table bound')
    # and the third copy: the animated placement of troops around their commander at the start of a battle
    # ($14BDC, the player's deployed heroes); with a big party in a cramped spot it hung the game
    a6 = r.alloc(0x50)
    code6, _ = assemble('''
        addq.w  #2,$ffffe89c.l
        cmpi.w  #48,$ffffe89c.l
        bcc.w   ap_out
        jmp     $14bdc.l
ap_out: movea.l (a1),a3
        bset    #1,2(a3)
        move.b  #0,3(a3)
        move.w  $ffffe8a4.l,d0          ; the commander's tile (registers were reused by the checks)
        move.b  d0,$b(a3)
        move.w  $ffffe8a6.l,d0
        move.b  d0,$c(a3)
        jmp     $14c4c.l''', a6)
    r.put(a6, code6)
    r.patch(0x14CA2, bytes.fromhex('4ef9') + a6.to_bytes(4, 'big') + bytes.fromhex('4e714e71'),
            bytes.fromhex('5479ffffe89c6000ff32'), 'battle-start troop placement bound')
    # combat scene: per-class soldier animation handlers at $FCBE (91 words): new classes use their base's
    anim = [r.o16(0xFCBE + 2 * c) for c in range(N_CLASS_OLD)]
    import pixelart
    for c in range(N_CLASS_OLD, N_CLASS):
        anim.append(pixelart.anim_handler(c) if c in pixelart.DESIGNS else anim[65])
    for cid, (base, _) in CLONE_CLASSES.items():
        anim[cid] = anim[base]
    r.repoint([0xE280], 0xFCBE, r.add(b''.join(struct.pack('>H', v) for v in anim)), 'combat animation handlers')
    # combat scene: per-class graphics table at $FD74 (91 entries) and 'class + 29' icons
    r.repoint([0xDF30], 0xFD74, a_spr, 'combat class graphics')
    for site in (0xDF66, 0xDF82):
        r.patch(site, tramp['SPRRES'], bytes.fromhex('0641001d'), 'combat class icon')
    # load the new mercenary sprites right after the 26 original ones (battle map, $B876)
    mres = b''.join(struct.pack('>H', sprite[c]) for c in range(MERC_FIRST, N_MERC_LAST + 1))
    a_mres = r.add(mres)
    a = r.alloc(0x60)
    code, _ = assemble(f'''
        movem.l d1-d6/a0,-(sp)
        lea     ${a_mres:x}.l,a0
        move.w  #$9500,d2
        move.w  #$b500,d5
        move.w  #4,d4
        move.w  #{N_MERC_LAST - MERC_FIRST},d6
mx_lp:  move.w  (a0)+,d1
        move.w  #0,d3
        jsr     $5696.l
        exg     d2,d5
        move.w  #4,d3
        jsr     $5696.l
        exg     d2,d5
        addi.w  #$80,d2
        addi.w  #$80,d5
        dbra    d6,mx_lp
        movem.l (sp)+,d1-d6/a0
        move.w  #$fff7,(a1)+
        move.w  #$a000,(a1)+
        rts''', a)
    r.put(a, code)
    r.patch(0xB916, bytes.fromhex('4eb9') + a.to_bytes(4, 'big') + bytes.fromhex('4e71'), bytes.fromhex('32fcfff732fca000'), 'extra merc sprites')

    # ---- characters ----
    for c, n in CHAR_NAMES.items():
        r.put(0x2B33A + 16 * c, n.ljust(15).encode()[:15] + b'\xff')
    # 2026-12-17: the new characters' portraits come from the user's approved sheet (portraits7.py: crop, 48x48,
    # own 15-colour palette each); Vorn (29) keeps the original face of char 60 through PORTRAITS below
    import portraits7
    new = {} if os.environ.get("SAGA_NOPORT") else portraits7.build()
    for c, (g, pal) in new.items():
        tiles, pb = portraits7.md(g, pal)
        r.w16(0x2AC8C + 6 * c, b.RES.add(encode2(tiles))); r.w32(0x2AC8E + 6 * c, r.add(pb))
    for c, (src, f) in PORTRAITS.items():
        if c in new: continue
        res = r.o16(0x2AC8C + 6 * src); pa = r.o32(0x2AC8E + 6 * src)
        if f:
            pa = r.add(shift_palette(bytes(r.orig[pa:pa + 32]), f))
        r.w16(0x2AC8C + 6 * c, res); r.w32(0x2AC8E + 6 * c, pa)
    # ST-42: Baldarov as the Pale King's Death Knight (S26, S33) speaks with a ghost-palette portrait.
    # Portrait palettes are loaded by $C036 (d2 = character); scenario index at $FFAEAC.
    ghost_b = r.add(shift_palette(bytes(r.orig[r.o32(0x2AC8E + 6 * 1):r.o32(0x2AC8E + 6 * 1) + 32]), ghost))
    a = r.alloc(0x40)
    code, _ = assemble(f'''
        lea     $2ac8c.l,a1
        move.w  d2,d0
        add.w   d2,d0
        add.w   d2,d0
        add.w   d0,d0
        movea.l 2(a1,d0.w),a1
        cmpi.w  #1,d2
        bne.w   pp_x
        cmpi.w  #{DK_BALDAROV[0] - 1},$ffffaeac.l
        beq.w   pp_g
        cmpi.w  #{DK_BALDAROV[1] - 1},$ffffaeac.l
        bne.w   pp_x
pp_g:   lea     ${ghost_b:x}.l,a1
pp_x:   rts''', a)
    assert len(code) <= 0x40
    r.put(a, code)
    r.patch(0xC03C, bytes.fromhex('4eb9') + a.to_bytes(4, 'big') + bytes.fromhex('4e71') * 6,
            bytes.fromhex('43f90002ac8c3002d042d042d04022710002'), 'Death Knight Baldarov portrait palette')
