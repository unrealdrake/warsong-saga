"""Data-driven scenario events.

Each scenario keeps the game's own event list format: pairs (condition fn, action fn), -1 terminated.
For new events we emit tiny stubs   pea desc.l / jsr GENERIC / addq.l #4,sp / rts
that call one generic condition routine and one generic action routine (68000 code below).

Condition descriptor: dc.w type, flagbit, p1..p5   (flagbit: bit of $E8D4 that makes it fire once)
  high byte of type: 0, or char+1 = only while that character lives, $80+char+1 = only when he has fallen (gate())
Action descriptor:    list of ops, 0-terminated (see ACT_*)
"""
from asm68k import assemble

# condition types
C_TURN, C_CHAR_DEAD, C_ALL_ENEMIES_DEAD, C_HERO_DEAD, C_HERO_IN_RECT, C_CHAR_IN_RECT, C_ENEMIES_LEFT, C_ENEMY_IN_RECT, C_TURN_GE, C_TURN_ALIVE = range(10)
# action ops
A_END, A_DIALOG, A_REINF, A_WIN, A_LOSE, A_SETCLASS, A_REMOVE_HERO, A_GIVE_ITEM, A_UNPETRIFY, A_REVIVE, A_TRANSFORM, A_BETRAY, A_LOSE_IN, A_SOUND, A_MUSIC, A_CLEAR_GROUP, A_SET_HP = range(17)

GENERIC_SRC = r'''
; ---------------------------------------------------------------- conditions
GCOND:  movem.l d1-d7/a0-a6,-(sp)
        tst.w   $ffffaec8.w          ; a defeat already queued must not be followed by a victory
        bne.w   c_false
        move.l  60(sp),a0
        move.w  2(a0),d7            ; once-flag bit (16+ = bit in $E8DC instead of $E8D4)
        lea     $ffffe8d4.w,a4
        cmpi.w  #16,d7
        blt.w   c_fl
        subi.w  #16,d7
        lea     $ffffe8dc.w,a4
c_fl:   move.w  (a4),d6
        btst    d7,d6
        bne.w   c_false
        moveq   #0,d1
        move.b  (a0),d1             ; gate: a character who must be alive / fallen (2026-12-30)
        beq.w   c_gok
        moveq   #0,d5               ; d5: 1 = he has to be fallen
        bclr    #7,d1
        beq.w   c_g1
        moveq   #1,d5
c_g1:   subq.w  #1,d1
        moveq   #1,d4               ; d4: 1 = fallen
        bsr.w   findchar
        beq.w   c_gp
        btst    #1,2(a3)
        bne.w   c_gc
        moveq   #0,d4
        bra.w   c_gc
c_gp:   cmpi.w  #10,d1              ; a hero who is not on the field: alive if he is in the party
        bcc.w   c_gc
        move.w  d1,d0
        add.w   d0,d0
        lea     $ff3004.l,a1
        tst.w   (a1,d0.w)
        bmi.w   c_gc
        moveq   #0,d4
c_gc:   cmp.w   d4,d5
        bne.w   c_false
c_gok:  moveq   #0,d0
        move.b  1(a0),d0
        cmpi.w  #0,d0
        beq.w   c_turn
        cmpi.w  #1,d0
        beq.w   c_chardead
        cmpi.w  #2,d0
        beq.w   c_alldead
        cmpi.w  #3,d0
        beq.w   c_herodead
        cmpi.w  #4,d0
        beq.w   c_herorect
        cmpi.w  #5,d0
        beq.w   c_charrect
        cmpi.w  #6,d0
        beq.w   c_left
        cmpi.w  #7,d0
        beq.w   c_enrect
        cmpi.w  #8,d0
        beq.w   c_turnge
        cmpi.w  #9,d0
        beq.w   c_turnal
        bra.w   c_false
c_turnal:                           ; turn p1, and character p2 is still alive (a betrayal needs its traitor)
        move.w  $ffffaeb2.w,d0
        cmp.w   4(a0),d0
        bne.w   c_false
        move.w  6(a0),d1
        bsr.w   findchar
        beq.w   c_false
        btst    #1,2(a3)
        bne.w   c_false
        bra.w   c_true
c_turnge:
        move.w  $ffffaeb2.w,d0
        cmp.w   4(a0),d0
        blt.w   c_false
        bra.w   c_true
c_enrect:                           ; any living enemy commander in rect p1..p4
        moveq   #8,d2
er_lp:  bsr.w   grpptr
        beq.w   er_nx
        move.b  2(a3),d0
        andi.b  #6,d0
        bne.w   er_nx
        lea     4(a0),a1
        bsr.w   inrect
        bne.w   c_true
er_nx:  addq.w  #1,d2
        cmpi.w  #16,d2
        blt.w   er_lp
        bra.w   c_false
c_turn: move.w  $ffffaeb2.w,d0
        beq.w   c_false
        cmp.w   4(a0),d0
        bne.w   c_false
        bra.w   c_true
; find group of char p1 among groups 0..15 -> a3 = commander, or false
c_chardead:
        move.w  4(a0),d1
        bsr.w   findchar
        beq.w   c_false
        move.b  2(a3),d0
        andi.b  #6,d0
        beq.w   c_false
        bra.w   c_true
c_alldead:                          ; p1: earliest turn, p2: exclusive upper limit (zero = unlimited)
        move.w  $ffffaeb2.w,d0
        cmp.w   4(a0),d0
        blt.w   c_false
        tst.w   6(a0)
        beq.w   ad_scan
        cmp.w   6(a0),d0
        bge.w   c_false
ad_scan: moveq  #8,d2
        moveq   #0,d3               ; seen any
ad_lp:  bsr.w   grpptr
        beq.w   ad_nx
        moveq   #1,d3
        move.b  2(a3),d0
        andi.b  #6,d0
        beq.w   c_false             ; somebody alive
ad_nx:  addq.w  #1,d2
        cmpi.w  #16,d2
        blt.w   ad_lp
        tst.w   d3
        beq.w   c_false
        bra.w   c_true
c_left: moveq   #8,d2
        moveq   #0,d3
lf_lp:  bsr.w   grpptr
        beq.w   lf_nx
        move.b  2(a3),d0
        andi.b  #6,d0
        bne.w   lf_nx
        addq.w  #1,d3
lf_nx:  addq.w  #1,d2
        cmpi.w  #16,d2
        blt.w   lf_lp
        cmp.w   4(a0),d3
        bgt.w   c_false
        bra.w   c_true
c_herodead:
        move.w  4(a0),d1
        move.w  d1,d2
        lsl.w   #2,d1
        lea     $ff311a.l,a1
        move.l  (a1,d1.w),d0
        beq.w   c_false
        movea.l d0,a3
        cmp.b   1(a3),d2            ; stale pointer from another battle?
        bne.w   c_false
        btst    #1,2(a3)            ; dead
        bne.w   hd_yes
        tst.w   d2                  ; turned to stone (bit 2) counts only for Garett, as in the original ($176DE)
        bne.w   c_false
        btst    #2,2(a3)
        beq.w   c_false
hd_yes:
        move.b  9(a3),$ffffe8df.w
        bra.w   c_true
c_herorect:                         ; any living hero (not guest) commander in rect p1..p4
        moveq   #0,d2
hr_lp:  bsr.w   grpptr
        beq.w   hr_nx
        move.b  2(a3),d0
        andi.b  #$86,d0             ; dead/retreated or guest
        bne.w   hr_nx
        lea     4(a0),a1
        bsr.w   inrect
        bne.w   c_true
hr_nx:  addq.w  #1,d2
        cmpi.w  #8,d2
        blt.w   hr_lp
        bra.w   c_false
c_charrect:
        move.w  4(a0),d1
        bsr.w   findchar
        beq.w   c_false
        move.b  2(a3),d0
        andi.b  #6,d0
        bne.w   c_false
        lea     6(a0),a1
        bsr.w   inrect
        bne.w   c_true
        bra.w   c_false
c_true: bset    d7,d6
        move.w  d6,(a4)
        moveq   #1,d0
        bra.w   c_out
c_false:
        moveq   #0,d0
c_out:  movem.l (sp)+,d1-d7/a0-a6
        rts
; d2 = group -> a3 = commander ptr (Z set if none)
grpptr: move.w  d2,d0
        lsl.w   #6,d0
        lea     $ff517c.l,a3
        move.l  (a3,d0.w),d0
        movea.l d0,a3
        tst.l   d0
        rts
; d1 = char -> a3 commander of the group showing that char (Z set if none)
findchar:
        moveq   #8,d2
fc_lp:  move.w  d2,d0
        lsl.w   #2,d0
        lea     $ff30da.l,a1
        cmp.w   (a1,d0.w),d1
        bne.w   fc_nx
        bsr.w   grpptr
        bne.w   fc_ok
fc_nx:  addq.w  #1,d2
        andi.w  #15,d2
        cmpi.w  #8,d2
        bne.w   fc_lp
        moveq   #0,d0
        rts
fc_ok:  moveq   #1,d0
        rts
; a3 unit, a1 -> x0,y0,x1,y1 words ; NZ if inside
inrect: moveq   #0,d0
        move.b  $b(a3),d0
        cmp.w   (a1),d0
        blt.w   ir_no
        cmp.w   4(a1),d0
        bgt.w   ir_no
        move.b  $c(a3),d0
        cmp.w   2(a1),d0
        blt.w   ir_no
        cmp.w   6(a1),d0
        bgt.w   ir_no
        moveq   #1,d0
        rts
ir_no:  moveq   #0,d0
        rts
; ---------------------------------------------------------------- actions
GACT:   movem.l d1-d7/a0-a6,-(sp)
        move.l  60(sp),a0
        clr.w   $ffffe8d6.w
        moveq   #0,d5
        moveq   #0,d4
a_lp:   move.w  (a0)+,d0
        beq.w   a_done
        cmpi.w  #1,d0
        bne.w   a_2
        move.l  (a0)+,d5
        bra.w   a_lp
a_2:    cmpi.w  #2,d0
        bne.w   a_3
        move.w  (a0)+,$ffffe8aa.w
        movem.l d4-d5/a0,-(sp)
        jsr     $14448.l
        movem.l (sp)+,d4-d5/a0
        bra.w   a_lp
a_3:    cmpi.w  #3,d0
        bne.w   a_4
        moveq   #3,d4
        bra.w   a_lp
a_4:    cmpi.w  #4,d0
        bne.w   a_5
        moveq   #4,d4
        bra.w   a_lp
a_5:    cmpi.w  #5,d0
        bne.w   a_6
        move.w  (a0)+,d1
        add.w   d1,d1
        lea     $ff3004.l,a1
        move.w  (a0)+,(a1,d1.w)
        bra.w   a_lp
a_6:    cmpi.w  #6,d0
        bne.w   a_7
        move.w  (a0)+,d1
        move.w  d1,d3
        move.w  d1,d2
        add.w   d2,d2
        lea     $ff3004.l,a1
        move.w  #$ffff,(a1,d2.w)
        lsl.w   #2,d1
        lea     $ff311a.l,a1
        move.l  (a1,d1.w),d2
        beq.w   a_lp
        movea.l d2,a1
        cmp.b   1(a1),d3
        bne.w   a_lp
        move.b  #$4c,1(a1)
        bset    #1,2(a1)
        bra.w   a_lp
a_7:    cmpi.w  #7,d0
        bne.w   a_8
        move.w  (a0)+,d1
        or.w    d1,$ff3156.l
        bra.w   a_lp
a_8:    cmpi.w  #8,d0               ; the mirror: cure stone on every player unit, immunity afterwards
        bne.w   a_9
        lea     $ff517c.l,a1
        move.w  #127,d2
up_lp:  move.l  (a1)+,d1
        beq.w   up_nx
        movea.l d1,a2
        bclr    #2,2(a2)
up_nx:  dbra    d2,up_lp
        move.w  #1,$ffffe8e0.w
        bra.w   a_lp
a_9:    cmpi.w  #9,d0               ; necromancy: fallen soldiers of living enemy commanders rise where they fell
        bne.w   a_10
        movem.l d4-d5/a0,-(sp)
        moveq   #8,d3
rv_g:   move.w  d3,d0
        lsl.w   #6,d0
        lea     $ff517c.l,a1
        adda.w  d0,a1
        move.l  (a1),d0
        beq.w   rv_ng
        movea.l d0,a2
        btst    #1,2(a2)
        bne.w   rv_ng
        moveq   #1,d4
rv_s:   move.w  d4,d0
        lsl.w   #2,d0
        move.l  (a1,d0.w),d0
        beq.w   rv_ns
        movea.l d0,a2
        btst    #1,2(a2)
        beq.w   rv_ns
        moveq   #0,d1
        moveq   #0,d2
        move.b  $b(a2),d1
        move.b  $c(a2),d2
        movem.l d3-d4/a1-a2,-(sp)
        jsr     $b550.l
        movem.l (sp)+,d3-d4/a1-a2
        tst.w   d0
        bne.w   rv_ns
        bclr    #1,2(a2)
        move.b  #10,3(a2)
        movem.l d1-d4/a0-a2,-(sp)
        jsr     $b600.l
        movem.l (sp)+,d1-d4/a0-a2
rv_ns:  addq.w  #1,d4
        cmpi.w  #16,d4
        blt.w   rv_s
rv_ng:  addq.w  #1,d3
        cmpi.w  #16,d3
        blt.w   rv_g
        movem.l (sp)+,d4-d5/a0
        bra.w   a_lp
a_10:   cmpi.w  #10,d0              ; transformation: every unit of class p1 becomes class p2 (B10: wounds stay)
        bne.w   a_11
        move.w  (a0)+,d1
        move.w  (a0)+,d2
        lea     $ff517c.l,a1
        move.w  #255,d3
tf_lp:  move.l  (a1)+,d0
        beq.w   tf_nx
        movea.l d0,a2
        cmp.b   (a2),d1
        bne.w   tf_nx
        move.b  d2,(a2)
tf_nx:  dbra    d3,tf_lp
        movem.l d4-d5/a0,-(sp)
        jsr     $b876.l
        movem.l (sp)+,d4-d5/a0
        bra.w   a_lp
a_11:   cmpi.w  #11,d0              ; betrayal: the allied group of character p1 joins the enemy where it stands
        bne.w   a_12
        move.w  (a0)+,d1
        movem.l d4-d5/a0,-(sp)
        moveq   #0,d2
bt_f:   move.w  d2,d0
        lsl.w   #2,d0
        lea     $ff30da.l,a1
        cmp.w   (a1,d0.w),d1
        bne.w   bt_nf
        bsr.w   grpptr
        beq.w   bt_nf
        btst    #1,2(a3)
        beq.w   bt_ok
bt_nf:  addq.w  #1,d2
        cmpi.w  #8,d2
        blt.w   bt_f
        bra.w   bt_x
bt_ok:  move.w  $ff316a.l,d3        ; the new enemy group goes after the existing ones
        cmpi.w  #8,d3
        bcc.w   bt_x
        addq.w  #8,d3
        lea     $ff30da.l,a1        ; character / gender of the group
        move.w  d2,d0
        lsl.w   #2,d0
        move.l  (a1,d0.w),d6
        move.w  #$ffff,(a1,d0.w)
        move.w  d3,d0
        lsl.w   #2,d0
        move.l  d6,(a1,d0.w)
        move.w  d3,d0
        add.w   d0,d0
        lea     $ff5e7c.l,a1        ; enemy side
        move.w  #2,(a1,d0.w)
        lea     $ff517c.l,a2
        move.w  d2,d0
        lsl.w   #6,d0
        adda.w  d0,a2
        lea     $ff517c.l,a4
        move.w  d3,d0
        lsl.w   #6,d0
        adda.w  d0,a4
        moveq   #0,d4
        moveq   #0,d7
bt_lp:  move.l  (a2),d0
        clr.l   (a2)+
        move.l  d0,(a4)+
        beq.w   bt_n
        movea.l d0,a1
        move.b  d3,9(a1)
        bclr    #7,2(a1)
        bclr    #4,2(a1)
        btst    #1,2(a1)
        bne.w   bt_n
        addq.w  #1,d7
        movem.l d1-d4/a0-a4,-(sp)
        moveq   #0,d1
        moveq   #0,d2
        move.b  $b(a1),d1
        move.b  $c(a1),d2
        jsr     $b600.l
        movem.l (sp)+,d1-d4/a0-a4
bt_n:   addq.w  #1,d4
        cmpi.w  #16,d4
        blt.w   bt_lp
        lea     $ff316a.l,a1
        addq.w  #1,(a1)
        move.w  d3,d0
        subq.w  #7,d0
        add.w   d0,d0
        move.w  d7,(a1,d0.w)
        lea     $ff5e9c.l,a1        ; living units of the new group
        move.w  d3,d0
        add.w   d0,d0
        move.w  d7,(a1,d0.w)
        jsr     $b876.l
bt_x:   movem.l (sp)+,d4-d5/a0
        bra.w   a_lp
a_12:   cmpi.w  #12,d0              ; defeat, but only in the scenarios of a 48-bit mask (p1..p3, bit = scenario-1)
        bne.w   a_13
        move.w  $ffffaeac.w,d1
        move.w  d1,d2
        lsr.w   #4,d2
        add.w   d2,d2
        move.w  (a0,d2.w),d0
        adda.w  #6,a0
        andi.w  #15,d1
        btst    d1,d0
        beq.w   a_lp
        moveq   #4,d4
        bra.w   a_lp
a_13:   cmpi.w  #13,d0              ; a sound effect p1 (mechanics: SFX)
        bne.w   a_14
        move.w  (a0)+,d0
        bsr.w   SNDJ
        bra.w   a_lp
a_14:   cmpi.w  #14,d0              ; music track p1 until the next phase (mechanics: MUS)
        bne.w   a_15
        move.w  (a0)+,d0
        bsr.w   MUSJ
        bra.w   a_lp
a_15:   cmpi.w  #15,d0              ; clear every unit of a char's player group after the commander falls
        bne.w   a_16
        move.w  (a0)+,d1
        moveq   #0,d2
cl_lp:  move.w  d2,d0
        lsl.w   #2,d0
        lea     $ff30da.l,a1
        cmp.w   (a1,d0.w),d1
        bne.w   cl_nx
        move.w  d2,d0
        lsl.w   #6,d0
        lea     $ff517c.l,a1
        adda.w  d0,a1
        moveq   #15,d3
cl_s:   move.l  (a1)+,d0
        beq.w   cl_sn
        movea.l d0,a2
        bset    #1,2(a2)
cl_sn:  dbra    d3,cl_s
cl_nx:  addq.w  #1,d2
        cmpi.w  #8,d2
        blt.w   cl_lp
        bra.w   a_lp
a_16:   cmpi.w  #16,d0              ; set a living enemy commander's HP (boss phases)
        bne.w   a_done
        move.l  d5,-(sp)            ; d5 holds the dialog to show at the end (2026-12-18: a lone sethp clobbered it)
        move.w  (a0)+,d1
        move.w  (a0)+,d5
        bsr.w   findchar
        beq.w   a16_x
        move.b  d5,3(a3)
a16_x:  move.l  (sp)+,d5
        bra.w   a_lp
a_done: cmpi.w  #3,d4
        bne.w   a_dl
        move.l  #$179da,d0
        jsr     $485e.l
        bra.w   a_dd
a_dl:   cmpi.w  #4,d4
        bne.w   a_dd
        move.w  #1,$ffffe8da.w
        addq.w  #1,$ffffaec8.w
        move.l  #$18c8a,d0
        jsr     $485e.l
a_dd:   tst.l   d5
        beq.w   a_out
        move.l  d5,$ffffe8ce.w
        move.l  #$15456,d0
        jsr     $485e.l
a_out:  movem.l (sp)+,d1-d7/a0-a6
        rts
SNDJ:   jmp     $0.l                ; -> SFX / MUS, set by mechanics (set_sound)
MUSJ:   jmp     $0.l
'''


def gate(char, fallen):
    """to be added to a condition type: it holds only while `char` lives / only when he has fallen"""
    assert 0 <= char < 127
    return (char + 1 | (0x80 if fallen else 0)) << 8


class EventBuilder:
    def __init__(self, rom):
        self.rom = rom
        SIZE = 0x900
        a = rom.alloc(SIZE)
        code, self.labels = assemble(GENERIC_SRC, a)
        assert len(code) <= SIZE, len(code)
        rom.put(a, code)
        self.gcond, self.gact = self.labels['GCOND'], self.labels['GACT']

    def set_sound(self, sfx, mus):
        for lab, a in (('SNDJ', sfx), ('MUSJ', mus)):
            assert self.rom.u16(self.labels[lab]) == 0x4EF9
            self.rom.w32(self.labels[lab] + 2, a)

    def stub(self, target, desc_addr):
        a = self.rom.alloc(16)          # pea.l 6 + jsr.l 6 + addq 2 + rts 2
        code, _ = assemble(f'pea ${desc_addr:x}.l\n jsr ${target:x}.l\n addq.l #4,sp\n rts', a)
        assert len(code) == 16
        self.rom.put(a, code)
        return a

    def cond(self, ctype, bit, *p):
        p = list(p) + [0] * (5 - len(p))
        d = b''.join(v.to_bytes(2, 'big', signed=v < 0) for v in [ctype, bit] + p)
        return self.stub(self.gcond, self.rom.add(d))

    def action(self, ops):
        """ops: list like [('dialog', addr), ('reinf', g), ('win',), ('lose',), ('setclass', ch, cls), ('sethp', ch, hp), ('remove', ch), ('item', mask)]"""
        d = bytearray()
        for op in ops:
            k = op[0]
            if k == 'dialog': d += A_DIALOG.to_bytes(2, 'big') + op[1].to_bytes(4, 'big')
            elif k == 'reinf': d += A_REINF.to_bytes(2, 'big') + op[1].to_bytes(2, 'big')
            elif k == 'win': d += A_WIN.to_bytes(2, 'big')
            elif k == 'lose': d += A_LOSE.to_bytes(2, 'big')
            elif k == 'setclass': d += A_SETCLASS.to_bytes(2, 'big') + op[1].to_bytes(2, 'big') + (op[2] & 0xFFFF).to_bytes(2, 'big')
            elif k == 'remove': d += A_REMOVE_HERO.to_bytes(2, 'big') + op[1].to_bytes(2, 'big')
            elif k == 'item': d += A_GIVE_ITEM.to_bytes(2, 'big') + op[1].to_bytes(2, 'big')
            elif k == 'unpetrify': d += A_UNPETRIFY.to_bytes(2, 'big')
            elif k == 'revive': d += A_REVIVE.to_bytes(2, 'big')
            elif k == 'transform': d += A_TRANSFORM.to_bytes(2, 'big') + op[1].to_bytes(2, 'big') + op[2].to_bytes(2, 'big')
            elif k == 'betray': d += A_BETRAY.to_bytes(2, 'big') + op[1].to_bytes(2, 'big')
            elif k == 'sound': d += A_SOUND.to_bytes(2, 'big') + op[1].to_bytes(2, 'big')     # ('sound', sfx $21..)
            elif k == 'music': d += A_MUSIC.to_bytes(2, 'big') + op[1].to_bytes(2, 'big')     # ('music', track 1..$10)
            elif k == 'clear': d += A_CLEAR_GROUP.to_bytes(2, 'big') + op[1].to_bytes(2, 'big')
            elif k == 'sethp': d += A_SET_HP.to_bytes(2, 'big') + op[1].to_bytes(2, 'big') + op[2].to_bytes(2, 'big')
            elif k == 'losein':          # ('losein', set of scenario numbers 1..48)
                m = sum(1 << (n - 1) for n in op[1])
                d += A_LOSE_IN.to_bytes(2, 'big') + b''.join(((m >> (16 * w)) & 0xFFFF).to_bytes(2, 'big') for w in range(3))
            else: raise ValueError(op)
        d += b'\0\0'
        return self.stub(self.gact, self.rom.add(bytes(d)))


# ---------------------------------------------------------------- engine patches for the story
# speaker codes of dialogue scripts (runner $15456), in addition to the original ones:
#   0x100+char   portrait of `char`, but the line is skipped when the character is dead in this battle, or is a
#                hero (0..9) neither on the field nor in the party (fallen, gone), or a non-hero not on the field
#   0x150+char   Garett speaks (group 0), but only under the same condition for `char` (a reply to that character)
SPK_PRESENT, SPK_GARETT_IF = 0x100, 0x150
ENGINE_SRC = r'''
SPK:    cmpi.w  #$1f4,d4            ; the replaced code: $1F4 = the hero who has just fallen
        bne.w   sp_1
        move.w  $ffffe8de.l,d4
        jmp     $1552c.l
sp_1:   cmpi.w  #$100,d4
        bcs.w   sp_o
        cmpi.w  #$1a0,d4
        bcc.w   sp_o
        movem.l d0-d3/a0,-(sp)
        move.w  d4,d3               ; d3: the code, d4: the character
        andi.w  #$ff,d4
        cmpi.w  #$150,d3
        bcs.w   sp_2
        subi.w  #$50,d4
sp_2:   moveq   #0,d2
        moveq   #0,d1               ; d1: a dead group shows the character
sp_g:   move.w  d2,d0
        lsl.w   #2,d0
        lea     $ff30da.l,a0
        cmp.w   (a0,d0.w),d4
        bne.w   sp_gn
        move.w  d2,d0
        lsl.w   #6,d0
        lea     $ff517c.l,a0
        move.l  (a0,d0.w),d0
        beq.w   sp_gn
        movea.l d0,a0
        btst    #1,2(a0)
        beq.w   sp_yes
        moveq   #1,d1
sp_gn:  addq.w  #1,d2
        cmpi.w  #16,d2
        blt.w   sp_g
        tst.w   d1
        bne.w   sp_no
        cmpi.w  #10,d4              ; a hero not on the field still talks from the party
        bcc.w   sp_no
        move.w  d4,d0
        add.w   d0,d0
        lea     $ff3004.l,a0
        cmpi.w  #$ffff,(a0,d0.w)
        beq.w   sp_no
sp_yes: cmpi.w  #$150,d3
        bcc.w   sp_gar
        movem.l (sp)+,d0-d3/a0
        move.w  d4,$ffffe8cc.l      ; portrait path of the original ($154D8)
        move.l  a1,$ffffe8ba.l
        jmp     $15620.l
sp_gar: movem.l (sp)+,d0-d3/a0
        moveq   #0,d4
        jmp     $1552c.l
sp_no:  movem.l (sp)+,d0-d3/a0
        jmp     $15578.l            ; skip the line
sp_o:   jmp     $154c6.l
; battle start ($7896): the event flags, and the petrification immunity of the mirror (S13) too
SCLR:   clr.w   $ffffe8d4.w
        clr.w   $ffffe8dc.w
        clr.w   $ffffe8e0.w
        rts
; after a victory ($1971A, hero joining table): class $FFFE = keep the hero out of the party for the next
; scenario, where he fights as a story guest; his class is parked in byte 0 of $FF309E[char] (bit 7 = valid)
JOIN:   lea     $ff3004.l,a2
        move.w  (a1,d1.w),d2
        beq.w   jn_x
        move.w  2(a1,d1.w),d3
        add.w   d2,d2
        cmpi.w  #$fffe,d3
        beq.w   jn_res
        bsr.w   KEEP
jn_x:   rts
jn_res: move.w  (a2,d2.w),d3
        bmi.w   jn_x
        move.w  #$ffff,(a2,d2.w)
        lea     $ff309e.l,a2
        add.w   d2,d2
        ori.w   #$80,d3
        move.b  d3,(a2,d2.w)
        rts
; the original's own joining after scenario 6 ($19732): Calais as a Warlock (25), Tiberon as class 21
JOIN6:  lea     $ff3004.l,a2
        moveq   #4,d2
        moveq   #25,d3
        bsr.w   KEEP
        moveq   #10,d2
        moveq   #21,d3
        bsr.w   KEEP
        rts
; give party member d2/2 (a2: party table) the class d3, but keep the class change he earned while he fought
; as an ally ($d422: the pointer to the class change table)
KEEP:   movem.l d0/d4/a3,-(sp)
        move.w  (a2,d2.w),d0
        ble.w   kp_w
        movea.l $d422.l,a3
        move.w  d3,d4
        lsl.w   #2,d4
        cmp.w   (a3,d4.w),d0
        beq.w   kp_x
        cmp.w   2(a3,d4.w),d0
        beq.w   kp_x
kp_w:   move.w  d3,(a2,d2.w)
kp_x:   movem.l (sp)+,d0/d4/a3
        rts
; battle start, allied commanders ($1493C, d1 = 2*char): a parked hero comes back with his own class
ALLY:   move.w  2(a1),d5
        cmpi.w  #20,d1
        bcc.w   al_w
        movem.l d0/a0,-(sp)
        lea     $ff309e.l,a0
        move.w  d1,d0
        add.w   d0,d0
        move.b  (a0,d0.w),d0
        bpl.w   al_n
        andi.w  #$7f,d0
        move.w  d0,d5
al_n:   movem.l (sp)+,d0/a0
al_w:   move.w  d5,(a6,d1.w)
        rts
'''


def patch_engine(rom):
    a = rom.alloc(0x200)
    code, L = assemble(ENGINE_SRC, a)
    assert len(code) <= 0x200, len(code)
    rom.put(a, code)
    jmp = lambda lab: bytes.fromhex('4ef9') + L[lab].to_bytes(4, 'big')
    jsr = lambda lab: bytes.fromhex('4eb9') + L[lab].to_bytes(4, 'big')
    rom.patch(0x154B8, jmp('SPK') + bytes.fromhex('4e71') * 4, bytes.fromhex('0c4401f466083839ffffe8de6066'),
              'dialogue: speaker codes that check the character is present')
    rom.patch(0x7896, jsr('SCLR') + bytes.fromhex('4e71'), bytes.fromhex('4278e8d44278e8dc'),
              'battle start: clear the petrification immunity')
    rom.patch(0x1971A, jmp('JOIN') + bytes.fromhex('4e71') * 8, bytes.fromhex('45f900ff300434311000670a36311002e34a35832000'),
              'after victory: park a hero for a guest appearance')
    rom.patch(0x19732, jmp('JOIN6') + bytes.fromhex('4e71') * 7, bytes.fromhex('45f900ff3004357c00190004357c0015000a4e75'),
              'after scenario 6: Calais and Tiberon join, a class change earned as an ally stays')
    rom.patch(0x1493C, jsr('ALLY') + bytes.fromhex('4e71'), bytes.fromhex('3a2900023d851000'),
              'allied commanders: parked hero keeps his class')
    return L
