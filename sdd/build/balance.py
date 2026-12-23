"""Specification 03: balance and progression (BAL-01..BAL-08).  Data: sdd/data/balance.toml.

Experience: scenario percent and catch-up for lagging heroes (BAL-01..03), veterancy of Part II enemies (BAL-04),
regeneration of the undead and of the great bosses (BAL-05, 06), bosses with more than 10 HP (BAL-07, 08).
"""
import base64, json, os, struct
from . import core, classes, magic

CHANGE_ENTRIES = 34
HEROES = 10                             # characters 0..9 are the player's heroes
GROUPS, VETERAN_SIDE = 0xFF517C, 0xFF5E7C
SCENARIO = 0xFFFFAEAC                   # word: scenario index 0..39
HEAL_SITES = ((0x1C5A2, 0x1C5C4, 0x1C5CE), (0x1C5F8, 0x1C61A, 0x1C61E), (0x1C68C, 0x1C6AE, 0x1C6B2))


def balance():
    d = core.data('balance')
    if len(d['xp_percent']) != 40 or len(d['veterans']) != 40:
        raise core.BuildError('BAL-01/04: one entry per scenario')
    return d


def hero_tiers(b):
    """tier 1..4 of every hero class along the class change graph, 0 = not a hero class"""
    rows = classes.change_rows(b)
    alt = core.data('class_change')['high_king']['alt_entry']
    kids = {c: [k for k in struct.unpack('>hh', rows[c]) if 0 < k < classes.N and k != c]
            for c in range(1, classes.N) if c != alt}
    tier = [0] * classes.N

    def walk(c, depth):
        if tier[c] >= depth: return
        tier[c] = depth
        for k in kids.get(c, []): walk(k, depth + 1)
    changed_into = {k for v in kids.values() for k in v}
    for c, v in kids.items():
        if v and c not in changed_into: walk(c, 1)
    return bytes(tier)


def experience(b, d):
    a_tier = b.add(hero_tiers(b), 'BAL-02 tiers')
    a_pct = b.add(struct.pack('>40H', *d['xp_percent']), 'BAL-01 percent')
    new = magic.spells()
    heals = [1 if (magic.category(new[s]['base']) == magic.HEAL if s in new else s in (9, 10, 11)) else 0 for s in range(64)]
    a_heal = b.add(bytes(heals), 'BAL-03 healing spells')
    L = b.code(f'''
; a1 = unit -> d0 = experience percent for it: the scenario's, x1.5 / x2 for a hero who lags behind the party
CATCH:  movem.l d1-d7/a0-a4,-(sp)
        move.w  ${SCENARIO:x}.l,d6
        cmpi.w  #40,d6
        bcs.w   ca_p
        moveq   #39,d6
ca_p:   add.w   d6,d6
        lea     ${a_pct:x}.l,a0
        move.w  (a0,d6.w),d6
        cmpi.b  #{HEROES},1(a1)
        bcc.w   ca_x
        move.w  a1,d5                   ; who we are looking for among the party
        moveq   #0,d1                   ; sum of ranks
        moveq   #0,d2                   ; heroes counted
        moveq   #-1,d3                  ; our rank
        lea     ${GROUPS:x}.l,a0
        lea     ${VETERAN_SIDE:x}.l,a2
        moveq   #15,d4
ca_l:   move.l  (a0),d0
        beq.w   ca_n
        tst.w   (a2)                    ; the player's own side only
        bne.w   ca_n
        andi.l  #$ffff,d0
        ori.l   #$ff0000,d0
        movea.l d0,a3
        cmpi.b  #{HEROES},1(a3)
        bcc.w   ca_n
        move.b  2(a3),d0
        andi.b  #6,d0                   ; fallen or gone
        bne.w   ca_n
        moveq   #0,d0
        move.b  (a3),d0
        lea     ${a_tier:x}.l,a4
        move.b  (a4,d0.w),d0
        beq.w   ca_n
        mulu.w  #10,d0                  ; rank = tier * 10 + level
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
        mulu.w  d2,d3                   ; behind * heroes = sum - heroes * our rank
        sub.w   d3,d1
        ble.w   ca_x
        move.w  d2,d0
        mulu.w  #{d['catch_big']},d0
        cmp.w   d0,d1
        bcs.w   ca_1
        add.w   d6,d6
        bra.w   ca_x
ca_1:   move.w  d2,d0
        mulu.w  #{d['catch_small']},d0
        cmp.w   d0,d1
        bcs.w   ca_x
        move.w  d6,d0
        lsr.w   #1,d0
        add.w   d0,d6
ca_x:   move.w  d6,d0
        movem.l (sp)+,d1-d7/a0-a4
        rts

; a kill: a1 = striker, a0 = the victim's class record, a3 = the striker's experience accumulator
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

; a spell: a1 = caster, $FFE36E = the spell experience, $F120 = spell id, $F326 = target tiles, ended by -1
SXP:    movem.l d0/d2/a0,-(sp)
        moveq   #0,d1
        move.w  $ffffe36e.l,d1
        cmpi.b  #{HEROES},1(a1)
        bcc.w   sx_1
        move.w  $fffff120.l,d0
        cmpi.w  #64,d0
        bcc.w   sx_1
        lea     ${a_heal:x}.l,a0
        tst.b   (a0,d0.w)
        beq.w   sx_1
        lea     $fffff326.l,a0
sx_c:   tst.w   (a0)
        bmi.w   sx_1
        addi.w  #{d['heal_xp']},d1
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
        rts''', 'BAL-01..03')
    b.shared['xp_code'] = L
    b.hook(0xF104, L['KXP'], '720032280066d353', 'BAL-02')
    b.hook(0xD430, L['SXP'], '3239ffffe36ed3290007', 'BAL-03')


def veterans(b, d):
    """BAL-04: every unit of an enemy group gets the scenario's hidden +AT/+DF in battle"""
    a_tab = b.add(b''.join(struct.pack('>hh', *v) for v in d['veterans']), 'BAL-04 table')
    L = b.code(f'''
; d0 = group, a1 -> its battle AT word (DF follows)
VADD:   movem.l d0-d1/a0,-(sp)
        add.w   d0,d0
        lea     ${VETERAN_SIDE:x}.l,a0
        cmpi.w  #2,(a0,d0.w)
        bcs.w   va_x
        move.w  ${SCENARIO:x}.l,d0
        cmpi.w  #40,d0
        bcs.w   va_1
        moveq   #39,d0
va_1:   lsl.w   #2,d0
        lea     ${a_tab:x}.l,a0
        move.w  (a0,d0.w),d1
        add.w   d1,(a1)
        move.w  2(a0,d0.w),d1
        add.w   d1,2(a1)
va_x:   movem.l (sp)+,d0-d1/a0
        rts
VETA:   movem.l d0/a1,-(sp)
        move.w  $ffffe3e0.l,d0
        lea     $ffffe3be.l,a1
        bsr.w   VADD
        movem.l (sp)+,d0/a1
        move.w  $ffffe422.l,d1          ; the replaced instruction
        rts
VETB:   movem.l d1/a1,-(sp)
        move.w  $ffffe428.l,d0
        lea     $ffffe406.l,a1
        bsr.w   VADD
        movem.l (sp)+,d1/a1
        move.w  $ffffe3c4.l,d0          ; the replaced instruction, last: the caller branches on it
        rts''', 'BAL-04')
    b.shared['veteran_code'] = L
    b.hook(0xDA54, L['VETA'], '3239ffffe422', 'BAL-04')
    b.hook(0xDAB2, L['VETB'], '3039ffffe3c4', 'BAL-04')


def regeneration(b, d):
    """BAL-05, BAL-06: at the start of every turn"""
    caps = {(n, c): hp for n, c, hp in d['boss_hp']}
    a_tab = b.add(b''.join(struct.pack('>HHH', n - 1, c, caps.get((n, c), 10)) for n, c in d['boss_regen'])
                  + b'\xff\xff', 'BAL-06 table')
    L = b.code(f'''
TURN:   addq.w  #1,$ffffaeb2.w          ; the replaced instruction: the turn counter
        movem.l d0-d5/a0-a3,-(sp)
        lea     ${GROUPS:x}.l,a1
        move.w  #255,d2
rg_lp:  move.l  (a1)+,d0
        beq.w   rg_nx
        movea.l d0,a2
        move.b  2(a2),d0
        andi.b  #6,d0
        bne.w   rg_nx
        cmpi.b  #10,3(a2)
        bcc.w   rg_nx
        moveq   #0,d1
        move.b  (a2),d1
        lsl.l   #7,d1                   ; class * 128
        lea     ${b.shared['class_table']:x}.l,a0
        cmpi.w  #5,(a0,d1.l)            ; troop type 5: the undead
        bne.w   rg_nx
        addq.b  #1,3(a2)
rg_nx:  dbra    d2,rg_lp
; the great bosses and every living unit of their groups: scenario index, character, the boss's maximum HP
        move.w  ${SCENARIO:x}.l,d0
        lea     ${a_tab:x}.l,a0
bs_t:   move.w  (a0)+,d1
        bmi.w   bs_end
        move.w  (a0)+,d2
        move.w  (a0)+,d5
        cmp.w   d1,d0
        bne.w   bs_t
        lea     ${GROUPS + 8 * 64:x}.l,a1       ; the enemy's groups
        moveq   #7,d3
bs_g:   move.l  (a1),d1
        beq.w   bs_ng
        movea.l d1,a2
        cmp.b   1(a2),d2
        bne.w   bs_ng
        move.b  2(a2),d1
        andi.b  #6,d1
        bne.w   bs_ng                   ; a dead boss heals nobody
        movea.l a1,a3
        moveq   #15,d4
bs_s:   move.l  (a3)+,d1
        beq.w   bs_sn
        movea.l d1,a2
        move.b  2(a2),d1
        andi.b  #6,d1
        bne.w   bs_sn                   ; the fallen do not rise
        moveq   #0,d1
        move.b  3(a2),d1
        cmp.w   d5,d1
        bcc.w   bs_sn                   ; at (or above) the maximum: never lowered
        addq.w  #{d['boss_regen_hp']},d1
        cmp.w   d5,d1
        bls.w   bs_ok
        move.w  d5,d1
bs_ok:  move.b  d1,3(a2)
bs_sn:  moveq   #10,d5                  ; the troops after the commander: up to 10
        dbra    d4,bs_s
        bra.w   bs_t
bs_ng:  lea     64(a1),a1
        dbra    d3,bs_g
        bra.w   bs_t
bs_end: movem.l (sp)+,d0-d5/a0-a3
        rts''', 'BAL-05, BAL-06')
    b.shared['turn_code'] = L['TURN']
    t = b.vector(0x54, L['TURN'], 'BAL-05')
    b.patch(0xCEEA, bytes.fromhex('4eb8') + struct.pack('>H', t), '5278aeb2', 'BAL-05')


def boss_hp(b, d):
    """BAL-07, BAL-08: a commander with a boss_hp entry has that maximum HP instead of 10.  Healing fills up to
    it; the engine's "HP = 10 is full" becomes "full above a third of the maximum" for the AI (the events that
    give the bosses their HP are part of the campaign)."""
    a_tab = b.add(b''.join(struct.pack('>HHH', n - 1, c, hp) for n, c, hp in d['boss_hp']) + b'\xff\xff', 'BAL-07 table')
    hurt = 10 // d['boss_hurt_scaled']          # "hurt" = hp * 3 <= maximum
    ehp = b.reserve_ram(0xFF7FE0, 2, 'scaled boss HP')
    L = b.code(f'''
; record a0 -> d1 = its maximum HP: 10, or the boss_hp entry if it is the commander of its group
MAXHP:  movem.l d0/d2/a1,-(sp)
        moveq   #10,d1
        moveq   #0,d0
        move.b  9(a0),d0                ; group
        cmpi.w  #16,d0
        bcc.w   mx_x
        lsl.w   #6,d0
        lea     ${GROUPS:x}.l,a1
        move.l  (a1,d0.w),d0
        andi.l  #$ffffff,d0
        move.l  a0,d2
        andi.l  #$ffffff,d2
        cmp.l   d0,d2
        bne.w   mx_x
        lea     ${a_tab:x}.l,a1
mx_l:   move.w  (a1)+,d0
        bmi.w   mx_x
        move.w  (a1)+,d2
        cmp.w   ${SCENARIO:x}.l,d0
        bne.w   mx_n
        cmp.b   1(a0),d2
        bne.w   mx_n
        move.w  (a1),d1
        bra.w   mx_x
mx_n:   addq.l  #2,a1
        bra.w   mx_l
mx_x:   movem.l (sp)+,d0/d2/a1
        rts
; record a3 -> EHPV = its HP on the scale 0..10 of its maximum; flags = compare(EHPV, 10)
EHP:    movem.l d0-d1/a0,-(sp)
        movea.l a3,a0
        bsr.w   MAXHP
        moveq   #0,d0
        move.b  3(a0),d0
        cmpi.w  #10,d1
        beq.w   eh_w
        move.w  d0,-(sp)
        mulu.w  #{hurt},d0
        cmp.w   d1,d0
        movem.w (sp)+,d0
        bls.w   eh_s                    ; at a third or less: really scaled, so the AI sees him hurt
        moveq   #10,d0
        bra.w   eh_w
eh_s:   mulu.w  #10,d0
        divu.w  d1,d0
eh_w:   move.w  d0,${ehp:x}.l
        movem.l (sp)+,d0-d1/a0
        cmpi.w  #10,${ehp:x}.l
        rts
; the healing spells: record a2, amount d1 -> NE = already full; else HP = min(HP + d1, maximum)
HCAP:   movem.l d1/a0,-(sp)
        move.w  d1,d5
        movea.l a2,a0
        bsr.w   MAXHP
        moveq   #0,d0
        move.b  3(a2),d0
        cmp.w   d1,d0
        bcc.w   hc_full
        add.w   d5,d0
        cmp.w   d1,d0
        bls.w   hc_w
        move.w  d1,d0
hc_w:   move.b  d0,3(a2)
        movem.l (sp)+,d1/a0
        moveq   #0,d5
        rts
hc_full:movem.l (sp)+,d1/a0
        moveq   #1,d5
        rts''', 'BAL-07, BAL-08')
    b.shared.update(hp_code=L, ehp=ehp)
    # the AI's rest decision: "cmpi.b #10,3(a3) / beq"
    b.patch(0x1A15E, bytes.fromhex('4eb9') + struct.pack('>I', L['EHP']), '0c2b000a0003', 'BAL-08')
    b.patch(0x1A164, b'\x64', '67', 'BAL-08')                       # beq -> bcc: 10 and above is full
    old = ('0c2a000a000367241a2a0003da010c05000a6d0a123c0000157c000a0003d32a0003',
           '0c2a000a0003671e1a2a0003da010c05000a6d0a123c0000157c000a0003d32a0003',
           '0c2a000a0003671e1a2a0003da010c05000a6d0a123c0000157c000a0003d32a0003')
    for (block, end, full), was in zip(HEAL_SITES, old):
        new = bytes.fromhex('4eb9') + struct.pack('>I', L['HCAP']) + bytes.fromhex('6600') + struct.pack('>h', full - (block + 8))
        b.patch(block, new + bytes.fromhex('4e71') * ((end - block - len(new)) // 2), was, 'BAL-07')


# VRAM $FC20.. is free: in combat ten numerals of three tiles, on the map one label tile per commander's group
HP_VRAM = 0xFC20


def vram_write(address):
    return (((address & 0x3FFF) | 0x4000) << 16) | (address >> 14)


def hp_numbers(b):
    """BAL-07: HP above 10 is shown as digits, on the map label and in the battle panel (the original has only the
    pictures 0..10)"""
    with open(os.path.join(core.ROOT, 'sdd', 'assets', 'hp_digits.json')) as f:
        art = {k: base64.b64decode(v) for k, v in json.load(f).items()}
    a_battle, a_map = b.add(art['battle'], 'BAL-07 numerals'), b.add(art['map'], 'BAL-07 labels')

    # the map: "addi.w #$ff,d1 / add.w d2,d1" turns the HP (d1) of the unit a0 into its label tile
    L = b.code(f'''
LABEL:  cmpi.w  #10,d1
        bhi.w   big
        addi.w  #$ff,d1
        add.w   d2,d1
        rts
big:    movem.l d0/d3/a1,-(sp)
        subi.w  #11,d1
        lsl.w   #5,d1                   ; one tile per value from 11 on
        lea     ${a_map:x}.l,a1
        adda.w  d1,a1
        moveq   #0,d1
        move.b  9(a0),d1                ; the group has its own VRAM tile
        move.l  d1,d0
        lsl.l   #8,d0
        lsl.l   #8,d0
        lsl.l   #5,d0                   ; group * 32 bytes, in the address field of the control word
        addi.l  #${vram_write(HP_VRAM):x},d0
        dc.w    $40e7,$46fc,$2700       ; interrupts off around the VRAM write
        move.l  d0,$c00004.l
        moveq   #7,d3
copy:   move.l  (a1)+,$c00000.l
        dbra    d3,copy
        dc.w    $46df
        addi.w  #${HP_VRAM // 32:x},d1
        movem.l (sp)+,d0/d3/a1
        rts''', 'BAL-07')
    b.hook(0x9DE4, L['LABEL'], '064100ffd242', 'BAL-07')

    # the battle panel: $F90C draws the picture of HP d4 at column d1; loss marks ($5EB0) are kept in the panel
    P = b.code(f'''
INIT:   movem.l d0/a0,-(sp)             ; the first panel of a battle: upload the numerals
        lea     ${a_battle:x}.l,a0
        move.w  #{len(art['battle']) // 4 - 1},d0
        dc.w    $40e7,$46fc,$2700
        move.l  #${vram_write(HP_VRAM):x},$c00004.l
in_up:  move.l  (a0)+,$c00000.l
        dbra    d0,in_up
        dc.w    $46df
        movem.l (sp)+,d0/a0
DRAW:   cmpi.w  #10,d4
        bhi.w   dr_big
        jmp     $f90c.l
dr_big: movem.l d1-d7/a1,-(sp)
        moveq   #0,d1
        move.w  d4,d1
        jsr     $6672.l                 ; decimal digits, packed
        move.w  d0,d4
        movem.l (sp),d1                 ; the caller's column again
        jsr     $665e.l
        move.w  d0,d1                   ; tile position
        jsr     $4a6c.l                 ; a0 = the engine's buffer of tile writes
        movea.l a0,a1
        bsr.w   DIGIT
        move.w  d0,d7
        bsr.w   DIGIT
        move.w  d0,d6
        moveq   #1,d3
        tst.w   d4
        bne.w   dr_three
        move.w  d6,d5                   ; two digits: the third column stays blank
        move.w  d7,d6
        move.w  #$84d7,d7
        moveq   #0,d3
        bra.w   dr_rows
dr_three: bsr.w DIGIT
        move.w  d0,d5
dr_rows: moveq  #2,d2
dr_row: move.w  d1,(a1)+
        move.w  d5,(a1)+
        addq.w  #2,d1
        move.w  d1,(a1)+
        move.w  d6,(a1)+
        addq.w  #2,d1
        move.w  d1,(a1)+
        move.w  d7,(a1)+
        addi.w  #124,d1                 ; next row of the plane
        addq.w  #1,d5
        addq.w  #1,d6
        add.w   d3,d7
        dbra    d2,dr_row
        jsr     $4a74.l
        movem.l (sp)+,d1-d7/a1
        move.w  d4,d0
        rts
DIGIT:  move.w  d4,d0                   ; the lowest digit of d4 -> its first tile; d4 moves on
        andi.w  #15,d0
        mulu.w  #3,d0
        addi.w  #${0x8000 | (HP_VRAM // 32):x},d0
        lsr.w   #4,d4
        rts
LEFT:   cmpi.w  #11,d1                  ; ten marks in columns 2..11
        bhi.w   no_mark
        jmp     $5eb0.l
RIGHT:  cmpi.w  #28,d1                  ; ten marks in columns 37..28
        blt.w   no_mark
        jmp     $5eb0.l
no_mark: rts''', 'BAL-07')
    for site, label, old in ((0xD674, 'INIT', 0xF90C), (0xD68C, 'DRAW', 0xF90C), (0xD70C, 'DRAW', 0xF90C),
                             (0xD724, 'DRAW', 0xF90C), (0xEFE2, 'LEFT', 0x5EB0), (0xF076, 'RIGHT', 0x5EB0)):
        b.repoint([site], old, P[label], 'BAL-07')


def apply(b):
    d = balance()
    experience(b, d)
    veterans(b, d)
    regeneration(b, d)
    boss_hp(b, d)
    hp_numbers(b)
