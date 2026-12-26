"""The unit window shows the real class of an enemy or an ally.

2026-12-26 (user: which stats must the Death Knight of S27 have?): the window (state $FEAE) reads the class by
character from the party table $FF3004.  The game writes that table for the player's heroes only; the entries of
enemies and allies stay at the classes of the original game, so Hadrian the Death Knight (AT 36, DF 30) was shown as a
Knight (31/19) with the Knight's aura.  The bottom panel and the battles read the unit record and were right.
When the window opens, the class of the unit under the cursor is copied into the table (heroes keep their entries).
"""
from asm68k import assemble

HEROES, TABLE = 10, 77                    # characters 0..9 keep their own entries; the table has 77 words (saved too)


def apply(b):
    r = b.rom
    code, _ = assemble(f'''
; a0 = record of the unit under the cursor
        move.b  1(a0),$ffffe78b.l        ; original instruction
        tst.b   $a(a0)
        bne.w   pt_x                     ; a soldier: no character
        movem.l d0-d1/a1,-(sp)
        moveq   #0,d0
        move.b  1(a0),d0
        cmpi.w  #{HEROES},d0
        bcs.w   pt_e
        cmpi.w  #{TABLE},d0
        bcc.w   pt_e
        add.w   d0,d0
        lea     $ff3004.l,a1
        moveq   #0,d1
        move.b  (a0),d1
        move.w  d1,0(a1,d0.w)
pt_e:   movem.l (sp)+,d0-d1/a1
pt_x:   rts
''', 0)
    a = r.add(code)
    r.patch(0xFED6, bytes.fromhex('4eb9') + a.to_bytes(4, 'big') + bytes.fromhex('4e71'), r.orig[0xFED6:0xFEDE],
            'unit window: class of the unit, not of the original character')
    assert r.orig[0xFED6:0xFEDE] == bytes.fromhex('13e80001ffffe78b')
