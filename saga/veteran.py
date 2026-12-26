"""Veterans of Part II (2026-12-18 balance pass, docs/balance.md).

Every unit of the enemy side (group side word $FF5E7C[g] >= 2) gets VET[scenario] = (+AT, +DF) in battle, on top
of its class, item, commander and vs-type bonuses.  It is how the enemy keeps up with a party at the last tier
when the engine is already at its ceiling (8 groups x 8 troops x level 9): the rank and file grow, the bosses grow
by their classes and HP (content.NEW_CLASSES, story2.BOSS_HP).

Engine sites (battle set-up $D8A4): side A base AT/DF $FFE3BE/$FFE3C0 (group $FFE3E0), side B $FFE406/$FFE408
(group $FFE428), both after the item bonus:
  $DA54  move.w $FFE422,d1          (6 bytes)  -> jsr VETA
  $DAB2  move.w $FFE3C4,d0 / bne    (6 bytes)  -> jsr VETB (sets the flags for the bne)
A boss (story2.BOSS_STAT) and every unit of his group also get his own (+AT, +DF) while he lives (2026-12-25);
so does every other enemy commander of Part II, with a smaller one (b.GENERALS, campaign.py).

2026-12-26: the unit window and the bottom panel show AT / DF with all of it (unitwin.stats).
"""
import struct
from asm68k import assemble

# (AT, DF) by scenario 1..40
VET = [(0, 0)] * 20 + [(1, 0)] * 5 + [(1, 1)] * 5 + [(2, 1)] * 5 + [(3, 2)] * 5


def bonus(n):
    """the veterancy of scenario n (1..40)"""
    return VET[n - 1]


def apply(b):
    r = b.rom
    assert len(VET) == 40
    tab = b''.join(struct.pack('>hh', a, d) for a, d in VET) + bytes(4 * 8)
    a_tab = r.add(tab)
    import story2
    boss = b''.join(struct.pack('>hhhh', n - 1, c, a, d) for (n, c), (a, d) in sorted({**b.GENERALS, **story2.BOSS_STAT}.items()))
    a_boss = r.add(boss + b'\xff\xff')
    a = r.alloc(0x180)
    code, L = assemble(f'''
; d0 = group, a1 -> AT word (DF follows): add the veterancy if the group is on the enemy side
VADD:   movem.l d0-d1/a0,-(sp)
        add.w   d0,d0
        lea     $ff5e7c.l,a0
        cmpi.w  #2,0(a0,d0.w)
        bcs.w   va_x
        move.w  $ffffaeac.w,d0
        andi.w  #$3f,d0
        cmpi.w  #48,d0
        bcs.w   va_1
        moveq   #47,d0
va_1:   lsl.w   #2,d0
        lea     ${a_tab:x}.l,a0
        move.w  0(a0,d0.w),d1
        add.w   d1,(a1)
        move.w  2(a0,d0.w),d1
        add.w   d1,2(a1)
        move.l  (sp),d0         ; d0 = group
        lsl.w   #6,d0
        lea     $ff517c.l,a0
        move.l  0(a0,d0.w),d0   ; its commander
        beq.w   va_x
        movea.l d0,a0
        move.b  2(a0),d0
        andi.b  #2,d0
        bne.w   va_x            ; dead
        moveq   #0,d1
        move.b  1(a0),d1        ; character
        move.w  $ffffaeac.w,d0
        lea     ${a_boss:x}.l,a0
va_b:   tst.w   (a0)
        bmi.w   va_x
        cmp.w   (a0),d0
        bne.w   va_n
        cmp.w   2(a0),d1
        bne.w   va_n
        move.w  4(a0),d1
        add.w   d1,(a1)
        move.w  6(a0),d1
        add.w   d1,2(a1)
        bra.w   va_x
va_n:   addq.l  #8,a0
        bra.w   va_b
va_x:   movem.l (sp)+,d0-d1/a0
        rts
VETA:   movem.l d0/a1,-(sp)
        move.w  $ffffe3e0.l,d0
        lea     $ffffe3be.l,a1
        bsr.w   VADD
        movem.l (sp)+,d0/a1
        move.w  $ffffe422.l,d1
        rts
VETB:   movem.l d1/a1,-(sp)
        move.w  $ffffe428.l,d0
        lea     $ffffe406.l,a1
        bsr.w   VADD
        movem.l (sp)+,d1/a1
        move.w  $ffffe3c4.l,d0
        rts''', a)
    assert len(code) <= 0x180, len(code)
    r.put(a, code)
    b.VADD = L['VADD']                                             # the windows show it too (unitwin.stats)
    r.patch(0xDA54, bytes.fromhex('4eb9') + L['VETA'].to_bytes(4, 'big'), bytes.fromhex('3239ffffe422'), 'veterans: side A')
    r.patch(0xDAB2, bytes.fromhex('4eb9') + L['VETB'].to_bytes(4, 'big'), bytes.fromhex('3039ffffe3c4'), 'veterans: side B')
