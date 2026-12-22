"""Only Garett (char 0) may become the High King (2026-12-22, the user's rule).

The class King is shared with Bayard, and the class-change table knows classes, not characters.  The promotion screen
($14E9E..$15390) reads the class of hero $E8B0 from the party table $FF3004 in six places; there a King who is not
Garett is looked up as class ALT, a free entry of the table that holds only the Rune Knight.  His real class stays King.
"""
from asm68k import assemble

KING, ALT = 8, 127
OTHERS = (93, -1)           # what the other Kings may become

SRC = f'''
; d1 = char -> d1 = the class whose change options he gets
OPT1:   move.l  a0,-(sp)
        add.w   d1,d1
        lea     $ff3004.l,a0
        move.w  (a0,d1.w),d1
        cmpi.w  #{KING},d1
        bne.w   o1_x
        tst.w   $ffffe8b0.w
        beq.w   o1_x
        move.w  #{ALT},d1
o1_x:   movea.l (sp)+,a0
        rts
; d1 = char -> d2 = that class, d1 = 2 * char
OPT2:   move.w  d1,-(sp)
        bsr.w   OPT1
        move.w  d1,d2
        move.w  (sp)+,d1
        add.w   d1,d1
        rts
'''
SITES = ((0x14EBA, 'e34932321000', 'OPT1'), (0x14F26, 'e34932321000', 'OPT1'), (0x150E4, 'e34934331000', 'OPT2'),
         (0x1516A, 'd24132321000', 'OPT1'), (0x152FE, 'e34932331000', 'OPT1'), (0x1536C, 'e34932331000', 'OPT1'))


def patch(r):
    a = r.alloc(0x60)
    code, L = assemble(SRC, a)
    assert len(code) <= 0x60, len(code)
    r.put(a, code)
    for site, old, lab in SITES:
        r.patch(site, bytes.fromhex('4eb9') + L[lab].to_bytes(4, 'big'), bytes.fromhex(old), 'only Garett becomes the High King')
