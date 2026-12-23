"""Specification 04: the combat scene (CMB-01..CMB-08, CMB-15).

Critical, deadly and magic blows of commanders, pop-up words, palette flashes, the shape of a magic strike,
our sounds next to the engine's ones, status spells made visible and the battle draw order.  The approved art
of the words and effects is in sdd/assets/effects.json, the numbers in sdd/data/combat.toml.
"""
import json, os, struct
from . import core, classes

KINDS = ['bolt', 'fire', 'ice', 'holy', 'dark', 'earth', 'wind', 'arcane', 'flame', 'arch', 'beam', 'rev', 'revy']
W_CRIT, W_DEADLY, W_MAGIC, W_SLEEP, W_CONFUSED, W_REST = range(6)
HIGH_KING = 92

# VRAM that is empty through whole battles, on the map and in the combat scene
WORD_VRAM, FX_VRAM = 0xF280, 0xF820
# RAM the original game never touches
PALETTE_SAVE, PALETTE_FLASHED = 0xFF0800, 0xFF0880
MAGIC_KEY, POPUPS, N_POPUPS = 0xFF0E00, 0xFF0E20, 4
EFFECT, FLASH_STATE, SOUND = 0xFF0E70, 0xFF0E80, 0xFF0E90


def rules():
    return core.data('combat')


def art():
    with open(os.path.join(core.ROOT, 'sdd', 'assets', 'effects.json'), encoding='utf-8') as f:
        d = json.load(f)
    return ([(bytes.fromhex(w['tiles']), w['frames']) for w in d['words']],
            {k: bytes.fromhex(v) for k, v in d['sets'].items()})


def vram_write(address):
    """the VDP control long that starts a write at this VRAM address"""
    return (((address & 0x3FFF) | 0x4000) << 16) | (address >> 14)


def popups(b):
    """CMB-04: words over the fighters; records in RAM drawn every frame, at most 4 letters in a sprite"""
    words, _ = art()
    table = b''
    for tiles, frames in words:
        n = len(tiles) // 64                        # one letter: an 8x16 column
        if n > 16:
            raise core.BuildError('CMB-04: a word has more than 16 letters')
        table += struct.pack('>IHH', b.add(tiles, 'CMB-04'), n, frames)
    a_words = b.add(table, 'CMB-04')
    a_sizes = b.add(b''.join(bytes([0, (n - 1) << 2 | 1, 0, 0]) for n in (1, 2, 3, 4)), 'CMB-04')
    b.reserve_ram(POPUPS, N_POPUPS * 16, 'pop-up records')
    L = b.code(f'''
; d0 = word: copy its letters to VRAM
UPL:    movem.l d0/d6/a1-a2,-(sp)
        lsl.w   #3,d0
        lea     ${a_words:x}.l,a1
        movea.l (a1,d0.w),a2
        move.w  4(a1,d0.w),d6
        lsl.w   #4,d6
        subq.w  #1,d6
        dc.w    $40e7,$46fc,$2700       ; interrupts off around the VRAM write
        move.l  #${vram_write(WORD_VRAM):x},$c00004.l
ul_lp:  move.l  (a2)+,$c00000.l
        dbra    d6,ul_lp
        dc.w    $46df
        movem.l (sp)+,d0/d6/a1-a2
        rts
CLEAR:  movem.l d0/a0,-(sp)
        lea     ${POPUPS:x}.l,a0
        moveq   #{N_POPUPS - 1},d0
cl_lp:  clr.w   8(a0)
        adda.w  #16,a0
        dbra    d0,cl_lp
        movem.l (sp)+,d0/a0
        rts
; d0 = word, d1 = x of its centre, d2 = y, d3 = 1 for combat scene coordinates, 0 for the map
SPAWN:  bsr.w   CLEAR
        bsr.w   UPL
; one more pop-up of the word that is already in VRAM
AGAIN:  movem.l d0-d7/a0-a1,-(sp)
        lea     ${POPUPS:x}.l,a0
        moveq   #{N_POPUPS - 1},d5
sp_lp:  tst.w   8(a0)
        beq.w   sp_ok
        adda.w  #16,a0
        dbra    d5,sp_lp
        bra.w   sp_x
sp_ok:  move.w  d0,(a0)
        clr.w   2(a0)
        move.w  d3,10(a0)
        move.w  d0,d4
        lsl.w   #3,d4
        lea     ${a_words:x}.l,a1
        move.w  4(a1,d4.w),d5
        lsl.w   #2,d5
        sub.w   d5,d1
        move.w  d1,4(a0)
        move.w  d2,6(a0)
        move.w  6(a1,d4.w),8(a0)
sp_x:   movem.l (sp)+,d0-d7/a0-a1
        rts
; d0 = 1 while a pop-up is on the screen
BUSY:   movem.l d1/a0,-(sp)
        lea     ${POPUPS:x}.l,a0
        moveq   #0,d0
        moveq   #{N_POPUPS - 1},d1
by_lp:  tst.w   8(a0)
        beq.w   by_nx
        moveq   #1,d0
by_nx:  adda.w  #16,a0
        dbra    d1,by_lp
        movem.l (sp)+,d1/a0
        rts
; every frame
TICK:   movem.l d0-d7/a0-a6,-(sp)
        lea     ${POPUPS:x}.l,a6
        moveq   #{N_POPUPS - 1},d7
tk_lp:  tst.w   8(a6)
        beq.w   tk_nx
        movem.l d7/a6,-(sp)
        bsr.w   DRAW
        movem.l (sp)+,d7/a6
tk_nx:  adda.w  #16,a6
        dbra    d7,tk_lp
        movem.l (sp)+,d0-d7/a0-a6
        rts
DRAW:   addq.w  #1,2(a6)
        move.w  2(a6),d7
        cmp.w   8(a6),d7
        bcs.w   dr_on
        clr.w   8(a6)
        rts
dr_on:  move.w  8(a6),d0
        sub.w   d7,d0
        cmpi.w  #18,d0                  ; blinks before it goes
        bcc.w   dr_vis
        btst    #1,d7
        bne.w   dr_x
dr_vis: move.w  (a6),d0
        lsl.w   #3,d0
        lea     ${a_words:x}.l,a0
        move.w  4(a0,d0.w),d6           ; letters left
        move.w  4(a6),d4
        move.w  6(a6),d5
        move.w  d7,d0                   ; rises by 8 pixels
        cmpi.w  #16,d0
        bls.w   dr_up
        moveq   #16,d0
dr_up:  lsr.w   #1,d0
        sub.w   d0,d5
        tst.w   10(a6)
        beq.w   dr_map
        sub.w   $ffff8cbe.l,d4
        sub.w   $ffff8cc0.l,d5
dr_map: move.w  #${0x8000 | WORD_VRAM // 32:x},d3
dr_lp:  move.w  d6,d7
        cmpi.w  #4,d7
        bls.w   dr_n
        moveq   #4,d7
dr_n:   sub.w   d7,d6
        subq.w  #1,d7                   ; letters in this sprite - 1
        move.w  d4,d1
        move.w  d5,d2
        lea     ${a_sizes:x}.l,a1
        move.w  d7,d0
        lsl.w   #2,d0
        adda.w  d0,a1
        jsr     $4fda.l
        move.w  d7,d0
        lsl.w   #3,d0
        add.w   d0,d4
        addq.w  #8,d4
        add.w   d7,d3
        add.w   d7,d3
        addq.w  #2,d3
        tst.w   d6
        bne.w   dr_lp
dr_x:   rts
; leaving the combat scene: its pop-ups must not stay on the map
LEAVE:  bsr.w   CLEAR
        jmp     $8a4c.l
; the Treat command (a0 = the commander): REST over him (CMB-07); the HP come at the start of the next turn
TREAT:  move.w  #$ffff,$fffff190.l
        movem.l d0-d3,-(sp)
        moveq   #0,d1
        moveq   #0,d2
        move.b  $b(a0),d1
        move.b  $c(a0),d2
        sub.w   $ffffb0b8.l,d1
        bmi.w   tr_no
        sub.w   $ffffb0ba.l,d2
        bmi.w   tr_no
        mulu.w  $ffffb0a0.l,d1
        mulu.w  $ffffb0a0.l,d2
        addq.w  #8,d1
        cmpi.w  #312,d1
        bhi.w   tr_no
        subi.w  #10,d2
        bmi.w   tr_no
        cmpi.w  #208,d2
        bhi.w   tr_no
        moveq   #{W_REST},d0
        moveq   #0,d3
        bsr.w   SPAWN
tr_no:  movem.l (sp)+,d0-d3
        rts''', 'CMB-04')
    b.hook(0xD762, L['LEAVE'], '4eb900008a4c', 'CMB-04')
    b.hook(0x1C914, L['TREAT'], '31fcfffff190', 'CMB-07')
    return L


def flashes(b):
    """CMB-05: the whole palette goes dark, white or red for a few frames and comes back"""
    b.reserve_ram(PALETTE_SAVE, 128, 'palette before a flash')
    b.reserve_ram(PALETTE_FLASHED, 128, 'palette of the flash')
    b.reserve_ram(FLASH_STATE, 8, 'flash')          # +0 frames, +2 next mode, +4 its frames, +6 active
    return b.code(f'''
; d0 = 0 dark, 1 white, 2 red for d1 frames, then mode d2 for d3 frames (d2 < 0: none)
FLASH:  movem.l d0-d1/a0-a1,-(sp)
        tst.w   ${FLASH_STATE + 6:x}.l
        bne.w   fl_on
        lea     $ffff8f92.l,a1
        lea     ${PALETTE_SAVE:x}.l,a0
        moveq   #31,d1
fl_cp:  move.l  (a1)+,(a0)+
        dbra    d1,fl_cp
fl_on:  movem.l (sp)+,d0-d1/a0-a1
        bsr.w   APPLY
        move.w  d1,${FLASH_STATE:x}.l
        move.w  d2,${FLASH_STATE + 2:x}.l
        move.w  d3,${FLASH_STATE + 4:x}.l
        move.w  #1,${FLASH_STATE + 6:x}.l
        rts
APPLY:  movem.l d0-d3/a0-a2,-(sp)
        lea     ${PALETTE_SAVE:x}.l,a0
        lea     $ffff8f92.l,a1
        lea     ${PALETTE_FLASHED:x}.l,a2
        moveq   #63,d3
ap_lp:  move.w  (a0)+,d1
        move.w  d1,d2
        lsr.w   #1,d1
        cmpi.w  #1,d0
        beq.w   ap_w
        cmpi.w  #2,d0
        beq.w   ap_r
        andi.w  #$0666,d1
        bra.w   ap_s
ap_w:   andi.w  #$0666,d1
        addi.w  #$0888,d1
        bra.w   ap_s
ap_r:   andi.w  #$0660,d1
        andi.w  #$000e,d2
        or.w    d2,d1
        ori.w   #$0008,d1
ap_s:   move.w  d1,(a1)+
        move.w  d1,(a2)+
        dbra    d3,ap_lp
        jsr     $5b62.l
        movem.l (sp)+,d0-d3/a0-a2
        rts
; every frame
TICK:   movem.l d0-d2/a0-a1,-(sp)
        tst.w   ${FLASH_STATE + 6:x}.l
        beq.w   tk_x
        subq.w  #1,${FLASH_STATE:x}.l
        bgt.w   tk_x
        move.w  ${FLASH_STATE + 2:x}.l,d0
        bmi.w   tk_end
        move.w  ${FLASH_STATE + 4:x}.l,${FLASH_STATE:x}.l
        move.w  #$ffff,${FLASH_STATE + 2:x}.l
        bsr.w   APPLY
        bra.w   tk_x
tk_end: clr.w   ${FLASH_STATE + 6:x}.l
        lea     $ffff8f92.l,a0          ; the screen may have changed meanwhile: then keep its new palette
        lea     ${PALETTE_FLASHED:x}.l,a1
        moveq   #31,d1
tk_cmp: move.l  (a0)+,d2
        cmp.l   (a1)+,d2
        bne.w   tk_x
        dbra    d1,tk_cmp
        lea     ${PALETTE_SAVE:x}.l,a0
        lea     $ffff8f92.l,a1
        moveq   #31,d1
tk_cp:  move.l  (a0)+,(a1)+
        dbra    d1,tk_cp
        jsr     $5b62.l
tk_x:   movem.l (sp)+,d0-d2/a0-a1
        rts''', 'CMB-05')


def sounds(b, d):
    """CMB-06: our effects through the Z80 mailbox, not cut off by the engine's clash and death cries"""
    # +0 window A, +2 waiting command, +4 last, +6 age, +8 window B, +10 frames until the main theme
    b.reserve_ram(SOUND, 12, 'sound windows')
    windows = b''.join(struct.pack('>HHH', int(s, 0), frames, 8 * channel)
                       for s, (frames, channel) in d['protect'].items())
    a_win = b.add(windows + bytes(2), 'CMB-06')
    A, QUEUE, LAST, AGE, LATE = (SOUND + k for k in (0, 2, 4, 6, 10))
    MAIN_THEME = 0x10
    L = b.code(f'''
; d0 = effect: not twice within 20 frames, not over a longer one on its channel, never lost
SFX:    movem.l d0-d1/a0,-(sp)
        tst.w   $ffff8008.l
        beq.w   sx_x
        andi.w  #$ff,d0
        cmp.w   ${LAST:x}.l,d0
        bne.w   sx_new
        tst.w   ${AGE:x}.l
        bne.w   sx_x
sx_new: move.w  d0,${LAST:x}.l
        move.w  #20,${AGE:x}.l
        lea     ${a_win:x}.l,a0
sx_wl:  move.w  (a0)+,d1
        beq.w   sx_put
        cmp.w   d1,d0
        beq.w   sx_wf
        addq.l  #4,a0
        bra.w   sx_wl
sx_wf:  move.w  (a0)+,d1
        move.w  (a0),d0
        lea     ${A:x}.l,a0
        adda.w  d0,a0
        cmp.w   (a0),d1
        bcs.w   sx_x
        move.w  d1,(a0)
        move.w  2(sp),d0
        andi.w  #$ff,d0
sx_put: bsr.w   PUT
        bne.w   sx_x
        move.w  d0,${QUEUE:x}.l
sx_x:   movem.l (sp)+,d0-d1/a0
        rts
; d0 = music track (story events, CAM-02): only while the music is on ($AEAA)
MUS:    movem.l d0,-(sp)
        tst.w   $ffff8008.l
        beq.w   mu_x
        tst.w   $ffffaeaa.l
        beq.w   mu_x
        bsr.w   PUT
        bne.w   mu_x
        move.w  d0,${QUEUE:x}.l
mu_x:   movem.l (sp)+,d0
        rts
; d0 = a command for the Z80 driver, written when it has taken the previous one; Z=1: the mailbox stayed busy
PUT:    movem.l d1-d2,-(sp)
        move.w  #200,d2
pt_lp:  move.w  #$100,$a11100.l
pt_w:   btst    #0,$a11100.l
        bne.w   pt_w
        tst.b   $a01fff.l
        beq.w   pt_put
        move.w  #0,$a11100.l
        moveq   #15,d1
pt_d:   dbra    d1,pt_d
        dbra    d2,pt_lp
        moveq   #0,d1
        movem.l (sp)+,d1-d2
        rts
pt_put: move.b  #0,$a01ffe.l
        move.b  d0,$a01fff.l
        move.w  #0,$a11100.l
        moveq   #1,d1
        movem.l (sp)+,d1-d2
        rts
; every frame: the windows run down, a command that found the mailbox busy goes now
TICK:   movem.l d0,-(sp)
        tst.w   ${A:x}.l
        beq.w   tk_1
        subq.w  #1,${A:x}.l
tk_1:   tst.w   ${A + 8:x}.l
        beq.w   tk_2
        subq.w  #1,${A + 8:x}.l
tk_2:   tst.w   ${LATE:x}.l
        beq.w   tk_l
        subq.w  #1,${LATE:x}.l
        bne.w   tk_l
        moveq   #{MAIN_THEME},d0
        bsr.w   MUS
tk_l:   tst.w   ${AGE:x}.l
        beq.w   tk_3
        subq.w  #1,${AGE:x}.l
tk_3:   move.w  ${QUEUE:x}.l,d0
        beq.w   tk_x
        tst.w   $ffff8008.l
        beq.w   tk_x
        bsr.w   PUT
        beq.w   tk_x
        clr.w   ${QUEUE:x}.l
tk_x:   movem.l (sp)+,d0
        rts
; the engine's clash (d1 = $28) and class death cries come here: dropped while our sound holds that channel
ENGINE: tst.w   $ffff8008.l
        beq.w   en_x
        movem.l d0/a0,-(sp)
        lea     ${A:x}.l,a0
        move.w  d1,d0
        andi.w  #$ff,d0
        cmpi.w  #$21,d0
        beq.w   en_b
        cmpi.w  #$22,d0
        beq.w   en_b
        cmpi.w  #$25,d0
        beq.w   en_b
        cmpi.w  #$34,d0
        beq.w   en_b
        cmpi.w  #$35,d0
        bne.w   en_t
en_b:   addq.l  #8,a0                   ; channel B
en_t:   tst.w   (a0)
        bne.w   en_n
        move.w  d1,d0
        bsr.w   PUT
en_n:   movem.l (sp)+,d0/a0
en_x:   rts''', 'CMB-06')
    # the engine's four places that play a sound themselves; each starts with tst.w $ffff8008
    clash = ('move.l d1,-(sp)\n moveq #$28,d1\n', '\n move.l (sp)+,d1')
    for site, end, pre, post in ((0xE8F6, 0xE928) + clash, (0x0DFC, 0x0E2E) + clash,
                                 (0xEF7A, 0xEFAA, '', ''), (0xF00E, 0xF03E, '', '')):
        code, _ = core.asm(f"{pre} jsr ${L['ENGINE']:x}.l{post}\n bra.w ${end:x}", site)
        if b.orig[site:site + 6] != bytes.fromhex('4a79ffff8008'):
            raise core.BuildError(f'CMB-06: no sound call at ${site:X}')
        b.patch(site, code + bytes.fromhex('4e71') * ((end - site - len(code)) // 2), b.orig[site:end], 'CMB-06')
    return dict(L, late=LATE)


def strikes(b, d, pop, flash, sound):
    """CMB-03: the magic strike takes the shape of the caster's first spell (or of the class)"""
    _, sets = art()
    a_sets = b.add(b''.join(sets[k] for k in KINDS), 'CMB-03')
    a_spell = b.add(bytes(KINDS.index(d['spell_kind'].get(str(s), 'dark')) for s in range(32)), 'CMB-03')
    a_class = b.add(bytes(KINDS.index(d['class_kind'][str(c)]) if str(c) in d['class_kind'] else 0xFF
                          for c in range(classes.N)), 'CMB-03')
    a_impact = b.add(b''.join(struct.pack('>HH', *d['impact'][k]) for k in KINDS), 'CMB-06')
    a_32 = b.add(bytes([0, 15, 0, 0]), 'CMB-03')             # one 32x32 sprite
    b.reserve_ram(EFFECT, 8, 'magic strike')                 # +0 kind+1, +2 frame, +4 x, +6 y
    tile = 0x8000 | FX_VRAM // 32
    fire = KINDS.index('fire')
    return b.code(f'''
; d0 = kind: its 32 tiles to VRAM
UPLOAD: movem.l d0-d1/a0,-(sp)
        mulu.w  #1024,d0
        lea     ${a_sets:x}.l,a0
        adda.l  d0,a0
        move.w  #255,d1
        dc.w    $40e7,$46fc,$2700
        move.l  #${vram_write(FX_VRAM):x},$c00004.l
up_lp:  move.l  (a0)+,$c00000.l
        dbra    d1,up_lp
        dc.w    $46df
        movem.l (sp)+,d0-d1/a0
        rts
; a1 = the caster's record, a4 = the soldier it strikes
CAST:   movem.l d0-d3/a0-a1,-(sp)
        moveq   #0,d0
        move.b  (a1),d0
        lea     ${a_class:x}.l,a0
        moveq   #0,d1
        move.b  (a0,d0.w),d1
        cmpi.w  #$ff,d1
        bne.w   ca_k
        lsl.w   #7,d0
        lea     ${b.shared['class_table']:x}.l,a0
        lea     $68(a0,d0.w),a0         ; the class's spell slots
        moveq   #3,d2
        moveq   #{KINDS.index('dark')},d1
ca_lp:  move.w  (a0)+,d0
        ble.w   ca_nx
        cmpi.w  #32,d0
        bcc.w   ca_nx
        lea     ${a_spell:x}.l,a1
        moveq   #0,d1
        move.b  (a1,d0.w),d1
        bra.w   ca_k
ca_nx:  dbra    d2,ca_lp
ca_k:   tst.w   d1                      ; lightning is heard as thunder only
        beq.w   ca_s
        moveq   #{d['sound']['cast']},d0
        jsr     ${sound['SFX']:x}.l
ca_s:   move.w  d1,d0
        bsr.w   UPLOAD
        addq.w  #1,d1
        move.w  d1,${EFFECT:x}.l
        clr.w   ${EFFECT + 2:x}.l
        move.w  $a(a4),${EFFECT + 4:x}.l
        move.w  $c(a4),d0
        addi.w  #112,d0
        move.w  d0,${EFFECT + 6:x}.l
        cmpi.w  #{fire + 1},d1
        beq.w   ca_x
        moveq   #1,d0
        moveq   #4,d1
        moveq   #0,d2
        moveq   #8,d3
        jsr     ${flash['FLASH']:x}.l
ca_x:   movem.l (sp)+,d0-d3/a0-a1
        rts
; every frame: a column that falls (or a ball that flies) and the burst where it lands
TICK:   movem.l d0-d7/a0-a1/a3,-(sp)
        lea     ${EFFECT:x}.l,a3
        move.w  (a3),d6
        beq.w   tk_x
        addq.w  #1,2(a3)
        move.w  2(a3),d7
        cmpi.w  #44,d7
        bcs.w   tk_on
        clr.w   (a3)
        bra.w   tk_x
tk_on:  move.w  d6,d0
        subq.w  #1,d0
        lsl.w   #2,d0
        lea     ${a_impact:x}.l,a0
        cmp.w   (a0,d0.w),d7
        bne.w   tk_ns
        move.w  2(a0,d0.w),d0
        jsr     ${sound['SFX']:x}.l
tk_ns:  move.w  4(a3),d4
        move.w  6(a3),d5
        cmpi.w  #{fire + 1},d6
        beq.w   tk_fire
        cmpi.w  #26,d7
        bcc.w   tk_burst
        move.w  d7,d0                   ; the column grows downwards to the victim
        mulu.w  #24,d0
        addi.w  #16,d0
        cmp.w   d5,d0
        bls.w   tk_c1
        move.w  d5,d0
tk_c1:  subi.w  #32,d0
        moveq   #0,d6
tk_col: cmpi.w  #$ffe0,d0
        ble.w   tk_burst
        move.w  d4,d1
        subi.w  #16,d1
        move.w  d0,d2
        move.w  d7,d3
        lsr.w   #1,d3
        add.w   d6,d3
        andi.w  #1,d3
        lsl.w   #8,d3
        lsl.w   #3,d3                   ; $800: mirrored every other piece and step
        addi.w  #${tile:x},d3
        lea     ${a_32:x}.l,a1
        movem.l d0/d4-d7,-(sp)
        jsr     $4fda.l
        movem.l (sp)+,d0/d4-d7
        subi.w  #32,d0
        addq.w  #1,d6
        bra.w   tk_col
tk_fire:
        cmpi.w  #16,d7
        bcc.w   tk_burst
        move.w  d7,d1
        lsl.w   #2,d1
        add.w   d4,d1
        subi.w  #64,d1
        move.w  d5,d2
        addi.w  #16,d2
        mulu.w  d7,d2
        lsr.w   #4,d2
        subi.w  #32,d2
        move.w  #${tile:x},d3
        bsr.w   QUAD
        bra.w   tk_x
tk_burst:
        moveq   #4,d0
        cmpi.w  #{fire + 1},(a3)
        bne.w   tk_b1
        moveq   #16,d0
        cmp.w   d0,d7
        bne.w   tk_b1
        movem.l d0-d3,-(sp)
        moveq   #2,d0
        moveq   #10,d1
        moveq   #-1,d2
        moveq   #0,d3
        jsr     ${flash['FLASH']:x}.l
        movem.l (sp)+,d0-d3
tk_b1:  cmp.w   d0,d7
        bcs.w   tk_x
        cmpi.w  #40,d7
        bcc.w   tk_x
        btst    #1,d7                   ; flickers
        beq.w   tk_x
        move.w  d4,d1
        move.w  d5,d2
        subi.w  #16,d2
        move.w  #${tile + 16:x},d3
        bsr.w   QUAD
tk_x:   movem.l (sp)+,d0-d7/a0-a1/a3
        rts
; four mirrored 32x32 quarters around d1, d2 (d3 = tile word of the upper left one)
QUAD:   movem.l d0-d4/a0-a1,-(sp)
        move.w  d1,d4
        subi.w  #32,d1
        subi.w  #32,d2
        bsr.w   ONEQ
        move.w  d4,d1
        ori.w   #$800,d3
        bsr.w   ONEQ
        addi.w  #32,d2
        ori.w   #$1000,d3
        bsr.w   ONEQ
        subi.w  #32,d1
        andi.w  #$f7ff,d3
        bsr.w   ONEQ
        movem.l (sp)+,d0-d4/a0-a1
        rts
ONEQ:   movem.l d1-d4,-(sp)
        lea     ${a_32:x}.l,a1
        jsr     $4fda.l
        movem.l (sp)+,d1-d4
        rts''', 'CMB-03')


def blows(b, d, pop, flash, sound, strike):
    """CMB-01..03, CMB-08: the extra harm of critical, deadly and magic blows of commanders"""
    b.reserve_ram(MAGIC_KEY, 10, 'magic strike of this battle')     # attacker, defender, turn
    c = d['chance']
    L = b.code(f'''
; d6 = level (0..9), d0 = roll 0..999 -> d7 = 2 deadly, 1 critical, 0 neither
CHANCE: move.w  d6,d4
        mulu.w  #{c['deadly'][1]},d4
        addi.w  #{c['deadly'][0]},d4
        moveq   #2,d7
        cmp.w   d4,d0
        bcs.w   ch_x
        move.w  d6,d3
        mulu.w  #{c['critical'][1]},d3
        addi.w  #{c['critical'][0]},d3
        add.w   d4,d3
        moveq   #1,d7
        cmp.w   d3,d0
        bcs.w   ch_x
        moveq   #0,d7
ch_x:   rts
; d0 = class -> d0 = 1 for a commander (a mercenary troop never strikes critically)
ISCMD:  cmpi.w  #65,d0
        bcs.w   ic_y
        cmpi.w  #91,d0
        bcs.w   ic_n
        cmpi.w  #113,d0
        bcs.w   ic_y
        cmpi.w  #{classes.MERC_COMMANDER},d0
        beq.w   ic_y
ic_n:   moveq   #0,d0
        rts
ic_y:   moveq   #1,d0
        rts
; instead of the hit roll of a melee clash: a6, a2 = the two soldiers; d1 = a6 falls, d2 = a2 falls
CLASH:  jsr     $ed54.l
        movem.l d0-d7/a0-a5,-(sp)
        tst.w   d2
        beq.w   cr_b
        movea.l a6,a3
        movea.l a2,a4
        bsr.w   KILLED
cr_b:   move.w  d1,d0
        or.w    d2,d0
        bne.w   cr_c
        movea.l a6,a3
        movea.l a2,a4
        bsr.w   MISSED
        bra.w   cr_x
cr_c:   tst.w   d1
        beq.w   cr_x
        btst    #7,$22(a2)
        bne.w   cr_x
        movea.l a2,a3
        movea.l a6,a4
        bsr.w   KILLED
cr_x:   movem.l (sp)+,d0-d7/a0-a5
        rts
; one-sided blows (commanders, arrows, charges): a6 strikes $28(a6), d2 = it falls
BLOW:   jsr     $ed54.l
        movem.l d0-d7/a0-a5,-(sp)
        tst.w   $28(a6)
        beq.w   bl_x
        movea.l a6,a3
        movea.w $28(a6),a4
        tst.w   d2
        beq.w   bl_m
        bsr.w   KILLED
        bra.w   bl_x
bl_m:   bsr.w   MISSED
bl_x:   movem.l (sp)+,d0-d7/a0-a5
        rts
; a3 = who struck, a4 = whom
MISSED: bsr.w   LEVEL
        bra.w   MAGIC
KILLED: bsr.w   LEVEL
        move.b  $22(a4),d0              ; the striking side's fighting unit
        lea     $ffffe3fa.l,a0
        btst    #0,d0
        bne.w   kl_a
        lea     $ffffe442.l,a0
kl_a:   movea.l (a0),a0
        moveq   #0,d0
        move.b  (a0),d0
        bsr.w   ISCMD
        beq.w   MAGIC                   ; CMB-01: only commanders in person
        jsr     $6722.l
        andi.l  #$ffff,d0
        divu.w  #1000,d0
        swap    d0
        bsr.w   CHANCE
        tst.w   d7
        beq.w   MAGIC
        moveq   #{W_CRIT},d0
        cmpi.w  #1,d7
        beq.w   kl_go
        moveq   #{W_DEADLY},d0
kl_go:  move.w  d0,d5
        bsr.w   LOOK
        move.w  d5,d0
        bsr.w   WHERE
        moveq   #1,d3
        jsr     ${pop['SPAWN']:x}.l
        btst    #4,$23(a4)
        beq.w   EXTRA
        bra.w   WOUND
; d7 = 1: a sharp dark flash and the short ring; 2: white, then blood red, and the crash
LOOK:   movem.l d0-d3,-(sp)
        cmpi.w  #2,d7
        beq.w   lk_d
        moveq   #{d['sound']['critical']},d0
        jsr     ${sound['SFX']:x}.l
        moveq   #0,d0
        moveq   #8,d1
        moveq   #-1,d2
        moveq   #0,d3
        bra.w   lk_go
lk_d:   moveq   #{d['sound']['deadly']},d0
        jsr     ${sound['SFX']:x}.l
        moveq   #1,d0
        moveq   #5,d1
        moveq   #2,d2
        moveq   #14,d3
lk_go:  jsr     ${flash['FLASH']:x}.l
        movem.l (sp)+,d0-d3
        rts
; d6 = level of the striking side's commander, at most 9
LEVEL:  lea     $ffffe3ea.l,a0
        btst    #0,$22(a4)
        bne.w   lv_a
        lea     $ffffe432.l,a0
lv_a:   move.w  (a0),d6
        cmpi.w  #9,d6
        bls.w   lv_x
        moveq   #9,d6
lv_x:   rts
; d1, d2 = over the striking side's commander, or over the striker when no commander is in the scene
WHERE:  movem.l d0/d4/d6/a0,-(sp)
        move.w  $a(a3),d1
        addq.w  #8,d1
        move.w  $c(a3),d2
        addi.w  #78,d2
        move.b  $22(a4),d6
        andi.b  #1,d6
        movea.w #$9d12,a0
        move.w  #59,d4
wr_lp:  tst.w   (a0)
        beq.w   wr_nx
        tst.w   $36(a0)
        beq.w   wr_nx
        btst    #4,$23(a0)
        beq.w   wr_nx
        btst    #2,$22(a0)
        bne.w   wr_nx
        move.b  $22(a0),d0
        andi.b  #1,d0
        cmp.b   d6,d0
        beq.w   wr_nx
        move.w  $a(a0),d1
        addq.w  #8,d1
        move.w  $c(a0),d2
        addi.w  #78,d2
        bra.w   wr_cl
wr_nx:  adda.w  #$4a,a0
        dbra    d4,wr_lp
wr_cl:  cmpi.w  #60,d1
        bge.w   wr_l
        moveq   #60,d1
wr_l:   cmpi.w  #260,d1
        ble.w   wr_x
        move.w  #260,d1
wr_x:   movem.l (sp)+,d0/d4/d6/a0
        rts
; a commander a4 loses d7 more HP, counted like real hits, never the last one (the blow itself takes it)
WOUND:  subq.w  #1,d7
wd_lp:  cmpi.w  #1,$2c(a4)
        bls.w   wd_x
        exg     a4,a6
        jsr     $ef48.l
        exg     a4,a6
        subq.w  #1,$2c(a4)
        dbra    d7,wd_lp
wd_x:   rts
; d7 more soldiers of a4's side fall: the nearest ones that are not fighting
EXTRA:  move.b  $22(a4),d6
        andi.b  #1,d6
        subq.w  #1,d7
ex_lp:  suba.l  a5,a5
        move.w  #$7fff,d5
        movea.w #$9d12,a0
        move.w  #59,d4
ex_sc:  tst.w   (a0)
        beq.w   ex_nx
        cmpa.l  a0,a4
        beq.w   ex_nx
        cmpa.l  a0,a3
        beq.w   ex_nx
        tst.w   $36(a0)
        beq.w   ex_nx
        tst.w   $28(a0)
        bne.w   ex_nx
        btst    #2,$22(a0)
        bne.w   ex_nx
        btst    #4,$23(a0)
        bne.w   ex_nx
        move.b  $22(a0),d0
        andi.b  #1,d0
        cmp.b   d6,d0
        bne.w   ex_nx
        move.w  $e(a0),d0
        sub.w   $e(a4),d0
        bpl.w   ex_a
        neg.w   d0
ex_a:   move.w  $12(a0),d1
        sub.w   $12(a4),d1
        bpl.w   ex_b
        neg.w   d1
ex_b:   add.w   d1,d0
        cmp.w   d5,d0
        bcc.w   ex_nx
        move.w  d0,d5
        movea.l a0,a5
ex_nx:  adda.w  #$4a,a0
        dbra    d4,ex_sc
        cmpa.l  #0,a5
        beq.w   ex_end
        movea.w $36(a5),a1
        move.w  $18(a1),(a5)
        exg     a5,a6
        jsr     $f4d4.l
        exg     a5,a6
        clr.w   $32(a5)
        dbra    d7,ex_lp
ex_end: rts
; a spellcaster commander in person: a rare strike, once a battle (CMB-03); the High King always (CMB-08)
MAGIC:  lea     $ffffe3fa.l,a0
        btst    #0,$22(a4)
        bne.w   mg_a
        lea     $ffffe442.l,a0
mg_a:   movea.l (a0),a1
        moveq   #0,d0
        move.b  (a1),d0
        move.w  d0,d4
        bsr.w   ISCMD
        beq.w   mg_no
        lsl.w   #7,d4
        lea     ${b.shared['class_table']:x}.l,a0
        tst.w   4(a0,d4.w)              ; the class has magic points
        beq.w   mg_no
        move.l  $ffffe3fa.l,d0
        cmp.l   ${MAGIC_KEY:x}.l,d0
        bne.w   mg_new
        move.l  $ffffe442.l,d0
        cmp.l   ${MAGIC_KEY + 4:x}.l,d0
        bne.w   mg_new
        move.w  $ffffaeb2.l,d0
        cmp.w   ${MAGIC_KEY + 8:x}.l,d0
        beq.w   mg_no
mg_new: cmpi.b  #{HIGH_KING},(a1)
        beq.w   mg_yes
        jsr     $6722.l
        andi.l  #$ffff,d0
        divu.w  #1000,d0
        swap    d0
        move.w  d6,d1
        mulu.w  #{c['magic'][1]},d1
        addi.w  #{c['magic'][0]},d1
        cmp.w   d1,d0
        bcc.w   mg_no
mg_yes: move.l  $ffffe3fa.l,${MAGIC_KEY:x}.l
        move.l  $ffffe442.l,${MAGIC_KEY + 4:x}.l
        move.w  $ffffaeb2.l,${MAGIC_KEY + 8:x}.l
        jsr     ${strike['CAST']:x}.l
        moveq   #{W_MAGIC},d0
        bsr.w   WHERE
        moveq   #1,d3
        jsr     ${pop['SPAWN']:x}.l
        moveq   #2,d7
        btst    #4,$23(a4)
        beq.w   EXTRA
        bra.w   WOUND
mg_no:  rts''', 'CMB-01')
    b.hook(0xE970, L['CLASH'], '4eb90000ed54', 'CMB-01')
    for site in (0x0D4C, 0x18C8, 0x1FD4, 0x25C8, 0x2B8A, 0x3204, 0x39A6):
        b.hook(site, L['BLOW'], '4eb90000ed54', 'CMB-01')
    return L


def status(b, pop):
    """CMB-07: sleep and confusion are announced and stay visible on the map"""
    def source(after):
        cast = '\n'.join(f'''{name}:    movem.l d0-d7/a0-a2,-(sp)
        moveq   #{word},d0
        bra.w   go''' for name, word in (('SLEEP', W_SLEEP), ('CONF', W_CONFUSED)))
        return f'''
; after a spell: Requiem (20, a mass Sleep) gets the Sleep animation too
CHAIN:  cmpi.w  #12,$fffff120.l
        beq.w   st_s
        cmpi.w  #20,$fffff120.l
        beq.w   st_s
        jmp     $1cc26.l
st_s:   move.l  #$1cca0,$ffff8010.l
        rts
; states instead of $1D4F0: the sparkles and a word over every victim, then wait until both are gone
{cast}
go:     move.w  d0,d6
        move.w  #$b1,d1
        move.w  #$a000,d2
        jsr     $53b4.l
        move.w  d6,d0
        jsr     ${pop['CLEAR']:x}.l
        jsr     ${pop['UPL']:x}.l
        lea     $fffff234.l,a2
        moveq   #3,d7
ws_lp:  move.w  (a2)+,d1
        bmi.w   ws_end
        move.w  (a2)+,d2
        jsr     $1d546.l
        tst.w   d7
        bmi.w   ws_lp
        sub.w   $ffffb0b8.l,d1
        move.w  $ffffb0a0.l,d4
        mulu.w  d4,d1
        addq.w  #8,d1
        sub.w   $ffffb0ba.l,d2
        mulu.w  d4,d2
        subi.w  #10,d2
        moveq   #0,d3
        move.w  d6,d0
        jsr     ${pop['AGAIN']:x}.l
        subq.w  #1,d7
        bra.w   ws_lp
ws_end: movem.l (sp)+,d0-d7/a0-a2
        move.l  #${after:x},$ffff8010.l
        rts
WAIT:   movem.l d0-d7/a0-a6,-(sp)
        move.w  #$3b54,d1
        jsr     $65ae.l
        tst.w   d0
        bne.w   wt_go
        jsr     ${pop['BUSY']:x}.l
        tst.w   d0
        bne.w   wt_go
        movem.l (sp)+,d0-d7/a0-a6
        jsr     $4878.l
        rts
wt_go:  movem.l (sp)+,d0-d7/a0-a6
        rts
; map tiles of a unit (a0, d1 = tile word): asleep greyed like one that has acted, confused facing the
; other side.  Z=0: drawn facing left
LOOK:   moveq   #0,d0
        btst    #0,2(a0)
        bne.w   md_g
        btst    #2,2(a0)
        bne.w   md_g
        btst    #5,2(a0)
        beq.w   md_c
md_g:   move.w  #$2000,d0
md_c:   or.w    d0,d1
        moveq   #0,d0
        cmpi.b  #8,9(a0)
        bcs.w   md_s
        moveq   #1,d0
md_s:   btst    #4,2(a0)
        beq.w   md_x
        eori.w  #1,d0
md_x:   tst.w   d0
        rts'''
    size = len(core.asm(source(0), core.ORIG_SIZE)[0])
    a = b.alloc(size, 'CMB-07')
    _, labels = core.asm(source(0), a)
    blob, L = core.asm(source(labels['WAIT']), a)
    b.rom[a:a + size] = blob
    b.hook(0x1CC12, L['CHAIN'], '0c78000cf120', 'CMB-07', call=False)
    for site, name in ((0x1CCAA, 'SLEEP'), (0x1CCC2, 'CONF')):
        b.patch(site, bytes.fromhex('203c') + struct.pack('>I', L[name]), '203c0001d4f0', 'CMB-07')
    old = '303c2000082800000002660c0828000200026604303c000082400c28000800096c18'
    new = bytes.fromhex('4eb9') + struct.pack('>I', L['LOOK']) + bytes.fromhex('66000032') + bytes.fromhex('4e71') * 12
    b.patch(0x98D2, new, old, 'CMB-07')
    return L


def draw_order(b):
    """CMB-15: fighters are drawn before explosions, explosions before dust and shots, so that a line with too
    many sprites loses an effect and not a soldier"""
    L = b.code('''
; instead of the comparison of the battle sort: a4, a5 = two objects; Z=0: swap them
COMPARE:
        move.l  a0,-(sp)
        move.l  d1,-(sp)
        movea.l a4,a0
        bsr.w   RANK
        move.w  d0,d1
        movea.l a5,a0
        bsr.w   RANK
        cmp.w   d1,d0
        blt.w   sc_sw
        bgt.w   sc_no
        btst    #5,$23(a5)
        bne.w   sc_sw
        move.w  $12(a4),d0
        cmp.w   $12(a5),d0
        bgt.w   sc_no
sc_sw:  moveq   #1,d0
        bra.w   sc_x
sc_no:  moveq   #0,d0
sc_x:   move.l  (sp)+,d1
        movea.l (sp)+,a0
        tst.w   d0
        rts
; 0 fighter (it has a class table), 1 explosion, 2 dust or shot
RANK:   moveq   #0,d0
        tst.w   $36(a0)
        bne.w   rk_x
        moveq   #2,d0
        btst    #5,$23(a0)
        beq.w   rk_x
        moveq   #1,d0
rk_x:   rts''', 'CMB-15')
    new = bytes.fromhex('4eb9') + struct.pack('>I', L['COMPARE']) + bytes.fromhex('670e6008') + bytes.fromhex('4e71') * 4
    old = b.orig[0xEC02:0xEC14]
    b.patch(0xEC02, new, old, 'CMB-15')
    return L


def apply(b):
    from . import attacks          # it needs the routines made here
    d = rules()
    pop = popups(b)
    flash = flashes(b)
    sound = sounds(b, d)
    strike = strikes(b, d, pop, flash, sound)
    blow = blows(b, d, pop, flash, sound, strike)
    state = status(b, pop)
    order = draw_order(b)
    b.shared['combat'] = dict(pop=pop, flash=flash, sound=sound, strike=strike, blow=blow, status=state, order=order)
    attacks.apply(b)
    main = b.code(f'''
; the main loop's call of the effect objects, then our things
TICK:   jsr     $6432.l
        jsr     ${b.shared['quiet']:x}.l
        jsr     ${pop['TICK']:x}.l
        jsr     ${strike['TICK']:x}.l
        jsr     ${flash['TICK']:x}.l
        jmp     ${sound['TICK']:x}.l''', 'CMB-04')
    b.hook(0x4778, main['TICK'], '4eb900006432', 'CMB-04')
