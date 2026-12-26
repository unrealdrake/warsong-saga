"""Battle mechanics of Warsong Saga that live in the engine's code:

* one enemy side: the original split enemies into two factions by character id (monsters >= 74, reinforcements
  >= 68) and the two fought each other; the Saga reuses those ids for ordinary enemies
* HP above 10 extends survival without increasing the attack budget
* critical / deadly blows in melee and a rare magic strike in the combat scene, announced by a pop-up text
* status spells made visible: pop-up text over the victims, sleeping units greyed, confused units face the other way
* AI: commanders and troops decide whether to rest/heal with some randomness and look at the battle around them
"""
import os, struct, random
from asm68k import assemble

# ---------------------------------------------------------------- pop-up words (8x16 sprite letters)
FONT = {   # 5x7
    'A': ['.###.', '#...#', '#...#', '#####', '#...#', '#...#', '#...#'],
    'C': ['.###.', '#...#', '#....', '#....', '#....', '#...#', '.###.'],
    'D': ['####.', '#...#', '#...#', '#...#', '#...#', '#...#', '####.'],
    'E': ['#####', '#....', '#....', '####.', '#....', '#....', '#####'],
    'F': ['#####', '#....', '#....', '####.', '#....', '#....', '#....'],
    'G': ['.###.', '#...#', '#....', '#.###', '#...#', '#...#', '.###.'],
    'I': ['.###.', '..#..', '..#..', '..#..', '..#..', '..#..', '.###.'],
    'K': ['#...#', '#..#.', '#.#..', '##...', '#.#..', '#..#.', '#...#'],
    'L': ['#....', '#....', '#....', '#....', '#....', '#....', '#####'],
    'M': ['#...#', '##.##', '#.#.#', '#.#.#', '#...#', '#...#', '#...#'],
    'N': ['#...#', '##..#', '#.#.#', '#..##', '#...#', '#...#', '#...#'],
    'O': ['.###.', '#...#', '#...#', '#...#', '#...#', '#...#', '.###.'],
    'P': ['####.', '#...#', '#...#', '####.', '#....', '#....', '#....'],
    'R': ['####.', '#...#', '#...#', '####.', '#.#..', '#..#.', '#...#'],
    'S': ['.####', '#....', '#....', '.###.', '....#', '....#', '####.'],
    'T': ['#####', '..#..', '..#..', '..#..', '..#..', '..#..', '..#..'],
    'U': ['#...#', '#...#', '#...#', '#...#', '#...#', '#...#', '.###.'],
    'Y': ['#...#', '#...#', '.#.#.', '..#..', '..#..', '..#..', '..#..'],
    '!': ['..#..', '..#..', '..#..', '..#..', '..#..', '.....', '..#..'],
    'В': ['####.', '#...#', '#...#', '####.', '#...#', '#...#', '####.'],
    'Н': ['#...#', '#...#', '#...#', '#####', '#...#', '#...#', '#...#'],
    'Г': ['#####', '#....', '#....', '#....', '#....', '#....', '#....'],
    'Д': ['..##.', '.#.#.', '.#.#.', '.#.#.', '.#.#.', '#####', '#...#'],
    'И': ['#...#', '#...#', '#..##', '#.#.#', '##..#', '#...#', '#...#'],
    'Л': ['..###', '.#..#', '.#..#', '.#..#', '.#..#', '.#..#', '#...#'],
    'П': ['#####', '#...#', '#...#', '#...#', '#...#', '#...#', '#...#'],
    'Ы': ['#...#', '#...#', '#...#', '###.#', '#.#.#', '#.#.#', '###.#'],
    'Ь': ['#....', '#....', '#....', '####.', '#...#', '#...#', '####.'],
    'У': ['#...#', '#...#', '#...#', '.####', '....#', '#...#', '.###.'],
    'Х': ['#...#', '#...#', '.#.#.', '..#..', '.#.#.', '#...#', '#...#'],
    'Я': ['.####', '#...#', '#...#', '.####', '..#.#', '.#..#', '#...#'],
    '.': ['.....', '.....', '.....', '.....', '.....', '.....', '..#..'],
    ' ': ['.....'] * 7,
}
FONT.update({ru: FONT[en] for ru, en in zip('АЕКМОРСТ', 'AEKMOPCT')})     # letters shared with Latin
# line-0 palette (same in the map and the combat scene; colours are 0BGR): 15 white, 7 gold, 3 orange,
# 8 red, 4 dark red, 5 light blue, 6 blue, 11 magenta, 12 purple, 14 black
STYLES = {'gold': (15, 7, 3), 'blood': (15, 8, 4), 'ice': (15, 5, 6), 'arcane': (15, 11, 12)}
# id: (text, style, frames on screen)
WORDS = [('КРИТ. УДАР!', 'gold', 80), ('СМЕРТЕЛЬНО!', 'blood', 95), ('УДАР МАГИИ!', 'arcane', 95),
         ('СПИТ', 'ice', 75), ('СМЯТЕНИЕ', 'arcane', 75), ('ОТДЫХ', 'ice', 70)]
W_CRIT, W_DEADLY, W_MAGIC, W_SLEEP, W_CONF, W_REST = range(6)
VRAM = 0xF280            # empty through whole battles in the map and the combat scene; the sprite table is $F000-$F27F
MAXCH = 16


FONT.update({   # letters that bold badly from 5x7: drawn bold by hand (6 or 7 wide)
    'М': ['#.....#', '##...##', '###.###', '##.#.##', '##...##', '##...##', '##...##'],
    'Д': ['.####.', '.#..#.', '.#..#.', '.#..#.', '.#..#.', '######', '#....#'],
    'Ы': ['##...##', '##...##', '##...##', '####.##', '##.#.##', '##.#.##', '####.##'],
})


def letter_tiles(ch, style):
    """one letter -> two 8x8 tiles (top, bottom), 4bpp, column of an 8x16 sprite"""
    g = FONT[ch]
    rows = []
    for k, r in enumerate(g):                    # bold (6 wide), rows stretched to 10 high
        if len(r) > 5:                           # drawn bold already (its holes would close up)
            b = [c == '#' for c in r]
        else:
            b = [r[x] == '#' or (x > 0 and r[x - 1] == '#') for x in range(5)] + [r[4] == '#']
        rows += [b] * (2 if k in (1, 3, 5) else 1)
    H = len(rows)
    cell = [[0] * 8 for _ in range(16)]
    y0 = 3
    hi, mid, lo = STYLES[style]
    for y in range(H):
        for x in range(len(rows[y])):
            if rows[y][x]:
                col = hi if y < 3 else mid if y < 7 else lo
                cell[y0 + y][(8 - len(rows[y])) // 2 + x] = col
    for y in range(16):                           # black outline
        for x in range(8):
            if cell[y][x] == 0 and any(0 <= y + dy < 16 and 0 <= x + dx < 8 and cell[y + dy][x + dx] not in (0, 14)
                                       for dy in (-1, 0, 1) for dx in (-1, 0, 1)):
                cell[y][x] = 14
    out = b''
    for t in range(2):
        for y in range(8 * t, 8 * t + 8):
            r = cell[y]
            out += bytes((r[2 * i] << 4) | r[2 * i + 1] for i in range(4))
    return out


def word_tiles(text, style):
    return b''.join(letter_tiles(c, style) for c in text)


def cap_attack_budget(r):
    # The original commander animations use floor(HP/2) + 5 for their attack budget.
    # Keep the actual HP in the battle object and cap only the input to this calculation.
    budget = bytes.fromhex('302e002ce2485a40')
    code, labels = assemble('''
budget:     move.w  $2c(a6),d0
            bsr.w   cap
            lsr.w   #1,d0
            addq.w  #5,d0
            rts
forecast:   move.w  $ffffe3a4.l,d0
            bsr.w   cap
            subq.w  #1,d0
            move.w  d0,$ffffe3a4.l
            move.w  $ffffe3a6.l,d0
            bsr.w   cap
            subq.w  #1,d0
            move.w  d0,$ffffe3a6.l
            rts
cap:        cmpi.w  #10,d0
            bls.w   capped
            move.w  #10,d0
capped:     rts
''', 0)
    budget_base = r.add(code)
    budget_call = bytes.fromhex('4eb9') + (budget_base + labels['budget']).to_bytes(4, 'big') + bytes.fromhex('4e71')
    for site in (0x15BC, 0x166A, 0x1D50, 0x1DFE, 0x2156, 0x21C0, 0x2332, 0x277A, 0x2FBA, 0x34D2, 0x3640):
        r.patch(site, budget_call, budget, 'cap HP used by commander attacks at 10')
    # AI rolls once per HP point in its forecast. Cap its roll counts, while retaining full target HP.
    forecast_call = bytes.fromhex('4eb9') + (budget_base + labels['forecast']).to_bytes(4, 'big')
    r.patch(0xECD8, forecast_call + bytes.fromhex('4e71') * 3,
            bytes.fromhex('5379ffffe3a45379ffffe3a6'), 'cap attacks in the battle forecast at 10')
    return budget, budget_call


def apply(b):
    r = b.rom
    cls = b.CLASS_ADDR

    # ---- 1. one enemy side ----
    r.patch(0x147A6, bytes.fromhex('7fff'), bytes.fromhex('004a'), 'enemies: no monster faction')
    r.patch(0x14494, bytes.fromhex('7fff'), bytes.fromhex('0044'), 'reinforcements: no monster faction')
    budget, budget_call = cap_attack_budget(r)

    # ---- pop-up text: word table, VRAM upload, spawn, sprite object ----
    wtab = b''
    for text, style, dur in WORDS:
        assert len(text) <= MAXCH and len(text) * 2 <= 32
        wtab += struct.pack('>IHH', r.add(word_tiles(text, style)), len(text), dur)
    a_wtab = r.add(wtab)
    # 2026-12-10: up to 4 letters in one 32x16 sprite (their tiles are already top/bottom per column = column-major):
    # one sprite a letter put 13 sprites on a line ('MAGIC STRIKE!') and with the fighters there passed the VDP's
    # 20 sprites a line - parts of the fighters vanished (saga/spritecheck.py)
    a_spr = r.add(b''.join(bytes([0, (n - 1) << 2 | 1, 0, 0]) for n in (1, 2, 3, 4)))   # 8x16 .. 32x16 sprites
    vcmd = (((VRAM & 0x3FFF) | 0x4000) << 16) | (VRAM >> 14)
    tile0 = 0x8000 | (VRAM // 32)                # priority, palette line 0
    # pop-ups are records in RAM (the effect object slots are often all taken by spell effects), drawn by the
    # main loop every frame: +0 word, +2 timer, +4 x, +6 y, +8 frames (0 = free), +10 1 = screen position
    REC, NREC = 0xFF0E20, 4
    SIZE = [0x400]; a = r.alloc(0x400)
    code, L = assemble(f"""
; d0 = word id: copy its letters to VRAM
UPL:    movem.l d0-d6/a0-a2,-(sp)
        lsl.w   #3,d0
        lea     ${a_wtab:x}.l,a1
        movea.l (a1,d0.w),a2
        move.w  4(a1,d0.w),d6
        lsl.w   #4,d6
        subq.w  #1,d6
        dc.w    $40e7,$46fc,$2700
        move.l  #${vcmd:x},$c00004.l
ul_lp:  move.l  (a2)+,$c00000.l
        dbra    d6,ul_lp
        dc.w    $46df
        movem.l (sp)+,d0-d6/a0-a2
        rts
; drop every pop-up
PCLR:   movem.l d0/a0,-(sp)
        lea     ${REC:x}.l,a0
        moveq   #{NREC - 1},d0
pc_lp:  clr.w   8(a0)
        adda.w  #16,a0
        dbra    d0,pc_lp
        movem.l (sp)+,d0/a0
        rts
; combat scene exit: combat-position pop-ups must not survive on the map
PEND:   bsr.w   PCLR
        jmp     $8a4c.l
; d0 = word id, d1 = x centre, d2 = y, d3 = 1: screen position (combat), 0: map position
SPAWN:  bsr.w   PCLR
        bsr.w   UPL
; another pop-up of the word already in VRAM
SPAWN2: movem.l d0-d7/a0-a2,-(sp)
        lea     ${REC:x}.l,a0
        moveq   #{NREC - 1},d5
s2_lp:  tst.w   8(a0)
        beq.w   s2_ok
        adda.w  #16,a0
        dbra    d5,s2_lp
        bra.w   sp_x
s2_ok:  move.w  d0,(a0)
        clr.w   2(a0)
        move.w  d3,10(a0)
        move.w  d0,d4
        lsl.w   #3,d4
        lea     ${a_wtab:x}.l,a1
        move.w  4(a1,d4.w),d5
        lsl.w   #2,d5
        sub.w   d5,d1
        move.w  d1,4(a0)
        move.w  d2,6(a0)
        move.w  6(a1,d4.w),8(a0)
sp_x:   movem.l (sp)+,d0-d7/a0-a2
        rts
; d0 = 1 while a pop-up is on screen
PBUSY:  movem.l d1/a0,-(sp)
        lea     ${REC:x}.l,a0
        moveq   #0,d0
        moveq   #{NREC - 1},d1
pb_lp:  tst.w   8(a0)
        beq.w   pb_nx
        moveq   #1,d0
pb_nx:  adda.w  #16,a0
        dbra    d1,pb_lp
        movem.l (sp)+,d1/a0
        rts
; main loop: effect objects, then the pop-ups
TICK:   jsr     $6432.l
        movem.l d0-d7/a0-a6,-(sp)
        lea     ${REC:x}.l,a6
        moveq   #{NREC - 1},d7
tk_lp:  tst.w   8(a6)
        beq.w   tk_nx
        movem.l d7/a6,-(sp)
        bsr.w   POP
        movem.l (sp)+,d7/a6
tk_nx:  adda.w  #16,a6
        dbra    d7,tk_lp
        movem.l (sp)+,d0-d7/a0-a6
        rts
POP:    addq.w  #1,2(a6)
        move.w  2(a6),d7
        cmp.w   8(a6),d7
        bcs.w   pp_on
        clr.w   8(a6)
        rts
pp_on:  move.w  8(a6),d0
        sub.w   d7,d0
        cmpi.w  #18,d0
        bcc.w   pp_vis
        btst    #1,d7
        bne.w   pp_x
pp_vis: move.w  (a6),d0
        lsl.w   #3,d0
        lea     ${a_wtab:x}.l,a0
        move.w  4(a0,d0.w),d6
        subq.w  #1,d6
        move.w  4(a6),d4
        move.w  6(a6),d5
        move.w  d7,d0
        cmpi.w  #16,d0
        bls.w   pp_r
        moveq   #16,d0
pp_r:   lsr.w   #1,d0
        sub.w   d0,d5
        tst.w   10(a6)
        beq.w   pp_w
        sub.w   $ffff8cbe.l,d4
        sub.w   $ffff8cc0.l,d5
pp_w:   move.w  #${tile0:x},d3
        addq.w  #1,d6                   ; letters left
pp_lp:  move.w  d6,d7
        cmpi.w  #4,d7
        bls.w   pp_n
        moveq   #4,d7
pp_n:   sub.w   d7,d6
        subq.w  #1,d7                   ; letters in this sprite - 1 ($4FDA uses d0 / a0)
        move.w  d4,d1
        move.w  d5,d2
        lea     ${a_spr:x}.l,a1
        move.w  d7,d0
        lsl.w   #2,d0
        adda.w  d0,a1                   ; the list of a sprite d7+1 letters wide
        jsr     $4fda.l
        move.w  d7,d0
        lsl.w   #3,d0
        add.w   d0,d4
        addq.w  #8,d4
        add.w   d7,d3
        add.w   d7,d3
        addq.w  #2,d3
        tst.w   d6
        bne.w   pp_lp
pp_x:   rts
; $1C914, Treat command (a0 = the commander): show RESTING over him, the HP come at the start of the next turn
TREATP: move.w  #$ffff,$fffff190.l
        movem.l d0-d3,-(sp)
        moveq   #0,d1
        moveq   #0,d2
        move.b  $b(a0),d1
        move.b  $c(a0),d2
        sub.w   $ffffb0b8.l,d1
        bmi.w   tp_no
        sub.w   $ffffb0ba.l,d2
        bmi.w   tp_no
        mulu.w  $ffffb0a0.l,d1
        mulu.w  $ffffb0a0.l,d2
        addq.w  #8,d1
        cmpi.w  #312,d1
        bhi.w   tp_no
        subi.w  #10,d2
        bmi.w   tp_no
        cmpi.w  #208,d2
        bhi.w   tp_no
        moveq   #{W_REST},d0
        moveq   #0,d3
        bsr.w   SPAWN
tp_no:  movem.l (sp)+,d0-d3
        rts
""", a)
    r.put(a, code); assert len(code) <= SIZE[0], len(code)
    SPAWN, SPAWN2 = L['SPAWN'], L['SPAWN2']
    r.patch(0xD762, bytes.fromhex('4eb9') + L['PEND'].to_bytes(4, 'big'),
            bytes.fromhex('4eb900008a4c'), 'clear combat pop-ups on scene exit')
    r.patch(0x1C914, bytes.fromhex('4eb9') + L['TREATP'].to_bytes(4, 'big'),
            bytes.fromhex('31fcfffff190'), 'RESTING pop-up on Treat')

    # ---- combat effects: palette flashes and spell-shaped magic strikes (art in fx.py) ----
    import fx
    a_sets = r.add(b''.join(fx.SETS[k]() for k in fx.KINDS))
    ktab = bytes(fx.KINDS.index(fx.SPELL_KIND.get(sp, 'dark')) for sp in range(32))
    a_ktab = r.add(ktab)
    a_kov = r.add(bytes(fx.KINDS.index(fx.CLASS_KIND[c]) if c in fx.CLASS_KIND else 0xFF for c in range(128)))   # UI-13
    a_szc, a_szb = r.add(bytes([0, 7, 0, 0])), r.add(bytes([0, 15, 0, 0]))   # 16x32, 32x32 sprites
    # sound effects (recorded in the emulator, out/review/audio): $28 the engine's clash, $29 a heavy blow, $2A the
    # thunder of the Thunder spell, $23 a sharp crash, $3B a short ring, $39 a bright chime, $22 a high bell (channel
    # B, like the class cries), $24 a low boom. Not $2C (the engine plays it after every combat), $35 (the death cry
    # of 33 classes) or $32 (the engine's own spell sound).
    SND_CRIT, SND_DEADLY, SND_CAST = 0x3B, 0x23, 0x39
    IMPACT = {'bolt': (4, 0x2A), 'fire': (16, 0x29), 'ice': (6, 0x29), 'holy': (4, 0x3B), 'dark': (4, 0x24),
              'earth': (4, 0x24), 'wind': (6, 0x29), 'arcane': (4, 0x2A), 'flame': (6, 0x29), 'arch': (4, 0x2A),
              'beam': (4, 0x2A),
              'rev': (4, 0x2A), 'revy': (4, 0x2A), 'orb': (4, 0x2A)}
    a_snd = r.add(b''.join(struct.pack('>HH', *IMPACT[k]) for k in fx.KINDS))
    # A1: while one of our sounds plays, the engine's clash / death cries on the same driver channel are skipped
    # (dc.w sound, frames, window offset: 0 channel A, 8 channel B = the class cries $21 $22 $25 $34 $35)
    # (about the length of each sound, the long boom $24 capped); a sound is not started over a more important one
    # (a longer window still running on its channel)
    SNDWIN = [(SND_CRIT, 20, 0), (SND_DEADLY, 40, 0), (SND_CAST, 12, 0), (0x2A, 56, 0), (0x29, 44, 0), (0x24, 60, 0),
              (0x22, 54, 8)]
    a_win = r.add(b''.join(struct.pack('>HHH', *w) for w in SNDWIN) + bytes(2))
    SNDW, SNDQ, SNDL, SNDT = 0xFF0E96, 0xFF0E98, 0xFF0E9A, 0xFF0E9C     # window A (+8: window B), queue, last, age
    SNDD, SNDM = 0xFF0E8C, 0xFF0E8E     # a music track to start after a delay (frames)
    SIRT, CASTP = 0xFF0EA0, 0xFF0EA2    # Archsage: siren watchdog (frames), his bolt caster object (0: none)
    STR = os.environ.get('SAGA_SNDSTRESS')        # test builds: count SFX calls ($FF0E88) and deliberate skips ($FF0E8A)
    SC_CALL = (chr(10) + '        addq.w  #1,$ff0e88.l') if STR else ''
    SC_SKIP = (chr(10) + '        addq.w  #1,$ff0e8a.l') if STR else ''
    FXV = 0xF820                    # 32 tiles, empty through whole battles
    fxcmd = (((FXV & 0x3FFF) | 0x4000) << 16) | (FXV >> 14)
    FT = 0x8000 | (FXV // 32)
    FXR, FLS, SAVE, FLASHED = 0xFF0E70, 0xFF0E80, 0xFF0800, 0xFF0880
    SFXTEST = ('        move.w  $ff0e90.l,d0' + chr(10) + '        beq.w   tk2_x' + chr(10) + '        clr.w   $ff0e90.l' + chr(10) +
               '        bsr.w   SFX' + chr(10) + 'tk2_x:  ' + chr(10)) if __import__('os').environ.get('SAGA_SFXTEST') else ''
    FXK = os.environ.get('SAGA_FXKIND', '')      # test builds: every magic strike of this kind (0-8, fx.KINDS)
    FXKIND = (f'moveq   #{int(FXK)},d1' + chr(10) + '        ') if FXK else ''
    SIZE[0] = 0x700; a = r.alloc(0x700)
    code, LF = assemble(f"""
; d0 = effect kind: its 32 tiles to VRAM
FXUP:   movem.l d0-d1/a0,-(sp)
        mulu.w  #1024,d0
        lea     ${a_sets:x}.l,a0
        adda.l  d0,a0
        move.w  #255,d1
        dc.w    $40e7,$46fc,$2700
        move.l  #${fxcmd:x},$c00004.l
fu_lp:  move.l  (a0)+,$c00000.l
        dbra    d1,fu_lp
        dc.w    $46df
        movem.l (sp)+,d0-d1/a0
        rts
; d0 = mode (0 dark, 1 white, 2 red) for d1 frames, then mode d2 for d3 frames (d2 < 0: none)
FLASH:  movem.l d0-d1/a0-a1,-(sp)
        lea     ${FLS:x}.l,a0
        tst.w   6(a0)
        bne.w   fl_k
        lea     $ffff8f92.l,a1
        lea     ${SAVE:x}.l,a0
        moveq   #31,d1
fl_cp:  move.l  (a1)+,(a0)+
        dbra    d1,fl_cp
fl_k:   movem.l (sp)+,d0-d1/a0-a1
        movem.l d0-d1/a0,-(sp)
        bsr.w   APPLY
        lea     ${FLS:x}.l,a0
        move.w  d1,(a0)
        move.w  d2,2(a0)
        move.w  d3,4(a0)
        move.w  #1,6(a0)
        movem.l (sp)+,d0-d1/a0
        rts
; palette = saved palette seen through mode d0
APPLY:  movem.l d0-d3/a0-a2,-(sp)
        lea     ${SAVE:x}.l,a0
        lea     $ffff8f92.l,a1
        lea     ${FLASHED:x}.l,a2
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
; every frame: the flash and the magic strike
FXTICK: movem.l d0-d7/a0-a4,-(sp)
        lea     ${FLS:x}.l,a3
        tst.w   6(a3)
        beq.w   ft_fx
        subq.w  #1,(a3)
        bgt.w   ft_fx
        move.w  2(a3),d0
        bmi.w   ft_rs
        move.w  4(a3),(a3)
        move.w  #$ffff,2(a3)
        bsr.w   APPLY
        bra.w   ft_fx
ft_rs:  clr.w   6(a3)
        lea     $ffff8f92.l,a0
        lea     ${FLASHED:x}.l,a1
        moveq   #31,d1
ft_cmp: move.l  (a0)+,d2
        cmp.l   (a1)+,d2
        bne.w   ft_fx
        dbra    d1,ft_cmp
        lea     ${SAVE:x}.l,a0
        lea     $ffff8f92.l,a1
        moveq   #31,d1
ft_cp:  move.l  (a0)+,(a1)+
        dbra    d1,ft_cp
        jsr     $5b62.l
ft_fx:  lea     ${FXR:x}.l,a3
        move.w  (a3),d6
        beq.w   ft_x
        addq.w  #1,2(a3)
        move.w  2(a3),d7
        cmpi.w  #44,d7
        bcs.w   ft_on
        clr.w   (a3)
        bra.w   ft_x
ft_on:  move.w  d6,d0                   ; the impact sound of this kind of strike
        subq.w  #1,d0
        lsl.w   #2,d0
        lea     ${a_snd:x}.l,a0
        cmp.w   (a0,d0.w),d7
        bne.w   ft_ns
        move.w  2(a0,d0.w),d0
        bsr.w   SFX
ft_ns:  move.w  4(a3),d4
        move.w  6(a3),d5
        cmpi.w  #2,d6
        beq.w   ft_fire
        cmpi.w  #26,d7
        bcc.w   ft_bu
        move.w  d7,d0
        mulu.w  #24,d0
        addi.w  #16,d0
        cmp.w   d5,d0
        bls.w   ft_c1
        move.w  d5,d0
ft_c1:  subi.w  #32,d0
        moveq   #0,d6
ft_cl:  cmpi.w  #$ffe0,d0
        ble.w   ft_bu
        move.w  d4,d1
        subi.w  #16,d1
        move.w  d0,d2
        move.w  d7,d3
        lsr.w   #1,d3
        add.w   d6,d3
        andi.w  #1,d3
        lsl.w   #8,d3
        lsl.w   #3,d3                   ; $800: horizontal flip
        addi.w  #${FT:x},d3
        lea     ${a_szb:x}.l,a1
        movem.l d0/d4-d7,-(sp)
        jsr     $4fda.l
        movem.l (sp)+,d0/d4-d7
        subi.w  #32,d0
        addq.w  #1,d6
        bra.w   ft_cl
ft_fire: cmpi.w  #16,d7
        bcc.w   ft_bu
        move.w  d7,d1
        lsl.w   #2,d1
        add.w   d4,d1
        subi.w  #64,d1
        move.w  d5,d2
        addi.w  #16,d2
        mulu.w  d7,d2
        lsr.w   #4,d2
        subi.w  #32,d2
        move.w  #${FT:x},d3
        bsr.w   QUAD
        bra.w   ft_x
ft_bu:  move.w  (a3),d6
        moveq   #4,d0
        cmpi.w  #2,d6
        bne.w   ft_b1
        moveq   #16,d0
        cmp.w   d0,d7
        bne.w   ft_b1
        movem.l d0-d3,-(sp)
        moveq   #2,d0
        moveq   #10,d1
        move.w  #$ffff,d2
        moveq   #0,d3
        bsr.w   FLASH
        movem.l (sp)+,d0-d3
ft_b1:  cmp.w   d0,d7
        bcs.w   ft_x
        cmpi.w  #40,d7
        bcc.w   ft_x
        move.w  d4,d1
        move.w  d5,d2
        subi.w  #16,d2
        move.w  #${FT + 16:x},d3
        btst    #1,d7                   ; flicker
        beq.w   ft_b2
        bsr.w   QUAD
ft_b2:  bra.w   ft_x
; four mirrored 32x32 quarters around the centre d1, d2 (d3 = tile word of the top-left quarter)
QUAD:   movem.l d0-d4/a0-a1,-(sp)
        move.w  d1,d4
        lea     ${a_szb:x}.l,a1
        subi.w  #32,d1
        subi.w  #32,d2
        movem.l d1-d3,-(sp)
        lea     ${a_szb:x}.l,a1
        jsr     $4fda.l
        movem.l (sp)+,d1-d3
        move.w  d4,d1
        ori.w   #$800,d3
        movem.l d1-d3,-(sp)
        lea     ${a_szb:x}.l,a1
        jsr     $4fda.l
        movem.l (sp)+,d1-d3
        addi.w  #32,d2
        ori.w   #$1000,d3
        movem.l d1-d3,-(sp)
        lea     ${a_szb:x}.l,a1
        jsr     $4fda.l
        movem.l (sp)+,d1-d3
        subi.w  #32,d1
        andi.w  #$f7ff,d3
        lea     ${a_szb:x}.l,a1
        jsr     $4fda.l
        movem.l (sp)+,d0-d4/a0-a1
        rts
ft_x:   movem.l (sp)+,d0-d7/a0-a4
        rts
; a1 = caster unit, a4 = soldier it strikes: start the strike shaped like the caster's first spell
MAGFX:  movem.l d0-d7/a0-a2,-(sp)
        moveq   #0,d0
        move.b  (a1),d0
        lea     ${a_kov:x}.l,a2         ; UI-13: a class with its own look of the strike
        moveq   #0,d1
        move.b  (a2,d0.w),d1
        cmpi.w  #$ff,d1
        bne.w   mf_k
        lsl.w   #7,d0
        lea     ${cls:x}.l,a0
        adda.w  d0,a0
        lea     $68(a0),a0
        moveq   #3,d2
        moveq   #4,d1
mf_lp:  move.w  (a0)+,d0
        ble.w   mf_nx
        cmpi.w  #32,d0
        bcc.w   mf_nx
        lea     ${a_ktab:x}.l,a2
        moveq   #0,d1
        move.b  (a2,d0.w),d1
        bra.w   mf_k
mf_nx:  dbra    d2,mf_lp
mf_k:   {FXKIND}tst.w   d1                      ; 2026-12-10: lightning = thunder only (its impact sound), no chime
        beq.w   mf_ks
        moveq   #{SND_CAST},d0
        bsr.w   SFX
mf_ks:
        move.w  d1,d0
        bsr.w   FXUP
        lea     ${FXR:x}.l,a0
        addq.w  #1,d1
        move.w  d1,(a0)
        clr.w   2(a0)
        move.w  $a(a4),4(a0)
        move.w  $c(a4),d0
        addi.w  #112,d0
        move.w  d0,6(a0)
        cmpi.w  #2,d1
        beq.w   mf_x
        moveq   #1,d0
        moveq   #4,d1
        moveq   #0,d2
        moveq   #8,d3
        bsr.w   FLASH
mf_x:   movem.l (sp)+,d0-d7/a0-a2
        rts
; d7 = 1 critical: a sharp dark flash; 2 deadly: white, then blood red
CFL:    movem.l d0-d3,-(sp)
        cmpi.w  #2,d7
        beq.w   cf_d
        moveq   #{SND_CRIT},d0
        bsr.w   SFX
        moveq   #0,d0
        moveq   #8,d1
        move.w  #$ffff,d2
        moveq   #0,d3
        bra.w   cf_go
cf_d:   moveq   #{SND_DEADLY},d0
        bsr.w   SFX
        moveq   #1,d0
        moveq   #5,d1
        moveq   #2,d2
        moveq   #14,d3
cf_go:  bsr.w   FLASH
        movem.l (sp)+,d0-d3
        rts
TICK2:  jsr     ${L['TICK']:x}.l
        bsr.w   FXTICK
        bsr.w   SNDTK
        bsr.w   SIRTK
{SFXTEST}        rts
; 2026-12-10 Archsage: his charge's siren is written to the PSG by the 68000 every frame (mechanics ATKST); if it
; stops being fed (the charge ended or was cut short), silence the noise channel and tones 2-3 after 3 frames
SIRTK:  tst.w   ${SIRT:x}.l
        beq.w   sr_x
        subq.w  #1,${SIRT:x}.l
        bne.w   sr_x
        move.b  #$ff,$c00011.l
        move.b  #$bf,$c00011.l
        move.b  #$df,$c00011.l
sr_x:   rts
; every frame: the sound windows run down, a command that found the mailbox busy is sent now (A2)
SNDTK:  movem.l d0/a0,-(sp)
        lea     ${SNDW:x}.l,a0
        tst.w   (a0)
        beq.w   sk_1
        subq.w  #1,(a0)
sk_1:   tst.w   8(a0)
        beq.w   sk_2
        subq.w  #1,8(a0)
sk_2:   tst.w   6(a0)
        beq.w   sk_3
        subq.w  #1,6(a0)
sk_3:   tst.w   ${SNDD:x}.l
        beq.w   sk_4
        subq.w  #1,${SNDD:x}.l
        bne.w   sk_4
        move.w  ${SNDM:x}.l,d0
        bsr.w   MUS
sk_4:   move.w  2(a0),d0
        beq.w   sk_x
        tst.w   $ffff8008.l
        beq.w   sk_x
        bsr.w   SNDPUT
        beq.w   sk_x
        clr.w   2(a0)
sk_x:   movem.l (sp)+,d0/a0
        rts
; d0 = sound effect number (ours): not again within 20 frames (A12), opens its window (A1), never lost (A2)
SFX:    movem.l d0-d1/a0,-(sp)
        tst.w   $ffff8008.l
        beq.w   sx_x{SC_CALL}
        andi.w  #$ff,d0
        cmp.w   ${SNDL:x}.l,d0
        bne.w   sx_n
        tst.w   ${SNDT:x}.l
        bne.w   sx_sk
sx_n:   move.w  d0,${SNDL:x}.l
        move.w  #20,${SNDT:x}.l
        lea     ${a_win:x}.l,a0
sx_wl:  move.w  (a0)+,d1
        beq.w   sx_put
        cmp.w   d1,d0
        beq.w   sx_wf
        addq.l  #4,a0
        bra.w   sx_wl
sx_wf:  move.w  (a0)+,d1
        move.w  (a0),d0
        lea     ${SNDW:x}.l,a0
        adda.w  d0,a0
        cmp.w   (a0),d1
        bcs.w   sx_sk
        move.w  d1,(a0)
        move.w  2(sp),d0
        andi.w  #$ff,d0
sx_put: bsr.w   SNDPUT
        bne.w   sx_x
        move.w  d0,${SNDQ:x}.l
        bra.w   sx_x
sx_sk:{SC_SKIP}
sx_x:   movem.l (sp)+,d0-d1/a0
        rts
; d0 = a command for the Z80, written only when the driver has taken the previous one (it clears $A01FFF);
; Z=0 sent, Z=1 the mailbox stayed busy
SNDPUT: movem.l d1-d2,-(sp)
        move.w  #200,d2
sp_lp:  move.w  #$100,$a11100.l
sp_w:   btst    #0,$a11100.l
        bne.w   sp_w
        tst.b   $a01fff.l
        beq.w   sp_put
        move.w  #0,$a11100.l
        moveq   #15,d1
sp_d:   dbra    d1,sp_d
        dbra    d2,sp_lp
        moveq   #0,d1
        movem.l (sp)+,d1-d2
        rts
sp_put: move.b  #0,$a01ffe.l
        move.b  d0,$a01fff.l
        move.w  #0,$a11100.l
        moveq   #1,d1
        movem.l (sp)+,d1-d2
        rts
; d0 = music track (story events): only with the music on ($AEAA, as the engine's $CD82)
MUS:    movem.l d0,-(sp)
        tst.w   $ffff8008.l
        beq.w   mu_x
        tst.w   $ffffaeaa.l
        beq.w   mu_x
        bsr.w   SNDPUT
        bne.w   mu_x
        move.w  d0,${SNDQ:x}.l
mu_x:   movem.l (sp)+,d0
        rts
; the victory jingle ($1911A, d0 = $FE / $E): S39 has none (Lance's farewell track goes on, A8); after S40
; the main theme follows it on the score screen (A11). $AEAC is already the number of the scenario just won.
VJ:     move.w  #$fe,d0
        tst.w   $ffffaeaa.l
        beq.w   vj_x
        move.w  #$e,d0
        cmpi.w  #39,$ffffaeac.l
        bne.w   vj_40
        addq.l  #4,sp
        jmp     $19150.l
vj_40:  cmpi.w  #40,$ffffaeac.l
        bne.w   vj_x
        move.w  #360,${SNDD:x}.l
        move.w  #$10,${SNDM:x}.l
vj_x:   rts
; the engine's combat sounds (d1: the clash $28 at $E8F6 / $0DFC, the class death cries at $EF7A / $F00E) come here:
; skipped while our sound on the same channel has its window (A1), else sent without overwriting a waiting command
ESFX:   tst.w   $ffff8008.l
        beq.w   es_x
        movem.l d0/a0,-(sp)
        lea     ${SNDW:x}.l,a0
        move.w  d1,d0
        andi.w  #$ff,d0
        cmpi.w  #$21,d0
        beq.w   es_b
        cmpi.w  #$22,d0
        beq.w   es_b
        cmpi.w  #$25,d0
        beq.w   es_b
        cmpi.w  #$34,d0
        beq.w   es_b
        cmpi.w  #$35,d0
        bne.w   es_t
es_b:   addq.l  #8,a0
es_t:   tst.w   (a0)
        bne.w   es_n
        bsr.w   SNDPUT
es_n:   movem.l (sp)+,d0/a0
es_x:   rts
""", a)
    r.put(a, code); assert len(code) <= SIZE[0], len(code)

    # ---- 2026-12-10 Star Ranger (94): Ganelon's sweeping column, of fire ----
    # Classes 32 / 54 (Saint, Wight = Ganelon) attack with handler $22E4: at the strike $23F4..$2545 spawns an unseen
    # hitter ($2560, 3 px a frame across the field, burning trail $1954, hits everyone on its way) and the four
    # pieces of a thin lightning ($2654, tiles $28A-$28E). The Star Ranger is a big class (24x24, table $2094 of the
    # riders' handler $1DAA): his handler INIT94 is $1DAA with a table T94 = $2094 whose attack state is Ganelon's
    # $2392. At $23F4 his strike uploads the 'flame' set (fx.flame_set) to FXV and spawns three pieces - two 32x32
    # of the pillar, the top as three sprites (its empty corners hold two small flames) - which open from the
    # middle up and down over 4 frames (STAGE switches their sprite lists), and his own hitter HITL (a copy of
    # $2564) leaves tongues of fire (FLOBJ, one 8x16 sprite, 28 frames) instead of the puffs $1954.
    # The engine keeps handlers, frame routines and sprite lists as words: they sit in 24 unused bytes at $44B0
    # and in $2400.. (the original $23FE-$2545 is dead code after the hook at $23F4).
    # 2026-12-10: the star leaves his hand (strike frame = empty-handed throw, idle frame SRFI shows the empty hand
    # until his column has run out, HEND) and flies TS frames as the pieces' one sprite before the column tears
    # open, 3 frames a stage, from about his chest up and down (STAGE: per piece a table of four sprite lists).
    LOW, D = 0x44B0, 0x2400
    TS = 8
    T94, A_INIT, A_HIT, A_FLO, A_FLF, A_SRI, A_SRA = (D, D + 0x36, D + 0x3C, D + 0x42, D + 0x48, D + 0x4E,
                                                      D + 0x54)
    PY = (-32, -34, -36, -52, -60, -64)                 # pillar tops (32x32)
    CY = (-52, -72, -86, -96)                           # cap tops (three sprites)
    BOTS, MIDS, TOPS = (-36, -34, -32, -32), (-36, -52, -60, -64), (-52, -72, -86, -96)
    LP = {y: D + 0x5A + 4 * i for i, y in enumerate(PY)}
    LC = {y: D + 0x5A + 4 * len(PY) + 12 * i for i, y in enumerate(CY)}
    STARL = D + 0x5A + 4 * len(PY) + 12 * len(CY)
    FL1, FL2 = STARL + 4, STARL + 8
    CAP96 = LC[-96]
    A_PC = FL2 + 4                                      # trampoline of the pieces' handler
    SWON, RWT = 0xFF0EB0, 0xFF0EB2                      # his column is on the field; frames he has waited
    import pixelart
    assert pixelart.STAR_HANDLER == A_INIT
    i_flame = fx.KINDS.index('flame')
    SIZE[0] = 0x900; a = r.alloc(0x900)
    RMAX, RNEAR, RBURN = 150, 56, 200      # longest wait; 'upon him' (px); longest fire at the edge (frames)
    blk0 = bytes(r.orig[0x23F4:0x2546])
    fire = bytearray(blk0)
    def sub(buf, old, new):
        k = buf.find(old); assert k >= 0 and buf.find(old, k + 1) < 0, old.hex()
        buf[k:k + len(old)] = new
    w = lambda v: v.to_bytes(2, 'big')
    sub(fire, bytes.fromhex('32bc2560'), bytes.fromhex('32bc') + w(A_HIT))                     # his own hitter
    sub(fire, bytes.fromhex('337c27080002'), bytes.fromhex('337c') + w(LOW + 18) + bytes.fromhex('0002'))   # top
    sub(fire, bytes.fromhex('337c271a0004'), bytes.fromhex('337c') + w(CAP96) + bytes.fromhex('0004'))
    sub(fire, bytes.fromhex('337c271e0002'), bytes.fromhex('337c') + w(LOW) + bytes.fromhex('0002'))
    sub(fire, bytes.fromhex('363c0002'), bytes.fromhex('363c0001'))                     # two more pieces, not three
    assert fire.count(bytes.fromhex('32bc2654')) == 2
    fire = bytearray(bytes(fire).replace(bytes.fromhex('32bc2654'), bytes.fromhex('32bc') + w(A_PC)))
    init = bytearray(r.orig[0x1DAA:0x1E58])                                              # big class, table T94
    sub(init, bytes.fromhex('337c20940036'), bytes.fromhex('337c') + w(T94) + bytes.fromhex('0036'))
    sub(init, budget, budget_call)
    src = lambda fire_at: f"""
SWEEP:  lea     $ffffe3da.l,a0
        btst.b  #0,$22(a6)
        beq.w   sw_s
        lea     $ffffe422.l,a0
sw_s:   cmpi.w  #94,(a0)
        beq.w   sw_f
        bra.w   ORIG
sw_f:   bset.b  #7,$20(a6)
        move.w  #1,${SWON:x}.l
        moveq   #{i_flame},d0
        jsr     ${LF['FXUP']:x}.l
        jmp     ${fire_at:x}.l
; piece frame: the star in flight, then the flame tiles, flipped by turns as the column runs
FTILE:  moveq   #0,d0
        bra.w   ft_go
FTILE2: moveq   #16,d0
ft_go:  movem.l d1-d2/a0,-(sp)
        move.w  d0,d2
        bsr.w   STAGE
        move.w  #${FT + 31:x},d0
        tst.w   d1
        bmi.w   ft_x
        move.w  $20(a6),d0              ; by its age: it also burns standing at the edge
        lsr.w   #1,d0
        move.w  $1e(a6),d1
        lsr.w   #2,d1
        add.w   d1,d0
        andi.w  #1,d0
        moveq   #11,d1
        lsl.w   d1,d0
        ori.w   #${FT:x},d0
        add.w   d2,d0
ft_x:   movem.l (sp)+,d1-d2/a0
        rts
; the piece's sprite list by its age: TS frames the star (d1 = -1), then the column opens, 3 frames a stage
STAGE:  move.w  $20(a6),d1
        bne.w   st_1
        move.w  $4(a6),$1e(a6)
st_1:   addq.w  #1,$20(a6)
        subi.w  #{TS},d1
        bcc.w   st_2
        move.w  #${STARL:x},$4(a6)
        moveq   #-1,d1
        rts
st_2:   ext.l   d1
        divu.w  #3,d1
        cmpi.w  #3,d1
        bls.w   st_3
        moveq   #3,d1
st_3:   add.w   d1,d1
        lea     BOTL,a0
        move.w  $1e(a6),d0
        cmpi.w  #${LOW + 6:x},d0
        beq.w   st_4
        lea     MIDL,a0
        cmpi.w  #${LOW + 10:x},d0
        beq.w   st_4
        lea     CAPL,a0
st_4:   move.w  0(a0,d1.w),$4(a6)
        rts
; his frames: the strike state holds the star 8 frames, then raises it blazing; once thrown the hand stays empty
SRFA:   moveq   #$a,d0
        cmpi.w  #8,$1e(a6)
        bgt.w   sa_x
        moveq   #$1c,d0
sa_x:   rts
SRFI:   moveq   #$a,d0
        tst.b   $20(a6)
        bpl.w   si_x
        moveq   #$13,d0
si_x:   rts
; ---- 2026-12-26 (2), the user: he strikes too early and never kills all ten.  The squad runs in one by one, and
; every roll a soldier dodged was taken from the ten of the strike.  Now he waits until the squad is on the field
; (or close to him, WAITQ), only a kill is taken from the ten when he fights soldiers, and the column stops at the
; far edge and burns there while others are still to come in.
; d0 = living fighters of the other side on the field, d1 = distance of the nearest one (x), d2 = HP of the other
; side (its soldiers alive), d3 = 1: a commander is among them.  Keeps the other registers
SCAN:   movem.l d4-d6/a0,-(sp)
        moveq   #0,d0
        move.w  #$7fff,d1
        moveq   #0,d3
        move.b  $22(a6),d6
        andi.b  #1,d6
        move.w  $ffffe414.l,d2
        tst.b   d6
        beq.w   sc_a
        move.w  $ffffe3cc.l,d2
sc_a:   movea.w #$9d12,a0
        moveq   #$3b,d4
sc_l:   tst.w   (a0)
        beq.w   sc_n
        tst.w   $36(a0)
        beq.w   sc_n
        move.b  $22(a0),d5
        btst    #2,d5
        bne.w   sc_n                    ; falling
        btst    #5,d5
        bne.w   sc_n                    ; a missile
        andi.b  #1,d5
        cmp.b   d6,d5
        beq.w   sc_n
        btst.b  #4,$23(a0)
        beq.w   sc_s
        moveq   #1,d3
sc_s:   addq.w  #1,d0
        move.w  $e(a0),d5
        sub.w   $e(a6),d5
        bpl.w   sc_p
        neg.w   d5
sc_p:   cmp.w   d1,d5
        bcc.w   sc_n
        move.w  d5,d1
sc_n:   adda.w  #$4a,a0
        dbra    d4,sc_l
        movem.l (sp)+,d4-d6/a0
        rts
; the wait of the attack state ($23B4): Z = strike now.  Class 94 stops at 9 frames to go until the squad is there
WAITQ:  tst.w   $1e(a6)
        beq.w   wq_x
        cmpi.w  #9,$1e(a6)
        bne.w   wq_d
        lea     $ffffe3da.l,a0
        btst.b  #0,$22(a6)
        beq.w   wq_s
        lea     $ffffe422.l,a0
wq_s:   cmpi.w  #94,(a0)
        bne.w   wq_d
        cmpi.w  #{RMAX},${RWT:x}.l
        bcc.w   wq_d
        movem.l d0-d3,-(sp)
        bsr.w   SCAN
        tst.w   d3
        bne.w   wq_go                   ; a commander alone
        cmpi.w  #{RNEAR},d1
        bcs.w   wq_go                   ; they are upon him
        cmp.w   d2,d0
        bcc.w   wq_go                   ; everybody is here
        movem.l (sp)+,d0-d3
        addq.w  #1,${RWT:x}.l
        bra.w   wq_n
wq_go:  movem.l (sp)+,d0-d3
wq_d:   subq.w  #1,$1e(a6)
wq_n:   cmpi.w  #$ffff,$1e(a6)          ; NE
wq_x:   rts
; his hitter: 3 px a frame, everyone it touches is rolled for; $1e = frames it has burned at the far edge
HITL:   movem.l d1-d7/a1-a6,-(sp)
        cmpi.w  #1,${SWON:x}.l
        bne.w   hi_go
        move.w  #2,${SWON:x}.l          ; its first frame: these fields come from an old object
        clr.w   $1e(a6)
        clr.w   $20(a6)
hi_go:  addq.w  #1,$20(a6)
        move.w  $e(a6),$a(a6)
        move.w  $12(a6),$c(a6)
        tst.w   $1e(a6)
        bne.w   hi_st
hi_mv:  move.l  $16(a6),d0
        add.l   d0,$e(a6)
        move.w  $e(a6),d1
        jsr     $ea7a.l
        tst.w   d0
        beq.w   hi_mv
hi_st:  btst.b  #0,$ffff8005.w
        beq.w   hi_f
        lea     $ffffe6e0.l,a1
        jsr     $e7cc.l
        lea     $ffffe6e0.l,a2
hi_t:   movea.w (a2)+,a1
        cmpa.l  #$ffffffff,a1
        beq.w   hi_f
        tst.w   $2e(a6)
        beq.w   hi_f
        move.w  a1,$28(a6)
        jsr     $e87a.l
        beq.w   hi_t
        movem.l a2,-(sp)
        jsr     $ed54.l                 ; the roll
        movem.l (sp)+,a2
        movea.w $28(a6),a1
        btst.b  #4,$23(a1)
        bne.w   hi_c
        tst.w   d2
        beq.w   hi_t                    ; a soldier dodged: nothing is spent
hi_c:   subq.w  #1,$2e(a6)
        tst.w   d2
        beq.w   hi_f
        movea.w $36(a1),a0
        move.w  $18(a0),(a1)
        exg.l   a1,a6
        jsr     $f4d4.l
        exg.l   a1,a6
        move.w  $30(a6),$32(a1)
hi_f:   move.w  $20(a6),d0
        andi.w  #3,d0
        bne.w   hi_e
        jsr     $6544.l
        tst.w   d0
        bne.w   hi_e                    ; no free object
        movea.l a0,a1
        move.w  #${A_FLO:x},(a1)
        move.w  $e(a6),$e(a1)
        move.w  $12(a6),$12(a1)
        clr.w   $20(a1)
        clr.w   $22(a1)
        bset.b  #5,$22(a1)
        bset.b  #3,$23(a1)
        move.b  $22(a6),d0
        andi.b  #1,d0
        or.b    d0,$22(a1)
hi_e:   tst.w   $1e(a6)
        bne.w   hi_l
        cmpi.w  #$20,$e(a6)
        blt.w   hi_l
        cmpi.w  #$120,$e(a6)
        ble.w   hi_x
hi_l:   addq.w  #1,$1e(a6)              ; at the far edge
        cmpi.w  #{RBURN},$1e(a6)
        bcc.w   hi_z
        tst.w   $2e(a6)
        beq.w   hi_z
        bsr.w   SCAN
        tst.w   d3
        bne.w   hi_z                    ; a commander: one pass, as before
        cmp.w   d2,d0
        bcs.w   hi_x                    ; somebody is still to come
        cmpi.w  #24,$1e(a6)
        bcs.w   hi_x                    ; the last ones walk out of the fire or fall in it
hi_z:   movea.w $34(a6),a1              ; the strike is over and a new star is in his hand
        bset.b  #4,$22(a1)
        bclr.b  #7,$20(a1)
        clr.w   ${SWON:x}.l
        clr.w   (a6)
hi_x:   movem.l (sp)+,d1-d7/a1-a6
        rts
; a piece of the column: runs with the hitter, stands at the edge while he burns there
PIECE:  tst.w   ${SWON:x}.l
        beq.w   pc_z
        cmpi.w  #$20,$e(a6)
        blt.w   pc_d
        cmpi.w  #$120,$e(a6)
        bgt.w   pc_d
pc_mv:  move.l  $16(a6),d0
        add.l   d0,$e(a6)
        move.w  $e(a6),d1
        jsr     $ea7a.l
        tst.w   d0
        beq.w   pc_mv
pc_d:   jmp     $ebd6.l
pc_z:   clr.w   (a6)
        rts
; a tongue of fire left on the ground (object handler): 28 frames like the engine's puffs, then gone. ONE sprite
; each: more would pass the VDP's 20 sprites on a line and cut the fighters standing on those lines
FLOBJ:  addq.w  #1,$20(a6)
        cmpi.w  #28,$20(a6)
        blt.w   fo_d
        clr.w   (a6)
        rts
fo_d:   move.w  #${A_FLF:x},$2(a6)
        jsr     $ebd6.l
        rts
; its frame: tall or low by where it burns, burning down to low; flickering
FLF:    move.w  #${FL1:x},$4(a6)
        move.w  $20(a6),d0
        lsr.w   #2,d0
        andi.w  #1,d0
        lsl.w   #8,d0
        lsl.w   #3,d0
        ori.w   #${FT + 28:x},d0
        cmpi.w  #14,$20(a6)
        bge.w   fl_b
        btst.b  #3,$f(a6)
        beq.w   fl_x
fl_b:   move.w  #${FL2:x},$4(a6)
        addq.w  #2,d0
fl_x:   rts
BOTL:   dc.w    {','.join('$%x' % LP[y] for y in BOTS)}
MIDL:   dc.w    {','.join('$%x' % LP[y] for y in MIDS)}
CAPL:   dc.w    {','.join('$%x' % LC[y] for y in TOPS)}
PLIST:  dc.w    ${LOW + 6:x},${LOW + 10:x},${LOW + 10:x},${LOW + 10:x}
ORIG:
"""
    code, LS = assemble(src(a), a)
    code, LS = assemble(src(LS['ORIG'] + len(blk0) + 2), a)
    k = fire.find(bytes.fromhex('45f90000255a')); assert k >= 0
    fire[k + 2:k + 6] = LS['PLIST'].to_bytes(4, 'big')
    a_init = LS['ORIG'] + 2 * len(blk0) + 4
    code = code + blk0 + bytes.fromhex('4e75') + bytes(fire) + bytes.fromhex('4e75') + bytes(init)
    r.put(a, code); assert len(code) <= SIZE[0], len(code)
    jmp = lambda t: bytes.fromhex('4ef9') + t.to_bytes(4, 'big')
    r.patch(LOW, jmp(LS['FTILE']) + bytes([0xE0, 0x0F, 0xF0, 0, 0xC0, 0x0F, 0xF0, 0, 0xA0, 0x0F, 0xF0, 0]) +
            jmp(LS['FTILE2']), b'\xff' * 24, 'Star Ranger fire column: frames + sprite lists')
    t94 = bytearray(r.orig[0x2094:0x2094 + 54]); t94[6:8] = w(0x2392)                 # attack: Ganelon's
    t94[2:4] = w(A_SRI); t94[8:10] = w(A_SRA)                                          # his own frames
    def lst(*e): return b''.join(bytes([y & 255, s, x & 255, 1]) for y, s, x in e)[:-1] + b'\0'
    cap = lambda top: lst((top + 16, 1, -16), (top, 7, -8), (top + 16, 1, 8))
    low2 = (bytes(t94) + jmp(a_init) + jmp(LS['HITL']) + jmp(LS['FLOBJ']) + jmp(LS['FLF']) + jmp(LS['SRFI']) +
            jmp(LS['SRFA']) + b''.join(lst((y, 15, -16)) for y in PY) + b''.join(cap(y) for y in CY) +
            lst((-22, 0, -4)) + lst((-16, 1, -4)) + lst((-8, 0, -4)) + jmp(LS['PIECE']))
    assert D + len(low2) == A_PC + 6 <= 0x2510, hex(D + len(low2))
    r.patch(D, low2, r.orig[D:D + len(low2)], 'Star Ranger: big-class table with Ganelon attack, trampolines, lists')
    r.patch(0x23F4, bytes.fromhex('4eb9') + LS['SWEEP'].to_bytes(4, 'big') + bytes.fromhex('6000') +
            (0x2546 - 0x23FA - 2).to_bytes(2, 'big'), r.orig[0x23F4:0x23FE], 'sweeping column: fire for the Star Ranger')

    # the attack state $2392: 16 frames of wait, class 94 holds them at 9 (WAITQ)
    code, _ = assemble(f'''
        move.w  #16,$1e(a6)
        clr.w   ${RWT:x}.l
        rts''', 0)
    rw = r.add(code)
    r.patch(0x23A2, bytes.fromhex('4eb9') + rw.to_bytes(4, 'big'), bytes.fromhex('3d7c0010001e'), 'Star Ranger: a new wait')
    r.patch(0x23B4, bytes.fromhex('4eb9') + LS['WAITQ'].to_bytes(4, 'big') + bytes.fromhex('6706') + bytes.fromhex('60000190') +
            bytes.fromhex('4e71'), bytes.fromhex('4a6e001e6708536e001e6000018e'), 'Star Ranger waits for the squad')

    # ---- 2026-12-10 Archsage (100): a charge with a siren, then ten bolts, each into its own target ----
    # A big class like the Star Ranger: INIT100 is the riders' handler $1DAA with a table T100 (= $2094 with his own
    # attack state and frames). The attack (ATK100) holds the rear frame CHG frames: the rumble $24 starts and the
    # siren rises (SIREN writes the PSG every frame: the noise channel in the periodic mode clocked by tone 3 - a harsh
    # buzz - and tone 2 just off it, louder as it rises; SIRTK silences it if it stops being fed). Then ARCHGO spawns
    # the caster CAST: every PER frames a bolt - it lists the enemies like Ganelon's hitter ($E7CC), takes the next
    # one, thunder $2A (restarted every bolt) and a white flash; HITF frames later one roll $ED54 against that target
    # (a kill: his falling handler, $F4D4 - as $2564 does). Ten bolts, then the commander's strike is over.
    # The bolts are drawn last of all sprites (BDRAW, at the end of the battle draw $EBE6), so if a line is too
    # crowded the VDP drops a piece of a bolt, never a fighter: a chain of 16x16 pieces (fx.archbolt_set) chosen by a
    # random walk to the target - every bolt a different line.
    D2 = 0x24B6
    assert FL2 + 4 <= D2
    T100, A_INIT100, A_ATK, A_ATKST, A_CAST, A_ARFA, A_ARFI = (D2, D2 + 0x36, D2 + 0x3C, D2 + 0x42, D2 + 0x48,
                                                               D2 + 0x4E, D2 + 0x54)
    assert pixelart.ARCH_HANDLER == A_INIT100 and A_ARFI + 6 <= 0x2546
    i_arch = fx.KINDS.index('arch')
    CHG, PER, HITF, NB = 72, 6, 2, 10         # 2026-12-26: the first ticks pass on the black screen
    ORB = 44                                  # the ticks the ball grows (its tiles go up then: the screen is set)
    CHGP, i_orb = 0xFF0EA6, fx.KINDS.index('orb')
    PALMX, PALMY = 10, 14
    sir = b''
    for i in range(CHG):
        u = i / CHG
        N = max(1, int(63 / (6.3 ** u))); N2 = min(1023, round(N * 16 / 1.06)); att = round((1 - u) * 5)
        sir += bytes([0xC0 | (N & 15), (N >> 4) & 0x3F, 0xDF, 0xA0 | (N2 & 15), (N2 >> 4) & 0x3F, 0xF0 | att,
                      0xB0 | min(15, att + 2), 0])
    a_sir = r.add(sir)
    a_l16 = r.add(bytes([0, 0x05, 0, 0]))
    a_orbl = r.add(bytes([252, 0, 252, 0, 248, 5, 248, 0, 244, 10, 244, 0, 240, 15, 240, 0]))     # the charge ball
    # 2026-12-11 Hierophant (101) shares this handler, table and trampolines (his frames are laid out the same: stand,
    # strike = the shot, rear = the charge); ATK100 / ATKST / CAST / BDRAW tell him apart by the class of the
    # combatant on his side ($FFE3DA side 0, $FFE422 side 1 - the words $E27A spawns the two commanders from).
    # Charge: BUZZ writes the PSG every frame - the noise channel's periodic buzz clocked by tone 3, climbing
    # 60 -> 230 Hz and swelling, every 5th frame a white crackle (a live wire, "тзззз"). Then BEAMGO spawns the beam
    # (the caster object with $42 = 1): it grows from the orb BSPD px a frame to the edge of the field, every enemy the
    # front passes gets a roll $ED54 (a kill as in $2564), then it burns HOLD frames, rolling against every enemy
    # still standing every BREP frames, flickering thin / thick. Its squeal (SQUEAL): tone 2 near 3.1 kHz jittered
    # +-14% every frame over a 1.1 kHz periodic buzz, a white crack for the first frames, fading as it burns out.
    i_beam = fx.KINDS.index('beam')
    ORBX, ORBY, BSPD, BMAX, HOLD, BREP = 2, 13, 32, 352, 36, 12
    CLK = 3579545
    buz = b''
    for i in range(CHG):
        u = i / CHG
        f = 60 * (230 / 60) ** u
        N = min(1023, round(CLK / 32 / 16 / f))
        att = min(15, round((1 - u) * 6) + (1 if (i // 2) % 2 else 0))
        buz += bytes([0xE4 if i % 5 == 4 else 0xE3, 0xC0 | (N & 15), (N >> 4) & 0x3F, 0xDF, 0xBF, 0xF0 | att, 0xF0 | att, 0xF0 | att])
    a_buz = r.add(buz)
    NBF = (BMAX + 16 + BSPD - 1) // BSPD + HOLD
    rj = random.Random(101)
    sq = b''
    for i in range(NBF + 1):
        v = max(0.0, 1 - i / NBF)
        f = 3100 * (0.88 + 0.12 * v) * (1 + 0.14 * rj.uniform(-1, 1))
        N2 = min(1023, round(CLK / 32 / f))
        att = min(15, round((1 - v) * 9))
        crack = i < 4
        sq += bytes([0xE4 if crack else 0xE3, 0xC6, 0x00, 0xDF, 0xA0 | (N2 & 15), (N2 >> 4) & 0x3F,
                     0xF0 | (0 if crack else min(15, att + 1)), 0xB0 | att])
    a_sq = r.add(sq)
    a_l32 = r.add(bytes([0, 0x0C, 0, 0]))
    # ---- 2026-12-11 Revenant (104): a giant (48x80) with his own storm (saga/giant104.py: art, tables, sounds) ----
    # He shares the Archsage's handler and trampolines: INITP spawns his body with the table T104 (in the last 54 free
    # bytes, $2510) whose frame routines are all GFR (a trampoline in the reserved vectors at $5A): GFR draws him
    # itself (ten 16-line strips, the orb, the raised staff, the glowing eyes, the crumble) and skips the engine's
    # 24x24 sprite. His attack (A_ATK -> ATK104) spawns a caster (A_CAST with $42 = 2 -> GCAST): the charge (the
    # orb swells, the buzz rises), the discharge into the sky (thunder, a flash, the field goes dark but the bolts and
    # his eyes keep their colours: GPAL), NB bolts from the sky, each onto its own enemy with its own thunder and roll,
    # the orb shrinks, he throws the staff up: a huge gold bolt into the sky and one onto the enemy commander (a roll,
    # a white flash, the dark lifts). GDRAW draws the bolts last of all sprites. A hit (T104 +$18 = A_CAST -> GHIT):
    # the hit sound $3B, he vanishes for a frame and rocks back (A_ATKST -> GSTATE); his death: flicker, the flame
    # goes out, he crumbles into rising sparks tile by tile from the bottom, his eyes hang last; the boom $24, thunder
    # $2A and a deep roar on the PSG.
    import giant104
    T104, GFRT, GCP = 0x2510, 0x5A, 0xFF0EA4
    G_NB, G_CHG, G_BOLTF, G_DEND, G_ROARN = 10, 54, 12, 100, 90
    _, ginfo = giant104.build(bytes(320))
    GT = {k: r.add(v) for k, v in ginfo['tables'].items()}
    a_gorbp = r.add(b''.join(GT['orb%d' % s].to_bytes(4, 'big') for s in range(5)))
    a_gopos = r.add(b''.join(struct.pack('>hhh', *p) for p in ginfo['orbpos']))
    a_gcsz = r.add(giant104.charge_sizes(G_CHG))
    a_gdsz = r.add(bytes([4, 4, 4, 4, 3, 3, 3, 3, 2, 2, 2, 2]))
    a_gssz = r.add(bytes([3, 3, 3, 2, 2, 2, 1, 1, 1, 0, 0, 0]))
    a_gbuzz = r.add(giant104.buzz(G_CHG))
    a_groar = r.add(giant104.roar(G_ROARN))
    a_gpi = r.add(bytes([3, 7, 11, 12, 15, 0]))
    a_glp = r.add(bytes([0xF0, 0x07, 0xF8, 0]))       # a 16x32 bolt piece, centred
    a_gly = r.add(bytes([0xF0, 0x0F, 0xF0, 0]))       # a 32x32 gold piece, centred
    a_gqb = r.add(bytes([0xF0, 0x05, 0xF0, 0]))       # a 16x16 quarter of the purple burst
    a_gqy = r.add(bytes([0xE0, 0x0F, 0xE0, 0]))       # a 32x32 quarter of the gold burst
    a_gsp = r.add(bytes([0xF8, 0x05, 0xF8, 0]))       # the 16x16 spark
    G_SPARK = ginfo['spark']; G_SKX, G_SKY = ginfo['skull']
    i_rev, i_revy = fx.KINDS.index('rev'), fx.KINDS.index('revy')
    PAL = 0xFFFF8F92
    G_MINY = 86
    G_ST0 = A_CAST if os.environ.get('SAGA_G104DIE') else 0x1E58     # test builds: he takes a hit at once
    G_HP = ('move.w  #%d,$2c(a1)' % int(os.environ['SAGA_G104HP'])) if os.environ.get('SAGA_G104HP') else 'move.w  $2c(a6),$2c(a1)'   # test builds: his HP
    gsrc = f"""
; ======== Revenant 104, the giant ========
INITP:  move.l  a0,-(sp)
        lea     $ffffe3da.l,a0
        btst.b  #0,$22(a6)
        beq.w   ip_0
        lea     $ffffe422.l,a0
ip_0:   cmpi.w  #104,(a0)
        movea.l (sp)+,a0
        beq.w   INIT104
        jmp     INIT100RAW
; his body (the riders' $1DAA with T104)
INIT104:
        movem.l d1-d7/a1-a6,-(sp)
        jsr     $6544.l
        movea.l a0,a1
        move.w  #${G_ST0:x},(a1)
        move.w  #${T104:x},$36(a1)
        jsr     $f4c2.l
        move.w  d0,d1
        muls.w  #$68,d1
        addi.w  #$a0,d1
        move.w  d1,$6(a1)
        move.w  d1,$e(a1)
        move.w  #-11,$8(a1)
        move.w  #-11,$12(a1)
        move.l  #$30000,$16(a1)
        move.l  #$20000,$1a(a1)
        clr.w   $28(a1)
        {G_HP}
        move.w  #1,$2e(a1)
        clr.w   $22(a1)
        move.b  $22(a6),d0
        andi.b  #1,d0
        or.b    d0,$22(a1)
        btst.b  #0,$22(a6)
        bne.w   i4_1
        bset.b  #6,$22(a1)
i4_1:   bset.b  #7,$22(a1)
        bset.b  #4,$23(a1)
        clr.w   $20(a1)
        move.w  #$14,$2a(a1)
        move.w  #-12,$24(a1)
        move.w  #12,$26(a1)
        move.w  $30(a6),$30(a1)
        clr.w   $44(a1)
        clr.w   $46(a1)
        clr.w   (a6)
        movem.l (sp)+,d1-d7/a1-a6
        rts
; his attack: one storm (the caster does it all); the body waits idle until the caster sets bit 4
ATK104: movem.l d1-d7/a1-a6,-(sp)
        clr.w   $2e(a6)
        move.w  ${GCP:x}.l,d0
        beq.w   a4_1
        movea.w d0,a1
        cmpi.w  #${A_CAST:x},(a1)
        bne.w   a4_1
        cmpi.w  #2,$42(a1)
        beq.w   a4_no
a4_1:   jsr     $6544.l
        bne.w   a4_no
        movea.l a0,a1
        move.w  #${A_CAST:x},(a1)
        move.w  a6,$34(a1)
        move.w  $30(a6),$30(a1)
        clr.w   $22(a1)
        move.b  $22(a6),d0
        andi.b  #1,d0
        move.b  d0,$22(a1)
        bset.b  #5,$22(a1)
        bset.b  #3,$23(a1)
        clr.w   $36(a1)
        move.w  #2,$42(a1)
        clr.w   $20(a1)
        clr.w   $38(a1)
        clr.w   $3a(a1)
        clr.w   $28(a1)
        clr.w   $2a(a1)
        clr.w   $2c(a1)
        clr.w   $44(a1)
        move.w  #{G_NB},$2e(a1)
        move.w  #-1,$1e(a1)
        move.w  a1,${GCP:x}.l
        moveq   #{i_rev},d0
        jsr     ${LF['FXUP']:x}.l
        bra.w   a4_x
a4_no:  bset.b  #4,$22(a6)
a4_x:   movea.w $36(a6),a0
        move.w  (a0),(a6)
        jsr     $ebd6.l
        movem.l (sp)+,d1-d7/a1-a6
        rts
; hit: the engine set his state to T104+$18
GHIT:   movem.l d1-d7/a1-a6,-(sp)
        cmpi.w  #2,$46(a6)
        beq.w   gh_st
        jsr     $ef48.l
        subq.w  #1,$2c(a6)
        bgt.w   gh_hit
        clr.w   $2c(a6)
        bset.b  #2,$22(a6)
        jsr     $f3dc.l
        move.w  #2,$46(a6)
        clr.w   $44(a6)
        clr.w   ${SNDT:x}.l
        moveq   #$24,d0
        jsr     ${LF['SFX']:x}.l
        bra.w   gh_st
gh_hit: move.w  #1,$46(a6)
        move.w  #6,$44(a6)
        clr.w   ${SNDT:x}.l
        moveq   #$3b,d0
        jsr     ${LF['SFX']:x}.l
gh_st:  move.w  #${A_ATKST:x},(a6)
        jsr     $ebd6.l
        movem.l (sp)+,d1-d7/a1-a6
        rts
; his body after a hit (rocking back) or dying
GSTATE: movem.l d1-d7/a1-a6,-(sp)
        cmpi.w  #2,$46(a6)
        beq.w   gs_die
        subq.w  #1,$44(a6)
        bgt.w   gs_x
        clr.w   $44(a6)
        clr.w   $46(a6)
        movea.w $36(a6),a0
        move.w  (a0),(a6)
gs_x:   jsr     $ebd6.l
gs_r:   movem.l (sp)+,d1-d7/a1-a6
        rts
gs_die: addq.w  #1,$44(a6)
        move.w  $44(a6),d0
        cmpi.w  #9,d0
        bne.w   gd_1
        clr.w   ${SNDT:x}.l
        moveq   #$2a,d0
        jsr     ${LF['SFX']:x}.l
        move.w  $44(a6),d0
gd_1:   subq.w  #6,d0
        bmi.w   gd_2
        cmpi.w  #{G_ROARN},d0
        bge.w   gd_2
        lsl.w   #3,d0
        lea     ${a_groar:x}.l,a0
        adda.w  d0,a0
        bsr.w   PSG8
gd_2:   cmpi.w  #{G_DEND},$44(a6)
        blt.w   gs_x
        bsr.w   PSGOFF
        jsr     $f3c2.l
        clr.w   (a6)
        bra.w   gs_r
PSGOFF: clr.w   ${SIRT:x}.l
        move.b  #$ff,$c00011.l
        move.b  #$bf,$c00011.l
        move.b  #$df,$c00011.l
        rts
THUND:  clr.w   ${SNDT:x}.l
        moveq   #$2a,d0
        jsr     ${LF['SFX']:x}.l
        rts
; ---- his frame routine: he draws himself (d6 base tile, d7 the side's flip, d1/d2 his feet, d5 facing +-1)
; and the engine's own sprite is skipped (the return goes past it, to the next object)
GFR:    movem.l d0-d7/a0-a6,-(sp)
        jsr     $eaf2.l
        move.w  d0,d7
        andi.w  #$1800,d7
        move.w  d0,d6
        andi.w  #$e7ff,d6
        jsr     $ebb2.l
        move.w  d0,d2
        cmpi.w  #{G_MINY},d2            ; on a high ground he stands in front of it (his head on the screen)
        bge.w   gf_y
        moveq   #{G_MINY},d2
gf_y:   move.w  $e(a6),d1
        moveq   #1,d5
        btst    #11,d7
        beq.w   gf_f
        moveq   #-1,d5
gf_f:   suba.l  a4,a4
        moveq   #0,d4
        move.w  ${GCP:x}.l,d0
        beq.w   gf_nc
        movea.w d0,a4
        cmpi.w  #${A_CAST:x},(a4)
        bne.w   gf_n0
        cmpi.w  #2,$42(a4)
        bne.w   gf_n0
        cmpa.w  $34(a4),a6
        bne.w   gf_n0
        move.w  $2c(a4),d4
        bra.w   gf_nc
gf_n0:  suba.l  a4,a4
gf_nc:  move.w  $46(a6),d0
        cmpi.w  #2,d0
        beq.w   GDIE
        cmpi.w  #1,d0
        bne.w   gf_orb
        move.w  $44(a6),d0
        cmpi.w  #6,d0
        bge.w   gf_out
        moveq   #0,d3
        cmpi.w  #2,d0
        blt.w   gf_r
        moveq   #1,d3
        cmpi.w  #4,d0
        blt.w   gf_r
        moveq   #2,d3
gf_r:   muls.w  d5,d3
        sub.w   d3,d1
        ori.w   #4,d4
gf_orb: cmpa.w  #0,a4
        beq.w   gf_eye
        move.w  $1e(a4),d0
        bmi.w   gf_sk
        lsl.w   #2,d0
        lea     ${a_gorbp:x}.l,a0
        movea.l 0(a0,d0.w),a2
        bsr.w   DRAWT
        move.w  $1e(a4),d0
        mulu.w  #6,d0
        lea     ${a_gopos:x}.l,a0
        adda.w  d0,a0
        move.w  (a0),d3
        muls.w  d5,d3
        add.w   d1,d3
        move.w  d3,$46(a4)
        move.w  2(a0),d3
        sub.w   4(a0),d3
        add.w   d2,d3
        move.w  d3,$48(a4)
gf_sk:  btst    #1,d4
        beq.w   gf_eye
        move.w  #{G_SKX},d3
        muls.w  d5,d3
        add.w   d1,d3
        move.w  d3,$46(a4)
        move.w  #{G_SKY},d3
        add.w   d2,d3
        move.w  d3,$48(a4)
gf_eye: btst    #2,d4
        beq.w   gf_bd
        lea     ${GT['glow']:x}.l,a2
        bsr.w   DRAWT
gf_bd:  lea     ${GT['norm']:x}.l,a2
        btst    #0,d4
        beq.w   gf_b1
        lea     ${GT['nofl']:x}.l,a2
gf_b1:  btst    #1,d4
        beq.w   gf_b2
        lea     ${GT['rais']:x}.l,a2
gf_b2:  bsr.w   DRAWT
gf_out: movem.l (sp)+,d0-d7/a0-a6
        move.l  #$ec8c,(a7)
        rts
; his death: t = $44 (1..): flicker to 24, the crumble (2 tiles a frame) 25-54, the eyes hang to 84
GDIE:   move.w  $44(a6),d0
        cmpi.w  #24,d0
        bgt.w   gd_cr
        move.w  d0,d3
        andi.w  #7,d3
        cmpi.w  #2,d3
        blt.w   gf_out
        bne.w   gd_f1
        sub.w   d5,d1
gd_f1:  lea     ${GT['glow']:x}.l,a2
        bsr.w   DRAWT
        lea     ${GT['norm']:x}.l,a2
        cmpi.w  #10,$44(a6)
        blt.w   gd_f2
        lea     ${GT['nofl']:x}.l,a2
gd_f2:  bsr.w   DRAWT
        bra.w   gf_out
gd_cr:  cmpi.w  #85,d0
        bge.w   gf_out
        lea     ${GT['glow']:x}.l,a2
        cmpi.w  #75,d0
        blt.w   gd_e
        lea     ${GT['plain']:x}.l,a2
gd_e:   bsr.w   DRAWT
        move.w  $44(a6),d0
        subi.w  #25,d0
        movea.w d0,a3
        add.w   d0,d0
        cmpi.w  #60,d0
        blt.w   gd_g
        moveq   #60,d0
gd_g:   movea.w d0,a5
        andi.l  #$ffff,d0
        divu.w  #12,d0
        moveq   #4,d4
        sub.w   d0,d4
        ble.w   gd_t
        move.w  d4,d0
        add.w   d0,d0
        lea     ${GT['nofl'] + 2:x}.l,a2
        bsr.w   DRAWN
gd_t:   move.w  a5,d0
        cmpi.w  #60,d0
        bge.w   gd_s
        andi.l  #$ffff,d0
        divu.w  #12,d0
        addq.w  #1,d0
        mulu.w  #12,d0
        sub.w   a5,d0
        move.w  a5,d3
        mulu.w  #6,d3
        lea     ${GT['crumb']:x}.l,a2
        adda.w  d3,a2
        bsr.w   DRAWN
gd_s:   move.w  a5,d4
        move.w  d4,d0
        subi.w  #16,d0
        bpl.w   gd_sl
        moveq   #0,d0
gd_sl:  cmp.w   d4,d0
        bge.w   gf_out
        move.w  d0,d3
        lsr.w   #1,d3
        neg.w   d3
        add.w   a3,d3
        cmpi.w  #8,d3
        bge.w   gd_sn
        movem.l d0-d4,-(sp)
        lea     ${GT['crumb']:x}.l,a1
        mulu.w  #6,d0
        adda.w  d0,a1
        cmpi.b  #$ff,1(a1)
        beq.w   gd_sx
        move.w  d3,d0
        add.w   d0,d0
        sub.w   d0,d2
        move.w  2(a7),d0
        mulu.w  #5,d0
        andi.w  #3,d0
        subq.w  #1,d0
        add.w   d0,d1
        moveq   #{G_SPARK},d0
        cmpi.w  #4,d3
        blt.w   gd_sb
        addq.w  #1,d0
gd_sb:  move.w  d0,d3
        add.w   d6,d3
        eor.w   d7,d3
        moveq   #0,d4
        jsr     $50ca.l
gd_sx:  movem.l (sp)+,d0-d4
gd_sn:  addq.w  #1,d0
        bra.w   gd_sl
; a sprite table at a2 (dc.w n, n entries of 6 bytes) / d0 entries at a2
DRAWT:  move.w  (a2)+,d0
DRAWN:  subq.w  #1,d0
        bmi.w   dw_x
dw_lp:  cmpi.b  #$ff,1(a2)
        beq.w   dw_n
        move.w  4(a2),d3
        add.w   d6,d3
        eor.w   d7,d3
        movem.l d0/d4/a2,-(sp)
        movea.l a2,a1
        moveq   #0,d4
        jsr     $50ca.l
        movem.l (sp)+,d0/d4/a2
dw_n:   addq.l  #6,a2
        dbra    d0,dw_lp
dw_x:   rts
; ---- the caster: phases $38 (frame in phase $3a): 0 charge, 1 discharge, 2 the storm, 3 the orb shrinks,
; 4 the staff goes up, 5 the gold bolt into the sky, 6 the gold bolt onto the commander, 7 a hold.
; $1e the orb's size (-1 none), $2c his pose (bit 0 no flame, 1 the staff raised, 2 eyes glowing, 3 the dark),
; $2a the step of the current bolt, $2e bolts left, $28 / $3c / $3e the target and where it stands, $40 a seed,
; $44 the seed of the bolts out of the orb, $46 / $48 the orb's top / the skull (GFR writes them)
GCAST:  movem.l d1-d7/a1-a6,-(sp)
        movea.w $34(a6),a5
        tst.w   (a5)
        beq.w   gc_end
        btst.b  #2,$22(a5)
        bne.w   gc_end
        addq.w  #1,$20(a6)
        move.w  $3a(a6),d1
        move.w  $38(a6),d0
        beq.w   gc_p0
        cmpi.w  #1,d0
        beq.w   gc_p1
        cmpi.w  #2,d0
        beq.w   gc_p2
        cmpi.w  #3,d0
        beq.w   gc_p3
        cmpi.w  #4,d0
        beq.w   gc_p4
        cmpi.w  #5,d0
        beq.w   gc_p5
        cmpi.w  #6,d0
        beq.w   gc_p6
        cmpi.w  #7,d0
        beq.w   gc_p7
        bra.w   gc_end
gc_next:
        addq.w  #1,$38(a6)
        clr.w   $3a(a6)
        bra.w   gc_x
gc_cont:
        addq.w  #1,$3a(a6)
gc_x:   btst.b  #3,$2d(a6)
        beq.w   gc_r
        bsr.w   GPAL
gc_r:   movem.l (sp)+,d1-d7/a1-a6
        rts
gc_p0:  move.w  #1,$2c(a6)
        lea     ${a_gcsz:x}.l,a0
        moveq   #0,d0
        move.b  0(a0,d1.w),d0
        move.w  d0,$1e(a6)
        move.w  d1,d0
        lsl.w   #3,d0
        lea     ${a_gbuzz:x}.l,a0
        adda.w  d0,a0
        bsr.w   PSG8
        cmpi.w  #{G_CHG - 1},d1
        bge.w   gc_next
        bra.w   gc_cont
gc_p1:  move.w  #13,$2c(a6)
        tst.w   d1
        bne.w   g1_a
        bsr.w   PSGOFF
        bsr.w   THUND
        moveq   #1,d0
        moveq   #4,d1
        moveq   #0,d2
        move.w  #3000,d3
        jsr     ${LF['FLASH']:x}.l
        move.w  $3a(a6),d1
g1_a:   lea     ${a_gdsz:x}.l,a0
        moveq   #0,d0
        move.b  0(a0,d1.w),d0
        move.w  d0,$1e(a6)
        cmpi.w  #11,d1
        blt.w   gc_cont
        move.w  #{G_NB},$2e(a6)
        clr.w   $2a(a6)
        bra.w   gc_next
gc_p2:  move.w  #13,$2c(a6)
        moveq   #0,d0
        move.w  $20(a6),d0
        divu.w  #3,d0
        move.w  d0,$44(a6)
        swap    d0
        moveq   #2,d2
        cmpi.w  #2,d0
        bne.w   g2_s
        moveq   #3,d2
g2_s:   move.w  d2,$1e(a6)
        move.w  $2a(a6),d2
        bne.w   g2_1
        tst.w   $2e(a6)
        beq.w   gc_next
        bsr.w   GTGT
        beq.w   gc_next
        bsr.w   THUND
        jsr     $6722.l
        move.w  d0,$40(a6)
        bra.w   g2_n
g2_1:   cmpi.w  #4,d2
        bne.w   g2_n
        bsr.w   GROLL
g2_n:   addq.w  #1,$2a(a6)
        cmpi.w  #{G_BOLTF},$2a(a6)
        blt.w   gc_cont
        clr.w   $2a(a6)
        bra.w   gc_cont
gc_p3:  move.w  #13,$2c(a6)
        lea     ${a_gssz:x}.l,a0
        moveq   #0,d0
        move.b  0(a0,d1.w),d0
        move.w  d0,$1e(a6)
        cmpi.w  #11,d1
        blt.w   gc_cont
        moveq   #{i_revy},d0
        jsr     ${LF['FXUP']:x}.l
        move.w  #-1,$1e(a6)
        bra.w   gc_next
gc_p4:  move.w  #14,$2c(a6)
        cmpi.w  #5,d1
        blt.w   gc_cont
        bra.w   gc_next
gc_p5:  move.w  #14,$2c(a6)
        tst.w   d1
        bne.w   g5_a
        bsr.w   THUND
g5_a:   cmpi.w  #13,d1
        blt.w   gc_cont
        bra.w   gc_next
gc_p6:  move.w  #14,$2c(a6)
        tst.w   d1
        bne.w   g6_1
        bsr.w   GCMD
        bsr.w   THUND
        move.w  $3a(a6),d1
g6_1:   cmpi.w  #6,d1
        blt.w   g6_x
        move.w  #6,$2c(a6)
        cmpi.w  #6,d1
        bne.w   g6_x
        bsr.w   GROLL
        moveq   #1,d0
        moveq   #4,d1
        moveq   #-1,d2
        moveq   #0,d3
        jsr     ${LF['FLASH']:x}.l
        move.w  $3a(a6),d1
g6_x:   cmpi.w  #15,d1
        blt.w   gc_cont
        bra.w   gc_next
gc_p7:  move.w  #6,$2c(a6)
        cmpi.w  #19,d1
        blt.w   gc_cont
gc_end: bsr.w   PSGOFF
        lea     ${FLS:x}.l,a0
        tst.w   6(a0)
        beq.w   ge_1
        move.w  #1,(a0)
        move.w  #-1,2(a0)
ge_1:   movea.w $34(a6),a5
        bset.b  #4,$22(a5)
        clr.w   ${GCP:x}.l
        clr.w   (a6)
        bra.w   gc_r
; the next target (the enemies in turn, as the Archsage's bolts); Z set: none
GTGT:   lea     $ffffe6e0.l,a1
        jsr     $e7cc.l
        lea     $ffffe6e0.l,a2
        moveq   #0,d1
gt_c:   cmpi.w  #-1,(a2)+
        beq.w   gt_n
        addq.w  #1,d1
        bra.w   gt_c
gt_n:   tst.w   d1
        beq.w   gt_x
        moveq   #0,d0
        move.w  #{G_NB},d0
        sub.w   $2e(a6),d0
        subq.w  #1,$2e(a6)
        divu.w  d1,d0
        swap    d0
        add.w   d0,d0
        lea     $ffffe6e0.l,a2
        movea.w 0(a2,d0.w),a1
        bsr.w   GSETT
        moveq   #1,d0
gt_x:   rts
GSETT:  move.w  a1,$28(a6)
        move.w  $e(a1),$3c(a6)
        exg     a1,a6
        jsr     $ebb2.l
        exg     a1,a6
        move.w  d0,$3e(a6)
        rts
; the gold bolt's target: the enemy commander, else anyone still standing
GCMD:   clr.w   $28(a6)
        lea     $ffffe6e0.l,a1
        jsr     $e7cc.l
        moveq   #0,d3
gm_ps:  lea     $ffffe6e0.l,a2
gm_lp:  move.w  (a2)+,d0
        cmpi.w  #-1,d0
        beq.w   gm_nx
        movea.w d0,a1
        tst.w   (a1)
        beq.w   gm_lp
        btst.b  #2,$22(a1)
        bne.w   gm_lp
        tst.w   d3
        bne.w   gm_ok
        btst.b  #4,$23(a1)
        beq.w   gm_lp
gm_ok:  bsr.w   GSETT
        rts
gm_nx:  addq.w  #1,d3
        cmpi.w  #2,d3
        blt.w   gm_ps
        rts
; one roll against the target $28 (a kill: his hit/fall state, as the Archsage's bolts)
GROLL:  move.w  $28(a6),d0
        beq.w   gr_x
        movea.w d0,a1
        tst.w   (a1)
        beq.w   gr_x
        btst.b  #2,$22(a1)
        bne.w   gr_x
        jsr     $ed54.l
        tst.w   d2
        beq.w   gr_x
        movea.w $28(a6),a1
        movea.w $36(a1),a0
        move.w  $18(a0),(a1)
        exg     a1,a6
        jsr     $f4d4.l
        exg     a1,a6
        move.w  $30(a6),$32(a1)
gr_x:   rts
; in the dark: the bolt colours (orange, gold, magenta, purple, white) keep their light, the red burns brighter
GPAL:   movem.l d0-d3/a0-a3,-(sp)
        lea     ${FLS:x}.l,a0
        tst.w   6(a0)
        beq.w   gp_x
        cmpi.w  #-1,2(a0)
        bne.w   gp_x
        lea     ${SAVE:x}.l,a0
        lea     ${PAL:x}.l,a1
        lea     ${FLASHED:x}.l,a2
        lea     ${a_gpi:x}.l,a3
        moveq   #0,d2
        moveq   #4,d3
gp_lp:  moveq   #0,d0
        move.b  (a3)+,d0
        add.w   d0,d0
        move.w  0(a0,d0.w),d1
        cmp.w   0(a1,d0.w),d1
        beq.w   gp_n
        move.w  d1,0(a1,d0.w)
        move.w  d1,0(a2,d0.w)
        moveq   #1,d2
gp_n:   dbra    d3,gp_lp
        move.w  #$000e,d1
        cmp.w   16(a1),d1
        beq.w   gp_e
        move.w  d1,16(a1)
        move.w  d1,16(a2)
        moveq   #1,d2
gp_e:   tst.w   d2
        beq.w   gp_x
        jsr     $5b62.l
gp_x:   movem.l (sp)+,d0-d3/a0-a3
        rts
; a column of bolt pieces: d1 x, d2 its bottom, pieces d4 .. d5-1 counted up from the bottom, d6 a seed,
; d7 0 purple 16x32 / 1 gold 32x32
PCOL:   movem.l d0-d7/a0-a1,-(sp)
        movea.w d2,a0
pc_lp:  cmp.w   d5,d4
        bge.w   pc_x
        move.w  d4,d0
        addq.w  #1,d0
        lsl.w   #5,d0
        move.w  a0,d2
        sub.w   d0,d2
        addi.w  #16,d2
        cmpi.w  #-16,d2
        blt.w   pc_x
        moveq   #0,d3
        lea     ${a_gly:x}.l,a1
        tst.w   d7
        bne.w   pc_f
        moveq   #0,d0
        move.w  d6,d0
        add.w   d4,d0
        divu.w  #3,d0
        swap    d0
        lsl.w   #3,d0
        move.w  d0,d3
        lea     ${a_glp:x}.l,a1
pc_f:   addi.w  #${FT:x},d3
        move.w  d6,d0
        lsr.w   #1,d0
        add.w   d4,d0
        andi.w  #3,d0
        lsl.w   #8,d0
        lsl.w   #3,d0
        or.w    d0,d3
        movem.l d4,-(sp)
        moveq   #0,d4
        jsr     $50ca.l
        movem.l (sp)+,d4
        addq.w  #1,d4
        bra.w   pc_lp
pc_x:   movem.l (sp)+,d0-d7/a0-a1
        rts
; d5 = the number of 32-line pieces from y = d2 up past the top of the screen
NPC:    move.w  d2,d5
        addi.w  #31,d5
        asr.w   #5,d5
        addq.w  #1,d5
        rts
; a burst: four flipped quarters around d1/d2 (d3 its first tile, a1 the quarter's list)
QUAD4:  movem.l d0-d4/a1,-(sp)
        moveq   #0,d4
        move.w  d3,d0
        moveq   #3,d3
qd_lp:  movem.l d0/d3,-(sp)
        lsl.w   #8,d3
        lsl.w   #3,d3
        or.w    d0,d3
        jsr     $50ca.l
        movem.l (sp)+,d0/d3
        dbra    d3,qd_lp
        movem.l (sp)+,d0-d4/a1
        rts
; his bolts, last of all sprites (from BDRAW)
GDRAW:  movem.l d0-d7/a0-a6,-(sp)
        move.w  ${GCP:x}.l,d0
        beq.w   gw_x
        movea.w d0,a6
        cmpi.w  #${A_CAST:x},(a6)
        bne.w   gw_x
        cmpi.w  #2,$42(a6)
        bne.w   gw_x
        move.w  $3a(a6),d0
        movea.w d0,a3
        move.w  $38(a6),d0
        cmpi.w  #1,d0
        beq.w   gw_p1
        cmpi.w  #2,d0
        beq.w   gw_p2
        cmpi.w  #5,d0
        beq.w   gw_p5
        cmpi.w  #6,d0
        beq.w   gw_p6
gw_x:   movem.l (sp)+,d0-d7/a0-a6
        rts
; the discharge: three bolts up from the orb, growing
gw_p1:  moveq   #0,d7
        move.w  $48(a6),d2
        addq.w  #4,d2
        moveq   #0,d4
        move.w  a3,d5
        lsr.w   #1,d5
        addq.w  #1,d5
        moveq   #-8,d0
g1_lp:  move.w  $46(a6),d1
        add.w   d0,d1
        move.w  d0,d6
        addi.w  #500,d6
        bsr.w   PCOL
        addq.w  #8,d0
        cmpi.w  #8,d0
        ble.w   g1_lp
        bra.w   gw_x
; the storm: two bolts out of the orb into the sky, the bolt from the sky onto the target and its burst
gw_p2:  moveq   #0,d7
        move.w  $48(a6),d2
        addq.w  #4,d2
        moveq   #0,d4
        moveq   #8,d5
        move.w  $44(a6),d6
        mulu.w  #37,d6
        moveq   #0,d0
        move.w  d6,d0
        divu.w  #40,d0
        swap    d0
        subi.w  #16,d0
        move.w  $46(a6),d1
        add.w   d0,d1
        bsr.w   PCOL
        addi.w  #23,d6
        moveq   #0,d0
        move.w  d6,d0
        divu.w  #44,d0
        swap    d0
        subi.w  #22,d0
        move.w  $46(a6),d1
        add.w   d0,d1
        bsr.w   PCOL
        tst.w   $28(a6)
        beq.w   gw_x
        move.w  $2a(a6),d0
        beq.w   gw_x
        cmpi.w  #8,d0
        bgt.w   gw_x
        move.w  $3c(a6),d1
        move.w  $3e(a6),d2
        subq.w  #6,d2
        bsr.w   NPC
        moveq   #0,d4
        cmpi.w  #2,d0
        bgt.w   g2_f
        move.w  d5,d4
        lsr.w   #1,d4
g2_f:   move.w  $40(a6),d6
        bsr.w   PCOL
        move.w  $2a(a6),d0
        cmpi.w  #5,d0
        blt.w   gw_x
        addq.w  #4,d2
        cmpi.w  #7,d0
        bge.w   g2_sp
        move.w  #${FT + 24:x},d3
        lea     ${a_gqb:x}.l,a1
        bsr.w   QUAD4
        bra.w   gw_x
g2_sp:  move.w  #${FT + 28:x},d3
        moveq   #0,d4
        lea     ${a_gsp:x}.l,a1
        jsr     $50ca.l
        bra.w   gw_x
; the gold bolt out of the skull into the sky
gw_p5:  bsr.w   GUP
        bra.w   gw_x
GUP:    moveq   #1,d7
        move.w  $46(a6),d1
        move.w  $48(a6),d2
        bsr.w   NPC
        moveq   #0,d4
        cmpa.w  #2,a3
        bge.w   gu_f
        cmpi.w  #5,$38(a6)
        bne.w   gu_f
        addq.w  #1,d5
        lsr.w   #1,d5
gu_f:   move.w  #77,d6
        bsr.w   PCOL
        rts
; the gold bolt onto the commander, then its huge burst
gw_p6:  cmpa.w  #6,a3
        bge.w   g6_d
        bsr.w   GUP
g6_d:   tst.w   $28(a6)
        beq.w   gw_x
        cmpa.w  #12,a3
        bge.w   gw_x
        moveq   #1,d7
        move.w  $3c(a6),d1
        move.w  $3e(a6),d2
        subq.w  #6,d2
        bsr.w   NPC
        moveq   #0,d4
        cmpa.w  #4,a3
        bge.w   g6_f
        move.w  d5,d4
        lsr.w   #2,d4
        cmpa.w  #2,a3
        bge.w   g6_f
        move.w  d5,d4
        lsr.w   #1,d4
g6_f:   move.w  #78,d6
        bsr.w   PCOL
        cmpa.w  #6,a3
        blt.w   gw_x
        addq.w  #4,d2
        move.w  #${FT + 16:x},d3
        lea     ${a_gqy:x}.l,a1
        bsr.w   QUAD4
        bra.w   gw_x
INIT100RAW:
"""
    # Scripted commander attacks. The interpreter consumes one entry per tick:
    # frame tile, sprite displacement, shot flag, and end flag.
    import hero_motion
    xfirst, xindices, xoffsets, xsockets, xsteps, xcount = hero_motion.scripts()
    a_xindices = r.add(xindices)
    a_xoffsets = r.add(xoffsets)
    a_xsockets = r.add(xsockets)
    a_xsteps = r.add(xsteps)
    XSRC = f"""
; Z/C (bls): a6 is a scripted commander, d0 is the attack table index
ISX:    move.l  a0,-(sp)
        lea     $ffffe3da.l,a0
        btst.b  #0,$22(a6)
        beq.w   ix_0
        lea     $ffffe422.l,a0
ix_0:   move.w  (a0),d0
        subi.w  #{xfirst},d0
        cmpi.w  #{len(xindices)-1},d0
        bhi.w   ix_no
        lea     ${a_xindices:x}.l,a0
        move.b  0(a0,d0.w),d0
        bra.w   ix_result
ix_no:  moveq   #-1,d0
ix_result:
        movea.l (sp)+,a0
        cmpi.w  #{xcount-1},d0
        rts
ATKX:   move.w  #${A_ARFA:x},$2(a6)
        move.w  a6,d0
        addi.w  #$46,d0
        move.w  d0,$4(a6)
        move.w  #$e80a,$46(a6)
        move.w  #$f400,$48(a6)
        move.w  #$a,$44(a6)
        clr.w   $1e(a6)
        move.w  #${A_ATKST:x},(a6)
ATKXS:  movem.l d1-d7/a1-a6,-(sp)
        addq.w  #1,$20(a6)
        bsr.w   ISX
        add.w   d0,d0
        lea     ${a_xoffsets:x}.l,a0
        move.w  0(a0,d0.w),d1
        lea     ${a_xsteps:x}.l,a0
        adda.w  d1,a0
        move.w  $1e(a6),d1
        lsl.w   #2,d1
        adda.w  d1,a0
        moveq   #0,d0
        move.b  (a0),d0
        move.w  d0,$44(a6)
        move.b  1(a0),d0
        addi.b  #$f4,d0
        move.b  d0,$48(a6)
        move.b  2(a0),d0
        addi.b  #$e8,d0
        move.b  d0,$46(a6)
        btst.b  #0,3(a0)
        beq.w   xs_ns
        bsr.w   XSHOT
xs_ns:  btst.b  #1,3(a0)
        beq.w   xs_nx
        movea.w $36(a6),a1
        move.w  (a1),(a6)
        bra.w   xs_d
xs_nx:  addq.w  #1,$1e(a6)
xs_d:   jsr     $ebd6.l
        movem.l (sp)+,d1-d7/a1-a6
        rts
; the shot ($1F10's spawn), from the weapon: XOFF dx forward, dy from the feet line
XSHOT:  movem.l d0-d3/a0-a2,-(sp)
        bsr.w   ISX
        add.w   d0,d0
        lea     ${a_xsockets:x}.l,a0
        move.b  0(a0,d0.w),d2
        ext.w   d2
        move.b  1(a0,d0.w),d3
        ext.w   d3
        jsr     $f4c2.l
        bmi.w   xh_1
        neg.w   d2
xh_1:   jsr     $6544.l
        movea.l a0,a1
        jsr     $e748.l
        movea.l a0,a2
        move.w  #$cfc,(a1)
        move.w  a6,$34(a1)
        move.w  a2,$28(a1)
        move.w  $e(a6),d0
        add.w   d2,d0
        move.w  d0,$6(a1)
        move.w  d0,$e(a1)
        jsr     $ebb2.l
        add.w   d3,d0
        move.w  d0,$8(a1)
        move.w  d0,$12(a1)
        clr.w   $22(a1)
        move.b  $22(a6),d0
        andi.b  #1,d0
        move.b  d0,$22(a1)
        bset.b  #0,$23(a1)
        bset.b  #5,$22(a1)
        move.w  #-8,$24(a1)
        move.w  #8,$26(a1)
        move.w  #$1a,$1e(a1)
        move.w  $30(a6),$30(a1)
        subq.w  #1,$2e(a6)
        bne.w   xh_x
        bset.b  #4,$22(a6)
xh_x:   movem.l (sp)+,d0-d3/a0-a2
        rts
"""
    SIZE[0] = 0x1700; a = r.alloc(0x1700)
    src = f"""
; attack state: the charge - his rear frame, the rumble $24, the siren - CHG frames, then the bolts
ATK100: cmpi.w  #${T104:x},$36(a6)
        beq.w   ATK104
        bsr.w   ISX
        bls.w   ATKX
        movea.w $36(a6),a0
        move.w  $8(a0),$2(a6)
        move.w  $a(a0),$4(a6)
        move.w  #{CHG},$1e(a6)
        move.w  #${A_ATKST:x},(a6)
        bsr.w   IS101
        beq.w   ATKST
        move.w  d0,-(sp)
        moveq   #$24,d0
        jsr     ${LF['SFX']:x}.l
        move.w  (sp)+,d0
ATKST:  cmpi.w  #${T104:x},$36(a6)
        beq.w   GSTATE
        bsr.w   ISX
        bls.w   ATKXS
        tst.w   $1e(a6)
        beq.w   at_go
        bsr.w   IS101
        beq.w   at_bz
        bsr.w   SIREN
        move.w  a6,${CHGP:x}.l
        cmpi.w  #{ORB},$1e(a6)
        bne.w   at_nu
        move.w  d0,-(sp)
        moveq   #{i_orb},d0
        jsr     ${LF['FXUP']:x}.l
        move.w  (sp)+,d0
at_nu:  jmp     $23ac.l
at_bz:  bsr.w   BUZZ
        jmp     $23ac.l
at_go:  clr.w   ${CHGP:x}.l
        movem.l d1-d7/a1-a6,-(sp)
        addq.w  #1,$20(a6)
        bsr.w   IS101
        beq.w   at_bm
        bsr.w   ARCHGO
        jmp     $2546.l
at_bm:  bsr.w   BEAMGO
        jmp     $2546.l
; Z set: the commander a6 is a Hierophant (101)
IS101:  move.l  a0,-(sp)
        lea     $ffffe3da.l,a0
        btst.b  #0,$22(a6)
        beq.w   i1_0
        lea     $ffffe422.l,a0
i1_0:   cmpi.w  #101,(a0)
        movea.l (sp)+,a0
        rts
; his charge: the PSG noise channel's buzz, one table row (8 bytes) a frame
BUZZ:   movem.l d0/a0,-(sp)
        move.w  #{CHG},d0
        sub.w   $1e(a6),d0
        lsl.w   #3,d0
        lea     ${a_buz:x}.l,a0
        adda.w  d0,a0
        bsr.w   PSG8
        movem.l (sp)+,d0/a0
        rts
; eight PSG writes from (a0); the watchdog SIRTK silences it 3 frames after it stops being fed
PSG8:   move.b  (a0)+,$c00011.l
        move.b  (a0)+,$c00011.l
        move.b  (a0)+,$c00011.l
        move.b  (a0)+,$c00011.l
        move.b  (a0)+,$c00011.l
        move.b  (a0)+,$c00011.l
        move.b  (a0)+,$c00011.l
        move.b  (a0)+,$c00011.l
        move.w  #3,${SIRT:x}.l
        rts
; the charge is done: the beam tiles up, a white flash, the beam object spawned at the orb (the strike frame stays)
BEAMGO: bset.b  #7,$20(a6)
        moveq   #{i_beam},d0
        jsr     ${LF['FXUP']:x}.l
        clr.w   $2e(a6)
        jsr     $6544.l
        bne.w   ag_x
        movea.l a0,a1
        move.w  #${A_CAST:x},(a1)
        move.w  a6,$34(a1)
        move.w  $30(a6),$30(a1)
        clr.w   $22(a1)
        move.b  $22(a6),d0
        andi.b  #1,d0
        move.b  d0,$22(a1)
        bset.b  #5,$22(a1)
        bset.b  #3,$23(a1)
        clr.w   $20(a1)
        clr.w   $36(a1)
        clr.w   $28(a1)
        clr.w   $2e(a1)
        move.w  #1,$42(a1)
        move.w  #-16,$3c(a1)
        clr.w   $44(a1)
        jsr     $f4c2.l
        neg.w   d0
        move.w  d0,$40(a1)
        muls.w  #{ORBX},d0
        add.w   $e(a6),d0
        move.w  d0,$e(a1)
        move.w  d0,$38(a1)
        move.w  $12(a6),d0
        subi.w  #{ORBY},d0
        move.w  d0,$12(a1)
        move.w  d0,$3a(a1)
        moveq   #1,d0
        moveq   #3,d1
        moveq   #-1,d2
        moveq   #0,d3
        jsr     ${LF['FLASH']:x}.l
        rts
SIREN:  movem.l d0/a0,-(sp)
        move.w  #{CHG},d0
        sub.w   $1e(a6),d0
        lsl.w   #3,d0
        lea     ${a_sir:x}.l,a0
        adda.w  d0,a0
        move.b  #$e3,$c00011.l
        move.b  (a0)+,$c00011.l
        move.b  (a0)+,$c00011.l
        move.b  (a0)+,$c00011.l
        move.b  (a0)+,$c00011.l
        move.b  (a0)+,$c00011.l
        move.b  (a0)+,$c00011.l
        move.b  (a0)+,$c00011.l
        move.w  #3,${SIRT:x}.l
        movem.l (sp)+,d0/a0
        rts
; the charge is done: the siren off, his bolt tiles up, the caster spawned at his palms (the hand flag: bit 15 of $20)
ARCHGO: bset.b  #7,$20(a6)
        clr.w   ${SIRT:x}.l
        move.b  #$ff,$c00011.l
        move.b  #$bf,$c00011.l
        move.b  #$df,$c00011.l
        moveq   #{i_arch},d0
        jsr     ${LF['FXUP']:x}.l
        clr.w   $2e(a6)
        jsr     $6544.l
        bne.w   ag_x
        movea.l a0,a1
        move.w  #${A_CAST:x},(a1)
        move.w  a6,$34(a1)
        move.w  $30(a6),$30(a1)
        clr.w   $22(a1)
        move.b  $22(a6),d0
        andi.b  #1,d0
        move.b  d0,$22(a1)
        bset.b  #5,$22(a1)
        bset.b  #3,$23(a1)
        clr.w   $20(a1)
        clr.w   $36(a1)
        clr.w   $28(a1)
        clr.w   $42(a1)
        move.w  #{NB},$2e(a1)
        jsr     $f4c2.l
        muls.w  #-{PALMX},d0
        add.w   $e(a6),d0
        move.w  d0,$e(a1)
        move.w  d0,$38(a1)
        move.w  $12(a6),d0
        subi.w  #{PALMY},d0
        move.w  d0,$12(a1)
        move.w  d0,$3a(a1)
        move.w  #-1,$44(a1)
        rts
ag_x:   bset.b  #4,$22(a6)
        bclr.b  #7,$20(a6)
        rts
; the caster (object handler): a bolt every PER frames, its roll HITF frames later; NB bolts
CAST:   cmpi.w  #${T104:x},$36(a6)
        beq.w   GHIT
        cmpi.w  #2,$42(a6)
        beq.w   GCAST
        movem.l d1-d7/a1-a6,-(sp)
        move.w  a6,${CASTP:x}.l
        tst.w   $42(a6)
        bne.w   BEAM
        moveq   #0,d0
        move.w  $20(a6),d0
        addq.w  #1,$20(a6)
        divu.w  #{PER},d0
        swap    d0
        move.w  d0,$44(a6)
        bne.w   cs_hit
        cmpi.w  #-4,$2e(a6)             ; up to 4 more bolts for soldiers a roll left standing
        ble.w   cs_end
        movea.w $34(a6),a0
        exg     a0,a6
        jsr     $f4c2.l
        exg     a0,a6
        muls.w  #-{PALMX},d0
        add.w   $e(a0),d0
        move.w  d0,$38(a6)
        move.w  $12(a0),d0
        subi.w  #{PALMY},d0
        move.w  d0,$3a(a6)
        lea     $ffffe6e0.l,a1
        jsr     $e7cc.l
        lea     $ffffe6e0.l,a2
        moveq   #0,d1
cs_cnt: cmpi.w  #-1,(a2)+
        beq.w   cs_n
        addq.w  #1,d1
        bra.w   cs_cnt
cs_n:   tst.w   d1
        beq.w   cs_end
        moveq   #0,d0
        move.w  #{NB},d0
        sub.w   $2e(a6),d0
        subq.w  #1,$2e(a6)
        divu.w  d1,d0
        swap    d0
        add.w   d0,d0
        lea     $ffffe6e0.l,a2
        movea.w 0(a2,d0.w),a1
        tst.w   $2e(a6)
        bpl.w   cs_go
        btst.b  #4,$23(a1)              ; a commander gets his ten and no more
        bne.w   cs_end
cs_go:  move.w  a1,$28(a6)
        move.w  $e(a1),$3c(a6)
        move.w  $12(a1),d0
        subq.w  #8,d0
        move.w  d0,$3e(a6)
        jsr     $6722.l
        move.w  d0,$40(a6)
        clr.w   ${SNDT:x}.l
        moveq   #$2a,d0
        jsr     ${LF['SFX']:x}.l
        moveq   #1,d0
        moveq   #2,d1
        moveq   #-1,d2
        moveq   #0,d3
        jsr     ${LF['FLASH']:x}.l
        bra.w   cs_x
cs_hit: cmpi.w  #{HITF},d0
        bne.w   cs_x
        movea.w $28(a6),a1
        tst.w   (a1)
        beq.w   cs_x
        btst.b  #2,$22(a1)
        bne.w   cs_x
        jsr     $ed54.l
        tst.w   d2
        beq.w   cs_x
        movea.w $28(a6),a1
        movea.w $36(a1),a0
        move.w  $18(a0),(a1)
        exg     a1,a6
        jsr     $f4d4.l
        exg     a1,a6
        move.w  $30(a6),$32(a1)
        bra.w   cs_x
cs_end: movea.w $34(a6),a1
        bset.b  #4,$22(a1)
        bclr.b  #7,$20(a1)
        clr.w   ${CASTP:x}.l
        clr.w   (a6)
cs_x:   movem.l (sp)+,d1-d7/a1-a6
        rts
; Hierophant's beam (the caster object with $42 = 1): $3c its length, $38/$3a the orb, $40 the direction (+-1),
; $20 frames since it fired, $44 frames it has burned at full length; the orb is followed every frame (he can be pushed)
BEAM:   movea.w $34(a6),a0
        move.w  $40(a6),d0
        muls.w  #{ORBX},d0
        add.w   $e(a0),d0
        move.w  d0,$38(a6)
        move.w  $12(a0),d0
        subi.w  #{ORBY},d0
        move.w  d0,$3a(a6)
        move.w  $20(a6),d0
        addq.w  #1,$20(a6)
        cmpi.w  #{NBF},d0
        bls.w   bm_s
        move.w  #{NBF},d0
bm_s:   lsl.w   #3,d0
        lea     ${a_sq:x}.l,a0
        adda.w  d0,a0
        bsr.w   PSG8
        move.w  $3c(a6),d5
        cmpi.w  #{BMAX},d5
        bge.w   bm_hold
        move.w  d5,d6
        addi.w  #{BSPD},d6
        move.w  d6,$3c(a6)
        bra.w   bm_roll
bm_hold:
        addq.w  #1,$44(a6)
        cmpi.w  #{HOLD},$44(a6)
        bgt.w   bm_end
        moveq   #0,d0
        move.w  $44(a6),d0
        divu.w  #{BREP},d0
        swap    d0
        tst.w   d0
        bne.w   cs_x
        move.w  #-32,d5
        move.w  #{BMAX + 32},d6
; every enemy whose distance ahead of the orb is in (d5, d6]: a roll, a kill
bm_roll:
        lea     $ffffe6e0.l,a1
        jsr     $e7cc.l
        lea     $ffffe6e0.l,a2
bm_lp:  move.w  (a2)+,d0
        cmpi.w  #-1,d0
        beq.w   cs_x
        movea.w d0,a1
        tst.w   (a1)
        beq.w   bm_lp
        btst.b  #2,$22(a1)
        bne.w   bm_lp
        move.w  $e(a1),d0
        sub.w   $38(a6),d0
        muls.w  $40(a6),d0
        cmp.w   d5,d0
        ble.w   bm_lp
        cmp.w   d6,d0
        bgt.w   bm_lp
        move.w  a1,$28(a6)
        movem.l d5-d6/a2,-(sp)
        jsr     $ed54.l
        movem.l (sp)+,d5-d6/a2
        tst.w   d2
        beq.w   bm_lp
        movea.w $28(a6),a1
        movea.w $36(a1),a0
        move.w  $18(a0),(a1)
        exg     a1,a6
        jsr     $f4d4.l
        exg     a1,a6
        move.w  $30(a6),$32(a1)
        bra.w   bm_lp
bm_end: clr.w   ${SIRT:x}.l
        move.b  #$ff,$c00011.l
        move.b  #$bf,$c00011.l
        move.b  #$df,$c00011.l
        bra.w   cs_end
; draw the beam: 32x8 pieces from the orb along $40 up to its length, the front piece blazing while it grows;
; at full length it flickers thick / thin / thickest / thin
BMDRAW: move.w  $3c(a6),d5
        ble.w   bd_x
        moveq   #4,d7
        cmpi.w  #{BMAX},d5
        blt.w   bw_1
        move.w  $44(a6),d0
        andi.w  #3,d0
        moveq   #0,d7
        btst    #0,d0
        bne.w   bw_1
        moveq   #4,d7
        tst.w   d0
        beq.w   bw_1
        moveq   #8,d7
bw_1:   move.w  $38(a6),d1
        jsr     $ea7a.l
        move.w  $3a(a6),d2
        subq.w  #3,d2
        add.w   d0,d2
        move.w  $38(a6),d1
        move.w  #${FT:x},d4
        tst.w   $40(a6)
        bpl.w   bw_lp
        ori.w   #$800,d4
bw_lp:  cmpi.w  #-32,d1
        blt.w   bd_x
        cmpi.w  #352,d1
        bgt.w   bd_x
        move.w  d4,d3
        add.w   d7,d3
        cmpi.w  #32,d5
        bgt.w   bw_2
        cmpi.w  #{BMAX},$3c(a6)
        bge.w   bw_2
        move.w  d4,d3
        addi.w  #12,d3
bw_2:   movem.l d4/d7,-(sp)
        moveq   #0,d4
        lea     ${a_l32:x}.l,a1
        jsr     $50ca.l
        movem.l (sp)+,d4/d7
        move.w  $40(a6),d0
        lsl.w   #5,d0
        add.w   d0,d1
        subi.w  #32,d5
        bgt.w   bw_lp
        bra.w   bd_x
; the end of the battle draw: the current bolt, last of all sprites (phases 0-4: growing, full, flickering out)
BDRAW:  bsr.w   GDRAW
        bsr.w   ORBDR
        move.w  ${CASTP:x}.l,d0
        beq.w   bd_x
        movea.w d0,a6
        cmpi.w  #${A_CAST:x},(a6)
        bne.w   bd_x
        tst.w   $42(a6)
        bne.w   BMDRAW
        move.w  $44(a6),d7
        bmi.w   bd_x
        cmpi.w  #4,d7
        bhi.w   bd_x
        jsr     $f4c2.l
        move.w  d0,d6
        muls.w  #-16,d6
        cmpi.w  #1,d7
        beq.w   bd_sp
        cmpi.w  #2,d7
        bne.w   bd_0
bd_sp:  move.w  $3c(a6),d1
        jsr     $ea7a.l
        move.w  $3e(a6),d2
        subq.w  #8,d2
        add.w   d0,d2
        subq.w  #8,d1
        move.w  #${FT + 28:x},d3
        moveq   #0,d4
        lea     ${a_l16:x}.l,a1
        jsr     $50ca.l
bd_0:   move.w  $3c(a6),d0
        sub.w   $38(a6),d0
        bpl.w   bd_1
        neg.w   d0
bd_1:   lsr.w   #4,d0
        addq.w  #1,d0
        cmpi.w  #19,d0
        bls.w   bd_2
        moveq   #19,d0
bd_2:   move.w  d0,d5
        tst.w   d7
        bne.w   bd_3
        mulu.w  #2,d0
        divu.w  #5,d0
        addq.w  #1,d0
bd_3:   movea.w d0,a3
        move.w  $38(a6),d1
        move.w  $3a(a6),$46(a6)
        move.w  $40(a6),$48(a6)
bd_lp:  tst.w   d1
        bmi.w   bd_x
        cmpi.w  #336,d1
        bgt.w   bd_x
        move.w  $3e(a6),d0
        sub.w   $46(a6),d0
        ext.l   d0
        divs.w  d5,d0
        move.w  $48(a6),d2
        mulu.w  #41,d2
        addi.w  #$3b,d2
        move.w  d2,$48(a6)
        lsr.w   #8,d2
        andi.w  #7,d2
        subq.w  #3,d2
        add.w   d2,d0
        cmpi.w  #-6,d0
        bge.w   bd_4
        moveq   #-6,d0
bd_4:   cmpi.w  #6,d0
        ble.w   bd_5
        moveq   #6,d0
bd_5:   addq.w  #6,d0
        lsr.w   #1,d0
        cmpi.w  #4,d7
        bne.w   bd_d
        btst    #0,d5
        bne.w   bd_s
bd_d:   move.w  d0,d3
        lsl.w   #2,d3
        addi.w  #${FT:x},d3
        tst.w   d6
        bpl.w   bd_r
        ori.w   #$800,d3
bd_r:   move.w  d0,-(sp)
        jsr     $ea7a.l
        move.w  $46(a6),d2
        subq.w  #8,d2
        add.w   d0,d2
        moveq   #0,d4
        lea     ${a_l16:x}.l,a1
        jsr     $50ca.l
        move.w  (sp)+,d0
bd_s:   add.w   d0,d0
        subq.w  #6,d0
        add.w   d0,$46(a6)
        add.w   d6,d1
        subq.w  #1,d5
        beq.w   bd_x
        subq.w  #1,a3
        cmpa.w  #0,a3
        bne.w   bd_lp
bd_x:   movem.l (sp)+,d1-d7/a1-a6
        rts
; the Archsage charging: the white ball at his palms, a size bigger every quarter of the charge, pulsing
ORBDR:  move.w  ${CHGP:x}.l,d0
        beq.w   ob_x
        movea.w d0,a6
        cmpi.w  #${A_ATKST:x},(a6)
        bne.w   ob_x
        tst.w   $1e(a6)
        beq.w   ob_x
        moveq   #0,d5
        move.w  #{ORB - 1},d5
        sub.w   $1e(a6),d5
        bmi.w   ob_x
        divu.w  #{ORB // 4},d5
        cmpi.w  #3,d5
        bls.w   ob_1
        moveq   #3,d5
ob_1:   btst.b  #2,$1f(a6)              ; the pulse: every 4 frames a size smaller
        beq.w   ob_2
        tst.w   d5
        beq.w   ob_2
        subq.w  #1,d5
ob_2:   jsr     $f4c2.l
        muls.w  #-{PALMX},d0
        move.w  d0,d1
        add.w   $e(a6),d1
        move.w  $12(a6),d2
        subi.w  #{PALMY},d2
        jsr     $ea7a.l                 ; the ground under him
        add.w   d0,d2
        add.w   d5,d5
        lea     OBT,a0
        move.w  #${FT:x},d3
        add.w   0(a0,d5.w),d3
        add.w   d5,d5
        lea     ${a_orbl:x}.l,a1
        adda.w  d5,a1
        moveq   #0,d4
        jsr     $50ca.l
ob_x:   rts
OBT:    dc.w    0,1,5,14
; his frames: the attack state is the charge (rear); once the bolts fly his arms stay out (strike) until they end
ARFA:   bsr.w   ISX
        bls.w   af_x
        moveq   #$1c,d0
        rts
af_x:   move.w  $44(a6),d0
        rts
{XSRC}ARFI:   moveq   #$a,d0
        tst.b   $20(a6)
        bpl.w   ar_x
        moveq   #$13,d0
ar_x:   rts
"""
    code, LS = assemble(src + gsrc, a)
    init100 = bytearray(r.orig[0x1DAA:0x1E58])
    sub(init100, bytes.fromhex('337c20940036'), bytes.fromhex('337c') + w(T100) + bytes.fromhex('0036'))
    sub(init100, budget, budget_call)
    a_init100 = a + len(code)
    assert LS['INIT100RAW'] == a_init100
    code = code + bytes(init100)
    r.put(a, code); assert len(code) <= SIZE[0], len(code)
    t100 = bytearray(r.orig[0x2094:0x2094 + 54])
    t100[2:4] = w(A_ARFI); t100[6:8] = w(A_ATK); t100[8:10] = w(A_ARFA)
    low3 = bytes(t100) + b''.join(jmp(x) for x in (LS['INITP'], LS['ATK100'], LS['ATKST'], LS['CAST'], LS['ARFA'],
                                                   LS['ARFI']))
    assert D2 + len(low3) == A_ARFI + 6
    r.patch(D2, low3, r.orig[D2:D2 + len(low3)], 'Archsage: big-class table, his attack, trampolines')
    r.patch(0xEC90, jmp(LS['BDRAW']), bytes.fromhex('4cdf7efe4e75'), 'battle draw: the Archsage bolts last')
    t104 = bytearray(r.orig[0x2094:0x2094 + 54])                  # the Revenant giant: every frame routine is GFR
    for k in range(9): t104[6 * k + 2:6 * k + 4] = w(GFRT)
    t104[6:8] = w(A_ATK); t104[0x18:0x1A] = w(A_CAST); t104[0x1E:0x20] = w(0x1E58)
    assert A_ARFI + 6 == T104 and T104 + 54 == 0x2546
    r.patch(T104, bytes(t104), r.orig[T104:T104 + 54], 'Revenant giant: his big-class table')
    r.patch(GFRT, jmp(LS['GFR']), r.orig[GFRT:GFRT + 6], 'Revenant giant: his frame routine (in reserved vectors)')

    # ---- 2. status spells made visible ----
    SIZE[0] = 0x300; a = r.alloc(0x300)
    src2 = lambda wrun: f'''
; post-spell chain: Requiem (20, a mass Sleep) gets the Sleep follow-up too
STC:    cmpi.w  #12,$fffff120.l
        beq.w   st_s
        cmpi.w  #20,$fffff120.l
        beq.w   st_s
        jmp     $1cc26.l
st_s:   move.l  #$1cca0,$ffff8010.l
        rts
; status animation (a state): sparkles and pop-ups over the victims, then wait until both are gone
WSL:    movem.l d0-d7/a0-a2,-(sp)
        moveq   #{W_SLEEP},d0
        bra.w   ws_go
WCF:    movem.l d0-d7/a0-a2,-(sp)
        moveq   #{W_CONF},d0
ws_go:  move.w  d0,d6
        move.w  #$b1,d1
        move.w  #$a000,d2
        jsr     $53b4.l
        move.w  d6,d0
        bsr.w   ws_up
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
        jsr     ${SPAWN2:x}.l
        subq.w  #1,d7
        bra.w   ws_lp
ws_end: movem.l (sp)+,d0-d7/a0-a2
        move.l  #${wrun:x},$ffff8010.l
        rts
WRUN:   movem.l d0-d7/a0-a6,-(sp)
        move.w  #$3b54,d1
        jsr     $65ae.l
        tst.w   d0
        bne.w   wr_go
        jsr     ${L['PBUSY']:x}.l
        tst.w   d0
        bne.w   wr_go
        movem.l (sp)+,d0-d7/a0-a6
        jsr     $4878.l
        rts
wr_go:  movem.l (sp)+,d0-d7/a0-a6
        rts
ws_up:  jsr     ${L['PCLR']:x}.l        ; clear old pop-ups, upload the word
        jsr     ${L['UPL']:x}.l
        rts
; map tiles of a unit (a0 unit, d1 tile word): asleep -> greyed like a unit that has acted,
; confused -> drawn facing the other side. Z=0: draw facing left (enemy layout)
MAPD:   moveq   #0,d0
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
        rts
'''
    code, L2 = assemble(src2(0), a)
    code, L2 = assemble(src2(L2['WRUN']), a)
    assert len(code) <= 0x300
    r.put(a, code); assert len(code) <= SIZE[0], len(code)
    r.patch(0x1CC12, bytes.fromhex('4ef9') + L2['STC'].to_bytes(4, 'big'), bytes.fromhex('0c78000cf120'), 'Requiem status follow-up')
    r.patch(0x1CCAA, bytes.fromhex('203c') + L2['WSL'].to_bytes(4, 'big'), bytes.fromhex('203c0001d4f0'), 'sleep pop-ups')
    r.patch(0x1CCC2, bytes.fromhex('203c') + L2['WCF'].to_bytes(4, 'big'), bytes.fromhex('203c0001d4f0'), 'confusion pop-ups')
    new = bytes.fromhex('4eb9') + L2['MAPD'].to_bytes(4, 'big') + bytes.fromhex('66000032') + bytes.fromhex('4e71') * 12
    assert len(new) == 0x22
    r.patch(0x98D2, new, bytes.fromhex('303c2000082800000002660c0828000200026604303c000082400c28000800096c18'),
            'status look on the map')

    # ---- 3. AI: rest / heal with randomness and a look at the battlefield ----
    PCMD = bytes([100, 100, 100, 100, 100, 100, 100, 95, 85, 30])   # commander, by HP left (2026-12-09: was 72/22/8 at 7/8/9)
    PTRP = bytes([100, 100, 100, 100, 95, 90, 85, 75, 55, 25])  # troop going back to its commander (was 55/30/12 at 7/8/9)
    a_pc, a_pt = r.add(PCMD), r.add(PTRP)
    SCR = 0xFF0E10      # scratch words (RAM that is never used by the original game)
    SIZE[0] = 0x300; a = r.alloc(0x300)
    code, L3 = assemble(f'''
; a3 = unit, d0 = radius, d1 = 'weak target' radius, d2 = 1: only commanders count as weak targets
; -> d4 = hostile units within the radius, d5 = 1 if a weak (<= 3) hostile unit is within the weak radius
SCAN:   movem.l d0-d3/d6-d7/a0-a1,-(sp)
        move.w  d0,${SCR:x}.l
        move.w  d1,${SCR + 2:x}.l
        move.w  d2,${SCR + 4:x}.l
        moveq   #0,d4
        moveq   #0,d5
        moveq   #0,d6
        move.b  $b(a3),d6
        moveq   #0,d7
        move.b  $c(a3),d7
        moveq   #0,d3
        cmpi.b  #8,9(a3)
        bcs.w   sc_p
        moveq   #1,d3
sc_p:   lea     $ff517c.l,a0
        move.w  #255,d0
sc_lp:  move.l  (a0)+,d1
        beq.w   sc_nx
        movea.l d1,a1
        move.b  2(a1),d1
        andi.b  #$46,d1
        bne.w   sc_nx
        tst.b   3(a1)
        beq.w   sc_nx
        moveq   #0,d2
        cmpi.b  #8,9(a1)
        bcs.w   sc_q
        moveq   #1,d2
sc_q:   cmp.w   d2,d3
        beq.w   sc_nx
        moveq   #0,d1
        move.b  $b(a1),d1
        sub.w   d6,d1
        bpl.w   sc_a
        neg.w   d1
sc_a:   moveq   #0,d2
        move.b  $c(a1),d2
        sub.w   d7,d2
        bpl.w   sc_b
        neg.w   d2
sc_b:   add.w   d2,d1
        cmp.w   ${SCR:x}.l,d1
        bhi.w   sc_w
        addq.w  #1,d4
sc_w:   cmp.w   ${SCR + 2:x}.l,d1
        bhi.w   sc_nx
        cmpi.b  #3,3(a1)
        bhi.w   sc_nx
        tst.w   ${SCR + 4:x}.l
        beq.w   sc_y
        tst.b   $a(a1)
        bne.w   sc_nx
sc_y:   moveq   #1,d5
sc_nx:  dbra    d0,sc_lp
        movem.l (sp)+,d0-d3/d6-d7/a0-a1
        rts
; d0 = random 0..99
R100:   jsr     $6722.l
        andi.l  #$ffff,d0
        divu.w  #100,d0
        swap    d0
        andi.l  #$ffff,d0
        rts
; commander a3: rest (Treat) this turn? d0 = 1 yes
HEAL:   movem.l d1-d7/a0-a2,-(sp)
        cmpi.b  #1,5(a3)               ; hold position: never leave the post to heal
        beq.w   hl_no
        jsr     ${b.EHP[3]:x}.l              ; 2026-12-17: HP scaled to 0..10 of the commander's own maximum (bosses)
        move.w  ${b.EHPV:x}.l,d7
        cmpi.w  #10,d7
        bcc.w   hl_no
        tst.w   2(a1)                   ; 2026-12-09: a healer with the MP casts his healing spell (on the most hurt
        bmi.w   hl_c                    ; friendly commander in reach, himself too) instead of resting: it heals now
        move.w  2(a1),d0
        add.w   d0,d0
        movea.l $1b752.l,a2
        move.w  (a2,d0.w),d0
        cmp.b   6(a3),d0
        ble.w   hl_no
hl_c:   cmpi.w  #3,d7                   ; 2026-12-09 (2): HP 1-3 always rests, no dice, no 'finish him', no retreat
        bls.w   hl_y
        lea     ${a_pc:x}.l,a0
        moveq   #0,d6
        move.b  (a0,d7.w),d6
        moveq   #6,d0
        moveq   #3,d1
        moveq   #1,d2
        bsr.w   SCAN
        tst.w   d4
        bne.w   hl_1
        addi.w  #15,d6                  ; nobody around: resting is free
hl_1:   cmpi.w  #6,d4
        bcs.w   hl_2
        addi.w  #10,d6                  ; swarmed: better get the soldiers back
hl_2:   tst.w   d5
        beq.w   hl_3
        subi.w  #35,d6                  ; a beaten enemy commander within reach: finish him
hl_3:   cmpi.w  #5,d7                   ; p5: a beaten commander without soldiers with enemies within 8 rather
        bhi.w   hl_r                    ; retreats (tactics AI-13) than rests on the spot
        moveq   #0,d0
        move.b  9(a3),d0
        lsl.w   #6,d0
        lea     $ff517c.l,a0
        adda.w  d0,a0
        addq.l  #4,a0
        moveq   #14,d1
hl_s:   move.l  (a0)+,d0
        beq.w   hl_sn
        movea.l d0,a1
        btst    #1,2(a1)
        beq.w   hl_r                    ; a soldier is alive
hl_sn:  dbra    d1,hl_s
        moveq   #8,d0
        moveq   #0,d1
        moveq   #1,d2
        bsr.w   SCAN
        tst.w   d4
        beq.w   hl_r
        moveq   #75,d6                  ; p7: was 20, 2026-12-09: 75 (a lone commander in danger treats more often)
hl_r:   bsr.w   R100
        cmp.w   d6,d0
        bge.w   hl_no
hl_y:   movem.l (sp)+,d1-d7/a0-a2
        moveq   #1,d0
        rts
hl_no:  movem.l (sp)+,d1-d7/a0-a2
        moveq   #0,d0
        rts
; troop a0 (AI mode 2): go back to the commander to heal? Z=1: no
TRP:    movem.l d0-d7/a0-a3,-(sp)
        movea.l a0,a3
        cmpi.b  #1,5(a3)               ; hold position: soldiers do not leave to heal
        beq.w   tp_no
        moveq   #0,d7
        move.b  3(a3),d7
        cmpi.w  #10,d7
        bcc.w   tp_no
        cmpi.w  #3,d7                  ; HP 1-3: always back to the commander
        bls.w   tp_y
        lea     ${a_pt:x}.l,a0
        moveq   #0,d6
        move.b  (a0,d7.w),d6
        moveq   #5,d0
        moveq   #2,d1
        moveq   #0,d2
        bsr.w   SCAN
        tst.w   d4
        bne.w   tp_1
        addi.w  #15,d6
tp_1:   tst.w   d5
        beq.w   tp_2
        subi.w  #30,d6
tp_2:   bsr.w   R100
        cmp.w   d6,d0
        bge.w   tp_no
tp_y:   moveq   #1,d7
        bra.w   tp_x
tp_no:  moveq   #0,d7
tp_x:   tst.w   d7
        movem.l (sp)+,d0-d7/a0-a3
        rts
; troop in AI mode 2, in place of 'bsr $1acf0 / bne $19f00' at $19ED6: a soldier with HP 1-3 does not attack
; (it died there, the user saw it 'not heal' at 1 HP): it stays, and the AIEND hook (tactics) makes it treat
TATK:   movem.l d0-d4/a0,-(sp)          ; on entry a0 = the commander (d6/d7 = the troop's group / index)
        move.w  d6,d3
        move.w  d7,d4
        jsr     $b5c8.l                 ; a0 = the troop
        cmpi.b  #3,3(a0)
        bhi.w   ta_n
        cmpi.b  #1,5(a0)                ; hold position: keeps the post
        beq.w   ta_n
        lea     24(sp),sp               ; HP 1-3: no attack, it stays and treats (+3 now, tactics AIEND)
        move.l  #$19fd4,(sp)
        rts
ta_n:   movem.l (sp)+,d0-d4/a0
        jsr     $1acf0.l
        beq.w   ta_r
        move.l  #$19f00,(sp)
ta_r:   rts
''', a)
    r.put(a, code); assert len(code) <= SIZE[0], len(code)
    r.patch(0x1B6C6, bytes.fromhex('4ef9') + L3['HEAL'].to_bytes(4, 'big'), bytes.fromhex('0c2b00070003'), 'AI: commander rest decision')
    r.patch(0x19EE6, bytes.fromhex('4eb9') + L3['TRP'].to_bytes(4, 'big'), bytes.fromhex('0c28000a0003'), 'AI: troop heal decision')
    r.patch(0x19ED6, bytes.fromhex('4eb9') + L3['TATK'].to_bytes(4, 'big'), bytes.fromhex('61000e186624'), 'AI: hurt troop does not attack')

    # ---- 4. critical / deadly blows and magic strikes in melee ----
    T = os.environ.get('SAGA_CRITTEST', '')     # test builds: 'deadly' / 'magic' make that event very likely
    DBASE, CBASE, MBASE = (400 if T == 'deadly' else 12), 45, (900 if T == 'magic' else 25)
    CNT_Y = (chr(10) + '        addq.w  #1,$ff0e92.l' + chr(10)) if T == 'deadly' else ''
    CNT_N = (chr(10) + '        addq.w  #1,$ff0e94.l' + chr(10)) if T == 'deadly' else ''
    KEY = 0xFF0E00      # once-per-battle magic: attacker unit, defender unit, turn
    # audio stress test builds (p5): every blow may be critical / deadly, every soldier may strike with magic
    STRESS = os.environ.get('SAGA_SNDSTRESS', '')
    SK_N = 'sk_y' if STRESS else 'sk_n'
    MG_CLS = 'mg_c' if STRESS else 'mg_no'
    MG_MP = 'mg_ok' if STRESS else 'mg_no'
    SIZE[0] = 0x400; a = r.alloc(0x400)
    code, L4 = assemble(f'''
; replaces the hit roll of a melee clash: a6, a2 = the two soldiers; d1 = a6 dies, d2 = a2 dies
CRIT:   jsr     $ed54.l
        movem.l d0-d7/a0-a5,-(sp)
        tst.w   d2
        beq.w   cr_b
        movea.l a6,a3
        movea.l a2,a4
        bsr.w   CR1
cr_b:   move.w  d1,d0
        or.w    d2,d0
        bne.w   cr_c
        movea.l a6,a3
        movea.l a2,a4
        bsr.w   MAG0
        bra.w   cr_x
cr_c:   tst.w   d1
        beq.w   cr_x
        btst    #7,$22(a2)
        bne.w   cr_x
        movea.l a2,a3
        movea.l a6,a4
        bsr.w   CR1
cr_x:   movem.l (sp)+,d0-d7/a0-a5
        rts
; one-sided blows (commanders, arrows, charges): a6 strikes $28(a6); d2 = it falls
ONE:    jsr     $ed54.l
        movem.l d0-d7/a0-a5,-(sp)
        tst.w   $28(a6)
        beq.w   on_x
        movea.l a6,a3
        movea.w $28(a6),a4
        tst.w   d2
        beq.w   on_m
        bsr.w   CR1
        bra.w   on_x
on_m:   bsr.w   MAG0
on_x:   movem.l (sp)+,d0-d7/a0-a5
        rts
; a3 = the soldier who struck, a4 = the one who falls
MAG0:   bsr.w   LVL
        bra.w   MAGIC
CR1:    bsr.w   LVL
        bsr.w   STRK                    ; critical and deadly blows only when a commander fights in person
        beq.w   MAGIC
        bra.w   c1_b
; a4 = the soldier who falls -> d1, d2 = above the striking side's commander,
; or above the actual striker when its commander is not present in the scene
WHO:    movem.l d0/d4-d6/a0,-(sp)
        move.w  $a(a3),d1
        addq.w  #8,d1
        move.w  $c(a3),d2
        addi.w  #78,d2
        move.b  $22(a4),d6
        andi.b  #1,d6
        movea.w #$9d12,a0
        move.w  #59,d4
wh_lp:  tst.w   (a0)
        beq.w   wh_nx
        tst.w   $36(a0)
        beq.w   wh_nx
        btst    #4,$23(a0)
        beq.w   wh_nx
        btst    #2,$22(a0)
        bne.w   wh_nx
        move.b  $22(a0),d0
        andi.b  #1,d0
        cmp.b   d6,d0
        beq.w   wh_nx
        move.w  $a(a0),d1
        addq.w  #8,d1
        move.w  $c(a0),d2
        addi.w  #78,d2
        bra.w   wh_clamp
wh_nx:  adda.w  #$4a,a0
        dbra    d4,wh_lp
wh_clamp:
        cmpi.w  #60,d1
        bge.w   wh_l
        moveq   #60,d1
wh_l:   cmpi.w  #260,d1
        ble.w   wh_x
        move.w  #260,d1
wh_x:   movem.l (sp)+,d0/d4-d6/a0
        rts
; is the striking side's fighting unit a commander (not a mercenary troop)? d0 = 1 / Z=0 yes
STRK:   lea     $ffffe3fa.l,a0
        btst    #0,$22(a4)
        bne.w   sk_a
        lea     $ffffe442.l,a0
sk_a:   movea.l (a0),a0
        moveq   #0,d0
        move.b  (a0),d0
        cmpi.w  #65,d0
        bcs.w   sk_y
        cmpi.w  #91,d0
        bcs.w   {SK_N}
        cmpi.w  #113,d0
        bcc.w   {SK_N}
sk_y:{CNT_Y}   moveq   #1,d0
        rts
sk_n:{CNT_N}   moveq   #0,d0
        rts
LVL:    lea     $ffffe3ea.l,a0          ; level of the striking side's commander (side A unless the
        btst    #0,$22(a4)              ; victim is on side A; arrows do not carry a reliable side bit)
        bne.w   c1_a
        lea     $ffffe432.l,a0
c1_a:   move.w  (a0),d6
        cmpi.w  #9,d6
        bls.w   c1_b2
        moveq   #9,d6
c1_b2:  rts
c1_b:   jsr     $6722.l
        andi.l  #$ffff,d0
        divu.w  #1000,d0
        swap    d0
        move.w  d6,d4
        add.w   d4,d4
        addi.w  #{DBASE},d4                  ; deadly: 1.2% .. 3.0%
        cmp.w   d4,d0
        bcs.w   c1_dd
        move.w  d6,d3
        lsl.w   #2,d3
        addi.w  #{CBASE},d3
        add.w   d4,d3                   ; critical: 4.5% .. 9.9% more
        cmp.w   d3,d0
        bcs.w   c1_cr
        bra.w   MAGIC
c1_dd:  moveq   #2,d7
        moveq   #{W_DEADLY},d0
        bra.w   c1_go
c1_cr:  moveq   #1,d7
        moveq   #{W_CRIT},d0
c1_go:  jsr     ${LF['CFL']:x}.l
        bsr.w   WHO
        moveq   #1,d3
        jsr     ${SPAWN:x}.l
        btst    #4,$23(a4)
        beq.w   EXTRA
        bra.w   CMDHIT
; a commander a4 loses d7 more hit points, booked like real hits ($EF48: losses, panel marks, end of the
; battle); never the last one - the blow itself takes it, so the fall animation always means a real death
CMDHIT: subq.w  #1,d7
ch_lp:  cmpi.w  #1,$2c(a4)
        bls.w   ch_x
        exg     a4,a6
        jsr     $ef48.l
        exg     a4,a6
        subq.w  #1,$2c(a4)
        dbra    d7,ch_lp
ch_x:   rts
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
; a spellcaster commander fighting in person: a rare magic strike, once per battle
MAGIC:  lea     $ffffe3fa.l,a0
        btst    #0,$22(a4)
        bne.w   mg_a
        lea     $ffffe442.l,a0
mg_a:   movea.l (a0),a1
        moveq   #0,d0
        move.b  (a1),d0
        cmpi.w  #65,d0
        bcs.w   mg_c
        cmpi.w  #91,d0
        bcs.w   {MG_CLS}
        cmpi.w  #113,d0
        bcc.w   {MG_CLS}
mg_c:   lsl.w   #7,d0
        lea     ${cls:x}.l,a0
        tst.w   4(a0,d0.w)
        beq.w   {MG_MP}
mg_ok:  move.l  $ffffe3fa.l,d0
        cmp.l   ${KEY:x}.l,d0
        bne.w   mg_new
        move.l  $ffffe442.l,d0
        cmp.l   ${KEY + 4:x}.l,d0
        bne.w   mg_new
        move.w  $ffffaeb2.l,d0
        cmp.w   ${KEY + 8:x}.l,d0
        beq.w   mg_no
mg_new: cmpi.b  #92,(a1)                ; 2026-12-10: the High King strikes with lightning in every battle he fights
        beq.w   mg_yes
        jsr     $6722.l
        andi.l  #$ffff,d0
        divu.w  #1000,d0
        swap    d0
        move.w  d6,d1
        mulu.w  #3,d1
        addi.w  #{MBASE},d1                  ; 2.5% .. 5.2% per blow of a spellcaster
        cmp.w   d1,d0
        bcc.w   mg_no
mg_yes: move.l  $ffffe3fa.l,${KEY:x}.l
        move.l  $ffffe442.l,${KEY + 4:x}.l
        move.w  $ffffaeb2.l,${KEY + 8:x}.l
        jsr     ${LF['MAGFX']:x}.l
        moveq   #{W_MAGIC},d0
        bsr.w   WHO
        moveq   #1,d3
        jsr     ${SPAWN:x}.l
        moveq   #2,d7
        btst    #4,$23(a4)
        beq.w   EXTRA
        bra.w   CMDHIT
mg_no:  rts
''', a)
    r.put(a, code); assert len(code) <= SIZE[0], len(code)
    r.patch(0xE970, bytes.fromhex('4eb9') + L4['CRIT'].to_bytes(4, 'big'), bytes.fromhex('4eb90000ed54'), 'melee: critical blows')
    for site in (0x0D4C, 0x18C8, 0x1FD4, 0x25C8, 0x2B8A, 0x3204, 0x39A6):
        r.patch(site, bytes.fromhex('4eb9') + L4['ONE'].to_bytes(4, 'big'), bytes.fromhex('4eb90000ed54'), 'blows: critical')
    r.patch(0x4778, bytes.fromhex('4eb9') + LF['TICK2'].to_bytes(4, 'big'), bytes.fromhex('4eb900006432'), 'main loop: pop-ups and effects')
    # A1/A2: the engine's combat sounds through ESFX (the clash at the start of every blow, the class death cries)
    clash = ('move.l d1,-(sp)\n moveq #$28,d1\n', '\n move.l (sp)+,d1')
    for site, end, pre, post in ((0xE8F6, 0xE928) + clash, (0x0DFC, 0x0E2E) + clash,      # melee / commander blows
                                 (0xEF7A, 0xEFAA, '', ''), (0xF00E, 0xF03E, '', '')):         # class death cries
        assert r.b[site:end] == r.orig[site:end] and r.orig[site:site + 6] == bytes.fromhex('4a79ffff8008'), hex(site)
        code, _ = assemble(f"{pre} jsr ${LF['ESFX']:x}.l{post}\n bra.w ${end:x}", site)
        r.patch(site, code + bytes.fromhex('4e71') * ((end - site - len(code)) // 2), r.orig[site:end], 'combat sounds: protection window')
    r.patch(0x1911A, bytes.fromhex('4eb9') + LF['VJ'].to_bytes(4, 'big') + bytes.fromhex('4e71') * 4,
            bytes.fromhex('303c00fe4a78aeaa6704303c000e'), 'victory jingle: none after S39, the main theme after S40')
    # A6: the story events' sound / music ops jump to SFX / MUS
    b.ev.set_sound(LF['SFX'], LF['MUS'])
    # 2026-12-16 battle sprite order (user: 'in the paladins' fight part of the sprites vanish'). The VDP draws at most
    # 320 sprite dots per line and drops the sprites last in the list; the battle sort ($EBF6) put explosions
    # (flag bit 5 of $23) first and dust / shots among the fighters, so with 8 big (24 px) troops plus effects
    # (up to 416 dots on a line) the VDP cut the fighters. Now fighters (objects with a class table, $36 <> 0) come
    # first, explosions next, dust and shots last: an overloaded line loses an effect, not a soldier.
    a = r.alloc(0x60)
    code, LSO = assemble("""
SCMP:   move.l  a0,-(sp)
        move.l  d1,-(sp)
        movea.l a4,a0
        bsr.w   SPRI
        move.w  d0,d1
        movea.l a5,a0
        bsr.w   SPRI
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
SPRI:   moveq   #0,d0
        tst.w   $36(a0)
        bne.w   sp_x
        moveq   #2,d0
        btst    #5,$23(a0)
        beq.w   sp_x
        moveq   #1,d0
sp_x:   rts
""", a)
    r.put(a, code); assert len(code) <= 0x60, len(code)
    new = bytes.fromhex('4eb9') + LSO['SCMP'].to_bytes(4, 'big') + bytes.fromhex('670e') + bytes.fromhex('6008') + bytes.fromhex('4e71') * 4
    assert len(new) == 0xEC14 - 0xEC02
    r.patch(0xEC02, new, r.orig[0xEC02:0xEC14], 'battle draw order: fighters first, explosions, then dust and shots')

