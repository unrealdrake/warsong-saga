"""Specifications 06 and 07: the 40 scenarios, their events and texts, the new ground (CAM-01..09, MAP-01..05, RU-01).

The content (maps, placements, events as data, texts and translations, tilesets) is the approved input asset
sdd/assets/campaign.json and tilesets.json; everything that puts it into the ROM is here.

Events keep the engine's own format: a list of (condition routine, action routine) pairs ended by -1.  Every pair
is two 12-byte stubs `lea descriptor,a0 / jmp COND|ACT`.
"""
import base64, json, os, re, struct
from functools import lru_cache
from . import core, classes, russian
from gfxenc import encode2

SCENARIOS, ORIGINAL_SCENARIOS = 40, 20

# the per-scenario tables of the original: name -> (address, entry size, code sites that hold the address)
TABLES = {
    'map': (0x23E96, 4, [0x8C30]), 'tileset': (0x23EE6, 2, [0x8C58]), 'cfg': (0x00288, 2, [0x77C0]),
    'music': (0x2F330, 4, [0xCD88]), 'deploy': (0x312A2, 4, [0x1104E]), 'deploy_n': (0x3127A, 2, [0x11054]),
    'max_deploy': (0x31ACC, 1, [0x11910, 0x12E72, 0x1319E, 0x18F06]),
    'enemy': (0x31BF2, 4, [0x14768, 0x18F6E, 0x198C6]), 'enemy_n': (0x31C42, 2, [0x1476E, 0x14AAC, 0x18F74, 0x198CC]),
    'ally': (0x32D86, 4, [0x148A2, 0x14CB2, 0x1985E]), 'ally_n': (0x32DD6, 2, [0x148A8, 0x14CB8, 0x19864]),
    'second': (0x32FA2, 4, [0x14DEA]), 'events': (0x33198, 4, [0x33156]), 'objective': (0x3A956, 4, [0x10CBE, 0x18E62]),
    'title': (0x39C48, 4, [0x18E20]), 'narration': (0x39EFA, 4, [0x18E4A]), 'ai_flags': (0x3ADAE, 16, [0x1A3E0]),
    'waypoints': (0x3AEEE, 4, [0x1A9AA]), 'ai_mode': (0x3AF7A, 4, [0x1BAD6]),
}
# indexed by scenario - 1: the money for winning, the hero who joins before the next battle
MONEY_TABLE, MONEY_SITES = 0x39AD2, [0x191F8, 0x1963C]
JOIN_TABLE, JOIN_SITES = 0x39A82, [0x19716]
REINF_PTRS, REINF_PTR_SITE, REINF_COUNTS, REINF_COUNT_SITE = 0x32A3E, 0x14456, 0x32A8E, 0x1445C
HERO_DEATH, HERO_DEATH_SIZE = 0x335B8, 84
TILESET_TABLE, TILESET_SITE, ORIGINAL_TILESETS = 0x23F10, 0x8C6C, 10

CONDITIONS = ('turn', 'char_dead', 'all_dead', 'hero_dead', 'hero_in', 'char_in', 'enemies_left', 'enemy_in',
              'turn_from', 'turn_alive')
OPS = ('end', 'dialog', 'reinf', 'win', 'lose', 'setclass', 'remove', 'item', 'unpetrify', 'revive', 'transform',
       'betray', 'losein', 'sound', 'music', 'clear', 'sethp')
# word arguments of the operations that have plain ones (an operation may carry more in the data: not passed on)
ARGS = dict(reinf=1, win=0, lose=0, setclass=2, remove=1, item=1, unpetrify=0, revive=0, transform=2, betray=1,
            sound=1, music=1, clear=1, sethp=2)

DIALOG_W, DIALOG_H, NARRATION_W, NARRATION_H = 22, 4, 32, 5


@lru_cache(maxsize=1)
def content():
    with open(os.path.join(core.ROOT, 'sdd', 'assets', 'campaign.json'), encoding='utf-8') as f:
        return json.load(f)


# ==================================================================== texts (CAM-07, RU-01)
@lru_cache(maxsize=1)
def translations():
    return {(spk, english): ru for spk, english, ru in content()['translations']}


def translate(text, speaker=None):
    table = translations()
    ru = table.get((speaker, text)) or table.get((None, text))
    if ru is None:
        if re.search('[A-Za-z]', text) and not re.search('[А-Яа-я]', text):
            raise core.BuildError(f'RU-01: no translation for {text!r}')
        return text
    return ru


def plain(s):
    for a, c in (('’', "'"), ('‘', "'"), ('“', '"'), ('”', '"'), ('„', '"'), ('–', '-'), ('ё', 'е'), ('Ё', 'Е')):
        s = s.replace(a, c)
    return s.replace('—', '-').replace('…', '...')


def wrap(text, width, max_lines, what):
    """words into lines; '/' or a new line in the text forces a break"""
    out = []
    for paragraph in plain(text).replace('/', '\n').split('\n'):
        line = ''
        for word in paragraph.split():
            if len(word) > width:
                raise core.BuildError(f'CAM-07: word {word!r} is wider than {width} ({what})')
            joined = f'{line} {word}' if line else word
            if len(joined) <= width:
                line = joined
            else:
                out.append(line)
                line = word
        out.append(line)
    if len(out) > max_lines:
        raise core.BuildError(f'CAM-07: {what} needs {len(out)} lines of {max_lines}: {text!r}')
    return out


def boxes(text):
    """the 22x4 boxes of one line of dialogue.  Five to eight rows are split at the end of a sentence nearest the
    middle (when both halves fit a box); otherwise every four rows."""
    rows = wrap(text, DIALOG_W, 99, 'dialog')
    if len(rows) <= DIALOG_H:
        return [rows]
    if len(rows) <= 2 * DIALOG_H:
        s = plain(text)
        best = None
        for m in re.finditer(r'[.!?]["`]?\s+', s):
            head, tail = s[:m.end()].strip(), s[m.end():].strip()
            if not tail: continue
            a, b_ = wrap(head, DIALOG_W, 99, 'dialog'), wrap(tail, DIALOG_W, 99, 'dialog')
            if len(a) <= DIALOG_H and len(b_) <= DIALOG_H and (best is None or abs(len(head) - len(tail)) < best[0]):
                best = (abs(len(head) - len(tail)), [a, b_])
        if best: return best[1]
    return [rows[k:k + DIALOG_H] for k in range(0, len(rows), DIALOG_H)]


def rows_bytes(rows):
    return b'\r\r'.join(russian.encode(row) for row in rows)


def script(lines):
    """[(speaker code, english)] -> a dialogue script of the engine ($15456): word speaker, the male and the female
    text each ended by $FF, padded to even; -1 ends"""
    out = bytearray()
    for speaker, english in lines:
        for box in boxes(translate(english, speaker)):
            chunk = rows_bytes(box)
            if len(chunk) < 2:                      # the engine's line skip would read past it
                raise core.BuildError(f'CAM-07: text shorter than two characters: {english!r}')
            if len(out) & 1: out.append(0xFF)
            out += struct.pack('>H', speaker) + chunk + b'\xff' + chunk + b'\xff'
    if len(out) & 1: out.append(0xFF)
    return bytes(out + b'\xff\xff')


def title(n, english):
    s = f'{n}. {plain(translate(english)).upper()}'
    if len(s) > 34:
        raise core.BuildError(f'RU-03: title {s!r} is longer than 34')
    return russian.encode(' ' * ((34 - len(s)) // 2) + s) + b'\xff'


def narration(english):
    return rows_bytes(wrap(translate(english), NARRATION_W, NARRATION_H, 'narration')) + b'\xff'


def objective(lines):
    out = [plain(translate(s)) for s in lines]
    for s in out:
        if len(s) > 28:
            raise core.BuildError(f'RU-03: objective {s!r} is longer than 28')
    return b'\r'.join(russian.encode(s) for s in out) + b'\xff'


# ==================================================================== the event engine (CAM-02..CAM-05)
def engine_source(sfx, music):
    return f'''
; ---------------------------------------------------------- condition: a0 = type, once bit, p1..p5 -> d0
COND:   movem.l d1-d7/a0-a6,-(sp)
        tst.w   $ffffaec8.w             ; a defeat is on its way: nothing may follow it
        bne.w   no
        move.w  2(a0),d7                ; fire once: bit 0..15 of $E8D4, 16..31 of $E8DC
        lea     $ffffe8d4.w,a4
        cmpi.w  #16,d7
        bcs.w   c_bit
        subi.w  #16,d7
        lea     $ffffe8dc.w,a4
c_bit:  move.w  (a4),d6
        btst    d7,d6
        bne.w   no
        move.w  4(a0),d1                ; p1
        move.w  $ffffaeb2.w,d5          ; the turn
        move.w  (a0),d0
        beq.w   c_turn
        subq.w  #1,d0
        beq.w   c_char_dead
        subq.w  #1,d0
        beq.w   c_all_dead
        subq.w  #1,d0
        beq.w   c_hero_dead
        subq.w  #1,d0
        beq.w   c_hero_in
        subq.w  #1,d0
        beq.w   c_char_in
        subq.w  #1,d0
        beq.w   c_left
        subq.w  #1,d0
        beq.w   c_enemy_in
        subq.w  #1,d0
        beq.w   c_from
        subq.w  #1,d0
        beq.w   c_turn_alive
        bra.w   no
c_turn: tst.w   d5
        beq.w   no
        cmp.w   d1,d5
        beq.w   yes
        bra.w   no
c_from: cmp.w   d1,d5
        bge.w   yes
        bra.w   no
c_turn_alive:                           ; turn p1 while character p2 lives (a betrayal needs its traitor)
        cmp.w   d1,d5
        bne.w   no
        move.w  6(a0),d1
        bsr.w   FIND
        beq.w   no
        move.b  2(a3),d0
        andi.b  #6,d0
        bne.w   no
        bra.w   yes
c_char_dead:
        bsr.w   FIND
        beq.w   no
        move.b  2(a3),d0
        andi.b  #6,d0
        bne.w   yes
        bra.w   no
c_all_dead:                             ; from turn p1, before turn p2 (0 = no limit): no enemy commander left
        cmp.w   d1,d5
        blt.w   no
        move.w  6(a0),d0
        beq.w   ad_go
        cmp.w   d0,d5
        bge.w   no
ad_go:  bsr.w   COUNT
        tst.w   d4
        beq.w   no
        tst.w   d3
        bne.w   no
        bra.w   yes
c_left: bsr.w   COUNT                   ; at most p1 enemy commanders left
        tst.w   d4
        beq.w   no
        cmp.w   d1,d3
        bgt.w   no
        bra.w   yes
c_hero_dead:                            ; hero p1 has fallen (Garett: or is stone)
        move.w  d1,d0
        lsl.w   #2,d0
        lea     $ff311a.l,a1
        move.l  (a1,d0.w),d0
        beq.w   no
        movea.l d0,a3
        cmp.b   1(a3),d1                ; a pointer left from another battle
        bne.w   no
        btst    #1,2(a3)
        bne.w   hd_yes
        tst.w   d1
        bne.w   no
        btst    #2,2(a3)
        beq.w   no
hd_yes: move.b  9(a3),$ffffe8df.w       ; who speaks the line "$1F4"
        bra.w   yes
c_hero_in:                              ; a hero of the player (not a guest) stands in the rectangle
        moveq   #0,d2
hi_lp:  bsr.w   CMDR
        beq.w   hi_nx
        move.b  2(a3),d0
        andi.b  #$86,d0
        bne.w   hi_nx
        lea     4(a0),a1
        bsr.w   INSIDE
        bne.w   yes
hi_nx:  addq.w  #1,d2
        cmpi.w  #8,d2
        blt.w   hi_lp
        bra.w   no
c_char_in:
        bsr.w   FIND
        beq.w   no
        move.b  2(a3),d0
        andi.b  #6,d0
        bne.w   no
        lea     6(a0),a1
        bsr.w   INSIDE
        bne.w   yes
        bra.w   no
c_enemy_in:
        moveq   #8,d2
ei_lp:  bsr.w   CMDR
        beq.w   ei_nx
        move.b  2(a3),d0
        andi.b  #6,d0
        bne.w   ei_nx
        lea     4(a0),a1
        bsr.w   INSIDE
        bne.w   yes
ei_nx:  addq.w  #1,d2
        cmpi.w  #16,d2
        blt.w   ei_lp
        bra.w   no
yes:    bset    d7,d6
        move.w  d6,(a4)
        moveq   #1,d0
        bra.w   c_out
no:     moveq   #0,d0
c_out:  movem.l (sp)+,d1-d7/a0-a6
        rts

; d2 = group -> a3 = its commander, Z = there is none
CMDR:   move.w  d2,d0
        lsl.w   #6,d0
        lea     $ff517c.l,a3
        move.l  (a3,d0.w),d0
        movea.l d0,a3
        tst.l   d0
        rts
; d1 = character -> a3 = commander of the group that shows him (enemy groups first), Z = none
FIND:   moveq   #8,d2
fi_lp:  move.w  d2,d0
        lsl.w   #2,d0
        lea     $ff30da.l,a3
        cmp.w   (a3,d0.w),d1
        bne.w   fi_nx
        bsr.w   CMDR
        bne.w   fi_ok
fi_nx:  addq.w  #1,d2
        andi.w  #15,d2
        cmpi.w  #8,d2
        bne.w   fi_lp
        moveq   #0,d0
        rts
fi_ok:  moveq   #1,d0
        rts
; -> d3 = living enemy commanders, d4 = enemy groups seen
COUNT:  moveq   #8,d2
        moveq   #0,d3
        moveq   #0,d4
co_lp:  bsr.w   CMDR
        beq.w   co_nx
        addq.w  #1,d4
        move.b  2(a3),d0
        andi.b  #6,d0
        bne.w   co_nx
        addq.w  #1,d3
co_nx:  addq.w  #1,d2
        cmpi.w  #16,d2
        blt.w   co_lp
        rts
; a3 = unit, a1 -> x0,y0,x1,y1; NZ = inside
INSIDE: moveq   #0,d0
        move.b  $b(a3),d0
        cmp.w   (a1),d0
        blt.w   in_no
        cmp.w   4(a1),d0
        bgt.w   in_no
        move.b  $c(a3),d0
        cmp.w   2(a1),d0
        blt.w   in_no
        cmp.w   6(a1),d0
        bgt.w   in_no
        moveq   #1,d0
        rts
in_no:  moveq   #0,d0
        rts

; ---------------------------------------------------------- action: a0 = words: operation, arguments ..., 0
; d4 = outcome (3 victory, 4 defeat), d5 = dialogue shown after everything else
ACT:    movem.l d1-d7/a0-a6,-(sp)
        clr.w   $ffffe8d6.w
        moveq   #0,d4
        moveq   #0,d5
next:   move.w  (a0)+,d0
        beq.w   done
        subq.w  #1,d0
        beq.w   o_dialog
        subq.w  #1,d0
        beq.w   o_reinf
        subq.w  #1,d0
        beq.w   o_win
        subq.w  #1,d0
        beq.w   o_lose
        subq.w  #1,d0
        beq.w   o_setclass
        subq.w  #1,d0
        beq.w   o_remove
        subq.w  #1,d0
        beq.w   o_item
        subq.w  #1,d0
        beq.w   o_unpetrify
        subq.w  #1,d0
        beq.w   o_revive
        subq.w  #1,d0
        beq.w   o_transform
        subq.w  #1,d0
        beq.w   o_betray
        subq.w  #1,d0
        beq.w   o_losein
        subq.w  #1,d0
        beq.w   o_sound
        subq.w  #1,d0
        beq.w   o_music
        subq.w  #1,d0
        beq.w   o_clear
        subq.w  #1,d0
        beq.w   o_sethp
        bra.w   done
o_dialog: move.l (a0)+,d5
        bra.w   next
o_reinf: move.w (a0)+,$ffffe8aa.w
        movem.l d4-d5/a0,-(sp)
        jsr     $14448.l                ; the engine places the group
        movem.l (sp)+,d4-d5/a0
        bra.w   next
o_win:  moveq   #3,d4
        bra.w   next
o_lose: moveq   #4,d4
        bra.w   next
o_setclass:                             ; hero p1 continues as class p2
        move.w  (a0)+,d1
        add.w   d1,d1
        lea     $ff3004.l,a1
        move.w  (a0)+,(a1,d1.w)
        bra.w   next
o_remove:                               ; hero p1 leaves the army and the field
        move.w  (a0)+,d1
        move.w  d1,d2
        add.w   d2,d2
        lea     $ff3004.l,a1
        move.w  #$ffff,(a1,d2.w)
        move.w  d1,d2
        lsl.w   #2,d2
        lea     $ff311a.l,a1
        move.l  (a1,d2.w),d0
        beq.w   next
        movea.l d0,a1
        cmp.b   1(a1),d1
        bne.w   next
        move.b  #$4c,1(a1)
        bset    #1,2(a1)
        bra.w   next
o_item: move.w  (a0)+,d1
        or.w    d1,$ff3156.l
        bra.w   next
o_unpetrify:                            ; the mirror: nobody stays stone, and nobody turns to stone again
        lea     $ff517c.l,a1
        move.w  #255,d2
up_lp:  move.l  (a1)+,d0
        beq.w   up_nx
        movea.l d0,a2
        bclr    #2,2(a2)
up_nx:  dbra    d2,up_lp
        move.w  #1,$ffffe8e0.w
        bra.w   next
o_revive:                               ; fallen soldiers of living enemy commanders rise where they fell
        movem.l d4-d5/a0,-(sp)
        moveq   #8,d6
rv_g:   move.w  d6,d0
        lsl.w   #6,d0
        lea     $ff517c.l,a4
        adda.w  d0,a4
        move.l  (a4)+,d0
        beq.w   rv_ng
        movea.l d0,a2
        btst    #1,2(a2)
        bne.w   rv_ng
        moveq   #14,d7
rv_s:   move.l  (a4)+,d0
        beq.w   rv_ns
        movea.l d0,a2
        btst    #1,2(a2)
        beq.w   rv_ns
        moveq   #0,d1
        moveq   #0,d2
        move.b  $b(a2),d1
        move.b  $c(a2),d2
        movem.l d6-d7/a2/a4,-(sp)
        jsr     $b550.l                 ; anyone on the tile?
        movem.l (sp)+,d6-d7/a2/a4
        tst.w   d0
        bne.w   rv_ns
        bclr    #1,2(a2)
        move.b  #10,3(a2)
        movem.l d1-d7/a0-a4,-(sp)
        jsr     $b600.l                 ; back on the tile map
        movem.l (sp)+,d1-d7/a0-a4
rv_ns:  dbra    d7,rv_s
rv_ng:  addq.w  #1,d6
        cmpi.w  #16,d6
        blt.w   rv_g
        movem.l (sp)+,d4-d5/a0
        bra.w   next
o_transform:                            ; every unit of class p1 becomes class p2, wounds stay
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
        jsr     $b876.l                 ; reload the sprites
        movem.l (sp)+,d4-d5/a0
        bra.w   next
o_betray:                               ; the allied group of character p1 joins the enemy where it stands
        move.w  (a0)+,d1
        movem.l d4-d5/a0,-(sp)
        moveq   #0,d2
bt_find: move.w d2,d0
        lsl.w   #2,d0
        lea     $ff30da.l,a1
        cmp.w   (a1,d0.w),d1
        bne.w   bt_nx
        bsr.w   CMDR
        beq.w   bt_nx
        btst    #1,2(a3)
        beq.w   bt_found
bt_nx:  addq.w  #1,d2
        cmpi.w  #8,d2
        blt.w   bt_find
        bra.w   bt_out
bt_found:
        move.w  $ff316a.l,d3            ; the new enemy group comes after the existing ones
        cmpi.w  #8,d3
        bcc.w   bt_out
        addq.w  #8,d3
        lea     $ff30da.l,a1            ; its character moves with it
        move.w  d2,d0
        lsl.w   #2,d0
        move.l  (a1,d0.w),d6
        move.w  #$ffff,(a1,d0.w)
        move.w  d3,d0
        lsl.w   #2,d0
        move.l  d6,(a1,d0.w)
        move.w  d3,d0
        add.w   d0,d0
        lea     $ff5e7c.l,a1
        move.w  #2,(a1,d0.w)            ; the enemy's side
        move.w  d2,d0
        lsl.w   #6,d0
        lea     $ff517c.l,a2
        adda.w  d0,a2
        move.w  d3,d0
        lsl.w   #6,d0
        lea     $ff517c.l,a4
        adda.w  d0,a4
        moveq   #15,d4
        moveq   #0,d7                   ; living units
bt_lp:  move.l  (a2),d0
        clr.l   (a2)+
        move.l  d0,(a4)+
        beq.w   bt_n
        movea.l d0,a1
        move.b  d3,9(a1)
        bclr    #7,2(a1)                ; no longer a guest, no longer confused
        bclr    #4,2(a1)
        btst    #1,2(a1)
        bne.w   bt_n
        addq.w  #1,d7
        movem.l d1-d7/a0-a4,-(sp)
        moveq   #0,d1
        moveq   #0,d2
        move.b  $b(a1),d1
        move.b  $c(a1),d2
        jsr     $b600.l
        movem.l (sp)+,d1-d7/a0-a4
bt_n:   dbra    d4,bt_lp
        addq.w  #1,$ff316a.l
        move.w  d3,d0
        subq.w  #7,d0
        add.w   d0,d0
        lea     $ff316a.l,a1
        move.w  d7,(a1,d0.w)
        move.w  d3,d0
        add.w   d0,d0
        lea     $ff5e9c.l,a1
        move.w  d7,(a1,d0.w)
        jsr     $b876.l
bt_out: movem.l (sp)+,d4-d5/a0
        bra.w   next
o_losein:                               ; defeat in the scenarios of a 48-bit mask
        move.w  $ffffaeac.w,d1
        move.w  d1,d2
        lsr.w   #4,d2
        add.w   d2,d2
        move.w  (a0,d2.w),d0
        adda.w  #6,a0
        andi.w  #15,d1
        btst    d1,d0
        beq.w   next
        moveq   #4,d4
        bra.w   next
o_sound: move.w (a0)+,d0
        jsr     ${sfx:x}.l
        bra.w   next
o_music: move.w (a0)+,d0
        jsr     ${music:x}.l
        bra.w   next
o_clear:                                ; the whole group of the player's character p1 leaves the field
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
        bra.w   next
o_sethp:                                ; a living commander's HP (the second wind of a boss)
        move.w  (a0)+,d1
        move.w  (a0)+,d3
        bsr.w   FIND
        beq.w   next
        move.b  d3,3(a3)
        bra.w   next
done:   cmpi.w  #3,d4
        bne.w   d_lose
        move.l  #$179da,d0              ; victory
        jsr     $485e.l
        bra.w   d_talk
d_lose: cmpi.w  #4,d4
        bne.w   d_talk
        move.w  #1,$ffffe8da.w          ; defeat, as the engine's own event at $18B3A does it
        addq.w  #1,$ffffaec8.w
        move.l  #$18c8a,d0
        jsr     $485e.l
d_talk: tst.l   d5
        beq.w   d_out
        move.l  d5,$ffffe8ce.w
        move.l  #$15456,d0
        jsr     $485e.l
d_out:  movem.l (sp)+,d1-d7/a0-a6
        rts'''


class Events:
    def __init__(self, b, sfx, music):
        self.b = b
        self.code = b.code(engine_source(sfx, music), 'CAM-02')
        self.scripts = {}

    def stub(self, routine, data):
        a = self.b.add(data, 'CAM-02 descriptor')
        return self.b.add(bytes.fromhex('41f9') + struct.pack('>I', a) + bytes.fromhex('4ef9')
                          + struct.pack('>I', self.code[routine]), 'CAM-02 stub')

    def script(self, lines):
        data = script(lines)
        if data not in self.scripts:
            self.scripts[data] = self.b.add(data, 'CAM-07 dialogue')
        return self.scripts[data]

    def condition(self, desc):
        kind, bit, *p = desc
        p += [0] * (5 - len(p))
        return self.stub('COND', struct.pack('>7H', kind, bit, *[v & 0xFFFF for v in p]))

    def action(self, ops):
        out = bytearray()
        for op in ops:
            name, args = op[0], op[1:]
            out += struct.pack('>H', OPS.index(name))
            if name == 'dialog':
                out += struct.pack('>I', self.script(args[0]))
            elif name == 'losein':                      # scenario numbers 1..48
                mask = sum(1 << (n - 1) for n in args[0])
                out += struct.pack('>3H', *[(mask >> (16 * k)) & 0xFFFF for k in range(3)])
            else:
                if len(args) < ARGS[name]:
                    raise core.BuildError(f'CAM-02: {name} needs {ARGS[name]} arguments')
                out += b''.join(struct.pack('>H', v & 0xFFFF) for v in args[:ARGS[name]])
        return self.stub('ACT', bytes(out + b'\0\0'))


# ==================================================================== tables of the scenarios (CAM-01)
def engine_limits(b):
    for site in (0x7090, 0x19758):                      # after the last scenario: the ending
        b.patch(site, struct.pack('>H', SCENARIOS), struct.pack('>H', ORIGINAL_SCENARIOS), 'CAM-01')
    # the class of an enemy comes from its record (the original took it from a table by character, so a
    # character could only ever have one class); the preparation screen is done with the sprites (CLS-12)
    b.patch(0x147EE, bytes.fromhex('32290002'), '32361000', 'CAM-01')
    b.patch(0x1453A, bytes.fromhex('32290002'), '32362000', 'CAM-01')


def records(units):
    return b''.join(struct.pack('>15H', *[v & 0xFFFF for v in u]) for u in units)


def scenario_tables(b, events):
    data = content()
    columns = {name: [] for name in TABLES}
    no_waypoints = b.add(bytes([0xFE, 0xFF]) * 4, 'CAM-01')
    nobody = b.add(bytes(2), 'CAM-01')
    maps, roles = {}, {}
    ptr = lambda a: struct.pack('>I', a)
    for k, s in enumerate(data['scenarios']):
        if s['n'] != k + 1:
            raise core.BuildError('CAM-01: scenarios out of order')
        blob = base64.b64decode(s['map'])
        if blob not in maps: maps[blob] = b.add(blob, 'MAP-01')
        columns['map'].append(ptr(maps[blob]))
        columns['tileset'].append(struct.pack('>H', s['tileset']))
        columns['cfg'].append(struct.pack('>H', s['cfg']))
        columns['music'].append(struct.pack('>2H', *s['music']))
        deploy = ptr(b.add(b''.join(struct.pack('>2H', *d) for d in s['deploy']), 'CAM-01'))
        columns['deploy'].append(deploy)
        columns['second'].append(deploy)
        columns['deploy_n'].append(struct.pack('>H', len(s['deploy'])))
        columns['max_deploy'].append(bytes([s['maxdep']]))
        for side in ('enemy', 'ally'):
            units = s['enemies' if side == 'enemy' else 'allies']
            columns[side].append(ptr(b.add(records(units), 'CAM-01') if units else nobody))
            columns[side + '_n'].append(struct.pack('>H', len(units)))
        pairs = b''.join(struct.pack('>2I', events.condition(c), events.action(ops)) for c, ops in s['events'])
        columns['events'].append(ptr(b.add(pairs + b'\xff\xff\xff\xff', 'CAM-02')))
        columns['objective'].append(ptr(b.add(objective(s['objective']), 'CAM-07')))
        columns['title'].append(ptr(b.add(title(s['n'], s['title']), 'CAM-07')))
        columns['narration'].append(ptr(b.add(narration(s['narration']), 'CAM-07')))
        columns['ai_flags'].append(b'\xff' * 16)
        columns['waypoints'].append(ptr(no_waypoints))
        columns['ai_mode'].append(ptr(b.add(bytes(s['aimode']) + bytes(8), 'CAM-01')))
        roles[k] = [(char, side, role, radius, x, y, helps) for char, side, role, radius, x, y, helps in s['roles']]
    b.shared['roles'] = roles                           # specification 05 reads them

    tables = {}
    for name, (address, size, sites) in TABLES.items():
        if any(len(e) != size for e in columns[name]):
            raise core.BuildError(f'CAM-01: {name}: wrong entry size')
        tables[name] = b.add(b''.join(columns[name]), f'CAM-01 {name}')
        b.repoint(sites, address, tables[name], 'CAM-01')

    money = [struct.pack('>H', s['money']) for s in data['scenarios']] + [bytes(2)]
    b.repoint(MONEY_SITES, MONEY_TABLE, b.add(b''.join(money), 'CAM-01 money'), 'CAM-01')
    join = [struct.pack('>2H', *j) for j in data['join']] + [bytes(4)]
    b.repoint(JOIN_SITES, JOIN_TABLE, b.add(b''.join(join), 'CAM-05 joining'), 'CAM-05')

    groups = data['reinforcements']
    pointers = [b.add(records(g) if g else bytes(2), 'CAM-02 reinforcements') for g in groups]
    a_ptr = b.add(struct.pack(f'>{len(groups)}I', *pointers), 'CAM-02')
    a_count = b.add(struct.pack(f'>{len(groups)}H', *map(len, groups)), 'CAM-02')
    b.repoint([REINF_PTR_SITE], REINF_PTRS, a_ptr, 'CAM-02')
    b.repoint([REINF_COUNT_SITE], REINF_COUNTS, a_count, 'CAM-02')
    b.shared['campaign'] = dict(tables=tables, events=events, reinforcements=a_ptr)


# ==================================================================== the story's own patches of the engine
def heroes_fall(b, events):
    """CAM-05: the game's global list of hero deaths ($335B8), with the story's last words and defeats"""
    out = bytearray()
    for desc, ops in content()['hero_death']:
        action = ops if isinstance(ops, int) else events.action(ops)        # an int: the original action stays
        out += struct.pack('>2I', events.condition(desc), action)
    out += b'\xff\xff\xff\xff'
    if len(out) != HERO_DEATH_SIZE:
        raise core.BuildError('CAM-05: ten heroes')
    b.patch(HERO_DEATH, bytes(out), b.orig[HERO_DEATH:HERO_DEATH + HERO_DEATH_SIZE], 'CAM-05')


def original_dialogues(b, events):
    """the scenes that the engine itself starts (move.l #script,$E8CE): the story's lines instead"""
    refs = {}
    for m in re.finditer(rb'\x21\xfc(....)\xe8\xce', b.orig[:0x40000], re.S):
        if m.start() % 2 == 0:
            refs.setdefault(struct.unpack('>I', m.group(1))[0], []).append(m.start() + 2)
    for address, lines in content()['scripts'].items():
        a = int(address, 16)
        if a not in refs:
            raise core.BuildError(f'CAM-07: no scene at ${a:X}')
        b.repoint(refs[a], a, events.script(lines), 'CAM-07')


def speakers(b):
    """CAM-07: two more speaker codes.  $100+c: the portrait of character c, the line is dropped if he is dead in
    this battle, or is a hero neither on the field nor in the party, or a stranger not on the field.  $150+c: the
    same test for c, but Garett speaks."""
    L = b.code('''
SPK:    cmpi.w  #$1f4,d4                ; the replaced code: the hero who has just fallen
        bne.w   s_new
        move.w  $ffffe8de.l,d4
        jmp     $1552c.l
s_new:  cmpi.w  #$100,d4
        bcs.w   s_old
        cmpi.w  #$1a0,d4
        bcc.w   s_old
        movem.l d0-d3/a0,-(sp)
        move.w  d4,d3                   ; d3 = the code, d4 = the character it asks about
        andi.w  #$ff,d4
        cmpi.w  #$150,d3
        bcs.w   s_scan
        subi.w  #$50,d4
s_scan: moveq   #0,d2
        moveq   #0,d1                   ; a dead group shows him
s_grp:  move.w  d2,d0
        lsl.w   #2,d0
        lea     $ff30da.l,a0
        cmp.w   (a0,d0.w),d4
        bne.w   s_next
        move.w  d2,d0
        lsl.w   #6,d0
        lea     $ff517c.l,a0
        move.l  (a0,d0.w),d0
        beq.w   s_next
        movea.l d0,a0
        btst    #1,2(a0)
        beq.w   s_yes
        moveq   #1,d1
s_next: addq.w  #1,d2
        cmpi.w  #16,d2
        blt.w   s_grp
        tst.w   d1
        bne.w   s_no
        cmpi.w  #10,d4                  ; a hero who is not on the field still answers from the party
        bcc.w   s_no
        move.w  d4,d0
        add.w   d0,d0
        lea     $ff3004.l,a0
        cmpi.w  #$ffff,(a0,d0.w)
        beq.w   s_no
s_yes:  cmpi.w  #$150,d3
        bcc.w   s_gar
        movem.l (sp)+,d0-d3/a0
        move.w  d4,$ffffe8cc.l          ; the engine's portrait path ($154D8)
        move.l  a1,$ffffe8ba.l
        jmp     $15620.l
s_gar:  movem.l (sp)+,d0-d3/a0
        moveq   #0,d4
        jmp     $1552c.l
s_no:   movem.l (sp)+,d0-d3/a0
        jmp     $15578.l                ; drop the line
s_old:  jmp     $154c6.l''', 'CAM-07')
    b.hook(0x154B8, L['start'], '0c4401f466083839ffffe8de6066', 'CAM-07', call=False)


def joining(b):
    """CAM-05 and CAM-08: a hero parked for a guest appearance, and a class change earned as an ally that the
    original threw away when he joined"""
    L = b.code('''
; after a victory: a2 = party classes.  Class $FFFE parks the hero until he has fought as a guest; the parked
; class lives in byte 0 of $FF309E[character] (bit 7 = valid)
JOIN:   lea     $ff3004.l,a2
        move.w  (a1,d1.w),d2
        beq.w   jn_x
        move.w  2(a1,d1.w),d3
        add.w   d2,d2
        cmpi.w  #$fffe,d3
        beq.w   jn_park
        bsr.w   KEEP
jn_x:   rts
jn_park: move.w (a2,d2.w),d3
        bmi.w   jn_x
        move.w  #$ffff,(a2,d2.w)
        lea     $ff309e.l,a2
        add.w   d2,d2
        ori.w   #$80,d3
        move.b  d3,(a2,d2.w)
        rts
; the original's joining after scenario 6: Calais (party entry 2) and Tiberon (entry 5)
JOIN6:  lea     $ff3004.l,a2
        moveq   #4,d2
        moveq   #25,d3
        bsr.w   KEEP
        moveq   #10,d2
        moveq   #21,d3
        bsr.w   KEEP
        rts
; give party entry d2 the class d3, unless he already holds a class that d3 changes into ($D422: the table)
KEEP:   movem.l d0/d4/a3,-(sp)
        move.w  (a2,d2.w),d0
        ble.w   kp_set
        movea.l $d422.l,a3
        move.w  d3,d4
        lsl.w   #2,d4
        cmp.w   (a3,d4.w),d0
        beq.w   kp_x
        cmp.w   2(a3,d4.w),d0
        beq.w   kp_x
kp_set: move.w  d3,(a2,d2.w)
kp_x:   movem.l (sp)+,d0/d4/a3
        rts
; an allied commander is set up (d1 = 2 * character): a parked hero comes with his own class
ALLY:   move.w  2(a1),d5
        cmpi.w  #20,d1
        bcc.w   al_set
        movem.l d0/a0,-(sp)
        lea     $ff309e.l,a0
        move.w  d1,d0
        add.w   d0,d0
        move.b  (a0,d0.w),d0
        bpl.w   al_no
        andi.w  #$7f,d0
        move.w  d0,d5
al_no:  movem.l (sp)+,d0/a0
al_set: move.w  d5,(a6,d1.w)
        rts
; a battle starts: event flags, and the immunity to stone of the mirror
FLAGS:  clr.w   $ffffe8d4.w
        clr.w   $ffffe8dc.w
        clr.w   $ffffe8e0.w
        rts''', 'CAM-05')
    b.hook(0x1971A, L['JOIN'], '45f900ff300434311000670a36311002e34a35832000', 'CAM-05', call=False)
    b.hook(0x19732, L['JOIN6'], '45f900ff3004357c00190004357c0015000a4e75', 'CAM-08', call=False)
    b.hook(0x1493C, L['ALLY'], '3a2900023d851000', 'CAM-05')
    b.hook(0x7896, L['FLAGS'], '4278e8d44278e8dc', 'CAM-04')


def ending(b):
    """CAM-01: the epilogues after scenario 40 (characters at $3B710, texts at $3B726) and the closing words"""
    data = content()
    for k, (char, quote, epilogue) in enumerate(data['epilogues']):
        body = rows_bytes(wrap(translate(epilogue), 24, 6, 'epilogue'))
        if quote:
            q = wrap(translate(quote), 21, 2, 'quote')
            body = b'\x01' + rows_bytes([(' ' if i == 0 else '  ') + r for i, r in enumerate(q)]) + b'\x01\r\r' + body
        a = 0x3B726 + 4 * k
        b.patch(a, struct.pack('>I', b.add(body + b'\xff', 'CAM-01 epilogue')), b.orig[a:a + 4], 'CAM-01')
        a = 0x3B710 + 2 * k
        b.patch(a, struct.pack('>H', char), b.orig[a:a + 2], 'CAM-01')
    rows = wrap(translate(data['chaos']), 20, 8, 'chaos')
    body = b'\x01' + rows_bytes([(' ' if i == 0 else '  ') + r for i, r in enumerate(rows)]) + b'\x01\xff'
    a = 0x3B726 + 4 * len(data['epilogues'])
    b.patch(a, struct.pack('>I', b.add(body, 'CAM-01 epilogue')), b.orig[a:a + 4], 'CAM-01')
    words = plain(translate(data['monologue']))
    if len(words) > 17 * 16:
        raise core.BuildError('CAM-07: the closing words are too long')
    words = russian.encode(words.ljust(17 * 16))        # 17 running chunks of 16 characters
    for k in range(17):
        a = b.u32(0x209CC + 4 * k)
        b.patch(a, words[16 * k:16 * k + 16], b.orig[a:a + 16], 'CAM-01')


def victory_jingle(b, sound):
    """CAM-02: scenario 39 ends on a farewell, so no jingle; after scenario 40 the main theme follows it.
    $1911A picks the jingle into d0; $AEAC already holds the number of the scenario just won"""
    L = b.code(f'''
VJ:     move.w  #$fe,d0
        tst.w   $ffffaeaa.l
        beq.w   vj_x
        move.w  #$e,d0
        cmpi.w  #{SCENARIOS - 1},$ffffaeac.l
        bne.w   vj_last
        addq.l  #4,sp
        jmp     $19150.l
vj_last: cmpi.w #{SCENARIOS},$ffffaeac.l
        bne.w   vj_x
        move.w  #360,${sound['late']:x}.l
vj_x:   rts''', 'CAM-02')
    b.hook(0x1911A, L['start'], '303c00fe4a78aeaa6704303c000e', 'CAM-02')


# ==================================================================== new ground (MAP-02, MAP-05)
def tilesets(b):
    with open(os.path.join(core.ROOT, 'sdd', 'assets', 'tilesets.json')) as f:
        data = json.load(f)
    entries = [bytes(b.orig[TILESET_TABLE + 18 * k:TILESET_TABLE + 18 * k + 18]) for k in range(ORIGINAL_TILESETS)]
    for t in data['tilesets']:
        ids = [b.resource(encode2(base64.b64decode(x)), 'MAP-02') for x in t['tiles']]
        entries.append(struct.pack('>5H', t['tid'], *ids) + base64.b64decode(t['tail']))
    a = b.add(b''.join(entries), 'MAP-02 tileset table')
    b.repoint([TILESET_SITE], TILESET_TABLE, a, 'MAP-02')

    # MAP-05: a palette of its own for a tileset.  A block is four lines: normal, bright, normal, grey;
    # the original's block is at $23DF4.  $FFB084 = tileset of the battle.
    blocks = {int(tid): b.add(base64.b64decode(v), 'MAP-05 palette') for tid, v in data['palettes'].items()}
    table = b.add(struct.pack('>64I', *[blocks.get(t, 0x23DF4) for t in range(64)]), 'MAP-05')
    end = b.add(b'\xff\xff', 'MAP-05')
    L = b.code(f'''
; a1 = the palette block of this tileset (+ a line offset)
L0:     move.w  d0,-(sp)
        move.w  $ffffb084.l,d0
        andi.w  #$3f,d0
        lsl.w   #2,d0
        lea     ${table:x}.l,a1
        movea.l (a1,d0.w),a1
        move.w  (sp)+,d0
        rts
L1:     bsr.w   L0
        adda.w  #$20,a1
        rts
L2:     bsr.w   L0
        adda.w  #$40,a1
        rts
L3:     bsr.w   L0
        adda.w  #$60,a1
        rts
; the engine's fill of the two lower palette lines: normal and grey of this tileset, then an empty list in a2
LOW:    movem.l d1/a1/a3-a4,-(sp)
        movea.l a1,a3
        adda.w  #$40,a3
        bsr.w   L0
        movea.l a1,a4
        moveq   #7,d1
lw_1:   move.l  (a4)+,(a3)+
        dbra    d1,lw_1
        adda.w  #$40,a4
        moveq   #7,d1
lw_2:   move.l  (a4)+,(a3)+
        dbra    d1,lw_2
        lea     ${end:x}.l,a2
        movem.l (sp)+,d1/a1/a3-a4
        rts''', 'MAP-05')
    lea = lambda a: bytes.fromhex('43f9') + struct.pack('>I', a)
    for site, entry, old in ((0x927E, 'L0', lea(0x23DF4)), (0x9290, 'L2', lea(0x23E34)), (0x95D6, 'L0', lea(0x23DF4)),
                             (0x95E6, 'L0', lea(0x23DF4)), (0x9600, 'L0', lea(0x23DF4)), (0x961A, 'L1', lea(0x23E14)),
                             (0x9624, 'L3', lea(0x23E54)), (0x95B4, 'LOW', bytes.fromhex('45f9000095c4'))):
        b.hook(site, L[entry], old, 'MAP-05')


def apply(b):
    sound = b.shared['combat']['sound']
    tilesets(b)
    engine_limits(b)
    events = Events(b, sound['SFX'], sound['MUS'])
    scenario_tables(b, events)
    heroes_fall(b, events)
    original_dialogues(b, events)
    speakers(b)
    joining(b)
    ending(b)
    victory_jingle(b, sound)
