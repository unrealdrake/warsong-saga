"""Hints for the player (2026-12-30, the list after the full playthrough).

* forecast(b): while the player chooses whom to attack, the 'Whom to hit?' label over a valid target turns into
  'Враг 10→4 / Мы 10→8': the average of 16 rolls of the engine's own quick battle ($EC96, the one the AI uses)
* items(b): the item list shows what the item under the cursor does (two lines above the list, from gear.ITEMS)
* goal_window(b): scenario 2 has two ways to win: an empty line between them and the defeat line
* wide_blank(b): the class name of the item screen was erased with 10 blanks, 'Чернокнижник' has 12 letters

Scratch RAM: $FF7FF0 (forecast shown), $FF7FF2 (item cell shown) - $FF6400-$FF7FFF is never used by the game.
"""
import struct
from asm68k import assemble
import ru_font

SHOWN, CELL = 0xFF7FF0, 0xFF7FF2
ROLLS = 16                                    # a power of two: the average is a shift
NOP2 = bytes.fromhex('4e714e71')


def raw(s): return ru_font.encode(s).encode('latin1')


def jsr(a): return bytes.fromhex('4eb9') + a.to_bytes(4, 'big')


# ---------------------------------------------------------------- battle forecast
def forecast(b):
    r = b.rom
    foe, we = r.add(raw('Враг ') + b'\xff'), r.add(raw('Мы   ') + b'\xff')
    arrow = raw('→')[0]
    code, L = assemble(f'''
; $BC66: a new cell under the cursor: the forecast (if any) gives its place back to the label tiles
LBL:    tst.w   ${SHOWN:x}.l
        beq.w   lb_x
        clr.w   ${SHOWN:x}.l
        jsr     $7726.l                  ; NE = the computer moves this side
        bne.w   lb_x
        movem.l d1-d3/a0-a1,-(sp)
        jsr     $4a6c.l
        movea.l a0,a1
        move.w  #$dc38,d1
        move.w  #$816a,d2
        bsr.w   lb_r
        move.w  #$dcb8,d1
        bsr.w   lb_r
        jsr     $4a74.l
        movem.l (sp)+,d1-d3/a0-a1
lb_x:   move.w  #2,d1                    ; original instructions
        jmp     $d170.l
lb_r:   moveq   #9,d3
lb_l:   move.w  d1,(a1)+
        move.w  d2,(a1)+
        addq.w  #2,d1
        addq.w  #1,d2
        dbra    d3,lb_l
        rts
; $BCDA: the cursor stands still
FC:     move.l  #$bc7a,$ffff8010.l       ; original instruction
        tst.w   ${SHOWN:x}.l
        bne.w   fc_r
        movem.l d0-d7/a0-a6,-(sp)
        jsr     $8f22.l
        jsr     $8f00.l                  ; NE = a dimmed cell, not a target
        bne.w   fc_x
        jsr     $b550.l
        beq.w   fc_x
        tst.b   3(a0)
        beq.w   fc_x
        movea.l a0,a5                    ; a5 = target
        movem.w d1-d2,-(sp)
        move.w  $ffffe210.l,d1
        move.w  $ffffe212.l,d2
        jsr     $b550.l
        movem.w (sp)+,d1-d2
        beq.w   fc_x
        tst.b   3(a0)
        beq.w   fc_x
        movea.l a0,a4                    ; a4 = attacker
        lea     $ffffe3a0.l,a1           ; the battle records stay as they were
        lea     -176(sp),sp
        movea.l sp,a2
        moveq   #43,d0
fc_s:   move.l  (a1)+,(a2)+
        dbra    d0,fc_s
        move.w  d1,d4
        move.w  d2,d5
        jsr     $8ed8.l
        move.w  d0,d6
        move.w  $ffffe210.l,d1
        move.w  $ffffe212.l,d2
        jsr     $8ed8.l
        move.w  d0,d3
        movea.w #0,a2                    ; losses: ours, theirs
        movea.w #0,a3
        moveq   #{ROLLS - 1},d7
fc_l:   move.w  $ffffe210.l,d1
        move.w  $ffffe212.l,d2
        jsr     $ec96.l
        neg.w   d1
        add.w   $ffffe3cc.l,d1
        adda.w  d1,a2
        neg.w   d2
        add.w   $ffffe414.l,d2
        adda.w  d2,a3
        dbra    d7,fc_l
        lea     $ffffe3a0.l,a1
        movea.l sp,a0
        moveq   #43,d0
fc_t:   move.l  (a0)+,(a1)+
        dbra    d0,fc_t
        lea     176(sp),sp
        lea     ${foe:x}.l,a1
        move.w  a3,d6
        moveq   #24,d2
        movea.l a5,a0
        bsr.w   ROW
        lea     ${we:x}.l,a1
        move.w  a2,d6
        moveq   #25,d2
        movea.l a4,a0
        bsr.w   ROW
        move.w  #1,${SHOWN:x}.l
fc_x:   movem.l (sp)+,d0-d7/a0-a6
fc_r:   rts
; a1 = word, a0 = unit, d6 = losses * ROLLS, d2 = row: "word HP>HP", ten cells
ROW:    lea     -20(sp),sp
        movea.l sp,a6
        move.l  #$20202020,(a6)
        move.l  #$20202020,4(a6)
        move.w  #$2020,8(a6)
        move.b  #$ff,10(a6)
rw_c:   move.b  (a1)+,d0
        cmpi.b  #$ff,d0
        beq.w   rw_n
        move.b  d0,(a6)+
        bra.w   rw_c
rw_n:   moveq   #0,d0
        move.b  3(a0),d0
        move.w  d0,d7
        bsr.w   NUM
        move.b  #${arrow:x},(a6)+
        addq.w  #{ROLLS // 2},d6
        lsr.w   #{ROLLS.bit_length() - 1},d6
        move.w  d7,d0
        sub.w   d6,d0
        bpl.w   rw_p
        moveq   #0,d0
rw_p:   bsr.w   NUM
        movea.l sp,a1
        moveq   #28,d1
        move.w  #$d000,d3
        move.w  #$8000,d4
        moveq   #0,d5
        moveq   #0,d6
        jsr     $5f60.l
        lea     20(sp),sp
        rts
; d0.w (0..99) as digits at (a6)+
NUM:    andi.l  #$ffff,d0
        cmpi.w  #99,d0
        bls.w   nm_1
        moveq   #99,d0
nm_1:   divu.w  #10,d0
        tst.w   d0
        beq.w   nm_2
        addi.b  #$30,d0
        move.b  d0,(a6)+
nm_2:   swap    d0
        addi.b  #$30,d0
        move.b  d0,(a6)+
        rts
''', 0)
    a = r.add(code)
    r.patch(0xBC66, jsr(a + L['LBL']) + NOP2, bytes.fromhex('323c00024eb90000d170'), 'the target label comes back')
    r.patch(0xBCDA, jsr(a + L['FC']) + NOP2, bytes.fromhex('23fc0000bc7affff8010'), 'battle forecast over a target')


# ---------------------------------------------------------------- what an item does
COLS = 17                                     # room to the right of the word 'ВЕЩИ'
SPECIAL = {'Lirien': 'ЗЩ отряда+2 МП/2'}      # more effects than fit in the usual words


def item_lines(it):
    """two lines for an item of gear.ITEMS: (what the bearer gets, what the troops and the magic get)"""
    name, at, df, rad, lat, ldf, mph, rng, spb = it

    def pair(a, d): return ' '.join(f'{w}{v:+d}' for w, v in (('А', a), ('ЗЩ', d)) if v)
    one = pair(at, df)
    two = []
    if lat or ldf: two.append('Отряд ' + pair(lat, ldf))
    if rng: two.append(f'Дальность магии{rng:+d}')
    if mph: two.append('Магия за пол-МП')
    if rad:
        if two: one += f' Даль{rad:+d}'
        else: two.append(f'Даль приказа{rad:+d}')
    if spb and name not in SPECIAL: one += f' Магия{spb:+d}'
    if name in SPECIAL: two = [SPECIAL[name]]
    assert len(two) == 1 and max(len(one), len(two[0])) <= COLS, (name, one, two)
    return one, two[0]


def items(b):
    import gear
    r = b.rom
    rec = (2 * (COLS + 1) + 3) & ~3
    data = bytearray()
    for it in [None] + gear.ITEMS[1:]:
        for s in item_lines(it) if it else ('', ''): data += raw(s.ljust(COLS)) + b'\xff'
        data += bytes(-len(data) % rec)
    a_t = r.add(bytes(data))
    code, L = assemble(f'''
; $13428: the item list opens
ENT:    move.l  #$13458,$ffff8010.l      ; original instruction
        move.w  #-1,${CELL:x}.l
        rts
; $135C0: d6 = cell of the cursor (0..8, 9 = END); the k-th cell holds the k-th item the party owns ($FF3156)
ITD:    move.w  d6,$ffffe83e.l           ; original instruction
        cmp.w   ${CELL:x}.l,d6
        beq.w   it_r
        move.w  d6,${CELL:x}.l
        movem.l d0-d7/a0-a6,-(sp)
        moveq   #0,d0                    ; record 0: blanks
        move.w  $ff3156.l,d1
        cmpi.w  #9,d6
        bcc.w   it_d
        moveq   #0,d2
it_l:   btst    d2,d1
        beq.w   it_n
        subq.w  #1,d6
        bpl.w   it_n
        move.w  d2,d0
        addq.w  #1,d0                    ; bit k of the mask = item k + 1
        cmpi.w  #{gear.N_ITEMS},d0
        bls.w   it_d
        moveq   #0,d0
        bra.w   it_d
it_n:   addq.w  #1,d2
        cmpi.w  #16,d2
        bcs.w   it_l
it_d:   mulu.w  #{rec},d0
        lea     ${a_t:x}.l,a1
        adda.l  d0,a1
        moveq   #8,d2
        bsr.w   it_p
        lea     {COLS + 1}(a1),a1
        moveq   #9,d2
        bsr.w   it_p
        movem.l (sp)+,d0-d7/a0-a6
it_r:   rts
it_p:   moveq   #21,d1
        move.w  #$c000,d3
        move.w  #$8000,d4
        moveq   #2,d5
        moveq   #0,d6
        move.l  a1,-(sp)
        jsr     $5f60.l
        movea.l (sp)+,a1
        rts
''', 0)
    a = r.add(code)
    r.patch(0x13428, jsr(a + L['ENT']) + NOP2, bytes.fromhex('23fc00013458ffff8010'), 'the item list opens')
    r.patch(0x135C0, jsr(a + L['ITD']), bytes.fromhex('33c6ffffe83e'), 'what the item under the cursor does')


# ---------------------------------------------------------------- small windows
def goal_window(b):
    """after relocate_tables. Only a goal of two lines needs it (scenario 2)"""
    r = b.rom
    table = r.u32(0x10CBC + 2)
    words = r.u32(0x10CA8 + 2)
    ptrs = [r.u32(table + 4 * n) for n in range(40)]
    two = []
    for n, p in enumerate(ptrs):
        s = bytes(r.b[p:p + 120]).split(b'\xff')[0]
        parts = s.split(b'\r')
        assert len(parts) == 3, (n + 1, s)
        if parts[1].strip():
            two.append(n)
            ptrs[n] = r.add(parts[0] + b'\r' + parts[1] + b'\r\r' + parts[2] + b'\xff')
    assert two == [1], two
    r.put(0x10CBC + 2, r.add(b''.join(struct.pack('>I', p) for p in ptrs)).to_bytes(4, 'big'))
    longer = r.add(raw('Цель\r\r\rКрах') + b'\xff')
    code, _ = assemble(f'''
        lea     ${words:x}.l,a1
        cmpi.w  #{4 * two[0]},d7
        bne.w   gw_x
        lea     ${longer:x}.l,a1
gw_x:   rts
''', 0)
    r.patch(0x10CA8, jsr(r.add(code)), bytes.fromhex('43f900030fa6'), 'goal words of two ways to win')


def wide_blank(b):
    r = b.rom
    r.repoint([0x1278E + 2, 0x1279C + 2], 0x31602, r.add(b' ' * 12 + b'\xff'), 'class name of the item screen: 12 cells')


# ---------------------------------------------------------------- staff roll
STAFF, PAGES, COUNT = 0x20090 + 2, 11, 0x20172 + 2      # lea of the page table, pages of the original, cmpi #11
SAGA_PAGES = [                                # four lines of 23 cells each, before the last page of the original
    ('WARSONG SAGA', 'НЕОФИЦИАЛЬНОЕ', 'ПРОДОЛЖЕНИЕ', ''),
    ('40 сценариев', '', 'НАРУШЕННАЯ КЛЯТВА', 'ПЕСНЬ ПЕПЛА'),
    ('', 'СЮЖЕТ, КАРТЫ, ГРАФИКА', 'команда Warsong Saga', ''),
    ('ПО МОТИВАМ ИГРЫ', 'Warsong - Langrisser', '', ''),
    ('СПАСИБО ЗА ИГРУ!', '', '', ''),
]


def staff(b):
    r = b.rom
    table = r.o32(STAFF)
    assert table == 0x204C6 and r.o16(COUNT) == PAGES
    old = [r.o32(table + 4 * k) for k in range(PAGES)]
    new = []
    for page in SAGA_PAGES:
        assert len(page) == 4 and all(len(s) <= 23 for s in page), page
        new.append(r.add(b''.join(raw((' ' * ((23 - len(s)) // 2) + s).ljust(23)) + b'\r\r' for s in page) + b'\xff'))
    ptrs = old[:-1] + new + old[-1:]
    r.put(STAFF, r.add(b''.join(struct.pack('>I', p) for p in ptrs)).to_bytes(4, 'big'))
    r.w16(COUNT, len(ptrs))


def combat_zero(b):
    """the 'Commander' page of the battle panel: no bonus was an empty line, now it says +0"""
    b.rom.patch(0xF8E4, NOP2, bytes.fromhex('67000020'), 'battle panel: +0')


def apply(b):
    """after campaign, gear, ru_ui"""
    forecast(b)
    items(b)
    wide_blank(b)
    combat_zero(b)
    staff(b)
