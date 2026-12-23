"""Specification 02: items with table-driven properties (ITM-01..ITM-04).  Data: sdd/data/items.toml.

A unit record holds its item number in byte 4.  The original hard-codes the Amulet, Orb, Wand and Cross
effects; each of those places now reads a table, as do two new ones (the bonus an item gives the troops).
"""
import struct
from . import core, russian

N_ITEMS, ENTRIES = 9, 16               # ITM-04: the item window holds 9 items + END; tables are padded to 16
NAMES, AT, DF = 0x2BDBA, 0x2BE5A, 0x2BE6E
NOP2 = bytes.fromhex('4e714e71')


def items():
    d = core.data('items')['item']
    if sorted(int(k) for k in d) != list(range(1, N_ITEMS + 1)):
        raise core.BuildError(f'ITM-04: exactly the items 1..{N_ITEMS}')
    return [d[str(k)] for k in range(1, N_ITEMS + 1)]


def column(key, fmt):
    """a table by item number; 0 = no item"""
    values = [0] + [i[key] for i in items()]
    return struct.pack(f'>{ENTRIES}{fmt}', *values, *[0] * (ENTRIES - len(values)))


def apply(b):
    names = bytearray(b.orig[NAMES:NAMES + 16])                   # entry 0 is never shown
    for i in items():
        names += russian.field(i['name_ru'], 8, 'item') + b'\xff' + b' ' * 7
    a = {k: b.add(column(k, 'h'), 'ITM-01 ' + k) for k in ('at', 'df', 'radius', 'troops_at', 'troops_df')}
    a.update({k: b.add(column(k, 'b'), 'ITM-01 ' + k) for k in ('half_mp', 'range', 'bonus')})
    a_names = b.add(bytes(names), 'ITM-01 names')
    b.shared.update(item_tables=a, item_names=a_names)
    b.repoint([0x135F2], NAMES, a_names, 'ITM-01')
    b.repoint([0xC5A4, 0xDA36, 0xDA94], AT, a['at'], 'ITM-01')
    b.repoint([0xC626, 0xDA3C, 0xDA9A], DF, a['df'], 'ITM-01')

    # command radius: d0 (RAD0) or d5 (RAD5) += radius of the item of unit a1
    radius = lambda label, reg: f'''
{label}:   movem.l d1/a2,-(sp)
        moveq   #0,d1
        move.b  4(a1),d1
        add.w   d1,d1
        lea     ${a['radius']:x}.l,a2
        add.w   (a2,d1.w),{reg}
        movem.l (sp)+,d1/a2
        rts'''
    # the commander's bonus for his troops (class + item), attacking side and defending side
    lead = lambda label, at, df: f'''
{label}:  movem.l d1/a2,-(sp)
        moveq   #0,d1
        move.b  4(a1),d1
        add.w   d1,d1
        lea     ${a['troops_at']:x}.l,a2
        move.w  (a2,d1.w),${at:x}.l
        lea     ${a['troops_df']:x}.l,a2
        move.w  (a2,d1.w),${df:x}.l
        move.w  $78(a0),d1
        add.w   d1,${at:x}.l
        move.w  $7a(a0),d1
        add.w   d1,${df:x}.l
        movem.l (sp)+,d1/a2
        rts'''
    L = b.code(radius('RAD0', 'd0') + radius('RAD5', 'd5') + lead('LEADA', 0xFFFFE3EC, 0xFFFFE3EE)
               + lead('LEADB', 0xFFFFE434, 0xFFFFE436), 'ITM-01')
    jsr = lambda label: bytes.fromhex('4eb9') + struct.pack('>I', L[label])
    for site in (0x9110, 0xDCC2, 0xDD40):                                   # was: Amulet? +5
        b.patch(site, jsr('RAD0') + NOP2, '0c290009000466025a40', 'ITM-01')
    b.patch(0xC326, jsr('RAD5') + NOP2, '0c290009000466025a45', 'ITM-01')
    for site, label, old in ((0xDCD8, 'LEADA', '33e80078ffffe3ec33e8007affffe3ee'),
                             (0xDD56, 'LEADB', '33e80078ffffe43433e8007affffe436')):
        b.patch(site, jsr(label) + NOP2 * 2 + bytes.fromhex('4e71'), old, 'ITM-01')

    # spells cast by unit a0: half MP (d1 = cost), longer range (d1), stronger (d1); d3/d4 are free here
    flag = lambda label, table, act: f'''
{label}:    moveq   #0,d3
        move.b  4(a0),d3
        move.l  a1,-(sp)
        lea     ${table:x}.l,a1
        move.b  (a1,d3.w),d4
        movea.l (sp)+,a1
        {act}
        rts'''
    S = b.code('''
MPH:    moveq   #0,d3
        move.b  4(a0),d3
        move.l  a1,-(sp)''' + f'''
        lea     ${a['half_mp']:x}.l,a1
        tst.b   (a1,d3.w)
        movea.l (sp)+,a1
        beq.w   mph_x
        lsr.w   #1,d1
mph_x:  rts''' + flag('RNG', a['range'], 'ext.w   d4\n        add.w   d4,d1')
               + flag('SPB', a['bonus'], 'ext.w   d4\n        add.w   d4,d1'), 'ITM-01')
    b.shared['item_code'] = dict(L, **S)
    for site, label, old in ((0x1E666, 'MPH', '0c28000800046602e249'),      # was: Orb halves the cost
                             (0x1E686, 'RNG', '0c280006000466025441'),      # was: Wand range +2
                             (0x1E6A6, 'SPB', '0c280007000466025441')):     # was: Cross +2
        b.patch(site, bytes.fromhex('4eb9') + struct.pack('>I', S[label]) + NOP2, old, 'ITM-01')
