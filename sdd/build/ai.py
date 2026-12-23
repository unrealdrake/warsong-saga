"""AI-01..AI-10: the tactician, written from specs/05-ai.md.

The engine asks one routine ($19D62) for the move of every computer unit.  For commanders that routine is
replaced: rest, spell, attack by the engine's own forecast, or approach by a distance map.  Soldiers keep the
engine's behaviour (follow the commander by his AI mode), with the rest rules of AI-06 added.

Engine facts used: unit record +2 flags, +3 HP, +5 AI mode, +6 MP, +9 group, +$B x, +$C y; reach map $E91C
(32 x 32 around the unit, low five bits = move cost + 1, bits 5-6 = occupied) filled by $19A9E; move cost of a
terrain for a class at class record +$28; path builder $1A490; attack list $1AF7C; forecast $1B258.
"""
import struct

SCENARIO = 0xFFFFAEAC
RAM = dict(INQ=(0xFF6400, 512), DMAP=(0xFF6600, 4096), QUE=(0xFF7600, 1024), VARS=(0xFF7A00, 256),
           HL=(0xFF7C00, 96 * 8))
WORDS = ('AX AY AG ROL RAD HX HY HCH MOV MHP GX GY GOK NHL NSOL NFC BV BX BY BSC BTX BTY GLX GLY CX CY CI '
         'TG TI ASIDE DMG LOSS MAFT FRIEND HELP BDY').split()
ROLES = {'attack': 0, 'defend': 1, 'escort': 2, 'follow': 3, 'goto': 4, 'hold': 5}

# AI-06: chance (percent) that a wounded commander rests, by HP 0..9 (HP <= 3 always)
REST_COMMANDER = (100, 100, 100, 100, 100, 100, 100, 95, 85, 30)
REST_SOLDIER = (100, 100, 100, 100, 95, 90, 85, 75, 55, 25)


def role_tables(b, roles):
    """roles: {scenario index 0..39: [(character, enemy_side, role, radius, x, y, help_character or None)]}"""
    ptrs = []
    empty = b.add(b'\xff\xff', 'AI-02 no roles')
    for n in range(40):
        d = b''
        for char, enemy, role, radius, x, y, helps in roles.get(n, ()):
            d += struct.pack('>6H', char + (0x4000 if enemy else 0), ROLES[role], radius, x, y,
                             0 if helps is None else helps + 1)
        ptrs.append(b.add(d + b'\xff\xff', 'AI-02 roles') if d else empty)
    return b.add(struct.pack('>40I', *ptrs), 'AI-02 role tables')


def source(v, a_roles, a_pc, a_ps, ehp_code, ehp_var):
    eq = lambda s: s.format(**v)
    return eq('''
; =================================================== entry: the engine asks for the move of the unit at d1,d2
; a1 = buffer: path words, then the attack list written by $1AF7C
THINK:  movem.l d0-d7/a0-a6,-(sp)
        jsr     $b550.l                 ; d3 = group, d4 = index, a0 = record
        beq.w   orig
        tst.w   d4
        bne.w   orig                    ; soldiers follow their commander (engine)
        btst    #4,2(a0)
        bne.w   orig                    ; confused: the engine moves him at random
        move.w  d1,{AX}
        move.w  d2,{AY}
        move.w  d3,{AG}
        movea.l a0,a3
        bsr.w   ROLEOF
        bsr.w   MODE
        moveq   #15,d0
        jsr     $19a9e.l                ; reach map, as far as 15 points
        moveq   #0,d1
        move.b  0(a3),d1
        jsr     $b61e.l                 ; a0 = class record
        move.w  $a(a0),{MOV}
        bsr.w   HOSTILES
        jsr     ${ehp:x}.l              ; a3 -> EHPV: HP on the scale 0..10 (BAL-08)
        move.w  ${ehpv:x}.l,{MHP}
; ---- 1. rest (AI-06): holders and marchers decide here, the others inside the engine's chooser
        cmpi.w  #5,{ROL}
        bne.w   th_spell
        cmpi.w  #5,{MHP}
        bls.w   th_treat
        cmpi.w  #7,{MHP}
        bhi.w   th_spell
        move.w  {AX},d1
        move.w  {AY},d2
        bsr.w   NEXTTO
        tst.w   d0
        bne.w   th_treat
; ---- 2. the engine's chooser: rest (HEAL below), healing spell, status spell, attack spell
th_spell:
        cmpi.w  #4,{ROL}
        beq.w   th_attack               ; on the way to a goal: no casting
        movea.l 36(sp),a1               ; the saved a1
        move.w  {AX},d1
        move.w  {AY},d2
        jsr     $1b6d6.l
        bne.w   th_stay_cmd
; ---- 3. attack: the best reachable tile next to a target, by the engine's forecast
th_attack:
        bsr.w   STRIKE                  ; NE = BX,BY chosen
        beq.w   th_move
        move.w  {BX},d3
        move.w  {BY},d4
        bra.w   th_go
; ---- 4. approach the goal of the role
th_move:
        bsr.w   GOAL                    ; d0: 0 = nothing to do, 1 = GLX,GLY, 2 = retreat
        tst.w   d0
        beq.w   th_idle
        cmpi.w  #2,d0
        beq.w   th_flee
        bsr.w   BFS
        bsr.w   STEP                    ; d3,d4 = the reachable tile nearest to the goal
        bra.w   th_go
th_flee:
        bsr.w   FLEE
th_go:  cmp.w   {AX},d3
        bne.w   th_path
        cmp.w   {AY},d4
        beq.w   th_still
th_path:
        movea.l 36(sp),a1
        move.w  {AX},d1
        move.w  {AY},d2
        movem.w d3-d4,-(sp)
        jsr     $1a490.l
        movem.w (sp)+,d1-d2
        jsr     $1af7c.l                ; whom to attack from the new tile
        bra.w   th_done
th_still:                               ; he stays: attack from here if an enemy is adjacent
        move.w  {AX},d1
        move.w  {AY},d2
        bsr.w   NEXTTO
        tst.w   d0
        beq.w   th_idle
        movea.l 36(sp),a1
        move.w  #$ffff,(a1)+
        move.w  {AX},d1
        move.w  {AY},d2
        jsr     $1af7c.l
        bra.w   th_done
th_idle:
        cmpi.w  #10,{MHP}               ; AI-06: a wounded commander never wastes a turn
        bcc.w   th_stay
th_treat:
        move.w  {AG},$fffff12a.l
        move.b  {AXL},$fffff127.l
        move.b  {AYL},$fffff129.l
        move.w  #$e,$fffff120.l
        bset    #2,$ffffef25.l
th_stay_cmd:
th_stay:
        movea.l 36(sp),a1
        move.l  #$ffffffff,(a1)
th_done:
        movem.l (sp)+,d0-d7/a0-a6
        rts
orig:   movem.l (sp)+,d0-d7/a0-a6
        movem.l d0-d4/d6-d7/a0-a2,-(sp)
        move.w  d1,$fffff02e.l
        jmp     $19d6c.l

; =================================================== role of group AG: ROL, RAD, HX, HY, HCH
ROLEOF: movem.l d0-d4/a0-a1,-(sp)
        move.w  #0,{ROL}                ; enemies attack
        cmpi.w  #8,{AG}
        bcc.w   ro_d
        move.w  #2,{ROL}                ; computer allies escort the player's hero
ro_d:   clr.w   {RAD}
        clr.w   {HCH}
        clr.w   {HELP}
        move.w  {AX},{HX}
        move.w  {AY},{HY}
        move.w  {AG},d3
        moveq   #0,d4
        jsr     $b5c8.l
        beq.w   ro_x
        moveq   #0,d0
        move.b  1(a0),d0                ; character
        cmpi.w  #8,{AG}
        bcs.w   ro_s
        ori.w   #$4000,d0
ro_s:   move.w  {SCEN},d1
        lsl.w   #2,d1
        lea     ${a_roles:x}.l,a1
        movea.l (a1,d1.w),a1
ro_l:   move.w  (a1),d1
        cmpi.w  #$ffff,d1
        beq.w   ro_x
        cmp.w   d0,d1
        beq.w   ro_f
        adda.w  #12,a1
        bra.w   ro_l
ro_f:   move.w  2(a1),{ROL}
        move.w  4(a1),{RAD}
        move.w  6(a1),{HX}
        move.w  8(a1),{HY}
        move.w  10(a1),{HCH}
ro_x:   movem.l (sp)+,d0-d4/a0-a1
        rts

; the engine AI mode of the commander (soldiers read it): 1 hold, 0 normal
MODE:   cmpi.w  #5,{ROL}
        bne.w   md_x
        bsr.w   HELPQ                   ; AI-08: a friend of a defender in trouble
        tst.w   d0
        beq.w   md_h
        move.w  #1,{ROL}                ; defend around the friend
        move.w  #4,{RAD}
        move.w  #1,{HELP}
        clr.b   5(a3)
        rts
md_h:   move.w  {AX},d0                 ; away from the post: walk back
        cmp.w   {HX},d0
        bne.w   md_back
        move.w  {AY},d0
        cmp.w   {HY},d0
        bne.w   md_back
        move.b  #1,5(a3)
md_x:   rts
md_back:
        tst.w   {RAD}
        beq.w   md_x
        move.w  #1,{ROL}
        clr.b   5(a3)
        rts

; d0 = 1: a holder with a radius is healthy, has no enemy near his post, and a friendly commander within the
; radius has an enemy next to him; HX,HY = that friend
HELPQ:  movem.l d1-d7/a0-a1,-(sp)
        tst.w   {RAD}
        beq.w   hq_no
        moveq   #0,d0
        move.b  3(a3),d0
        cmpi.w  #8,d0
        bcs.w   hq_no
        bsr.w   HOSTILES
        move.w  {HX},d1
        move.w  {HY},d2
        moveq   #6,d0
        bsr.w   COUNT
        tst.w   d0
        bne.w   hq_no
        moveq   #0,d7
hq_g:   cmp.w   {AG},d7
        beq.w   hq_n
        move.w  d7,d3
        moveq   #0,d4
        jsr     $b5c8.l
        beq.w   hq_n
        move.w  d7,d3
        move.w  {AG},d5
        moveq   #0,d6
        jsr     $1a914.l
        beq.w   hq_n                    ; hostile
        move.w  d7,d3
        moveq   #0,d4
        jsr     $b5c8.l
        tst.w   {HCH}
        beq.w   hq_any
        moveq   #0,d0
        move.b  1(a0),d0
        addq.w  #1,d0
        cmp.w   {HCH},d0
        bne.w   hq_n
hq_any: moveq   #0,d1
        move.b  $b(a0),d1
        moveq   #0,d2
        move.b  $c(a0),d2
        move.w  {HX},d3
        move.w  {HY},d4
        jsr     $1aa0e.l
        cmp.w   {RAD},d0
        bhi.w   hq_n
        bsr.w   NEXTTO
        tst.w   d0
        beq.w   hq_n
        move.w  d1,{HX}
        move.w  d2,{HY}
        moveq   #1,d0
        bra.w   hq_x
hq_n:   addq.w  #1,d7
        cmpi.w  #16,d7
        bcs.w   hq_g
hq_no:  moveq   #0,d0
hq_x:   movem.l (sp)+,d1-d7/a0-a1
        rts

; =================================================== every hostile unit on the map -> HL (x, y, group, index,
; move, weight 2 = commander); at most 96
HOSTILES:
        movem.l d0-d7/a0-a2,-(sp)
        lea     {HL},a2
        clr.w   {NHL}
        moveq   #0,d7                   ; group
hl_g:   move.w  d7,d3
        moveq   #0,d4
hl_one: move.w  d7,d3
        jsr     $b5c8.l
        beq.w   hl_n
        movea.l a0,a1
        move.w  d7,d3
        move.w  {AG},d5
        moveq   #0,d6
        move.w  d4,-(sp)
        jsr     $1a914.l                ; Z = hostile
        movem.w (sp)+,d4                ; movem keeps the flags
        bne.w   hl_ng
        move.b  2(a1),d0
        andi.b  #$46,d0
        bne.w   hl_n                    ; gone, petrified or not on the map
        tst.b   3(a1)
        beq.w   hl_n
        cmpi.w  #96,{NHL}
        bcc.w   hl_x
        move.b  $b(a1),(a2)+
        move.b  $c(a1),(a2)+
        move.b  d7,(a2)+
        move.b  d4,(a2)+
        moveq   #0,d1
        move.b  0(a1),d1
        jsr     $b61e.l
        move.w  $a(a0),d0
        move.b  d0,(a2)+
        moveq   #1,d0
        tst.w   d4
        bne.w   hl_w
        moveq   #2,d0
hl_w:   move.b  d0,(a2)+
        addq.l  #2,a2
        addq.w  #1,{NHL}
hl_n:   addq.w  #1,d4
        cmpi.w  #16,d4
        bcs.w   hl_one
hl_ng:  addq.w  #1,d7
        cmpi.w  #16,d7
        bcs.w   hl_g
hl_x:   movem.l (sp)+,d0-d7/a0-a2
        rts

; d0 = number of hostile units within d0 of d1,d2
COUNT:  movem.l d1-d7/a0,-(sp)
        move.w  d0,d7
        moveq   #0,d6
        lea     {HL},a0
        move.w  {NHL},d5
        bra.w   co_c
co_l:   moveq   #0,d3
        move.b  (a0),d3
        moveq   #0,d4
        move.b  1(a0),d4
        jsr     $1aa0e.l
        cmp.w   d7,d0
        bhi.w   co_n
        addq.w  #1,d6
co_n:   addq.l  #8,a0
co_c:   dbra    d5,co_l
        move.w  d6,d0
        movem.l (sp)+,d1-d7/a0
        rts

; d0 = 1 if a unit hostile to the actor stands next to d1,d2
NEXTTO: movem.l d1-d2,-(sp)
        moveq   #1,d0
        bsr.w   COUNT
        movem.l (sp)+,d1-d2
        tst.w   d0
        beq.w   nx_x
        moveq   #1,d0
nx_x:   rts

; weights of the hostile units that reach d1,d2 next turn (distance <= their move + 1), except entry CI -> d0
THREAT: movem.l d1-d7/a0,-(sp)
        moveq   #0,d6
        lea     {HL},a0
        moveq   #0,d5
th_l:   cmp.w   {NHL},d5
        bcc.w   th_x
        cmp.w   {CI},d5
        beq.w   th_n
        moveq   #0,d3
        move.b  (a0),d3
        moveq   #0,d4
        move.b  1(a0),d4
        jsr     $1aa0e.l
        moveq   #0,d7
        move.b  4(a0),d7
        addq.w  #1,d7
        cmp.w   d7,d0
        bhi.w   th_n
        moveq   #0,d7
        move.b  5(a0),d7
        add.w   d7,d6
th_n:   addq.l  #8,a0
        addq.w  #1,d5
        bra.w   th_l
th_x:   move.w  d6,d0
        movem.l (sp)+,d1-d7/a0
        rts

; d1,d2 -> d0 = move points to get there this turn (0 = the actor's tile), 99 = off the reach map or occupied,
; raw d3 = reach cost even when occupied (99 = none)
REACH:  movem.l d1-d2/a0,-(sp)
        moveq   #99,d3
        cmp.w   {AX},d1
        bne.w   re_1
        cmp.w   {AY},d2
        bne.w   re_1
        moveq   #0,d3
        moveq   #0,d0
        bra.w   re_x
re_1:   moveq   #99,d0
        sub.w   {AX},d1
        addi.w  #16,d1
        cmpi.w  #32,d1
        bcc.w   re_x
        sub.w   {AY},d2
        addi.w  #16,d2
        cmpi.w  #32,d2
        bcc.w   re_x
        lsl.w   #5,d2
        add.w   d1,d2
        lea     $ffffe91c.l,a0
        moveq   #0,d1
        move.b  (a0,d2.w),d1
        beq.w   re_x
        move.w  d1,d2
        andi.w  #$1f,d1
        cmpi.w  #$1f,d1
        beq.w   re_x
        subq.w  #1,d1
        move.w  d1,d3
        andi.w  #$60,d2
        bne.w   re_x                    ; somebody stands there
        cmp.w   {MOV},d1
        bhi.w   re_x
        move.w  d1,d0
re_x:   movem.l (sp)+,d1-d2/a0
        rts

; terrain defence of the tile d1,d2 -> d0
TDEF:   movem.l d1-d2/a0-a1,-(sp)
        jsr     $8ed8.l
        move.w  d0,d1
        jsr     $900a.l
        movem.l (sp)+,d1-d2/a0-a1
        rts

; neighbour d7 (0..3) of CX,CY -> d1,d2
NB:     move.w  {CX},d1
        move.w  {CY},d2
        cmpi.w  #0,d7
        bne.w   nb1
        addq.w  #1,d1
nb1:    cmpi.w  #1,d7
        bne.w   nb2
        subq.w  #1,d1
nb2:    cmpi.w  #2,d7
        bne.w   nb3
        addq.w  #1,d2
nb3:    cmpi.w  #3,d7
        bne.w   nb4
        subq.w  #1,d2
nb4:    rts

; =================================================== may the role fight the hostile at CX,CY? d0 = 1 yes
ALLOWED:
        movem.l d1-d4,-(sp)
        move.w  {CX},d1
        move.w  {CY},d2
        move.w  {AX},d3
        move.w  {AY},d4
        jsr     $1aa0e.l
        move.w  d0,d5                   ; distance from the actor
        move.w  {ROL},d0
        cmpi.w  #0,d0
        beq.w   al_y
        cmpi.w  #1,d0
        beq.w   al_def
        cmpi.w  #2,d0
        beq.w   al_esc
        cmpi.w  #4,d0
        beq.w   al_goto
        cmpi.w  #1,d5                   ; follow, hold: neighbours only
        bls.w   al_y
        bra.w   al_n
al_goto:
        move.w  {AX},d1
        move.w  {AY},d2
        move.w  {HX},d3
        move.w  {HY},d4
        jsr     $1aa0e.l
        cmp.w   {RAD},d0
        bls.w   al_y                    ; arrived: fights like an attacker
        cmpi.w  #1,d5
        bls.w   al_y
        bra.w   al_n
al_def: cmpi.w  #1,d5                   ; a neighbour, near home, or (not while helping) near the defender
        bls.w   al_y
        move.w  {HX},d3
        move.w  {HY},d4
        jsr     $1aa0e.l
        cmp.w   {RAD},d0
        bls.w   al_y
        tst.w   {HELP}
        bne.w   al_n
        cmpi.w  #6,d5
        bls.w   al_y
        bra.w   al_n
al_esc: cmpi.w  #4,d5                   ; self-defence, or what threatens the player's hero
        bls.w   al_y
        tst.w   {GOK}
        beq.w   al_y
        move.w  {GX},d3
        move.w  {GY},d4
        jsr     $1aa0e.l
        cmpi.w  #14,d0
        bhi.w   al_n
al_y:   moveq   #1,d0
        bra.w   al_x
al_n:   moveq   #0,d0
al_x:   movem.l (sp)+,d1-d4
        rts

HERO:   movem.l d0-d4/a0,-(sp)
        clr.w   {GOK}
        moveq   #0,d3
        moveq   #0,d4
        jsr     $b5c8.l
        beq.w   he_x
        moveq   #0,d0
        move.b  $b(a0),d0
        move.w  d0,{GX}
        move.b  $c(a0),d0
        move.w  d0,{GY}
        move.w  #1,{GOK}
he_x:   movem.l (sp)+,d0-d4/a0
        rts

; =================================================== AI-05: the best (target, tile) pair -> BX,BY; NE = found
; value = 8 * damage (10 * for a commander) + 16 for a kill (48 commander) - 6 * my loss + defence / 4
;         - (who can reach the tile next turn) * (2 + 10 - my HP after); a hopeless exchange is not fought
STRIKE: bsr.w   HERO
        move.w  #-32000,{BV}
        clr.w   {NFC}
        moveq   #2,d6                   ; commanders first, then soldiers
st_pass:
        clr.w   {CI}
        lea     {HL},a2
st_t:   move.w  {CI},d0
        cmp.w   {NHL},d0
        bcc.w   st_np
        cmp.b   5(a2),d6
        bne.w   st_n
        cmpi.w  #8,{NFC}                ; at most eight forecasts a turn
        bcc.w   st_end
        moveq   #0,d0
        move.b  (a2),d0
        move.w  d0,{CX}
        move.b  1(a2),d0
        move.w  d0,{CY}
        move.w  {CX},d1
        move.w  {CY},d2
        move.w  {AX},d3
        move.w  {AY},d4
        jsr     $1aa0e.l
        move.w  {MOV},d1
        addq.w  #1,d1
        cmpi.w  #1,d6
        bne.w   st_far
        cmpi.w  #6,d1                   ; soldiers only close by
        bls.w   st_far
        moveq   #6,d1
st_far: cmp.w   d1,d0
        bhi.w   st_n
        bsr.w   ALLOWED
        tst.w   d0
        beq.w   st_n
        moveq   #3,d7                   ; a free tile next to him, for the forecast
st_ff:  bsr.w   NB
        bsr.w   REACH
        cmpi.w  #99,d0
        bne.w   st_fc
        dbra    d7,st_ff
        bra.w   st_n
st_fc:  bsr.w   FORECAST                ; DMG, LOSS, MAFT, d0 = value of the exchange; -32000 = not to be fought
        cmpi.w  #-32000,d0
        beq.w   st_n
        move.w  d0,d5
        moveq   #3,d7
st_tl:  bsr.w   NB
        bsr.w   REACH
        cmpi.w  #99,d0
        beq.w   st_tn
        cmpi.w  #5,{ROL}                ; a holder strikes from where he stands
        bne.w   st_tv
        tst.w   d0
        bne.w   st_tn
st_tv:  move.w  d5,d4
        bsr.w   TDEF
        lsr.w   #2,d0
        add.w   d0,d4
        bsr.w   THREAT
        moveq   #12,d3
        sub.w   {MAFT},d3
        bpl.w   st_th
        moveq   #2,d3
st_th:  mulu.w  d3,d0
        sub.w   d0,d4
        cmp.w   {BV},d4
        ble.w   st_tn
        move.w  d4,{BV}
        move.w  d1,{BX}
        move.w  d2,{BY}
st_tn:  dbra    d7,st_tl
st_n:   addq.l  #8,a2
        addq.w  #1,{CI}
        bra.w   st_t
st_np:  subq.w  #1,d6
        bne.w   st_pass
st_end: move.w  #-1,{CI}
        cmpi.w  #-32000,{BV}
        rts

; the engine's forecast against the hostile HL entry a2 from the tile d1,d2 (next to CX,CY)
FORECAST:
        movem.l d1-d7/a0-a2,-(sp)
        addq.w  #1,{NFC}
        move.w  d2,d0
        sub.w   {CY},d0
        swap    d0
        move.w  d1,d0
        sub.w   {CX},d0                 ; offset of the attack tile from the enemy
        move.w  {CX},d1
        move.w  {CY},d2
        move.w  {AX},d3
        move.w  {AY},d4
        jsr     $1b258.l                ; d3 = his HP after, d4 = mine
        cmpi.w  #$ffff,d3
        beq.w   fc_no
        move.w  d3,d5
        move.w  d4,d6
        moveq   #0,d3
        move.b  2(a2),d3
        moveq   #0,d4
        move.b  3(a2),d4
        jsr     $b5c8.l                 ; the target's record
        moveq   #0,d0
        move.b  3(a0),d0
        cmp.w   d0,d5
        bls.w   fc_1
        move.w  d0,d5
fc_1:   sub.w   d5,d0                   ; damage
        move.w  d0,{DMG}
        move.w  {AG},d3
        moveq   #0,d4
        jsr     $b5c8.l
        moveq   #0,d1
        move.b  3(a0),d1
        cmp.w   d1,d6
        bls.w   fc_2
        move.w  d1,d6
fc_2:   move.w  d6,{MAFT}
        sub.w   d6,d1
        move.w  d1,{LOSS}
        tst.w   d5
        beq.w   fc_v                    ; a kill is always worth it
        tst.w   d6
        beq.w   fc_no                   ; he would die for nothing
        move.w  {DMG},d0
        add.w   d0,d0
        addq.w  #3,d0
        cmp.w   d0,d1
        bcc.w   fc_no                   ; hopeless: loses twice what he takes, and more
fc_v:   move.w  {DMG},d0
        lsl.w   #3,d0
        cmpi.b  #2,5(a2)
        bne.w   fc_3
        move.w  {DMG},d1
        add.w   d1,d1
        add.w   d1,d0
fc_3:   tst.w   d5
        bne.w   fc_4
        addi.w  #16,d0
        cmpi.b  #2,5(a2)
        bne.w   fc_4
        addi.w  #32,d0
fc_4:   move.w  {LOSS},d1
        mulu.w  #6,d1
        sub.w   d1,d0
        bra.w   fc_x
fc_no:  move.w  #-32000,d0
fc_x:   movem.l (sp)+,d1-d7/a0-a2
        rts

; =================================================== where the role wants to go -> d0, GLX, GLY
GOAL:   movem.l d1-d7/a0-a2,-(sp)
        bsr.w   HERO
        cmpi.w  #5,{MHP}                ; AI-06: a beaten commander without soldiers backs off
        bhi.w   go_role
        cmpi.w  #3,{ROL}
        bcc.w   go_role
        bsr.w   LONE
        tst.w   d0
        beq.w   go_role
        move.w  {AX},d1
        move.w  {AY},d2
        moveq   #8,d0
        bsr.w   COUNT
        tst.w   d0
        beq.w   go_role
        moveq   #2,d0
        bra.w   go_x
go_role:
        move.w  {ROL},d0
        cmpi.w  #3,d0
        beq.w   go_follow
        cmpi.w  #4,d0
        beq.w   go_point
        cmpi.w  #5,d0
        beq.w   go_none
        bsr.w   TARGET                  ; attack, defend, escort: the best target the role allows
        tst.w   d0
        bne.w   go_x
        cmpi.w  #1,{ROL}
        beq.w   go_point                ; defend: back home
        cmpi.w  #2,{ROL}
        bne.w   go_none
        tst.w   {GOK}                   ; escort: stay within 3 of the hero
        beq.w   go_none
        move.w  {AX},d1
        move.w  {AY},d2
        move.w  {GX},d3
        move.w  {GY},d4
        jsr     $1aa0e.l
        cmpi.w  #3,d0
        bls.w   go_none
        bra.w   go_hero
go_follow:
        tst.w   {GOK}
        beq.w   go_none
go_hero:
        move.w  {GX},{GLX}
        move.w  {GY},{GLY}
        moveq   #1,d0
        bra.w   go_x
go_point:
        move.w  {AX},d0
        cmp.w   {HX},d0
        bne.w   go_p1
        move.w  {AY},d0
        cmp.w   {HY},d0
        beq.w   go_none
go_p1:  move.w  {HX},{GLX}
        move.w  {HY},{GLY}
        moveq   #1,d0
        bra.w   go_x
go_none:
        moveq   #0,d0
go_x:   movem.l (sp)+,d1-d7/a0-a2
        rts

; d0 = 1: no soldier of group AG is left
LONE:   movem.l d1-d5/a0,-(sp)
        moveq   #1,d5
ln_l:   move.w  {AG},d3
        move.w  d5,d4
        jsr     $b5c8.l
        beq.w   ln_n
        tst.b   3(a0)
        beq.w   ln_n
        btst    #1,2(a0)
        beq.w   ln_no
ln_n:   addq.w  #1,d5
        cmpi.w  #16,d5
        bcs.w   ln_l
        moveq   #1,d0
        bra.w   ln_x
ln_no:  moveq   #0,d0
ln_x:   movem.l (sp)+,d1-d5/a0
        rts

; AI-03: the hostile commander with the lowest 8 * distance + 3 * HP - 10 * friends near him (2 at most);
; distance = path cost to a tile next to him (+4 beyond this turn), else Manhattan + 12 -> d0 = 1, GLX, GLY
TARGET: movem.l d1-d7/a0-a2,-(sp)
        move.w  #$7fff,{BSC}
        clr.w   {CI}
        lea     {HL},a2
tg_t:   move.w  {CI},d0
        cmp.w   {NHL},d0
        bcc.w   tg_end
        cmpi.b  #2,5(a2)
        bne.w   tg_n
        moveq   #0,d0
        move.b  (a2),d0
        move.w  d0,{CX}
        move.b  1(a2),d0
        move.w  d0,{CY}
        bsr.w   ALLOWTG
        tst.w   d0
        beq.w   tg_n
        moveq   #99,d5                  ; cheapest free neighbour
        moveq   #3,d7
tg_nb:  bsr.w   NB
        bsr.w   REACH
        cmpi.w  #99,d0
        bne.w   tg_c
        cmp.w   {MOV},d3
        bls.w   tg_nn                   ; taken
        move.w  d3,d0                   ; free but beyond this turn
tg_c:   cmp.w   d0,d5
        bls.w   tg_nn
        move.w  d0,d5
tg_nn:  dbra    d7,tg_nb
        cmpi.w  #99,d5
        bne.w   tg_in
        move.w  {CX},d1
        move.w  {CY},d2
        move.w  {AX},d3
        move.w  {AY},d4
        jsr     $1aa0e.l
        move.w  d0,d5
        addi.w  #12,d5
        bra.w   tg_sc
tg_in:  cmp.w   {MOV},d5
        bls.w   tg_sc
        addq.w  #4,d5
tg_sc:  lsl.w   #3,d5
        moveq   #0,d3
        move.b  2(a2),d3
        moveq   #0,d4
        jsr     $b5c8.l
        moveq   #0,d0
        move.b  3(a0),d0
        add.w   d0,d5
        add.w   d0,d5
        add.w   d0,d5
        bsr.w   FRIENDS
        mulu.w  #10,d0
        sub.w   d0,d5
        cmp.w   {BSC},d5
        bge.w   tg_n
        move.w  d5,{BSC}
        move.w  {CX},{BTX}
        move.w  {CY},{BTY}
tg_n:   addq.l  #8,a2
        addq.w  #1,{CI}
        bra.w   tg_t
tg_end: move.w  #-1,{CI}
        moveq   #0,d0
        cmpi.w  #$7fff,{BSC}
        beq.w   tg_x
        move.w  {BTX},{GLX}
        move.w  {BTY},{GLY}
        moveq   #1,d0
tg_x:   movem.l (sp)+,d1-d7/a0-a2
        rts

; like ALLOWED for a march: attackers go anywhere, defenders and escorts only to what their role covers
ALLOWTG:
        cmpi.w  #0,{ROL}
        bne.w   ALLOWED
        moveq   #1,d0
        rts

; friendly commanders within 6 of CX,CY, 2 at most -> d0
FRIENDS:
        movem.l d1-d7/a0,-(sp)
        moveq   #0,d6
        moveq   #0,d7
fr_l:   cmp.w   {AG},d7
        beq.w   fr_n
        move.w  d7,d3
        moveq   #0,d4
        jsr     $b5c8.l
        beq.w   fr_n
        move.w  d7,d3
        move.w  {AG},d5
        move.w  d6,-(sp)
        moveq   #0,d6
        jsr     $1a914.l
        movem.w (sp)+,d6
        beq.w   fr_n
        move.w  d7,d3
        moveq   #0,d4
        jsr     $b5c8.l
        moveq   #0,d1
        move.b  $b(a0),d1
        moveq   #0,d2
        move.b  $c(a0),d2
        move.w  {CX},d3
        move.w  {CY},d4
        jsr     $1aa0e.l
        cmpi.w  #6,d0
        bhi.w   fr_n
        addq.w  #1,d6
        cmpi.w  #2,d6
        bcc.w   fr_x
fr_n:   addq.w  #1,d7
        cmpi.w  #16,d7
        bcs.w   fr_l
fr_x:   move.w  d6,d0
        movem.l (sp)+,d1-d7/a0
        rts

; =================================================== AI-04: distance map from GLX,GLY by the class move costs
; DMAP[y * 64 + x] = cost to the goal + 1 (255 = farther or none); relaxation with a circular queue
BFS:    movem.l d0-d7/a0-a6,-(sp)
        lea     {DMAP},a0
        move.w  #1023,d0
        moveq   #-1,d1
bf_c:   move.l  d1,(a0)+
        dbra    d0,bf_c
        lea     {INQ},a0
        move.w  #127,d0
        moveq   #0,d1
bf_i:   move.l  d1,(a0)+
        dbra    d0,bf_i
        moveq   #0,d1
        move.b  0(a3),d1
        jsr     $b61e.l
        movea.l a0,a2                   ; class record: move costs
        movea.l $ffffb086.l,a4          ; terrain of the map
        lea     {DMAP},a5
        lea     {QUE},a6
        move.w  {GLY},d0
        lsl.w   #6,d0
        add.w   {GLX},d0
        move.b  #1,(a5,d0.w)
        move.w  d0,(a6)
        moveq   #0,d6                   ; queue head
        moveq   #2,d7                   ; queue tail (bytes)
bf_l:   cmp.w   d6,d7
        beq.w   bf_x
        move.w  (a6,d6.w),d5            ; tile
        addq.w  #2,d6
        andi.w  #1023,d6
        move.w  d5,d0
        move.w  d5,d1
        lsr.w   #3,d0
        andi.w  #7,d1
        lea     {INQ},a1
        bclr    d1,(a1,d0.w)
        move.w  d5,d0                   ; the cost of entering this tile: what a neighbour pays
        andi.w  #63,d0
        move.w  d5,d1
        lsr.w   #6,d1
        mulu.w  $ffffb08a.l,d1
        add.w   d0,d1
        moveq   #0,d2
        move.b  (a4,d1.w),d2
        andi.w  #$1f,d2
        add.w   d2,d2
        move.w  $28(a2,d2.w),d3
        cmp.w   #$ffff,d3
        bne.w   bf_k
        moveq   #1,d3                   ; the goal itself may be a tile the class cannot enter
bf_k:   tst.w   d3
        bne.w   bf_k2
        moveq   #1,d3
bf_k2:  moveq   #0,d4
        move.b  (a5,d5.w),d4
        add.w   d3,d4                   ; cost of a neighbour through this tile
        cmpi.w  #254,d4
        bcc.w   bf_l
        moveq   #3,d2
bf_n:   move.w  d5,d0
        cmpi.w  #0,d2
        bne.w   bf_n1
        move.w  d0,d1
        andi.w  #63,d1
        addq.w  #1,d1
        cmp.w   $ffffb08a.l,d1
        bcc.w   bf_nn
        addq.w  #1,d0
bf_n1:  cmpi.w  #1,d2
        bne.w   bf_n2
        move.w  d0,d1
        andi.w  #63,d1
        beq.w   bf_nn
        subq.w  #1,d0
bf_n2:  cmpi.w  #2,d2
        bne.w   bf_n3
        move.w  d0,d1
        lsr.w   #6,d1
        addq.w  #1,d1
        cmp.w   $ffffb08c.l,d1
        bcc.w   bf_nn
        addi.w  #64,d0
bf_n3:  cmpi.w  #3,d2
        bne.w   bf_n4
        cmpi.w  #64,d0
        bcs.w   bf_nn
        subi.w  #64,d0
bf_n4:  moveq   #0,d1
        move.b  (a5,d0.w),d1
        cmp.w   d1,d4
        bcc.w   bf_nn
        movem.l d0/d2,-(sp)             ; enterable at all?
        move.w  d0,d1
        andi.w  #63,d1
        lsr.w   #6,d0
        mulu.w  $ffffb08a.l,d0
        add.w   d1,d0
        moveq   #0,d2
        move.b  (a4,d0.w),d2
        andi.w  #$1f,d2
        add.w   d2,d2
        move.w  $28(a2,d2.w),d1
        movem.l (sp)+,d0/d2
        cmp.w   #$ffff,d1
        beq.w   bf_nn
        move.b  d4,(a5,d0.w)
        move.w  d0,d1
        lsr.w   #3,d1
        movem.l d2,-(sp)
        move.w  d0,d2
        andi.w  #7,d2
        lea     {INQ},a1
        bset    d2,(a1,d1.w)
        movem.l (sp)+,d2
        bne.w   bf_nn
        move.w  d0,(a6,d7.w)
        addq.w  #2,d7
        andi.w  #1023,d7
bf_nn:  dbra    d2,bf_n
        bra.w   bf_l
bf_x:   movem.l (sp)+,d0-d7/a0-a6
        rts

; d1,d2 -> d0 = distance map value - 1; off the map or unknown: Manhattan to the goal + 250
DIST:   movem.l d1-d4/a0,-(sp)
        move.w  d2,d0
        lsl.w   #6,d0
        add.w   d1,d0
        lea     {DMAP},a0
        moveq   #0,d3
        move.b  (a0,d0.w),d3
        cmpi.w  #255,d3
        bne.w   di_k
        move.w  {GLX},d3
        move.w  {GLY},d4
        jsr     $1aa0e.l
        addi.w  #250,d0
        bra.w   di_x
di_k:   move.w  d3,d0
        subq.w  #1,d0
di_x:   movem.l (sp)+,d1-d4/a0
        rts

; the free reachable tile nearest to the goal -> d3,d4.  Wounded: each enemy that reaches it costs 4 steps.
; Following: keep within the radius of the hero, on the far side from the enemy.
STEP:   movem.l d0-d2/d5-d7/a0,-(sp)
        move.w  #$7fff,{BSC}
        move.w  {AX},{BTX}
        move.w  {AY},{BTY}
        move.w  #-1,{CI}
        move.w  {AY},d2
        subi.w  #15,d2
        moveq   #30,d6
sp_y:   move.w  {AX},d1
        subi.w  #15,d1
        moveq   #30,d7
sp_x:   tst.w   d1
        bmi.w   sp_n
        tst.w   d2
        bmi.w   sp_n
        bsr.w   REACH
        cmpi.w  #99,d0
        beq.w   sp_n
        move.w  d0,d4                   ; points spent: the last tie break
        bsr.w   DIST
        move.w  d0,d5
        cmpi.w  #3,{ROL}
        bne.w   sp_s
        sub.w   {RAD},d5
        bpl.w   sp_f
        moveq   #0,d5
sp_f:   lsl.w   #5,d5
        moveq   #12,d0
        bsr.w   COUNT
        lsl.w   #2,d0
        add.w   d0,d5
        bra.w   sp_t
sp_s:   lsl.w   #5,d5
        cmpi.w  #5,{MHP}
        bhi.w   sp_t
        bsr.w   THREAT
        lsl.w   #7,d0
        add.w   d0,d5
sp_t:   add.w   d4,d5
        cmp.w   {BSC},d5
        bge.w   sp_n
        move.w  d5,{BSC}
        move.w  d1,{BTX}
        move.w  d2,{BTY}
sp_n:   addq.w  #1,d1
        dbra    d7,sp_x
        addq.w  #1,d2
        dbra    d6,sp_y
        move.w  {BTX},d3
        move.w  {BTY},d4
        movem.l (sp)+,d0-d2/d5-d7/a0
        rts

; the reachable tile farthest from the hostile units -> d3,d4
FLEE:   movem.l d0-d2/d5-d7,-(sp)
        move.w  #-1,{BSC}
        move.w  {AX},{BTX}
        move.w  {AY},{BTY}
        move.w  #-1,{CI}
        move.w  {AY},d2
        subi.w  #15,d2
        moveq   #30,d6
fl_y:   move.w  {AX},d1
        subi.w  #15,d1
        moveq   #30,d7
fl_x:   tst.w   d1
        bmi.w   fl_n
        tst.w   d2
        bmi.w   fl_n
        bsr.w   REACH
        cmpi.w  #99,d0
        beq.w   fl_n
        moveq   #1,d5                   ; the smallest radius with an enemy in it
fl_r:   move.w  d5,d0
        bsr.w   COUNT
        tst.w   d0
        bne.w   fl_s
        addq.w  #1,d5
        cmpi.w  #16,d5
        bcs.w   fl_r
fl_s:   lsl.w   #6,d5
        bsr.w   THREAT
        sub.w   d0,d5
        cmp.w   {BSC},d5
        ble.w   fl_n
        move.w  d5,{BSC}
        move.w  d1,{BTX}
        move.w  d2,{BTY}
fl_n:   addq.w  #1,d1
        dbra    d7,fl_x
        addq.w  #1,d2
        dbra    d6,fl_y
        move.w  {BTX},d3
        move.w  {BTY},d4
        movem.l (sp)+,d0-d2/d5-d7
        rts

; =================================================== AI-06: rest decision of the engine's chooser ($1B6C6)
; a3 = commander, a1 = his spell slots (2(a1) = healing spell) -> Z clear = rest
HEAL:   movem.l d1-d3/a0/a2,-(sp)
        jsr     ${ehp:x}.l
        move.w  ${ehpv:x}.l,d3
        cmpi.w  #10,d3
        bcc.w   hl_no
        tst.w   2(a1)                   ; a healer with the points casts instead: it heals at once
        bmi.w   hl_c
        move.w  2(a1),d0
        add.w   d0,d0
        movea.l $1b752.l,a2
        move.w  (a2,d0.w),d0
        cmp.b   6(a3),d0
        ble.w   hl_no
hl_c:   lea     ${a_pc:x}.l,a0
        bsr.w   DICE
        beq.w   hl_no
        movem.l (sp)+,d1-d3/a0/a2
        moveq   #1,d0
        rts
hl_no:  movem.l (sp)+,d1-d3/a0/a2
        moveq   #0,d0
        rts
; d3 = HP, a0 = chances by HP -> d0 = 1 with that chance
DICE:   moveq   #0,d1
        move.b  (a0,d3.w),d1
        cmpi.w  #100,d1
        bcc.w   dc_y
        jsr     $6722.l
        andi.l  #$ffff,d0
        divu.w  #100,d0
        swap    d0
        cmp.w   d1,d0
        bcc.w   dc_n
dc_y:   moveq   #1,d0
        rts
dc_n:   moveq   #0,d0
        rts

; a wounded soldier goes back to his commander to be healed ($19EE6): a0 = the soldier -> Z clear = goes
SOLDIER:
        movem.l d0-d3/a0,-(sp)
        moveq   #0,d3
        move.b  3(a0),d3
        cmpi.w  #10,d3
        bcc.w   so_no
        cmpi.b  #1,5(a0)                ; a holding group keeps the post
        beq.w   so_no
        lea     ${a_ps:x}.l,a0
        bsr.w   DICE
        beq.w   so_no
        moveq   #1,d0                   ; movem leaves the flags alone
        movem.l (sp)+,d0-d3/a0
        rts
so_no:  moveq   #0,d0
        movem.l (sp)+,d0-d3/a0
        rts

; a soldier with 3 HP or less does not attack: it stays and treats ($19ED6, d6/d7 = its group and index)
BADLY:  movem.l d0-d4/a0,-(sp)
        move.w  d6,d3
        move.w  d7,d4
        jsr     $b5c8.l
        cmpi.b  #3,3(a0)
        bhi.w   bd_n
        cmpi.b  #1,5(a0)
        beq.w   bd_n
        movem.l (sp)+,d0-d4/a0
        addq.l  #4,sp
        jmp     $19fd4.l                ; stay
bd_n:   movem.l (sp)+,d0-d4/a0
        jsr     $1acf0.l
        beq.w   bd_r
        addq.l  #4,sp
        jmp     $19f00.l
bd_r:   rts

; the attack list from the final tile ($A9EA): whoever stays wounded with nothing done, treats
LAST:   jsr     $1af7c.l
        movem.l d0-d4/a0,-(sp)
        move.w  $ffffb068.l,d1          ; where the unit started this turn
        move.w  $ffffb06a.l,d2
        jsr     $b550.l
        beq.w   la_x                    ; it moved
        cmpi.w  #$ffff,(a1)
        bne.w   la_x                    ; it attacks
        btst    #2,$ffffef25.l
        bne.w   la_x                    ; a spell or a command is set
        btst    #4,2(a0)
        bne.w   la_x
        cmpi.b  #10,3(a0)
        bcc.w   la_x
        move.w  d3,$fffff12a.l
        move.b  $b(a0),$fffff127.l
        move.b  $c(a0),$fffff129.l
        move.w  #$e,$fffff120.l
        bset    #2,$ffffef25.l
la_x:   movem.l (sp)+,d0-d4/a0
        rts

; =================================================== AI-09: the forecast only between two units on the map
FCGUARD:
        movem.l d5-d6,-(sp)             ; replaced instructions of $1B258
        clr.l   $fffff0be.l
        movem.l d0-d4/a0,-(sp)
        jsr     $b550.l
        beq.w   fg_no
        tst.b   3(a0)
        beq.w   fg_no
        movem.l (sp),d0-d4/a0
        move.w  d3,d1
        move.w  d4,d2
        jsr     $b550.l
        beq.w   fg_no
        tst.b   3(a0)
        beq.w   fg_no
        movem.l (sp)+,d0-d4/a0
        jmp     $1b262.l
fg_no:  movem.l (sp)+,d0-d4/a0
        jmp     $1b38a.l

; =================================================== AI-07: targets of spells ($1AB5E)
; the engine calls it to aim; for spells: the nearest hostile commander in range, not yet under a status spell,
; and no status spell at a crowd (3+ hostile units within 2 of him) when there is an attack spell
AIM:    move.l  (sp),d0
        cmpi.l  #$1b7b2,d0
        beq.w   am_6
        cmpi.l  #$1b818,d0
        beq.w   am_4
        cmpi.l  #$1b87e,d0
        beq.w   am_0
        movem.w d3-d7,-(sp)             ; not a spell: the engine's routine
        move.w  $fffff028.l,d1
        jmp     $1ab68.l
am_6:   move.w  6(a1),d5
        move.w  #1,d6
        bra.w   am_go
am_4:   move.w  4(a1),d5
        move.w  #1,d6
        bra.w   am_go
am_0:   move.w  0(a1),d5
        moveq   #0,d6
am_go:  movem.l d3-d7/a0-a3,-(sp)
        move.w  $fffff028.l,d1
        move.w  $fffff02a.l,d2
        jsr     $b550.l
        move.w  d3,$fffff070.l
        move.w  d4,$fffff072.l
        move.w  d3,{AG}
        move.w  d1,{AX}
        move.w  d2,{AY}
        tst.w   d6                      ; a status spell and an attack spell at hand?
        beq.w   am_s
        tst.w   0(a1)
        bmi.w   am_s
        moveq   #2,d6
am_s:   bsr.w   HOSTILES
        move.w  #$7fff,d7               ; best distance
        move.w  #-1,{BTX}
        move.w  #-1,{BTY}
        clr.w   {CI}
        lea     {HL},a2
am_l:   move.w  {CI},d0
        cmp.w   {NHL},d0
        bcc.w   am_e
        cmpi.b  #2,5(a2)
        bne.w   am_n
        moveq   #0,d1
        move.b  (a2),d1
        moveq   #0,d2
        move.b  1(a2),d2
        move.w  {AX},d3
        move.w  {AY},d4
        jsr     $1aa0e.l
        cmp.w   d7,d0
        bcc.w   am_n
        move.w  d0,d4
        move.w  d5,d1
        move.w  d0,d2
        jsr     $1be6e.l
        beq.w   am_n                    ; out of range
        tst.w   d6
        beq.w   am_t
        moveq   #0,d3
        move.b  2(a2),d3
        moveq   #0,d0
        movem.l d4,-(sp)
        moveq   #0,d4
        jsr     $b5c8.l
        movem.l (sp)+,d4
        move.b  2(a0),d0
        andi.w  #$30,d0
        bne.w   am_n                    ; already asleep or confused
        cmpi.w  #2,d6
        bne.w   am_t
        moveq   #0,d1
        move.b  (a2),d1
        moveq   #0,d2
        move.b  1(a2),d2
        moveq   #2,d0
        bsr.w   COUNT
        cmpi.w  #3,d0
        bcc.w   am_n                    ; a crowd: the attack spell is worth more
am_t:   move.w  d4,d7
        moveq   #0,d0
        move.b  (a2),d0
        move.w  d0,{BTX}
        move.b  1(a2),d0
        move.w  d0,{BTY}
am_n:   addq.l  #8,a2
        addq.w  #1,{CI}
        bra.w   am_l
am_e:   move.w  d7,d0
        move.w  {BTX},d1
        move.w  {BTY},d2
        movem.l (sp)+,d3-d7/a0-a3
        rts
''')


def apply(b):
    v = {name: '$%x.l' % (RAM['VARS'][0] + 2 * k) for k, name in enumerate(WORDS)}
    assert 2 * len(WORDS) <= RAM['VARS'][1]
    for name, (a, n) in RAM.items():
        b.reserve_ram(a, n, f'AI {name}')
    v.update({n: '$%x.l' % RAM[n][0] for n in ('INQ', 'DMAP', 'QUE', 'HL')})
    v['SCEN'] = '$%x.l' % SCENARIO
    v['AXL'], v['AYL'] = ('$%x.l' % (RAM['VARS'][0] + 2 * WORDS.index(n) + 1) for n in ('AX', 'AY'))
    a_roles = role_tables(b, b.shared.get('roles', {}))
    a_pc = b.add(bytes(REST_COMMANDER), 'AI-06')
    a_ps = b.add(bytes(REST_SOLDIER), 'AI-06')
    ehp = b.shared['hp_code']['EHP']
    v.update(a_roles=a_roles, a_pc=a_pc, a_ps=a_ps, ehp=ehp, ehpv=b.shared['ehp'])
    L = b.code(source(v, a_roles, a_pc, a_ps, ehp, b.shared['ehp']), 'AI-02..AI-09')
    b.shared['ai'] = dict(L, vars={n: RAM['VARS'][0] + 2 * k for k, n in enumerate(WORDS)},
                          **{n: RAM[n][0] for n in ('DMAP', 'HL')})
    jmp = lambda lab: b'\x4e\xf9' + struct.pack('>I', L[lab])
    jsr = lambda lab: b'\x4e\xb9' + struct.pack('>I', L[lab])
    nop = bytes.fromhex('4e71')
    b.patch(0x19D62, jmp('THINK') + 2 * nop, '48e7fbe033c1fffff02e', 'AI-02')
    b.patch(0x1B6C6, jmp('HEAL'), '0c2b00070003', 'AI-06')
    b.patch(0x19EE6, jsr('SOLDIER'), '0c28000a0003', 'AI-06')
    b.patch(0x19ED6, jsr('BADLY'), '61000e186624', 'AI-06')
    b.patch(0xA9EA, jsr('LAST'), '4eb90001af7c', 'AI-06')
    b.patch(0x1B76E, bytes.fromhex('0c430008'), '0c430006', 'AI-07')
    b.patch(0x1AB5E, jmp('AIM'), '48a71f003238', 'AI-07')
    b.patch(0x1B258, jmp('FCGUARD') + 2 * nop, '48e7060042b9fffff0be', 'AI-09')
    b.patch(0x147A6, bytes.fromhex('7fff'), '004a', 'AI-01')
    b.patch(0x14494, bytes.fromhex('7fff'), '0044', 'AI-01')
