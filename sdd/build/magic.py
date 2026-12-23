"""Specification 02: the new spells 17..27 (MAG-01, MAG-03) and the spell damage bug (MAG-04).
Data: sdd/data/spells.toml; who owns which spell is in classes.toml (MAG-05)."""
import struct
from . import core, russian

N_ORIG = 17                             # spell ids of the original; 14..16 have no name of their own
NAMES, MP, RECORDS = 0x2BE82, 0x2BF62, 0x1BF4C
MP_SITES = [0x1064C, 0x1069C, 0x10818, 0x1B752, 0x1B7A0, 0x1B806, 0x1B86C, 0x1CBC4]
ATTACK, HEAL, SLEEP = 0, 2, 4           # categories of the engine's AI


def spells():
    d = {int(k): v for k, v in core.data('spells')['spell'].items()}
    if sorted(d) != list(range(N_ORIG, N_ORIG + len(d))):
        raise core.BuildError('MAG-01: new spells are numbered from 17 without holes')
    return d


def category(base):
    return HEAL if base in (9, 10, 11) else SLEEP if base == 12 else ATTACK


def apply(b):
    new = spells()
    names = bytearray(b.orig[NAMES:NAMES + 16 * 14])
    for k in range(14):
        english = names[16 * k:16 * k + 12].split(b'\xff')[0].decode('latin1').strip()
        if english.strip('\x00'):
            names[16 * k:16 * k + 12] = russian.name(english, 12, 'spell')
    names += (russian.name('Stone Gaze', 12, 'spell') + b'\xff   ') * 3
    mp = bytearray(b.orig[MP:MP + 2 * N_ORIG])
    pointers = [b.u32(RECORDS + 4 * k) for k in range(N_ORIG)]
    for sid in sorted(new):
        s = new[sid]
        names += russian.field(s['name_ru'], 12, 'spell') + b'\xff   '
        mp += struct.pack('>h', s['mp'])
        base = pointers[s['base']]                  # the animation and code of the base spell, new numbers
        rec = bytearray(b.orig[base:base + 14])
        rec[9], rec[10] = s['area'], s['range']
        if 'mask' in s:
            rec[12] = s['mask']
        pointers.append(b.add(bytes(rec), 'MAG-01 record'))
    a_names = b.add(bytes(names), 'MAG-01 names')
    a_mp = b.add(bytes(mp), 'MAG-01 MP')
    a_ptr = b.add(struct.pack(f'>{len(pointers)}I', *pointers), 'MAG-01 records')
    b.shared.update(spell_names=a_names, spell_mp=a_mp, spell_records=a_ptr)
    b.repoint([0x10828], NAMES, a_names, 'MAG-01')
    b.repoint(MP_SITES, MP, a_mp, 'MAG-01')
    b.repoint([0x1BF3E], RECORDS, a_ptr, 'MAG-01')

    # MAG-03: the AI sorts spells by fixed id ranges and ignores ids above 16
    a_cat = b.add(struct.pack(f'>{len(new)}H', *[category(new[k]['base']) for k in sorted(new)]), 'MAG-03')
    L = b.code(f'''
CAT:    cmpi.w  #16,d1                  ; d1 = spell id -> d0 = its category, -1 = none
        beq.w   c_atk
        cmpi.w  #{N_ORIG},d1
        blt.w   c_none
        cmpi.w  #{N_ORIG + len(new) - 1},d1
        bgt.w   c_none
        move.l  a0,-(sp)
        move.w  d1,d0
        subi.w  #{N_ORIG},d0
        add.w   d0,d0
        lea     ${a_cat:x}.l,a0
        move.w  (a0,d0.w),d0
        movea.l (sp)+,a0
        rts
c_atk:  move.w  #{ATTACK},d0
        rts
c_none: move.w  #$ffff,d0
        rts''', 'MAG-03')
    b.shared['spell_category'] = L['CAT']
    b.hook(0x1B9F4, L['CAT'], '0c4100106606303c00004e75303cffff4e75', 'MAG-03', call=False)

    # MAG-04, a bug of the original: a commander killed by a spell marks his group number and nothing ever clears
    # the mark, so a later group with that number takes no spell damage.  The dead commander's troops are off the
    # map before the next cast, so the damage routine does not need the check at all.
    b.patch(0x1C526, bytes.fromhex('4e714e71'), '6600005a', 'MAG-04')
