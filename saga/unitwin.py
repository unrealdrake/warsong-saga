"""The unit window shows the unit under the cursor.

2026-12-26 (user: which stats must the Death Knight of S27 have?): the window (state $FEAE) reads the class by
character from the party table $FF3004.  The game writes that table for the player's heroes only; the entries of
enemies and allies stay at the classes of the original game, so Hadrian the Death Knight (AT 36 DF 30) was shown as a
Knight (31/19) with the Knight's aura, and Baldarov the Death Knight as the hero he had been.  The bottom panel and the
battles read the unit record and were right.  Now the window remembers the record ($FED6) and every class lookup of
the windows takes that commander first, the table (hiring, promotion) second.
"""
from asm68k import assemble

WREC, WSCN = 0xFF0EBC, 0xFF0EC0           # record of the commander whose window is open; the scenario it belongs to
# d0 = the record if it is the commander of character {reg}, else 0 (Z)
WVAL = '''        move.l  ${rec:x}.l,d0
        beq.w   {out}
        move.w  $ffffaeac.w,d0
        cmp.w   ${scn:x}.l,d0
        bne.w   {out}
        move.l  ${rec:x}.l,d0
        movea.l d0,a0
        cmp.b   1(a0),{reg}
        bne.w   {out}
'''


def wval(reg, out): return WVAL.format(reg=reg, out=out, rec=WREC, scn=WSCN)


def apply(b):
    r = b.rom
    code, _ = assemble(f'''
; a0 = record of the unit under the cursor
        move.b  1(a0),$ffffe78b.l        ; original instruction
        clr.l   ${WREC:x}.l
        tst.b   $a(a0)
        bne.w   pt_x                     ; a soldier: no window
        move.l  a0,${WREC:x}.l
        move.w  $ffffaeac.w,${WSCN:x}.l
pt_x:   rts
''', 0)
    a = r.add(code)
    r.patch(0xFED6, bytes.fromhex('4eb9') + a.to_bytes(4, 'big') + bytes.fromhex('4e71'), bytes.fromhex('13e80001ffffe78b'),
            'unit window: remember the commander under the cursor')
    code, L = assemble(f'''
; character d1 -> his class (a1 = the table, as after the replaced instructions)
CLS:    movem.l d0/a0,-(sp)
{wval('d1', 'cl_t')}        moveq   #0,d1
        move.b  (a0),d1
        bra.w   cl_x
cl_t:   lea     $ff3004.l,a0
        add.w   d1,d1
        move.w  0(a0,d1.w),d1
cl_x:   movem.l (sp)+,d0/a0
        lea     $ff3004.l,a1
        rts
; the same for d7
CLS7:   move.w  d1,-(sp)
        move.w  d7,d1
        bsr.w   CLS
        move.w  d1,d7
        move.w  (sp)+,d1
        rts''', 0)
    a = r.add(code)
    b.CLS = a + L['CLS']
    for sites, old, name in (((0x122C8, 0x12610, 0x126BA, 0x12752, 0x12860, 0x1294A), '43f900ff3004e34932311000', 'CLS'),
                             ((0x1231E, 0x12646, 0x126E6, 0x127AA), '43f900ff3004e34f3e317000', 'CLS7')):
        for site in sites:
            r.patch(site, bytes.fromhex('4eb9') + (a + L[name]).to_bytes(4, 'big') + bytes.fromhex('4e71') * 3,
                    bytes.fromhex(old), 'unit window: class of the unit under the cursor')


def stats(b):
    """2026-12-26 (the user: the Lich shows 33 / 33 and fights with 35-36): AT and DF of the bottom panel and of the
    unit window are the ones the battle starts from: class + item + the hidden bonuses (veteran.py, VADD)"""
    r = b.rom
    code, L = assemble(f'''
; the panel: d0 = item * 2, d2 = class value -> d2 with the item and the bonus of group $FFE384
P_AT:   lea     ${b.ITEM_T['at']:x}.l,a3
        add.w   0(a3,d0.w),d2
        move.l  d0,-(sp)
        move.w  $ffffe384.l,d0
        bsr.w   HID
        add.w   (a3),d2
        move.l  (sp)+,d0
        rts
P_DF:   lea     ${b.ITEM_T['df']:x}.l,a3
        add.w   0(a3,d0.w),d2
        move.l  d0,-(sp)
        move.w  $ffffe384.l,d0
        bsr.w   HID
        add.w   2(a3),d2
        move.l  (sp)+,d0
        rts
; d0 = group -> a3 = its hidden (AT, DF) in scratch memory
HID:    move.l  a1,-(sp)
        lea     $ff0eb4.l,a1
        clr.l   (a1)
        jsr     ${b.VADD:x}.l
        movea.l a1,a3
        movea.l (sp)+,a1
        rts
; the unit window ($1280E: the character on the stack at 8(sp), $128FE: at 20(sp)): d1 = class value -> BCD
W1_AT:  move.w  10(sp),$ff0eb8.l
        bra.w   W_AT
W2_AT:  move.w  22(sp),$ff0eb8.l
W_AT:   movem.l d0/a0/a3,-(sp)
        bsr.w   WHO
        beq.w   wa_x
        lea     ${b.ITEM_T['at']:x}.l,a0
        add.w   0(a0,d0.w),d1
        move.w  $ff0eb8.l,d0
        bsr.w   HID
        add.w   (a3),d1
wa_x:   movem.l (sp)+,d0/a0/a3
        jmp     $6672.l
W1_DF:  move.w  10(sp),$ff0eb8.l
        bra.w   W_DF
W2_DF:  move.w  22(sp),$ff0eb8.l
W_DF:   movem.l d0/a0/a3,-(sp)
        bsr.w   WHO
        beq.w   wd_x
        lea     ${b.ITEM_T['df']:x}.l,a0
        add.w   0(a0,d0.w),d1
        move.w  $ff0eb8.l,d0
        bsr.w   HID
        add.w   2(a3),d1
wd_x:   movem.l (sp)+,d0/a0/a3
        jmp     $6672.l
; character $FF0EB8 -> Z: no such commander; else $FF0EB8 = his group, d0 = his item * 2
WHO:    movem.l d1-d2/a0-a1,-(sp)
        lea     $ff517c.l,a1
        move.w  $ff0eb8.l,d2
        moveq   #0,d1
{wval('d2', 'wh_l')}        move.b  9(a0),d1
        bra.w   wh_f
wh_l:   move.l  (a1),d0
        beq.w   wh_n
        movea.l d0,a0
        cmp.b   1(a0),d2
        beq.w   wh_f
wh_n:   lea     64(a1),a1
        addq.w  #1,d1
        cmpi.w  #16,d1
        bcs.w   wh_l
        moveq   #0,d1                   ; Z
        bra.w   wh_x
wh_f:   move.w  d1,$ff0eb8.l
        moveq   #0,d0
        move.b  4(a0),d0
        add.w   d0,d0
        moveq   #1,d1
wh_x:   movem.l (sp)+,d1-d2/a0-a1
        rts''', 0)
    a = r.add(code)
    jsr = lambda n: bytes.fromhex('4eb9') + (a + L[n]).to_bytes(4, 'big')
    nop = bytes.fromhex('4e71')
    r.patch(0xC5A2, jsr('P_AT') + nop * 2, bytes.fromhex('47f90002be5ad4730000'), 'panel: AT with the hidden bonus')
    r.patch(0xC624, jsr('P_DF') + nop * 2, bytes.fromhex('47f90002be6ed4730000'), 'panel: DF with the hidden bonus')
    for site, n in ((0x1287A, 'W1_AT'), (0x1289C, 'W1_DF'), (0x12964, 'W2_AT'), (0x12986, 'W2_DF')):
        r.patch(site, jsr(n), bytes.fromhex('4eb900006672'), 'unit window: AT / DF as in battle')
