"""Specification 01: classes, class change, hire lists (CLS-01..CLS-12).  Data: sdd/data/classes.toml etc."""
import struct
from . import core, art, russian

N_OLD, N = 91, 128
CLASS_TABLE, NAME_TABLE, SPRITE_TABLE = 0x2C542, 0x2B80A, 0x2C48C
CHANGE_TABLE, HIRE_TABLE = 0x2C404, 0x2BFC4
ANIM_TABLE = 0xFCBE
MERC_FIRST, MERC_LAST = 113, 124
MERC_COMMANDER = 123                  # CLS-01: Moon Lord lies in the mercenary range but is a commander
VIRTUAL = 91                      # CLS-11: new mercenaries preload their sprites as "classes" 91.. ($9500/$B500)

# record offsets
FIELDS = dict(type=0, hp=2, mp=4, at=6, df=8, mv=0x0A, cost=0x62, xp=0x66, cmd=0x70, gender=0x72,
              cmd_at=0x78, cmd_df=0x7A, lvexp=0x7C)
SPELLS, VS = 0x68, 0x0C

# ART-02: the engine's own combat animation handlers (CMB-08..CMB-14 will replace some of them)
LARGE_COMMANDER, LARGE_MERC, GIANT_AS = 0x1DAA, 0x488, 60
SMALL_MERC = {113: 0x3AE, 114: 0x9D0, 116: 0xFE4, 117: 0x3AE, 119: 0x9D0, 120: 0x3AE, 122: 0xFE4}


def new_classes():
    return {int(k): v for k, v in core.data('classes')['class'].items()}


def records(b):
    """128 class records (bytearray)"""
    orig = [bytearray(b.orig[CLASS_TABLE + 128 * c:CLASS_TABLE + 128 * c + 128]) for c in range(N_OLD)]
    out = [bytearray(r) for r in orig] + [bytearray(orig[65]) for _ in range(N_OLD, N)]
    for cid, c in new_classes().items():
        rec = bytearray(orig[c['base']])
        for k, off in FIELDS.items():
            if k in c: struct.pack_into('>h', rec, off, c[k])
        if 'spells' in c:
            if len(c['spells']) != 4 or -1 not in c['spells']:
                raise core.BuildError(f'MAG-02 class {cid}: at most 3 spells, the list ends with -1')
            struct.pack_into('>4h', rec, SPELLS, *c['spells'])
        for t, (at, df) in c.get('vs', {}).items():
            assert 0 <= int(t) < 7, f'CLS-01 class {cid}: the vs table has 7 troop types'
            struct.pack_into('>hh', rec, VS + 4 * int(t), at, df)
        out[cid] = rec
    return out


def names(b):
    """128 name records, in Russian (RU-01)"""
    out = [bytes(b.orig[NAME_TABLE + 16 * c:NAME_TABLE + 16 * c + 16]) for c in range(N_OLD)]
    out += [b' ' * 15 + b'\xff'] * (N - N_OLD)
    new = new_classes()
    for c in range(N_OLD):
        english = out[c].split(b'\xff')[0].decode('latin1').strip()
        if english.strip('\x00') and c not in new:
            out[c] = russian.name(english, 15, 'class') + b'\xff'
    for cid, c in new.items():
        out[cid] = russian.field(c['name_ru'], 15, 'class') + b'\xff'
    return out


def change_rows(b):
    out = [bytes(b.orig[CHANGE_TABLE + 4 * c:CHANGE_TABLE + 4 * c + 4]) for c in range(34)]
    out += [b'\xff\xff\xff\xff'] * (N - 34)
    d = core.data('class_change')
    for c, row in d['change'].items():
        out[int(c)] = struct.pack('>hh', *row)
    hk = d['high_king']
    assert out[hk['alt_entry']] == b'\xff\xff\xff\xff'
    out[hk['alt_entry']] = struct.pack('>hh', *hk['others'])
    return out


def hire_rows(b):
    out = [bytes(b.orig[HIRE_TABLE + 32 * c:HIRE_TABLE + 32 * c + 32]) for c in range(34)]
    out += [b'\xff\xff' * 16] * (N - 34)
    for c, lst in core.data('hire')['hire'].items():
        assert 1 <= len(lst) <= 3, f'CLS-10 class {c}: the hire window shows 3 kinds'
        menu = (lst + [-1] * 8)[:8]
        auto = [lst[k % len(lst)] for k in range(8)]
        out[int(c)] = struct.pack('>8h', *menu) + struct.pack('>8h', *auto)
    return out


def apply(b):
    classes = new_classes()
    a_cls = b.add(b''.join(records(b)), 'CLS-01 class table')
    a_names = b.add(b''.join(names(b)), 'CLS-01 class names')
    a_chg = b.add(b''.join(change_rows(b)), 'CLS-04 class change')
    a_hire = b.add(b''.join(hire_rows(b)), 'CLS-10 hire lists')

    res = art.add_resources(b, [c for c in range(N_OLD, MERC_LAST + 1) if c in classes])
    sprite = [b.u16(SPRITE_TABLE + 2 * c) for c in range(N_OLD)]
    sprite += [sprite[65]] * (N - N_OLD)
    for cid, c in classes.items():
        if cid >= N_OLD or c['base'] != cid:                 # new classes and the clone in a free slot
            sprite[cid] = res.get(cid, sprite[c['base']])
    a_spr = b.add(struct.pack(f'>{N}H', *sprite), 'ART-01 class sprites')
    b.shared.update(class_table=a_cls, class_names=a_names, class_sprites=a_spr, sprites=sprite)

    b.repoint([0xB620], CLASS_TABLE, a_cls, 'CLS-01')
    b.repoint([0xC4CA, 0x12332, 0x12492, 0x1265A, 0x126FA, 0x127BE, 0x12B10, 0x136F4, 0x1530E, 0x1537C, 0x20D96],
              NAME_TABLE, a_names, 'CLS-01')
    b.repoint([0xB7DA, 0xB83E, 0xB89A, 0xB93E, 0x20CE6], SPRITE_TABLE, a_spr, 'ART-01')
    b.repoint([0xB764, 0xB794], SPRITE_TABLE + 2, a_spr + 2, 'ART-01')
    b.repoint([0xD422, 0xF12C, 0x14EAA, 0x14F16, 0x150D4, 0x15172, 0x152EE, 0x15362], CHANGE_TABLE, a_chg, 'CLS-04')
    b.repoint([0x13D8E, 0x13E86], HIRE_TABLE, a_hire, 'CLS-10')

    high_king(b)
    prep_screen(b)
    mercenary_checks(b, a_spr)
    combat_scene(b, a_spr)
    merc_preload(b, sprite)


def high_king(b):
    """CLS-07: the promotion screen looks a King who is not Garett up as the free entry ALT."""
    hk = core.data('class_change')['high_king']
    L = b.code(f'''
; d1 = char -> d1 = the class whose change options he gets
OPT1:   move.l  a0,-(sp)
        add.w   d1,d1
        lea     $ff3004.l,a0
        move.w  (a0,d1.w),d1
        cmpi.w  #{hk['king']},d1
        bne.w   o1_x
        tst.w   $ffffe8b0.w
        beq.w   o1_x
        move.w  #{hk['alt_entry']},d1
o1_x:   movea.l (sp)+,a0
        rts
; d1 = char -> d2 = that class, d1 = 2 * char
OPT2:   move.w  d1,-(sp)
        bsr.w   OPT1
        move.w  d1,d2
        move.w  (sp)+,d1
        add.w   d1,d1
        rts''', 'CLS-07')
    for site, old, lab in ((0x14EBA, 'e34932321000', 'OPT1'), (0x14F26, 'e34932321000', 'OPT1'),
                           (0x150E4, 'e34934331000', 'OPT2'), (0x1516A, 'd24132321000', 'OPT1'),
                           (0x152FE, 'e34932331000', 'OPT1'), (0x1536C, 'e34932331000', 'OPT1')):
        b.hook(site, L[lab], old, 'CLS-07')


def prep_screen(b):
    """CLS-12: the preparation screen preloads class sprites at tile $400 + 4 * class: extend to all classes."""
    b.patch(0xB7A4, bytes.fromhex('3a3c') + struct.pack('>H', MERC_LAST - 1), '3a3c0059', 'CLS-12')
    a_map = b.add(struct.pack(f'>{N - N_OLD}H', *range(N_OLD, N)), 'CLS-12')
    L = b.code(f'''
REMAP:  cmpi.w  #{N_OLD},d0
        blt.w   rm_ok
        move.l  a0,-(sp)
        subi.w  #{N_OLD},d0
        add.w   d0,d0
        lea     ${a_map:x}.l,a0
        move.w  (a0,d0.w),d0
        move.l  (sp)+,a0
rm_ok:  lsl.w   #2,d0
        addi.w  #$8400,d0
        rts''', 'CLS-12')
    jsr = bytes.fromhex('4eb9') + struct.pack('>I', L['REMAP'])
    # ally, enemy, troops: keep the game's read of the class into d0, replace "lsl #2 / addi #$8400" by REMAP
    # (CAM-01: the enemy's class is read from his record, as the battle itself does in the campaign)
    for site, read, new in ((0x1988C, '30290002', None), (0x1990C, '30332000', '30290002'), (0x19936, '3029000e', None)):
        b.patch(site, bytes.fromhex(new or read) + jsr, read + 'e54806408400', 'CLS-12')


def mercenary_checks(b, a_spr):
    """CLS-11: the engine takes "class >= 65" for a mercenary; new commanders must not be, and new mercenaries
    use their own preloaded slots."""
    virt = [VIRTUAL + c - MERC_FIRST if c <= MERC_LAST else 65 for c in range(MERC_FIRST, N)]
    a_virt = b.add(struct.pack(f'>{len(virt)}H', *virt), 'CLS-11')
    L = b.code(f'''
EFF:    cmpi.w  #{N_OLD},d0             ; d0 class -> class as the mercenary checks see it
        blt.w   ef_x
        cmpi.w  #{MERC_COMMANDER},d0
        beq.w   ef_c
        cmpi.w  #{MERC_FIRST},d0
        bge.w   EFF2
ef_c:   moveq   #0,d0
ef_x:   rts
EFF2:   cmpi.w  #{MERC_FIRST},d0        ; d0 class -> class whose mercenary sprite is preloaded
        blt.w   ef2_x
        movem.l a0,-(sp)
        subi.w  #{MERC_FIRST},d0
        add.w   d0,d0
        lea     ${a_virt:x}.l,a0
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
SPRRES: movem.l a0,-(sp)                ; d1 = class -> d1 = its sprite resource
        add.w   d1,d1
        lea     ${a_spr:x}.l,a0
        move.w  (a0,d1.w),d1
        movem.l (sp)+,a0
        rts''', 'CLS-11')
    jsr = {}
    for k, lab in enumerate(('CKA0B', 'CKD1', 'SBD1', 'SBD0', 'SBD2', 'SPRRES')):
        t = b.vector(0x30 + 6 * k, L[lab], 'CLS-11')
        jsr[lab] = bytes.fromhex('4eb8') + struct.pack('>H', t)
    nop = bytes.fromhex('4e71')
    for site in (0x985A, 0x9CFC):
        b.patch(site, jsr['CKA0B'] + nop, '0c2800410000', 'CLS-11')
    for site in (0xB6D6, 0xB6F4):
        b.patch(site, jsr['CKD1'], '0c410041', 'CLS-11')
    for site in (0x9850, 0x9CF2):
        b.patch(site, jsr['SBD1'], '04410041', 'CLS-11')
    for site in (0xB6E8, 0xB706, 0x14310, 0x143B8):
        b.patch(site, jsr['SBD0'], '04400041', 'CLS-11')
    b.patch(0x14280, jsr['SBD2'], '04420041', 'CLS-11')
    b.shared['sprres'] = jsr['SPRRES']


def combat_scene(b, a_spr):
    """CLS-12: the per-class tables of the combat scene (91 entries in the original)."""
    classes = new_classes()
    anim = [b.u16(ANIM_TABLE + 2 * c) for c in range(N_OLD)]
    anim += [anim[65]] * (N - N_OLD)
    for cid, c in classes.items():
        if cid < N_OLD:
            anim[cid] = anim[c['base']]
        elif cid == art.GIANT:
            anim[cid] = anim[GIANT_AS]
        elif cid in SMALL_MERC:
            anim[cid] = SMALL_MERC[cid]
        else:
            anim[cid] = LARGE_MERC if cid >= MERC_FIRST and cid != MERC_COMMANDER else LARGE_COMMANDER
    a_anim = b.add(struct.pack(f'>{N}H', *anim), 'CLS-12')
    b.shared['anim_table'] = a_anim                  # the attack animations of specification 04 go in later
    b.repoint([0xE280], ANIM_TABLE, a_anim, 'CLS-12')
    b.repoint([0xDF30], 0xFD74, a_spr, 'CLS-12')              # combat class graphics
    for site in (0xDF66, 0xDF82):                             # "class + 29" icons
        b.patch(site, b.shared['sprres'], '0641001d', 'CLS-12')


def merc_preload(b, sprite):
    """CLS-11: load the new mercenary sprites on the battle map after the 26 original ones."""
    a_res = b.add(struct.pack(f'>{MERC_LAST - MERC_FIRST + 1}H', *sprite[MERC_FIRST:MERC_LAST + 1]), 'CLS-11')
    L = b.code(f'''
        movem.l d1-d6/a0,-(sp)
        lea     ${a_res:x}.l,a0
        move.w  #$9500,d2
        move.w  #$b500,d5
        move.w  #4,d4
        move.w  #{MERC_LAST - MERC_FIRST},d6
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
        rts''', 'CLS-11')
    b.hook(0xB916, L['start'], '32fcfff732fca000', 'CLS-11')
