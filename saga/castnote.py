"""Who casts what: while a unit led by the computer (an enemy or an ally such as Vesna) casts a spell, the bottom
panel shows the caster with his name, "колдует:" and the name of the spell.

2026-12-26 (user: "Vorn had 12 HP and dropped to 10 by himself, nobody fought him"): Vesna, who is led by the
computer in S24, hits him with Lightning (spell 4) from 6-8 tiles right after 'End turn'. The panel kept showing the target."""
from asm68k import assemble
import text as T

CHAR_NAMES = 0x2B33A


def apply(b):
    r = b.rom
    word = r.add(T.raw(T.clean(' колдует:')) + b'\xff')
    blank = r.add(b' ' * 15 + b'\xff')
    code, L = assemble(f'''
; start of a spell effect: $f12a.w = group of the caster, $f120.w = spell
NOTE:   move.l  #$1cb82,$ffff8010.l      ; original instruction
        movem.l d0-d7/a0-a6,-(sp)
        jsr     $7726.l                  ; NE = the computer moves this side
        beq.w   nt_x
        move.w  $fffff12a.w,d3
        cmpi.w  #16,d3
        bcc.w   nt_x
        moveq   #0,d4
        jsr     $b5c8.l                  ; a0 = the commander's record
        beq.w   nt_x
        movea.l a0,a2
        moveq   #0,d1
        moveq   #0,d2
        move.b  $b(a2),d1
        move.b  $c(a2),d2
        bsr.w   PANEL
        lea     -40(sp),sp               ; "<name> колдует:"
        movea.l sp,a3
        moveq   #0,d0
        move.b  1(a2),d0
        lsl.w   #4,d0
        lea     ${CHAR_NAMES:x}.l,a1
        adda.w  d0,a1
        movea.l a3,a4                    ; a4 = end of the name without the padding
        moveq   #15,d1
nt_n:   move.b  (a1)+,d0
        cmpi.b  #$ff,d0
        beq.w   nt_e
        move.b  d0,(a3)+
        cmpi.b  #$20,d0
        beq.w   nt_s
        movea.l a3,a4
nt_s:   dbra    d1,nt_n
nt_e:   lea     ${word:x}.l,a1
nt_w:   move.b  (a1)+,d0
        move.b  d0,(a4)+
        cmpi.b  #$ff,d0
        bne.w   nt_w
        movea.l sp,a1
        moveq   #1,d2
        bsr.w   LINE
        lea     ${blank:x}.l,a1
        moveq   #2,d2
        bsr.w   LINE
        moveq   #0,d0
        move.w  $fffff120.w,d0
        lsl.w   #4,d0
        lea     ${b.A_SPELL_NAMES:x}.l,a1
        adda.w  d0,a1
        moveq   #2,d2
        bsr.w   LINE
        lea     40(sp),sp
        jsr     $8f22.l                  ; the cell under the cursor counts as drawn: the panel stays until the end
        move.w  d1,$ffffe398.l
        move.w  d2,$ffffe39a.l
nt_x:   movem.l (sp)+,d0-d7/a0-a6
        rts
; the game's own panel for the unit at d1,d2 (its entry saves d1-d7/a1-a6 and ends with rts)
PANEL:  movem.l d1-d7/a1-a6,-(sp)
        jmp     $c2a2.l
; a1 = text, d2 = line of the panel
LINE:   move.w  $ffffe392.l,d1
        addi.w  #12,d1
        add.w   $ffffe394.l,d2
        move.w  $ffffe396.l,d3
        move.w  #$8000,d4
        moveq   #0,d5
        moveq   #0,d6
        jmp     $5f60.l
; the end of the cast: draw the panel anew (it held the caster, and the target's HP before the hit)
DONE:   move.w  #0,$ffffb0dc.w           ; original instruction
        jmp     $c39e.l
''', 0)
    a = r.add(code)
    r.patch(0x1CB46, bytes.fromhex('4eb9') + (a + L['NOTE']).to_bytes(4, 'big') + bytes.fromhex('4e714e71'),
            bytes.fromhex('23fc0001cb82ffff8010'), 'the name of the caster and of the spell')
    r.patch(0x1CD00, bytes.fromhex('4eb9') + (a + L['DONE']).to_bytes(4, 'big'), bytes.fromhex('31fc0000b0dc'),
            'fresh unit panel after a spell')
