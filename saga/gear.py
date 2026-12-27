"""Items with table-driven special properties, and new spells."""
import struct
from asm68k import assemble

# ---------------------------------------------------------------- items (0 = none)
# name (<=8), AT, DF, command radius +, troops AT +, troops DF +, halves MP cost, spell range +, spell bonus +
ITEMS = [
    ('',         0,  0, 0, 0, 0, 0, 0, 0),
    ('Warsong',  6,  4, 1, 2, 2, 0, 0, 0),   # the sword of light
    ('G.Sword',  4,  1, 0, 1, 0, 0, 0, 0),   # Alfador's great sword
    ('Lirien',   2,  4, 2, 0, 2, 1, 0, 1),   # the Songkeeper's harp (replaces the vanished Dragon Slayer); B6: was DF 6, troops DF 3, range 1
    ('Evil Axe', 9, -8, 0, 3, -3, 0, 0, 0),  # cursed: frenzied troops
    ('Shield',   0,  5, 0, 0, 2, 0, 0, 0),
    ('Wand',     2,  1, 0, 0, 0, 0, 2, 0),   # longer spell range
    ('Cross',    0,  3, 0, 1, 1, 0, 0, 2),
    ('Orb',      0,  1, 0, 0, 0, 1, 0, 0),   # half MP cost
    ('Amulet',   0,  2, 5, 0, 0, 0, 0, 0),   # huge command radius
]
N_ITEMS = len(ITEMS) - 1           # the item window has room for 9 items + END

# ---------------------------------------------------------------- spells
# new spell: (name<=12, MP, base spell whose routines are reused, area, range[, damage mask])
# area = diamond radius - level/5 (measured in the emulator: out/review/fix/p3/spell_geo.py);
# damage = popcount(rand & mask) + (level >= 5) + 1, halved on resisting commanders ($1C4A0)
# B4 (radius at L9 / damage vs troops / MP):  Tornado 6 / 3.5 / 8 for reference
NEW_SPELLS = {
    17: ('Meteor', 8, 2, 6, 6),               # 7 / 2.5 / 8   (was 6 / 2.5 / 12): the widest cheap fire
    18: ('Frost Nova', 8, 3, 4, 6, 0x07),     # 5 / 3.5 / 8   (was 6 / 2.5 / 12): smaller than Tornado, longer range
    19: ('Holy Light', 12, 11, 3, 6),
    20: ('Requiem', 10, 12, 3, 6),
    21: ('Chain Bolt', 3, 5, 0, 9),           # 1 / 4.0 / 3   (was 6 MP): a cheap long-range sniper bolt
    22: ('Doom', 12, 5, 5, 6),                # 6 / 4.0 / 12  (was 16 MP)
    # 2026-12-18 balance pass (docs/balance.md): five spells for the tier-4 heroes and the last bosses
    23: ('Inferno', 10, 8, 2, 6, 0x3f),       # 3 / 5.0 / 10  a small, very hot fire (Star Ranger, Dragon Lord)
    24: ('Starfall', 24, 6, 8, 9, 0x1f),      # 9 / 4.5 / 24  the great mass cast: stars on the whole front (Archsage; Chaos)
    25: ('Sanctuary', 14, 11, 5, 6),          # 6 / heal      a mass Healing 3 (High King, Songkeeper)
    26: ('Judgment', 8, 5, 1, 8, 0x7f),       # 2 / 5.5 / 8   a long holy strike at one spot, the boss killer (Hierophant, Seraph)
    27: ('Blade Storm', 8, 7, 2, 2, 0x3f),    # 3 / 5.0 / 8   a whirl of blades around the caster's front (Sword Saint, Spellblade)
}
N_SPELLS = 28
# spell lists of classes (overrides content.NEW_CLASSES)
# B2: the AI keeps only the LAST spell of every category ($1B98C: attack <9 and 16..18/21/22, healing 9..11/19,
# sleep 12/20, confusion 13), so the spell an enemy is meant to cast must come last in its category
CLASS_SPELLS = {
    # at most 3 spells: the engine reads the list up to a -1 (a 4th spell leaves no end mark and the magic menu
    # runs into the next class fields and crashes)
    91: [4, 27], 92: [10, 22, 25], 93: [18, 4, 9], 94: [6, 10, 23], 96: [21, 27, 10], 99: [17, 3, 23],
    100: [17, 21, 24], 101: [19, 12, 26], 102: [19, 20, 25], 103: [26, 19, 10],
    104: [6, 20, 22], 106: [7, 18, 12], 107: [20, 13, 17], 111: [19, 13, 22], 112: [1, 18, 12],
    63: [5, 10, 24],      # Chaos of S40: Starfall is its last attack spell (the AI casts it)
}


def apply(b):
    r = b.rom
    # ---- item tables ----
    names = bytearray(r.orig[0x2BDBA:0x2BDBA + 16])       # entry 0 (unused)
    for k in range(1, len(ITEMS)):
        names += ITEMS[k][0].ljust(8).encode() + b'\xff' + b' ' * 7
    at = b''.join(struct.pack('>h', it[1]) for it in ITEMS) + b'\0\0' * 6
    df = b''.join(struct.pack('>h', it[2]) for it in ITEMS) + b'\0\0' * 6
    rad = b''.join(struct.pack('>h', it[3]) for it in ITEMS) + b'\0\0' * 6
    lat = b''.join(struct.pack('>h', it[4]) for it in ITEMS) + b'\0\0' * 6
    ldf = b''.join(struct.pack('>h', it[5]) for it in ITEMS) + b'\0\0' * 6
    mph = bytes(it[6] for it in ITEMS) + bytes(6)
    rng = bytes(it[7] & 0xFF for it in ITEMS) + bytes(6)
    spb = bytes(it[8] & 0xFF for it in ITEMS) + bytes(6)
    a_names, a_at, a_df = r.add(bytes(names)), r.add(at), r.add(df)
    b.A_ITEM_NAMES, b.N_ITEM_NAMES = a_names, len(names) // 16
    a_rad, a_lat, a_ldf = r.add(rad), r.add(lat), r.add(ldf)
    b.ITEM_T = dict(at=a_at, df=a_df, rad=a_rad, lat=a_lat, ldf=a_ldf)       # for the windows (ru_ui, unitwin)
    a_mph, a_rng, a_spb = r.add(mph), r.add(rng), r.add(spb)
    r.repoint([0x135F2], 0x2BDBA, a_names, 'item names')
    r.repoint([0xC5A4, 0xDA36, 0xDA94], 0x2BE5A, a_at, 'item AT')
    r.repoint([0xC626, 0xDA3C, 0xDA9A], 0x2BE6E, a_df, 'item DF')

    a = r.alloc(0x200)
    code, L = assemble(f'''
; d0 += command radius bonus of the item carried by unit a1
RAD0:   movem.l d1/a2,-(sp)
        moveq   #0,d1
        move.b  4(a1),d1
        add.w   d1,d1
        lea     ${a_rad:x}.l,a2
        add.w   (a2,d1.w),d0
        movem.l (sp)+,d1/a2
        rts
RAD5:   movem.l d1/a2,-(sp)
        moveq   #0,d1
        move.b  4(a1),d1
        add.w   d1,d1
        lea     ${a_rad:x}.l,a2
        add.w   (a2,d1.w),d5
        movem.l (sp)+,d1/a2
        rts
; commander bonus for its troops (class + item), attacker side / defender side
LEADA:  movem.l d1/a2,-(sp)
        moveq   #0,d1
        move.b  4(a1),d1
        add.w   d1,d1
        lea     ${a_lat:x}.l,a2
        move.w  (a2,d1.w),$ffffe3ec.l
        lea     ${a_ldf:x}.l,a2
        move.w  (a2,d1.w),$ffffe3ee.l
        move.w  $78(a0),d1
        add.w   d1,$ffffe3ec.l
        move.w  $7a(a0),d1
        add.w   d1,$ffffe3ee.l
        movem.l (sp)+,d1/a2
        rts
LEADB:  movem.l d1/a2,-(sp)
        moveq   #0,d1
        move.b  4(a1),d1
        add.w   d1,d1
        lea     ${a_lat:x}.l,a2
        move.w  (a2,d1.w),$ffffe434.l
        lea     ${a_ldf:x}.l,a2
        move.w  (a2,d1.w),$ffffe436.l
        move.w  $78(a0),d1
        add.w   d1,$ffffe434.l
        move.w  $7a(a0),d1
        add.w   d1,$ffffe436.l
        movem.l (sp)+,d1/a2
        rts
; spell helpers (a0 = caster unit, d3/d4 are free)
MPH:    moveq   #0,d3
        move.b  4(a0),d3
        move.l  a1,-(sp)
        lea     ${a_mph:x}.l,a1
        tst.b   (a1,d3.w)
        movea.l (sp)+,a1
        beq.w   mph_x
        lsr.w   #1,d1
mph_x:  rts
RNG:    moveq   #0,d3
        move.b  4(a0),d3
        move.l  a1,-(sp)
        lea     ${a_rng:x}.l,a1
        move.b  (a1,d3.w),d4
        ext.w   d4
        add.w   d4,d1
        movea.l (sp)+,a1
        rts
; $1E6A6: d1 = the target's resistance ($74), the caster's roll must reach it. 2026-12-27: the bonus was added to it,
; so the Cross and the harp made their owner's magic weaker
SPB:    moveq   #0,d3
        move.b  4(a0),d3
        move.l  a1,-(sp)
        lea     ${a_spb:x}.l,a1
        move.b  (a1,d3.w),d4
        ext.w   d4
        sub.w   d4,d1
        movea.l (sp)+,a1
        rts
; $1C546: d1 = the damage roll -> + the level bonus, + 1 when the caster (group $F12A) carries the harp or the Cross
SPD:    jsr     $1be96.l
        add.w   d0,d1
        movem.l d3-d4/a0-a1,-(sp)
        move.w  $fffff12a.l,d3
        moveq   #0,d4
        jsr     $b5c8.l
        beq.w   spd_x
        moveq   #0,d3
        move.b  4(a0),d3
        lea     ${a_spb:x}.l,a1
        tst.b   0(a1,d3.w)
        beq.w   spd_x
        addq.w  #1,d1
spd_x:  movem.l (sp)+,d3-d4/a0-a1
        rts
''', a)
    assert len(code) <= 0x200
    r.put(a, code)
    J = lambda lab: bytes.fromhex('4eb9') + L[lab].to_bytes(4, 'big')
    NOP2 = bytes.fromhex('4e714e71')
    old_rad = bytes.fromhex('0c290009000466025a40')
    for site in (0x9110, 0xDCC2, 0xDD40):
        r.patch(site, J('RAD0') + NOP2, old_rad, 'item command radius')
    r.patch(0xC326, J('RAD5') + NOP2, bytes.fromhex('0c290009000466025a45'), 'item command radius (status)')
    r.patch(0xDCD8, J('LEADA') + bytes.fromhex('4e71') * 5, bytes.fromhex('33e80078ffffe3ec33e8007affffe3ee'), 'leadership A')
    r.patch(0xDD56, J('LEADB') + bytes.fromhex('4e71') * 5, bytes.fromhex('33e80078ffffe43433e8007affffe436'), 'leadership B')
    r.patch(0x1E666, J('MPH') + bytes.fromhex('4e714e71'), bytes.fromhex('0c28000800046602e249'), 'half MP cost')
    r.patch(0x1E686, J('RNG') + bytes.fromhex('4e714e71'), bytes.fromhex('0c280006000466025441'), 'spell range')
    r.patch(0x1E6A6, J('SPB') + bytes.fromhex('4e714e71'), bytes.fromhex('0c280007000466025441'), 'spell bonus')
    r.patch(0x1C546, J('SPD'), bytes.fromhex('6100f94ed240'), 'spell damage +1 (harp, Cross)')

    # ---------------------------------------------------------------- spells
    names = bytearray(r.orig[0x2BE82:0x2BE82 + 16 * 14])
    names += b'Stone Gaze  \xff   ' * 3          # 14..16 (14/15 are internal)
    mp = bytearray(r.orig[0x2BF62:0x2BF62 + 2 * 17])
    ptrs = [r.o32(0x1BF4C + 4 * k) for k in range(17)]
    for sid in range(17, N_SPELLS):
        name, cost, base, area, rng_ = NEW_SPELLS[sid][:5]
        names += name.ljust(12).encode() + b'\xff   '
        mp += struct.pack('>h', cost)
        recd = bytearray(r.orig[ptrs[base]:ptrs[base] + 14])
        recd[9], recd[10] = area, rng_
        if len(NEW_SPELLS[sid]) > 5: recd[12] = NEW_SPELLS[sid][5]
        ptrs.append(r.add(bytes(recd)))
    a_sn, a_mp = r.add(bytes(names)), r.add(bytes(mp))
    b.A_SPELL_NAMES, b.N_SPELL_NAMES = a_sn, len(names) // 16
    a_sp = r.add(b''.join(p.to_bytes(4, 'big') for p in ptrs))
    r.repoint([0x10828], 0x2BE82, a_sn, 'spell names')
    mp_sites = [s for s in r.find_long_refs(0x2BF62, 0x200, 0x23000)]
    r.repoint(mp_sites, 0x2BF62, a_mp, 'spell MP')
    r.repoint([0x1BF3E], 0x1BF4C, a_sp, 'spell records')
    # 2026-12-22 (user: "sometimes Fire Ball takes nothing off"), a bug of the original game: a commander killed by a
    # spell marks his group number ($1C3FA, $F12E + group) and nothing ever clears the mark, so the next group with this
    # number (a later scenario, the player's own groups too) took no damage from spells while the MP were spent.
    # The dead commander's troops are off the map before the next cast, so the damage routine needs no such check.
    r.patch(0x1C526, bytes.fromhex('4e714e71'), bytes.fromhex('6600005a'), 'a group mark no longer stops spell damage')
    # the AI sorts spells by hard-coded id ranges ($1B9C4) and ignored ids 17+; give each new spell the
    # category of its base spell (attack 0, healing 2, sleep 4)
    cat = {sid: (2 if NEW_SPELLS[sid][2] in (9, 10, 11) else 4 if NEW_SPELLS[sid][2] == 12 else 0)
           for sid in range(17, N_SPELLS)}
    lines = ["        cmpi.w  #16,d1", "        beq.w   c_0"]
    for sid, c in cat.items():
        lines += [f"        cmpi.w  #{sid},d1", f"        beq.w   c_{c}"]
    src = "\n".join(lines) + "\n"
    src += """        move.w  #$ffff,d0
        rts
c_0:    move.w  #0,d0
        rts
c_2:    move.w  #2,d0
        rts
c_4:    move.w  #4,d0
        rts"""
    a_ai = r.alloc(0x100)
    code_ai, _ = assemble(src, a_ai)
    r.put(a_ai, code_ai)
    r.patch(0x1B9F4, bytes.fromhex('4ef9') + a_ai.to_bytes(4, 'big') + bytes.fromhex('4e71') * 6,
            bytes.fromhex('0c4100106606303c00004e75303cffff4e75'), 'AI spell categories for new spells')
    # spell data for the difficulty model (balance.py): MP cost, 14-byte record, AI category
    b.SPELL_MP = [struct.unpack('>h', bytes(mp[2 * k:2 * k + 2]))[0] for k in range(N_SPELLS)]
    b.SPELL_REC = [bytes(r.orig[ptrs[k]:ptrs[k] + 14]) if k < 17 else bytes(r.b[ptrs[k]:ptrs[k] + 14]) for k in range(N_SPELLS)]
    b.SPELL_CAT = [0 if k < 9 or k == 16 else 2 if k < 12 else 4 if k == 12 else 6 if k == 13 else -1 for k in range(17)] + \
                  [cat[k] for k in range(17, N_SPELLS)]
    b.SPELL_NAMES = [names[16 * k:16 * k + 12].split(b'\xff')[0].decode().strip() for k in range(N_SPELLS)]
