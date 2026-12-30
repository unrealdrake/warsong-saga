"""Catch-up experience and experience for healing (2026-12-03, the user's request).

* A player hero (char 0..9) who is behind the party gets more experience for every kill and every spell:
  rank = tier * 10 + level (tier 1..4 along the class-change graph), party average = the player's living hero
  commanders on the map; behind by CATCH_SMALL ranks -> x1.5, by CATCH_BIG -> x2.
* A healing spell cast by a hero (char 0..9) gives HEAL_XP extra points for every unit in the spell area (on top of the engine's own spell
  experience, the sum of the targets' class xp).

* 2026-12-30: experience over the limit of a hero at the last level of a class that has no next one (Baldarov in
  S1-S5, everybody at the end) is not lost: half of it goes to the hero of the smallest rank on the map who can
  still grow; when nobody can, all of it becomes gold (one coin per point).

Engine sites:
  $F104  kill experience: moveq #0,d1 / move.w $66(a0),d1 / add.w d1,(a3)   (a1 = striker, a0 = victim class,
         a3 = striker's experience accumulator)
  $D46C  a unit at the limit: move.b d1,7(a1) / jsr $4878 (d1 = experience of the limit)
  $D430  spell experience: move.w $FFE36E,d1 / add.b d1,7(a1)   (a1 = caster, $F120 = spell id,
         $F326 = list of target (x, y) words ended by a negative word)
"""
import struct
from asm68k import assemble

CATCH_SMALL, CATCH_BIG = 3, 8      # ranks behind the party average (10 ranks = one class tier)
# 2026-12-18 balance pass: experience percent of every scenario (kills and spells, before the catch-up factor):
# Part II enemies are veterans and the party needs ~2 more tiers' worth of levels there (docs/balance.md)
XP_PCT = [100] * 10 + [110] * 10 + [130] * 20
HEAL_XP = 3                         # extra experience per unit inside a healing spell's area


def tiers(b):
    """tier 1..4 of every hero class along the class-change graph (0 = not a hero class)"""
    import content
    r = b.rom
    ch = {c: struct.unpack('>hh', bytes(r.orig[0x2C404 + 4 * c:0x2C408 + 4 * c])) for c in range(1, 34)}
    ch.update(content.CLASS_CHANGE)
    kids = {c: [k for k in v if 0 < k < 128 and k != c] for c, v in ch.items()}
    child = {k for v in kids.values() for k in v}
    t = [0] * 128

    def walk(c, d):
        if t[c] >= d: return
        t[c] = d
        for k in kids.get(c, []): walk(k, d + 1)
    for c in kids:
        if c not in child: walk(c, 1)
    return t


def apply(b):
    r = b.rom
    t = tiers(b)
    a_t = r.add(bytes(t))
    assert len(XP_PCT) == 40
    a_pct = r.add(b''.join(struct.pack('>H', v) for v in XP_PCT) + struct.pack('>H', 100) * 8)
    cat = list(b.SPELL_CAT)
    heal = bytes([1 if c == 2 else 0 for c in cat] + [0] * (64 - len(cat)))
    a_h = r.add(heal)
    a_chg = r.u32(0xD420 + 2)            # class change table: long -1 = no next class
    SIZE = 0x300
    a = r.alloc(SIZE)
    src = f'''
; d0 = experience percent for unit a1 (100 / 150 / 200)
CATCH:  movem.l d1-d7/a0-a4,-(sp)
        move.w  $ffffaeac.w,d6          ; scenario index 0..39: its experience percent
        andi.w  #$3f,d6
        cmpi.w  #48,d6
        bcs.w   ca_p
        moveq   #47,d6
ca_p:   add.w   d6,d6
        lea     ${a_pct:x}.l,a0
        move.w  0(a0,d6.w),d6
        cmpi.b  #10,1(a1)
        bcc.w   ca_x
        move.w  a1,d5
        moveq   #0,d1
        moveq   #0,d2
        moveq   #-1,d3
        lea     $ff517c.l,a0
        lea     $ff5e7c.l,a2
        moveq   #15,d4
ca_l:   move.l  (a0),d0
        beq.w   ca_n
        tst.w   (a2)
        bne.w   ca_n
        andi.l  #$ffff,d0
        ori.l   #$ff0000,d0
        movea.l d0,a3
        cmpi.b  #10,1(a3)
        bcc.w   ca_n
        move.b  2(a3),d0
        andi.b  #6,d0
        bne.w   ca_n
        moveq   #0,d0
        move.b  (a3),d0
        lea     ${a_t:x}.l,a4
        move.b  0(a4,d0.w),d0
        beq.w   ca_n
        mulu.w  #10,d0
        moveq   #0,d7
        move.b  8(a3),d7
        add.w   d7,d0
        add.w   d0,d1
        addq.w  #1,d2
        move.w  a3,d7
        cmp.w   d5,d7
        bne.w   ca_n
        move.w  d0,d3
ca_n:   lea     64(a0),a0
        addq.l  #2,a2
        dbra    d4,ca_l
        tst.w   d3
        bmi.w   ca_x
        tst.w   d2
        beq.w   ca_x
        mulu.w  d2,d3
        sub.w   d3,d1
        ble.w   ca_x
        move.w  d2,d0
        mulu.w  #{CATCH_BIG},d0
        cmp.w   d0,d1
        bcs.w   ca_1
        add.w   d6,d6
        bra.w   ca_x
ca_1:   move.w  d2,d0
        mulu.w  #{CATCH_SMALL},d0
        cmp.w   d0,d1
        bcs.w   ca_x
        move.w  d6,d0
        lsr.w   #1,d0
        add.w   d0,d6
ca_x:   move.w  d6,d0
        movem.l (sp)+,d1-d7/a0-a4
        rts

; kill experience (replaces $F104..$F10B)
KXP:    movem.l d0/d2,-(sp)
        moveq   #0,d1
        move.w  $66(a0),d1
        bsr.w   CATCH
        mulu.w  d0,d1
        divu.w  #100,d1
        andi.l  #$ffff,d1
        add.w   d1,(a3)
        movem.l (sp)+,d0/d2
        rts

; spell experience (replaces $D430..$D439)
SXP:    movem.l d0/d2/a0,-(sp)
        moveq   #0,d1
        move.w  $ffe36e.l,d1
        cmpi.b  #10,1(a1)
        bcc.w   sx_1
        move.w  $fff120.l,d0
        cmpi.w  #64,d0
        bcc.w   sx_1
        lea     ${a_h:x}.l,a0
        tst.b   0(a0,d0.w)
        beq.w   sx_1
        lea     $fff326.l,a0
sx_c:   tst.w   (a0)
        bmi.w   sx_1
        addi.w  #{HEAL_XP},d1
        addq.l  #4,a0
        bra.w   sx_c
sx_1:   bsr.w   CATCH
        mulu.w  d0,d1
        divu.w  #100,d1
        andi.l  #$ffff,d1
        moveq   #0,d0
        move.b  7(a1),d0
        add.w   d1,d0
        cmpi.w  #255,d0
        bls.w   sx_2
        move.w  #255,d0
sx_2:   move.b  d0,7(a1)
        movem.l (sp)+,d0/d2/a0
        rts

; experience over the limit (replaces $D46C..$D475): a1 = the hero, d1 = the limit
OVER:   movem.l d0-d7/a0-a5,-(sp)
        moveq   #0,d2
        move.b  7(a1),d2
        move.b  d1,7(a1)
        andi.w  #$ff,d1
        sub.w   d1,d2                   ; d2 = what is over
        ble.w   ov_x
        cmpi.b  #10,1(a1)
        bcc.w   ov_x
        moveq   #0,d0
        move.b  9(a1),d0
        add.w   d0,d0
        lea     $ff5e7c.l,a2
        tst.w   0(a2,d0.w)
        bne.w   ov_x                    ; not the player's side
        moveq   #127,d3                 ; the smallest rank
        suba.l  a5,a5
        lea     $ff517c.l,a0
        moveq   #15,d4
ov_l:   move.l  (a0),d0
        beq.w   ov_n
        tst.w   (a2)
        bne.w   ov_n
        andi.l  #$ffff,d0
        ori.l   #$ff0000,d0
        movea.l d0,a3
        cmpi.b  #10,1(a3)
        bcc.w   ov_n
        tst.b   3(a3)
        beq.w   ov_n
        move.b  2(a3),d0
        andi.b  #6,d0
        bne.w   ov_n
        moveq   #0,d0
        move.b  (a3),d0
        lea     ${a_t:x}.l,a4
        moveq   #0,d5
        move.b  0(a4,d0.w),d5
        beq.w   ov_n                    ; not a hero class
        mulu.w  #10,d5
        moveq   #0,d6
        move.b  8(a3),d6
        add.w   d6,d5
        cmpi.w  #9,d6
        bcs.w   ov_g
        lsl.w   #2,d0
        lea     ${a_chg:x}.l,a4
        cmpi.l  #-1,0(a4,d0.w)
        beq.w   ov_n                    ; at the limit himself
ov_g:   cmp.w   d3,d5
        bcc.w   ov_n
        move.w  d5,d3
        movea.l a3,a5
ov_n:   lea     64(a0),a0
        addq.l  #2,a2
        dbra    d4,ov_l
        move.l  a5,d0
        beq.w   ov_p
        addq.w  #1,d2
        lsr.w   #1,d2
        moveq   #0,d0
        move.b  7(a5),d0
        add.w   d2,d0
        cmpi.w  #255,d0
        bls.w   ov_s
        move.w  #255,d0
ov_s:   move.b  d0,7(a5)
        bra.w   ov_x
ov_p:   add.w   d2,$ffffaeae.w          ; the purse
        bcc.w   ov_x
        move.w  #$ffff,$ffffaeae.w
ov_x:   movem.l (sp)+,d0-d7/a0-a5
        jmp     $4878.l
'''
    code, L = assemble(src, a)
    assert len(code) <= SIZE, len(code)
    r.put(a, code)
    r.patch(0xF104, bytes.fromhex('4eb9') + L['KXP'].to_bytes(4, 'big') + bytes.fromhex('4e71'),
            bytes.fromhex('720032280066d353'), 'catch-up kill experience')
    r.patch(0xD430, bytes.fromhex('4eb9') + L['SXP'].to_bytes(4, 'big') + bytes.fromhex('4e714e71'),
            bytes.fromhex('3239ffffe36ed3290007'), 'catch-up spell experience, healing experience')
    r.patch(0xD46C, bytes.fromhex('4eb9') + L['OVER'].to_bytes(4, 'big') + bytes.fromhex('4e714e71'),
            bytes.fromhex('134100074eb900004878'), 'experience over the limit is shared')
    b.XP_TIERS = t
