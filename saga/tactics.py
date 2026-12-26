"""Tactical AI for Warsong Saga: roles from the story, teamwork, reachability, approach by path, rest when idle,
good ground.

The engine picks a target for every AI commander with two routines ($1AAE8 by path, $1AB5E by distance, also used
to aim attack spells): the nearest hostile commander. They are replaced by one tactician (TCORE):

* roles per group, from the scenario spec (`roles`, keyed by character; one entry per group showing it):
  'defend' r   hold the home tile; fight what comes within r of it or within 3 of the defender or its soldiers;
               with nothing to fight, go back home
  'escort'     (default for AI allies) fight what threatens the player's hero (14 tiles) or comes within 4 of
               itself; with nothing to fight, stay within 3 tiles of the hero
  'follow' r   ('vip') stay within r (2) tiles of the hero on the side away from the enemy, hit only a neighbour
  'goto' (x,y),r   walk to (x,y), ignore the enemy on the way; within r of it fight like 'attack'
  'hold'       defend the post (engine AI mode 1); when healthy and not adjacent to enemies, take better
               nearby ground without approaching enemies or wandering more than 2 tiles from the post;
               at HP <= 5, treat before attacking; at 6-7 HP, treat if an enemy is adjacent.
               Tiberon and Sabra may also finish a nearby weak enemy when combat prediction is favorable;
               ('hold', r) with r > 0: once no enemy is within 6 of the post, a healthy holder leaves it to
               help a friendly commander attacked within r of it (acts as 'defend' r until back at the post)
               ('hold', r, char): help only that character (p9: S1 Calais -> the King)
  'attack'     default for enemies; an enemy whose death wins the battle defends his post (boss_posts)
  a commander without soldiers at HP <= 5 retreats and rests when safe, except when holding or going to a goal
* score of a target = 8 * effective distance + 3 * hp - 10 * friends near it (at most 2): the effective distance is
  the path cost to a free tile next to it (the unit's reach map, like the original $1AAE8), +4 when it cannot be
  reached this turn, Manhattan + 12 when no free neighbour is known, +30 more when every neighbour is taken.
  An adjacent commander target gets a bounded adjustment from the trained melee-exchange evaluator.
  Attack, defend and escort roles also consider hostile soldiers within 6 tiles, respecting their role boundaries.
* spells ($1B7AE/$1B814/$1B87A): only targets in the spell's range; a status spell (sleep/confusion) gives way to the
  attack spell when that would catch 3+ enemy units or finish a beaten commander
* approach ($1B5C0, the straight one-axis walk): a breadth-first distance map from the goal (whole map, terrain the
  unit can enter, cached per goal/class/turn) and the free reachable tile with the smallest distance; the path is
  built by the engine ($1A490)
* rest: an idle commander (no usable movement or target, no adjacent enemy) with HP < 10 or 30% of his
  soldiers' HP lost treats ($1A0B4/$1A0C6 without soldiers, $1A2F0 mode 0, $1A3C8 mode 5). A wounded commander
  with neither movement nor attack can treat even with an adjacent enemy.
* good ground ($1AF7C, AI moves only): the destination may be swapped for a neighbour with better terrain defence
  that is reachable this turn, free, not a step back and keeps the same contact with the enemy; the path is rebuilt
  to it ($1A490) so the unit really ends there. A stronger starting tile is kept when the same target is adjacent.
* p7, after $1AF7C: a hurt commander (HP <= 8) who only walks, not next to an enemy, stays and treats (MOVEQ);
  one who stays and does nothing treats at HP < 10 (STAYQ); a lone goto walker attacks only from his tile (GOTOQ)
"""
import os
import re
import struct
from asm68k import assemble
from tactical_weights import B1, B2, W1, W2

R_ATTACK, R_DEFEND, R_ESCORT, R_FOLLOW, R_GOTO, R_HOLD, R_RETREAT = range(7)
WDEF = (8, 10, 16, 5, 0)    # release weights: damage, my loss, risk, danger HP, finishing bonus (p7)
ROLE = {'attack': R_ATTACK, 'defend': R_DEFEND, 'escort': R_ESCORT, 'follow': R_FOLLOW, 'vip': R_FOLLOW,
        'goto': R_GOTO, 'hold': R_HOLD}
V = 0xFF7E80          # scratch RAM: $FF6400-$FF7FFF is never used by the game ($FF0F00-$FF0F4F is the debug trap's)
NAMES = ('AG AI AX AY ROL RAD HX HY GX GY GOK BEST BX BY CX CY CHP PR DST ADJ CTX SPL MOV PTF AMD APG ATX ATY ATOL '
         'CDM NTR THP MHP SPA SPS AFAC GLX GLY AMODE TOL BTX BTY BESTS AKEY CREC CREC2 NH TMP AMP BHP BW1 BH1 TTX TTY TTD GHP TSLOT '
         'ACR ACR2 CFL EX EY').split()
SYM = {n: V + 2 * k for k, n in enumerate(NAMES)}
assert SYM['CREC'] % 2 == 0 and V + 2 * len(NAMES) <= 0xFF7F00
SYM['SLIST'] = 0xFF7F00       # 16 x (x, y) soldiers of the actor
SYM['HLIST'] = 0xFF7F40       # 16 x (x, y) hostile commanders
# breadth-first distance map: RAM $FF6400-$FF7FFF is never used by the game (scanned in battles of 12 scenarios)
SYM['DMAP'] = 0xFF6500        # 64 x 64 bytes
SYM['QUE'] = 0xFF7500         # 1024 words, circular
SYM['PASS'] = 0xFF7D00        # 128 bytes: tile id enterable by the class
SYM['BKEY'] = 0xFF7D80        # goal x, goal y, class record (long), scenario, turn, valid mark
SYM['NNIN'] = 0xFF7E00        # ten words of fixed-point melee model inputs
SYM['HLPF'] = 0xFF7F80        # 16 bytes: a holding group leaves its post to help (or is on its way back)
SYM['NOMV'] = 0xFF7FA0        # p9: the AI unit being decided stays on its tile (no move list)
SYM.update(HMX=0xFF7FA2, HMY=0xFF7FA4, HAW=0xFF7FA6, HBD=0xFF7FA8, HCH=0xFF7FAA)   # p9 HELPQ scratch
SYM['HLPX'] = 0xFF7FB0        # p9: 16 + 16 bytes: the tile of the friend a holder helps
SYM['HLPY'] = 0xFF7FC0
# move evaluation (TEVAL): enemies near the target with forecasts, who threatens which tile next turn
SYM['EL'] = 0xFF6400          # 4 x 16 bytes: x, y, hp, hp after, my hp after, value, commander, -
SYM['HT'] = 0xFF6440          # 48 x 4 bytes: x, y, reach next turn, weight
SYM.update(EMH=0xFF7D90, NEL=0xFF7D92, NHT=0xFF7D94, BSC=0xFF7D96, BES=0xFF7D98, TKX=0xFF7D9A, TKY=0xFF7D9C,
           SSC=0xFF7D9E, TEK=0xFF7DA0, TMA=0xFF7DA2, TBX=0xFF7DA4, TBY=0xFF7DA6,
           WDV=0xFF7DA8, WLV=0xFF7DAA, WTV=0xFF7DAC, DHPV=0xFF7DAE, KBV=0xFF7DB0)   # p7 weights of the actor's side
AG, AI = SYM['AG'], SYM['AI']


def asm(src):
    """@NAME -> absolute address of a scratch variable (EHP0..4 / EHPV: content.py, set in apply)"""
    return re.sub(r'@(\w+)(\+1)?', lambda m: '$%x.l' % (SYM[m.group(1)] + (1 if m.group(2) else 0)), src)


def parse_role(r):
    if isinstance(r, str): r = (r,)
    name = r[0]
    if name == 'goto':
        (x, y), rad = r[1], (r[2] if len(r) > 2 else 0)
        return R_GOTO, rad, (x, y)
    rad = r[1] if len(r) > 1 else (2 if ROLE[name] == R_FOLLOW else 0)
    if name == 'hold' and len(r) > 2:      # ('hold', r, char): help only that character's commander
        rad += 256 * (r[2] + 1)
    return ROLE[name], rad, None


BOSS_POST = 5            # radius of the post of a boss without a role
BOSS_ROAMS = {3, 15}     # S3 Malvese storms the church, S15 the dragon comes for the heroes


def boss_posts(spec):
    """2026-12-26 (the user: bosses who should stand and guard run into the attack): every enemy commander whose
    death wins the battle keeps his post, unless the scenario gives him another role"""
    if spec['n'] in BOSS_ROAMS: return {}
    enemies = list(spec['enemies']) + [u for g in spec.get('reinf', {}).values() for u in g]
    own = {u[0] for u in enemies if u[0] >= 10 or u in spec['enemies']}
    return {c[1]: ('defend', BOSS_POST) for c, acts in spec.get('events', [])
            if c[0] == 'dead' and c[1] in own and any(a[0] in ('win', 'reinf') and (a[0] == 'win' or a[1] == 'chaos') for a in acts)}


def tables(b):
    """per scenario: (key, role, radius, home x, home y) words, -1 terminated.
    key = char + 256 * rank among the earlier groups of its side with that char + $4000 on the enemy side"""
    ptrs = []
    for info in sorted(b.SCEN_INFO, key=lambda i: i['n']):
        spec, d = info['spec'], b''
        roles = {**boss_posts(spec), **spec.get('roles', {})}
        allies = [(u[0], u[4], u[5], 0) for u in info['allies']]
        enemies = [(u[0], u[4], u[5], 0) for u in info['enemies']]
        for _, grp, raw in info.get('rgroups', []):
            for rec, u in zip(grp, raw):
                (enemies if u[0] >= 15 else allies).append((rec[0], rec[4], rec[5], u[7] if len(u) > 7 else 0))
        found = set()
        for sidebit, units in ((0, allies), (0x4000, enemies)):
            ranks = {}
            for ch, x, y, fl in units:
                j = ranks.get(ch, 0); ranks[ch] = j + 1
                if ch in roles:
                    role, rad, goal = parse_role(roles[ch]); found.add(ch)
                    hx, hy = goal or (x, y)
                elif fl == 1:          # a reinforcement ordered to hold (S4 Herald on the tower)
                    role, rad, hx, hy = R_HOLD, 0, x, y
                else: continue
                d += struct.pack('>5h', ch + 256 * j + sidebit, role, rad, hx, hy)
        assert found == set(roles), (info['n'], set(roles) - found)
        if os.environ.get('SAGA_AUTOGOAL'):
            # test builds only (saga/realrun.py lets the AI play the player's side): a hero who must reach a place
            # to win walks there (role goto, radius 0); the player's groups are side 0 like the allies
            for cond, acts in spec.get('events', []):
                if not any(a[0] == 'win' for a in acts): continue
                if cond[0] == 'rect': ch, gx, gy = 0, (cond[1] + cond[3]) // 2, (cond[2] + cond[4]) // 2
                elif cond[0] == 'charrect': ch, gx, gy = cond[1], (cond[2] + cond[4]) // 2, (cond[3] + cond[5]) // 2
                else: continue
                if ch < 10 and ch not in roles:
                    d += struct.pack('>5h', ch, R_GOTO, 0, gx, gy)
        ptrs.append(b.rom.add(d + b'\xff\xff'))
    while len(ptrs) < 40: ptrs.append(ptrs[-1])
    return b.rom.add(b''.join(p.to_bytes(4, 'big') for p in ptrs))


def logrec(tag, words):
    """test builds: one 16-byte record into the ring at $FF0A00 (read by out/review tools/observe.py)"""
    s = ['        movem.l d0/a0,-(sp)', '        move.w  $ff0a00.l,d0', '        addq.w  #1,$ff0a00.l',
         '        andi.w  #63,d0', '        lsl.w   #4,d0', '        lea     $ff0a10.l,a0', '        adda.w  d0,a0']
    s += [f'        move.w  {tag},(a0)+'] + [f'        move.{w[0]}  {w[1:]},(a0)+' for w in words]
    s += ['        movem.l (sp)+,d0/a0', '        rts']
    return '\n'.join(s) + '\n'


LOGSRC = ('LOGT:   movem.l d0,-(sp)\n        move.w  @ROL,d0\n        addi.w  #$10,d0\n        move.w  d0,@TMP\n'
          '        movem.l (sp)+,d0\n        bra.w   LOGT2\n'
          'LOGT2:' + logrec('@TMP', ['w@AG', 'w@AI', 'w@AX', 'w@AY', 'w@BX', 'w@BY', 'w@BEST'])[5:] +
          'LOGP:' + logrec('#2', ['w@AG', 'w@AI', 'w$fffff028.l', 'w$fffff02a.l', 'w@CX', 'w@CY', 'b@BX+1', 'b@BY+1'])[4:] +
          'LOGN:' + logrec('#3', ['wd3', 'wd4', 'wd1', 'wd2'])[4:] +
          'LOGE:' + logrec('#5', ['w$fffff028.l', 'w$fffff02a.l', 'w@NOMV', 'w(a1)', 'w2(a1)', 'w$ffffef24.l', 'w$fffff120.l'])[4:] +
          'LOGD:' + logrec('#6', ['w$fffff028.l', 'w$fffff02a.l', 'w(a1)', 'w2(a1)', 'w4(a1)', 'w6(a1)', 'w8(a1)'])[4:] +
          'LOGA:   movem.l d0,-(sp)\n        move.w  @AMODE,d0\n        lsl.w   #8,d0\n        addq.w  #4,d0\n'
          '        move.w  d0,@TMP\n        movem.l (sp)+,d0\n        bra.w   LOGA2\n'
          'LOGA2:' + logrec('@TMP', ['w@AKEY', 'w@AX', 'w@AY', 'w@GLX', 'w@GLY', 'b@BTX+1', 'b@BTY+1', 'w@MOV'])[5:])


def nb4(lab, cx, cy):
    """d1,d2 = neighbour d7 (0 right, 1 left, 2 down, 3 up) of the tile at cx,cy"""
    return f'''{lab}:  move.w  {cx},d1
        move.w  {cy},d2
        cmpi.w  #0,d7
        bne.w   {lab}1
        addq.w  #1,d1
{lab}1: cmpi.w  #1,d7
        bne.w   {lab}2
        subq.w  #1,d1
{lab}2: cmpi.w  #2,d7
        bne.w   {lab}3
        addq.w  #1,d2
{lab}3: cmpi.w  #3,d7
        bne.w   {lab}4
        subq.w  #1,d2
{lab}4:
'''


def apply(b):
    SYM.update({f'EHP{k}': v for k, v in b.EHP.items()}, EHPV=b.EHPV, EHR0=b.EHR0)   # 2026-12-17: scaled HP of bosses; EHR0 = raw scaling (nothing-to-do rules)
    r = b.rom
    import os
    a_tab = tables(b)
    a_mp = r.u32(0x1B752)            # spell MP table (repointed by gear.py)
    weights = b''.join(struct.pack('>12h', bias, *row, out) for row, bias, out in zip(W1, B1, W2))
    a_nn = r.add(weights)
    CNT = ''
    if os.environ.get('SAGA_TPOSCOUNT'):     # test builds: count good-ground decisions and swaps
        CNT = '        addq.w  #1,$ff0ff0.l\n        cmp.w   @CX,d1\n        bne.w   tp_cc\n        cmp.w   @CY,d2\n' \
              '        beq.w   tp_cd\ntp_cc:  addq.w  #1,$ff0ff2.l\ntp_cd:\n'
    CNT2 = ('   addq.w  #1,$ff0ff4.l' + chr(10)) if CNT else ''          # idle mode-0 commanders, rests
    CNT3 = ('   addq.w  #1,$ff0ff6.l' + chr(10)) if CNT else ''
    LOG = os.environ.get('SAGA_AILOG')       # test builds: ring of decisions at $FF0A00 (out/review/ai tools)
    LG = lambda lab: ('        bsr.w   ' + lab + '\n') if LOG else ''
    HLOG = ('        movem.l d1-d4,-(sp)\n        moveq   #0,d3\n        move.b  9(a0),d3\n        moveq   #0,d4\n'
            '        moveq   #0,d1\n        move.b  $b(a0),d1\n        moveq   #0,d2\n        move.b  $c(a0),d2\n'
            '        bsr.w   LOGN\n        movem.l (sp)+,d1-d4\n') if LOG else ''   # test builds: log every Treat
    # move/target weights (p7): damage, my loss, risk (TEVAL), HP at or below which an approach avoids enemy reach
    # (APPR danger map), bonus for a commander target at HP <= 3 (TCORE: finish him, two hit one).
    # SAGA_TEW = every side; SAGA_TEWE = the enemy side only (test builds for weight tuning, out/review/tune)
    wpar = lambda v: (tuple(int(x) for x in v.split(',')) + WDEF[len(v.split(',')):])[:5]
    WA = wpar(os.environ.get('SAGA_TEW', ','.join(map(str, WDEF))))
    WE = wpar(os.environ['SAGA_TEWE']) if os.environ.get('SAGA_TEWE') else WA
    a_w = r.add(struct.pack('>5h', *WA) + struct.pack('>5h', *WE))
    TEV = '' if os.environ.get('SAGA_NOTEVAL') else '''        bsr.w   TEVAL                   ; the best attack tile by forecast and risk
        tst.w   d0
        beq.w   tp_te0
        move.w  @BX,d1
        move.w  @BY,d2
        cmp.w   $fffff028.l,d1
        bne.w   tp_te1
        cmp.w   $fffff02a.l,d2
        bne.w   tp_te1
        move.l  #$ffffffff,-2(a2)       ; best from where it stands
        movea.l a2,a1
        bra.w   tp_lg
tp_te1: move.w  @CX,d1
        move.w  @CY,d2
        cmp.w   @BX,d1
        bne.w   tp_sw
        cmp.w   @BY,d2
        bne.w   tp_sw
        bra.w   tp_lg
tp_te0: move.w  @CX,d1
        move.w  @CY,d2
'''
    a = r.alloc(0x3000)
    src = f'''
; ============================================================ role of group d3 -> ROL, RAD, HX, HY
ROLEOF: movem.l d0-d7/a0-a2,-(sp)
        move.w  d3,d7
        moveq   #0,d4
        jsr     $b5c8.l
        moveq   #0,d0
        move.b  1(a0),d0
        moveq   #0,d1                   ; + 256 * number of earlier groups of this side with this character
        move.w  d7,d2
        andi.w  #8,d2
ro_k:   cmp.w   d7,d2
        bcc.w   ro_k2
        move.w  d2,d6
        lsl.w   #2,d6
        lea     $ff30da.l,a2
        cmp.w   (a2,d6.w),d0
        bne.w   ro_k1
        addi.w  #256,d1
ro_k1:  addq.w  #1,d2
        bra.w   ro_k
ro_k2:  add.w   d1,d0
        move.w  #{R_ESCORT},@ROL
        cmpi.w  #8,d7
        bcs.w   ro_0
        ori.w   #$4000,d0
        move.w  #{R_ATTACK},@ROL
ro_0:   clr.w   @RAD
        clr.w   @HCH
        clr.w   @HX
        clr.w   @HY
        lea     ${a_tab:x}.l,a1
        move.w  $ffffaeac.l,d5
        lsl.w   #2,d5
        movea.l (a1,d5.w),a1
ro_l:   move.w  (a1),d5
        bmi.w   ro_x
        cmp.w   d5,d0
        beq.w   ro_f
        adda.w  #10,a1
        bra.w   ro_l
ro_f:   move.w  2(a1),@ROL
        move.w  4(a1),@RAD
        moveq   #0,d5
        move.b  @RAD,d5
        move.w  d5,@HCH                 ; p9: whom a holder helps (char + 1, 0 = anybody)
        clr.b   @RAD
        move.w  6(a1),@HX
        move.w  8(a1),@HY
        cmpi.w  #{R_HOLD},@ROL
        bne.w   ro_x
        lea     @HLPF,a1
        tst.b   (a1,d7.w)
        beq.w   ro_x
        move.w  #{R_DEFEND},@ROL        ; helping: fight near the post (its radius), then walk back to it
        cmpi.b  #2,(a1,d7.w)
        bne.w   ro_x
        move.w  #4,@RAD                 ; p9: helping a friend: he is the centre
        lea     @HLPX,a1
        moveq   #0,d0
        move.b  (a1,d7.w),d0
        move.w  d0,@HX
        lea     @HLPY,a1
        move.b  (a1,d7.w),d0
        move.w  d0,@HY
ro_x:   movem.l (sp)+,d0-d7/a0-a2
        rts
; ============================================================ engine AI mode of a commander ($1A0E4): a0, d3 = group
MODE:   movem.l d1-d7/a0-a2,-(sp)
        tst.w   d4
        bne.w   md_r
        bsr.w   HELPQ                   ; the commander decides for his group
md_r:   bsr.w   ROLEOF
        moveq   #0,d0
        move.b  5(a0),d0
        cmpi.w  #{R_HOLD},@ROL
        bne.w   md_h
        moveq   #1,d0
        move.b  d0,5(a0)                ; soldiers read it from their commander
        bra.w   md_x
md_h:   lea     @HLPF,a1
        tst.b   (a1,d3.w)
        beq.w   md_x
        moveq   #0,d0                   ; helping: a normal commander, soldiers follow him
        tst.w   d4
        beq.w   md_s
        moveq   #2,d0
md_s:   move.b  d0,5(a0)
md_x:   movem.l (sp)+,d1-d7/a0-a2
        rts
; ============================================================ hostile to the actor's faction (@AFAC)? d0 = faction -> d0
HOSTF:  cmpi.w  #1,@AFAC
        bhi.w   hf_e
        cmpi.w  #1,d0
        bhi.w   hf_y
        bra.w   hf_n
hf_e:   cmp.w   @AFAC,d0
        bne.w   hf_y
hf_n:   moveq   #0,d0
        rts
hf_y:   moveq   #1,d0
        rts
; ============================================================ hostile commanders -> HLIST/NH; d0 = nearest to AX,AY
HLISTB: movem.l d1-d7/a0-a2,-(sp)
        lea     @HLIST,a1
        lea     $ff5e7c.l,a2
        clr.w   @NH
        move.w  #$7fff,d6
        moveq   #15,d7
hb_l:   move.w  d7,d3
        moveq   #0,d4
        jsr     $b5c8.l
        beq.w   hb_n
        move.w  d7,d0
        add.w   d0,d0
        move.w  (a2,d0.w),d0
        bsr.w   HOSTF
        tst.w   d0
        beq.w   hb_n
        moveq   #0,d1
        moveq   #0,d2
        move.b  $b(a0),d1
        move.b  $c(a0),d2
        move.w  d1,(a1)+
        move.w  d2,(a1)+
        addq.w  #1,@NH
        move.w  @AX,d3
        move.w  @AY,d4
        jsr     $1aa0e.l
        cmp.w   d6,d0
        bcc.w   hb_n
        move.w  d0,d6
hb_n:   dbra    d7,hb_l
        move.w  d6,d0
        movem.l (sp)+,d1-d7/a0-a2
        rts
; distance from d1,d2 to the nearest commander in HLIST (at most 15) -> d0
HMIN:   movem.l d1-d6/a0,-(sp)
        moveq   #15,d6
        lea     @HLIST,a0
        move.w  @NH,d5
        bra.w   hm_c
hm_l:   move.w  (a0)+,d3
        move.w  (a0)+,d4
        jsr     $1aa0e.l
        cmp.w   d6,d0
        bcc.w   hm_c
        move.w  d0,d6
hm_c:   dbra    d5,hm_l
        move.w  d6,d0
        movem.l (sp)+,d1-d6/a0
        rts
; ============================================================ the tactician: d1,d2 = target (or -1), d0 = distance
TCORE:  movem.l d3-d7/a0-a4,-(sp)
        move.w  $fffff028.l,d1
        move.w  $fffff02a.l,d2
        move.w  d1,@AX
        move.w  d2,@AY
        jsr     $b550.l
        move.w  d3,@AG
        move.w  d4,@AI
        move.w  d3,d0
        bsr.w   WSET
        moveq   #0,d0
        move.b  3(a0),d0
        move.w  d0,@MHP
        move.b  6(a0),d0
        move.w  d0,@AMP
        moveq   #0,d1
        move.b  0(a0),d1
        jsr     $b61e.l
        move.w  $a(a0),@MOV
        move.l  a0,@ACR
        move.w  @AG,d3
        bsr.w   ROLEOF
        lea     $ff5e7c.l,a0
        move.w  @AG,d0
        add.w   d0,d0
        move.w  (a0,d0.w),@AFAC
        clr.w   @GOK                    ; the player's hero: group 0 commander
        moveq   #0,d3
        moveq   #0,d4
        jsr     $b5c8.l
        beq.w   tc_g
        moveq   #0,d0
        move.b  $b(a0),d0
        move.w  d0,@GX
        move.b  $c(a0),d0
        move.w  d0,@GY
        moveq   #0,d0
        jsr     @EHP0
        move.w  @EHPV,d0
        move.w  d0,@GHP
        move.w  #1,@GOK
tc_g:   clr.w   @NTR                    ; the actor's soldiers
        clr.w   @THP
        lea     @SLIST,a1
        moveq   #1,d5
tc_s:   move.w  @AG,d3
        move.w  d5,d4
        jsr     $b5c8.l
        beq.w   tc_sn
        moveq   #0,d0
        move.b  $b(a0),d0
        move.w  d0,(a1)+
        move.b  $c(a0),d0
        move.w  d0,(a1)+
        move.b  3(a0),d0
        add.w   d0,@THP
        addq.w  #1,@NTR
tc_sn:  addq.w  #1,d5
        cmpi.w  #16,d5
        bcs.w   tc_s
        cmpi.w  #{R_GOTO},@ROL          ; arrived: fight like an attacker
        bne.w   tc_d1
        move.w  @AX,d1
        move.w  @AY,d2
        move.w  @HX,d3
        move.w  @HY,d4
        jsr     $1aa0e.l
        cmp.w   @RAD,d0
        bhi.w   tc_c
        move.w  #{R_ATTACK},@ROL
        bra.w   tc_c
tc_d1:  cmpi.w  #{R_HOLD},@ROL          ; a beaten commander without soldiers retreats
        beq.w   tc_c
        cmpi.w  #{R_GOTO},@ROL
        beq.w   tc_c
        tst.w   @NTR
        bne.w   tc_c
        cmpi.w  #5,@MHP
        bhi.w   tc_c
        move.w  #{R_RETREAT},@ROL
tc_c:   move.w  #$7fff,@BEST
        move.w  #$ffff,@BX
        move.w  #$ffff,@BY
        moveq   #15,d7
tc_cl:  move.w  d7,d3
        moveq   #0,d4
        jsr     $b5c8.l
        beq.w   tc_cn
        move.w  @AG,d5
        move.w  @AI,d6
        jsr     $1a914.l
        bne.w   tc_cn                   ; a friend
        move.w  d7,d3
        moveq   #0,d4
        jsr     $b5c8.l
        moveq   #0,d0
        move.b  $b(a0),d0
        move.w  d0,@CX
        move.b  $c(a0),d0
        move.w  d0,@CY
        jsr     @EHP0
        move.w  @EHPV,d0
        move.w  d0,@CHP
        move.b  2(a0),d0
        move.w  d0,@CFL
        move.w  @CX,d1
        move.w  @CY,d2
        move.w  @AX,d3
        move.w  @AY,d4
        jsr     $1aa0e.l
        move.w  d0,@CDM
        cmpi.w  #2,@CTX
        beq.w   tc_spl                  ; spells: any target in the spell's range
        move.w  @ROL,d0
        cmpi.w  #{R_ATTACK},d0
        beq.w   tc_e
        cmpi.w  #{R_DEFEND},d0
        beq.w   tc_fd
        cmpi.w  #{R_ESCORT},d0
        beq.w   tc_fe
        cmpi.w  #{R_FOLLOW},d0
        beq.w   tc_f1
        cmpi.w  #{R_HOLD},d0
        beq.w   tc_h1
        bne.w   tc_cn                   ; goto / retreat: no fighting on the way
tc_h1:  cmpi.w  #1,@CDM                 ; hold: only a neighbour
        bhi.w   tc_cn
        bra.w   tc_e
tc_f1:  cmpi.w  #1,@CDM                 ; follow / hold: only a neighbour
        bhi.w   tc_cn
        bra.w   tc_e
tc_fd:  move.w  @CX,d1                  ; defend: near home, or near the defender or his soldiers
        move.w  @CY,d2
        move.w  @HX,d3
        move.w  @HY,d4
        jsr     $1aa0e.l
        cmp.w   @RAD,d0
        bls.w   tc_e
        bsr.w   HLPQ2
        tst.w   d0
        beq.w   tc_fd2
        cmpi.w  #1,@CDM                 ; p9: helping a friend: besides his attackers only a neighbour
        bls.w   tc_e
        bra.w   tc_cn
tc_fd2: bsr.w   NEARG
        tst.w   d0
        bne.w   tc_e
        bra.w   tc_cn
tc_fe:  cmpi.w  #4,@CDM                 ; escort: self-defence, or what threatens the hero
        bls.w   tc_e
        tst.w   @GOK
        beq.w   tc_e
        move.w  @CX,d1
        move.w  @CY,d2
        move.w  @GX,d3
        move.w  @GY,d4
        jsr     $1aa0e.l
        cmpi.w  #14,d0
        bhi.w   tc_cn
        bra.w   tc_e
tc_spl: cmpi.w  #{R_GOTO},@ROL          ; on the way to the goal: no casting either
        beq.w   tc_cn
        bsr.w   HLPQ2
        tst.w   d0
        beq.w   tc_sp0
        move.w  @CX,d1                  ; p9: helping a friend: only spells on his attackers
        move.w  @CY,d2
        move.w  @HX,d3
        move.w  @HY,d4
        jsr     $1aa0e.l
        cmp.w   @RAD,d0
        bhi.w   tc_cn
tc_sp0:
        tst.w   @SPS
        beq.w   tc_sp1
        move.w  @CFL,d0
        andi.w  #$30,d0
        bne.w   tc_cn                   ; already asleep or confused: the status would be wasted
tc_sp1: move.w  @SPL,d1
        move.w  @CDM,d2
        jsr     $1be6e.l
        beq.w   tc_cn
        move.w  @CDM,d6
        bra.w   tc_sc
tc_e:   bsr.w   EDIST
tc_sc:  lsl.w   #3,d6                   ; score = 8 * distance + 3 * hp - 10 * friends around it (at most 2)
        move.w  @CHP,d0
        add.w   d0,d6
        add.w   d0,d6
        add.w   d0,d6
        cmpi.w  #3,d0
        bhi.w   tc_kb
        sub.w   @KBV,d6                 ; p7: a beaten commander - finish him
tc_kb:  cmpi.w  #{R_ESCORT},@ROL        ; escorts: what threatens the hero first
        bne.w   tc_p
        tst.w   @GOK
        beq.w   tc_p
        move.w  @CX,d1
        move.w  @CY,d2
        move.w  @GX,d3
        move.w  @GY,d4
        jsr     $1aa0e.l
        cmpi.w  #6,d0
        bhi.w   tc_p
        subi.w  #20,d6
        cmpi.w  #5,@GHP
        bhi.w   tc_p
        subi.w  #24,d6                  ; an injured hero needs cover more urgently
tc_p:   clr.w   @PR
        moveq   #15,d5
tc_fl:  movem.l d5-d6,-(sp)
        move.w  d5,d3
        moveq   #0,d4
        cmp.w   @AG,d3
        beq.w   tc_fn
        jsr     $b5c8.l
        beq.w   tc_fn
        movea.l a0,a2
        move.w  @AG,d5
        move.w  @AI,d6
        jsr     $1a914.l
        beq.w   tc_fn                   ; not a friend
        moveq   #0,d1
        moveq   #0,d2
        move.b  $b(a2),d1
        move.b  $c(a2),d2
        move.w  @CX,d3
        move.w  @CY,d4
        jsr     $1aa0e.l
        cmpi.w  #6,d0
        bhi.w   tc_fn
        addq.w  #1,@PR
tc_fn:  movem.l (sp)+,d5-d6
        dbra    d5,tc_fl
        move.w  @PR,d0
        cmpi.w  #2,d0
        bls.w   tc_p2
        moveq   #2,d0
tc_p2:  mulu.w  #10,d0
        sub.w   d0,d6
        cmpi.w  #2,@CTX
        beq.w   tc_nn_done
        cmpi.w  #1,@CDM
        bne.w   tc_nn_done
        bsr.w   NNSCORE
        add.w   d0,d6
tc_nn_done:
        cmp.w   @BEST,d6
        bge.w   tc_cn
        move.w  d6,@BEST
        move.w  @CX,@BX
        move.w  @CY,@BY
        move.w  @CHP,@BHP
tc_cn:  dbra    d7,tc_cl
        bsr.w   TROOPQ
        clr.w   @PTF
        move.w  @BX,d1
        move.w  @BY,d2
        tst.w   d1
        bmi.w   tc_pt
        move.w  @AX,d3
        move.w  @AY,d4
        jsr     $1aa0e.l
        cmpi.w  #2,@CTX
        bne.w   tc_x
        movem.l d0-d2,-(sp)
        bsr.w   STATQ
        movem.l (sp)+,d0-d2
        tst.w   d7
        beq.w   tc_x
        bra.w   tc_none
tc_pt:  cmpi.w  #2,@CTX
        beq.w   tc_none
        bsr.w   POINT                   ; no enemy to fight: a tile to go to (home, the hero, the goal, away)
        tst.w   d1
        bmi.w   tc_none
        move.w  #1,@PTF
        move.w  d1,@BX
        move.w  d2,@BY
        move.w  #-1,@BEST
        move.w  @AG,d0
        lsl.w   #4,d0
        add.w   @AI,d0
        addq.w  #1,d0
        move.w  d0,@APG
        move.w  d1,@ATX
        move.w  d2,@ATY
        tst.w   @CTX
        beq.w   tc_none                 ; TA: no unit -> the engine asks TB and walks there ($1B5C0 = APPR)
        move.w  @AX,d3
        move.w  @AY,d4
        jsr     $1aa0e.l
        bra.w   tc_x
tc_none: move.w #$ffff,d1
        move.w  #$ffff,d2
        moveq   #$7f,d0
tc_x:   {LG('LOGT')}        movem.l (sp)+,d3-d7/a0-a4
        rts
; ============================================================ p7: weights of the side of group d0 -> WDV..KBV
WSET:   movem.l d0/a0-a1,-(sp)
        lea     ${a_w:x}.l,a0
        lea     $ff5e7c.l,a1
        add.w   d0,d0
        cmpi.w  #2,(a1,d0.w)
        bcs.w   ws_a
        adda.w  #10,a0                  ; the enemy side
ws_a:   move.w  (a0)+,@WDV
        move.w  (a0)+,@WLV
        move.w  (a0)+,@WTV
        move.w  (a0)+,@DHPV
        move.w  (a0)+,@KBV
        movem.l (sp)+,d0/a0-a1
        rts
; Nearby hostile soldiers are valid targets too; keep the same role boundaries.
TROOPQ: movem.l d0-d7/a0-a2,-(sp)
        cmpi.w  #2,@CTX
        beq.w   ct_x
        cmpi.w  #{R_ATTACK},@ROL
        beq.w   ct_scan
        cmpi.w  #{R_DEFEND},@ROL
        beq.w   ct_scan
        cmpi.w  #{R_ESCORT},@ROL
        bne.w   ct_x
ct_scan:
        moveq   #15,d7
ct_g:   moveq   #1,d4
ct_s:   move.w  d7,d3
        jsr     $b5c8.l
        beq.w   ct_next
        move.w  @AG,d5
        move.w  @AI,d6
        jsr     $1a914.l
        bne.w   ct_next
        move.w  d4,@TSLOT
        moveq   #0,d0
        move.b  $b(a0),d0
        move.w  d0,@CX
        move.b  $c(a0),d0
        move.w  d0,@CY
        jsr     @EHP0
        move.w  @EHPV,d0
        move.w  d0,@CHP
        move.w  @CX,d1
        move.w  @CY,d2
        move.w  @AX,d3
        move.w  @AY,d4
        jsr     $1aa0e.l
        move.w  d0,@CDM
        cmpi.w  #6,d0
        bhi.w   ct_restore
        cmpi.w  #{R_DEFEND},@ROL
        bne.w   ct_escort
        move.w  @HX,d3
        move.w  @HY,d4
        jsr     $1aa0e.l
        cmp.w   @RAD,d0
        bls.w   ct_score
        bsr.w   NEARG
        tst.w   d0
        beq.w   ct_restore
        bra.w   ct_score
ct_escort:
        cmpi.w  #{R_ESCORT},@ROL
        bne.w   ct_score
        cmpi.w  #4,@CDM
        bls.w   ct_score
        tst.w   @GOK
        beq.w   ct_score
        move.w  @GX,d3
        move.w  @GY,d4
        jsr     $1aa0e.l
        cmpi.w  #14,d0
        bhi.w   ct_restore
ct_score:
        bsr.w   EDIST
        lsl.w   #3,d6
        move.w  @CHP,d0
        add.w   d0,d6
        add.w   d0,d6
        add.w   d0,d6
        cmp.w   @BEST,d6
        bge.w   ct_restore
        move.w  d6,@BEST
        move.w  @CX,@BX
        move.w  @CY,@BY
        move.w  @CHP,@BHP
ct_restore:
        move.w  @TSLOT,d4
ct_next:
        addq.w  #1,d4
        cmpi.w  #16,d4
        bcs.w   ct_s
        dbra    d7,ct_g
ct_x:   movem.l (sp)+,d0-d7/a0-a2
        rts
; ---------------------------------------- bounded learned adjustment for adjacent melee targets
NNSCORE: movem.l d1-d7/a0-a4,-(sp)
        lea     @NNIN,a4
        move.w  @MHP,0(a4)
        move.w  @CHP,2(a4)
        move.w  @AG,d3
        move.w  @AI,d4
        jsr     $b5c8.l
        beq.w   ns_zero
        moveq   #0,d1
        move.b  0(a0),d1
        jsr     $b61e.l
        move.w  6(a0),d0
        bsr.w   NSSTAT
        move.w  d0,4(a4)
        move.w  8(a0),d0
        bsr.w   NSSTAT
        move.w  d0,10(a4)
        move.w  (a0),d5
        move.w  @AG,d3
        moveq   #0,d4
        jsr     $b5c8.l
        beq.w   ns_zero
        moveq   #0,d0
        move.b  8(a0),d0
        cmpi.w  #9,d0
        bls.w   ns_l1
        moveq   #9,d0
ns_l1:  move.w  d0,12(a4)
        move.w  d7,d3
        moveq   #0,d4
        jsr     $b5c8.l
        beq.w   ns_zero
        moveq   #0,d0
        move.b  8(a0),d0
        cmpi.w  #9,d0
        bls.w   ns_l2
        moveq   #9,d0
ns_l2:  move.w  d0,14(a4)
        moveq   #0,d1
        move.b  0(a0),d1
        jsr     $b61e.l
        move.w  6(a0),d0
        bsr.w   NSSTAT
        move.w  d0,8(a4)
        move.w  8(a0),d0
        bsr.w   NSSTAT
        move.w  d0,6(a4)
        move.w  (a0),d6
        move.w  @CX,d1
        move.w  @CY,d2
        bsr.w   TDEF
        cmpi.w  #3,d6
        bne.w   ns_t1
        moveq   #30,d0
ns_t1:  bsr.w   NSTERR
        move.w  d0,16(a4)
        move.w  @AX,d1
        move.w  @AY,d2
        bsr.w   TDEF
        cmpi.w  #3,d5
        bne.w   ns_t2
        moveq   #30,d0
ns_t2:  bsr.w   NSTERR
        move.w  d0,18(a4)
        movea.l a4,a0
        bsr.w   NEVAL
        bra.w   ns_out
ns_zero: moveq  #0,d0
ns_out: movem.l (sp)+,d1-d7/a0-a4
        rts
NSSTAT: cmpi.w  #4,d0
        bge.w   ns_s1
        moveq   #4,d0
ns_s1:  cmpi.w  #60,d0
        ble.w   ns_s2
        moveq   #60,d0
ns_s2:  lsr.w   #2,d0
        rts
NSTERR: andi.l  #$ffff,d0
        cmpi.w  #45,d0
        bls.w   ns_t3
        moveq   #45,d0
ns_t3:  divu.w  #5,d0
        andi.l  #$ffff,d0
        rts
; a0 = ten nonnegative feature words; d0 = bounded score adjustment
NEVAL:  movem.l d1-d7/a0-a2,-(sp)
        lea     ${a_nn:x}.l,a1
        move.l  #{B2},d6
        moveq   #11,d7
ne_h:   move.w  (a1)+,d4
        ext.l   d4
        movea.l a0,a2
        moveq   #9,d5
ne_i:   move.w  (a2)+,d0
        muls.w  (a1)+,d0
        add.l   d0,d4
        dbra    d5,ne_i
        tst.l   d4
        bgt.w   ne_pos
        moveq   #0,d4
ne_pos: cmpi.l  #32767,d4
        ble.w   ne_cap
        move.l  #32767,d4
ne_cap: move.w  (a1)+,d1
        muls.w  d1,d4
        add.l   d4,d6
        dbra    d7,ne_h
        asr.l   #8,d6
        asr.l   #3,d6
        cmpi.l  #-16,d6
        bge.w   ne_min
        moveq   #-16,d6
ne_min: cmpi.l  #16,d6
        ble.w   ne_max
        moveq   #16,d6
ne_max: move.l  d6,d0
        movem.l (sp)+,d1-d7/a0-a2
        rts
; ---------------------------------------- effective distance to the target CX,CY -> d6
EDIST:  movem.l d0-d5/d7/a0/a5,-(sp)
        move.w  #$7fff,d6
        clr.w   @TMP
        moveq   #3,d7
{nb4('ed_l', '@CX', '@CY')}        tst.w   d1
        bmi.w   ed_n
        tst.w   d2
        bmi.w   ed_n
        cmp.w   $ffffb08a.l,d1
        bge.w   ed_n
        cmp.w   $ffffb08c.l,d2
        bge.w   ed_n
        cmp.w   @AX,d1                  ; the actor's own tile is free for him
        bne.w   ed_5
        cmp.w   @AY,d2
        beq.w   ed_6
ed_5:   jsr     $b550.l
        bne.w   ed_n
        bsr.w   ENTQ
        beq.w   ed_n                    ; a wall or ground this class cannot enter
ed_6:   jsr     $1ac9a.l                ; reach map: the path cost to this neighbour
        bne.w   ed_7
        addq.w  #1,@TMP                 ; outside the reach window: may be reachable later
        bra.w   ed_n
ed_7:   moveq   #0,d0
        move.b  (a5),d0
        beq.w   ed_n                    ; enterable, but no way to it
        move.w  d0,d3
        andi.w  #$60,d3
        bne.w   ed_n
        andi.w  #$1f,d0
        cmpi.w  #$1f,d0
        beq.w   ed_n
        addq.w  #1,@TMP
        subq.w  #1,d0
        cmp.w   d6,d0
        bcc.w   ed_n
        move.w  d0,d6
ed_n:   dbra    d7,ed_l
        cmpi.w  #$7fff,d6
        bne.w   ed_r
        move.w  @CDM,d6                 ; no free neighbour in reach: far, walled off or surrounded
        addi.w  #12,d6
        tst.w   @TMP
        bne.w   ed_x
        addi.w  #30,d6                  ; every neighbour taken: no room to attack
        bra.w   ed_x
ed_r:   cmp.w   @MOV,d6
        bls.w   ed_x
        addq.w  #4,d6                   ; not this turn
ed_x:   movem.l (sp)+,d0-d5/d7/a0/a5
        rts
; ---------------------------------------- d1,d2: can the actor's class (@ACR) enter it within a move? d0, flags
ENTQ:   movem.l d1-d2/a0,-(sp)
        lsl.w   #6,d2
        add.w   d1,d2
        lea     $ffffb0e4.l,a0
        moveq   #0,d1
        move.b  (a0,d2.w),d1
        andi.w  #$7f,d1
        movea.l $ffffb086.l,a0
        move.b  (a0,d1.w),d1
        andi.w  #$1f,d1
        add.w   d1,d1
        movea.l @ACR,a0
        move.w  $28(a0,d1.w),d1
        moveq   #0,d0
        cmpi.w  #$ffff,d1
        beq.w   en_x
        cmp.w   @MOV,d1
        bhi.w   en_x
        moveq   #1,d0
en_x:   movem.l (sp)+,d1-d2/a0
        tst.w   d0
        rts
; ---------------------------------------- holding group d3: leave the post to help a friend under attack?
; only holders allowed by the scenario (('hold', r), r > 0). p9: HLPF[d3] = 2 when HP >= 6, no enemy next to
; the holder, no enemy commander within 3 of him, and a friendly commander of another group
; within r of the post has an enemy within 3 of him
; (the nearest such friend to the holder: HLPX/HLPY = his tile, the centre of the help); HLPF[d3] = 1 while the
; group is still away from its post with nobody to help (it fights on its way back, then holds again)
HELPQ:  movem.l d0-d7/a0-a4,-(sp)
        move.w  d3,d7
        lea     @HLPF,a3
        clr.b   (a3,d7.w)
        bsr.w   ROLEOF
        cmpi.w  #{R_HOLD},@ROL
        bne.w   hk_x
        tst.w   @RAD
        beq.w   hk_x                    ; this holder never leaves the post
        move.w  d7,d3
        moveq   #0,d4
        jsr     $b5c8.l
        beq.w   hk_x
        movea.l a0,a4
        moveq   #0,d1
        moveq   #0,d2
        move.b  $b(a4),d1
        move.b  $c(a4),d2
        move.w  d1,@HMX
        move.w  d2,@HMY
        move.w  @HX,d3
        move.w  @HY,d4
        jsr     $1aa0e.l
        move.w  d0,@HAW                 ; how far from the post
        lea     $ff5e7c.l,a1
        move.w  d7,d0
        add.w   d0,d0
        move.w  (a1,d0.w),@AFAC
        jsr     @EHP4
        cmpi.w  #7,@EHPV
        bcs.w   hk_b                    ; too hurt to help
        move.w  d7,@AG
        clr.w   @AI
        move.w  @HMX,d1
        move.w  @HMY,d2
        bsr.w   ADJH
        tst.w   d0
        bne.w   hk_b                    ; in a fight of his own
        bsr.w   SECTQ
        tst.w   d0
        bne.w   hk_b                    ; an enemy commander still comes for his gate
        move.w  #$7fff,@HBD             ; the nearest friend in trouble
        moveq   #15,d5
hk_f:   cmp.w   d7,d5
        beq.w   hk_fn
        lea     $ff5e7c.l,a1
        move.w  d5,d0
        add.w   d0,d0
        move.w  (a1,d0.w),d0
        bsr.w   HOSTF
        tst.w   d0
        bne.w   hk_fn
        move.w  d5,d3
        moveq   #0,d4
        jsr     $b5c8.l
        beq.w   hk_fn
        tst.w   @HCH
        beq.w   hk_f1
        moveq   #0,d0
        move.b  1(a0),d0
        addq.w  #1,d0
        cmp.w   @HCH,d0
        bne.w   hk_fn                   ; the scenario names another friend to help
hk_f1:  moveq   #0,d1
        moveq   #0,d2
        move.b  $b(a0),d1
        move.b  $c(a0),d2
        move.w  @HX,d3
        move.w  @HY,d4
        jsr     $1aa0e.l
        cmp.w   @RAD,d0
        bhi.w   hk_fn                   ; too far from the post
        bsr.w   THR3
        tst.w   d0
        beq.w   hk_fn                   ; nobody threatens him
        move.w  @HMX,d3
        move.w  @HMY,d4
        jsr     $1aa0e.l
        cmp.w   @HBD,d0
        bcc.w   hk_fn
        move.w  d0,@HBD
        lea     @HLPX,a1
        move.b  d1,(a1,d7.w)
        lea     @HLPY,a1
        move.b  d2,(a1,d7.w)
hk_fn:  dbra    d5,hk_f
        cmpi.w  #$7fff,@HBD
        beq.w   hk_b
        move.b  #2,(a3,d7.w)
        bra.w   hk_x
hk_b:   cmpi.w  #2,@HAW
        bls.w   hk_x
        move.b  #1,(a3,d7.w)            ; away from the post: fight on the way back
hk_x:   movem.l (sp)+,d0-d7/a0-a4
        rts
; d1,d2 = a tile: a unit hostile to @AFAC within 3 of it? d0
THR3:   movem.l d1-d6/a0-a1,-(sp)
        moveq   #15,d5
t3_g:   lea     $ff5e7c.l,a1
        move.w  d5,d0
        add.w   d0,d0
        move.w  (a1,d0.w),d0
        bsr.w   HOSTF
        tst.w   d0
        beq.w   t3_gn
        moveq   #15,d6
t3_s:   move.w  d5,d3
        move.w  d6,d4
        jsr     $b5c8.l
        beq.w   t3_sn
        tst.b   3(a0)
        beq.w   t3_sn
        moveq   #0,d3
        moveq   #0,d4
        move.b  $b(a0),d3
        move.b  $c(a0),d4
        movem.l (sp),d1-d2
        jsr     $1aa0e.l
        cmpi.w  #3,d0
        bhi.w   t3_sn
        moveq   #1,d0
        bra.w   t3_x
t3_sn:  dbra    d6,t3_s
t3_gn:  dbra    d5,t3_g
        moveq   #0,d0
t3_x:   movem.l (sp)+,d1-d6/a0-a1
        rts
; d0 = 1 when a living commander hostile to @AFAC is within 3 of the holder (@HMX,@HMY)
SECTQ:  movem.l d1-d5/a0-a1,-(sp)
        moveq   #15,d5
sc_g:   lea     $ff5e7c.l,a1
        move.w  d5,d0
        add.w   d0,d0
        move.w  (a1,d0.w),d0
        bsr.w   HOSTF
        tst.w   d0
        beq.w   sc_n
        move.w  d5,d3
        moveq   #0,d4
        jsr     $b5c8.l
        beq.w   sc_n
        tst.b   3(a0)
        beq.w   sc_n
        moveq   #0,d1
        moveq   #0,d2
        move.b  $b(a0),d1
        move.b  $c(a0),d2
        move.w  @HMX,d3
        move.w  @HMY,d4
        jsr     $1aa0e.l
        cmpi.w  #3,d0
        bls.w   sc_y
sc_n:   dbra    d5,sc_g
        moveq   #0,d0
        bra.w   sc_x
sc_y:   moveq   #1,d0
sc_x:   movem.l (sp)+,d1-d5/a0-a1
        rts
; d0 = 1 when the actor's group (@AG) helps a friend (HLPF = 2)
HLPQ2:  move.l  a1,-(sp)
        lea     @HLPF,a1
        move.w  @AG,d0
        cmpi.b  #2,(a1,d0.w)
        movea.l (sp)+,a1
        beq.w   hq2_y
        moveq   #0,d0
        rts
hq2_y:  moveq   #1,d0
        rts
; d1,d2 next to a living friendly commander of a group other than d7? d0
HQF:    movem.l d3-d5/a0-a1,-(sp)
        moveq   #15,d5
hq_l:   cmp.w   d7,d5
        beq.w   hq_n
        lea     $ff5e7c.l,a1
        move.w  d5,d0
        add.w   d0,d0
        move.w  (a1,d0.w),d0
        bsr.w   HOSTF
        tst.w   d0
        bne.w   hq_n
        move.w  d5,d3
        moveq   #0,d4
        jsr     $b5c8.l
        beq.w   hq_n
        moveq   #0,d3
        moveq   #0,d4
        move.b  $b(a0),d3
        move.b  $c(a0),d4
        jsr     $1aa0e.l
        cmpi.w  #1,d0
        bhi.w   hq_n
        moveq   #1,d0
        bra.w   hq_x
hq_n:   dbra    d5,hq_l
        moveq   #0,d0
hq_x:   movem.l (sp)+,d3-d5/a0-a1
        rts
; ---------------------------------------- d0 = 1 if CX,CY is within 3 of the actor or one of its soldiers
NEARG:  movem.l d1-d4/d6/a0,-(sp)
        cmpi.w  #1,@CDM
        bls.w   ng_1
        move.w  @CX,d1                  ; 2026-12-26: never further than 2 tiles out of his post - his soldiers' fights
        move.w  @CY,d2                  ; led a boss across the whole map
        move.w  @HX,d3
        move.w  @HY,d4
        jsr     $1aa0e.l
        subq.w  #2,d0
        bcs.w   ng_1
        cmp.w   @RAD,d0
        bls.w   ng_1
        moveq   #0,d0
        bra.w   ng_x
ng_1:   moveq   #1,d0
        cmpi.w  #6,@CDM                 ; keep contact instead of walking home mid-fight
        bls.w   ng_x
        lea     @SLIST,a0
        move.w  @NTR,d6
        bra.w   ng_c
ng_l:   move.w  (a0)+,d3
        move.w  (a0)+,d4
        move.w  @CX,d1
        move.w  @CY,d2
        jsr     $1aa0e.l
        cmpi.w  #6,d0
        bhi.w   ng_c
        moveq   #1,d0
        bra.w   ng_x
ng_c:   dbra    d6,ng_l
        moveq   #0,d0
ng_x:   movem.l (sp)+,d1-d4/d6/a0
        rts
; ---------------------------------------- status spell on BX,BY: d7 = 1 when the attack spell is the better cast
STATQ:  moveq   #0,d7
        tst.w   @SPS
        beq.w   sq_x
        move.w  @SPA,d0
        bmi.w   sq_x
        add.w   d0,d0
        lea     ${a_mp:x}.l,a0
        move.w  (a0,d0.w),d0
        cmp.w   @AMP,d0
        bhi.w   sq_x                    ; not enough MP for it
        cmpi.w  #3,@BHP
        bls.w   sq_y                    ; a beaten commander: finish him
        move.w  @BX,d1
        move.w  @BY,d2
        bsr.w   CROWD
        cmpi.w  #3,d0
        bcs.w   sq_x
sq_y:   moveq   #1,d7
sq_x:   rts
; units hostile to the actor within 2 of d1,d2 -> d0
CROWD:  movem.l d1-d6/a0-a2,-(sp)
        moveq   #0,d6
        moveq   #0,d5
        lea     $ff517c.l,a1
        lea     $ff5e7c.l,a2
cr_l:   movea.l (a1)+,a0
        cmpa.l  #0,a0
        beq.w   cr_n
        btst    #1,2(a0)
        bne.w   cr_n
        btst    #2,2(a0)
        bne.w   cr_n
        move.w  d5,d0
        lsr.w   #4,d0
        add.w   d0,d0
        move.w  (a2,d0.w),d0
        bsr.w   HOSTF
        tst.w   d0
        beq.w   cr_n
        moveq   #0,d3
        move.b  $b(a0),d3
        sub.w   d1,d3
        bpl.w   cr_1
        neg.w   d3
cr_1:   moveq   #0,d4
        move.b  $c(a0),d4
        sub.w   d2,d4
        bpl.w   cr_2
        neg.w   d4
cr_2:   add.w   d4,d3
        cmpi.w  #2,d3
        bhi.w   cr_n
        addq.w  #1,d6
cr_n:   addq.w  #1,d5
        cmpi.w  #256,d5
        bcs.w   cr_l
        move.w  d6,d0
        movem.l (sp)+,d1-d6/a0-a2
        rts
; ---------------------------------------- role move point -> d1,d2 (or -1), AMD/ATOL for the approach
POINT:  movem.l d0/d3-d4,-(sp)
        clr.w   @AMD
        clr.w   @ATOL
        move.w  @ROL,d0
        cmpi.w  #{R_DEFEND},d0
        beq.w   pt_home
        cmpi.w  #{R_GOTO},d0
        beq.w   pt_goal
        cmpi.w  #{R_ESCORT},d0
        beq.w   pt_esc
        cmpi.w  #{R_FOLLOW},d0
        beq.w   pt_fol
        cmpi.w  #{R_RETREAT},d0
        beq.w   pt_ret
        bra.w   pt_no
pt_home: move.w @HX,d1
        move.w  @HY,d2
        cmp.w   @AX,d1
        bne.w   pt_x
        cmp.w   @AY,d2
        bne.w   pt_x
        bra.w   pt_no
pt_goal: move.w @HX,d1
        move.w  @HY,d2
        bra.w   pt_x
pt_esc: moveq   #3,d0
        bra.w   pt_g
pt_fol: move.w  #2,@AMD                 ; keep away from the enemy around the hero
        move.w  @RAD,d0
        bne.w   pt_f1
        moveq   #2,d0
pt_f1:  movem.l d0-d2,-(sp)             ; the enemy within 8 of the hero: hang back 3 tiles more
        bsr.w   HLISTB
        move.w  @GX,d1
        move.w  @GY,d2
        bsr.w   HMIN
        move.w  d0,d3
        movem.l (sp)+,d0-d2
        cmpi.w  #8,d3
        bhi.w   pt_g
        addq.w  #3,d0
pt_g:   tst.w   @GOK
        beq.w   pt_no
        move.w  d0,@ATOL
        move.w  @GX,d1
        move.w  @GY,d2
        move.w  @AX,d3
        move.w  @AY,d4
        move.w  d0,-(sp)
        jsr     $1aa0e.l
        cmp.w   (sp)+,d0
        bhi.w   pt_x
        bra.w   pt_no
pt_ret: bsr.w   HLISTB
        cmpi.w  #8,d0
        bhi.w   pt_no                   ; nobody near: rest instead
        move.w  #1,@AMD
        move.w  @AX,d1
        move.w  @AY,d2
        bra.w   pt_x
pt_no:  move.w  #$ffff,d1
        move.w  #$ffff,d2
pt_x:   movem.l (sp)+,d0/d3-d4
        rts
TA:{CNT2.replace('ff4', 'ff8')}     movem.l d0,-(sp)                ; replaces $1AAE8 (keeps d0)
        clr.w   @CTX
        bsr.w   TCORE
        move.w  @AG,$fffff06c.l         ; the original leaves the actor's group/index here for later steps
        move.w  @AI,$fffff06e.l
        movem.l (sp)+,d0
        rts
TB:     move.w  #1,@CTX                 ; replaces $1AB5E: a move, or the target of a spell (by the caller)
        clr.w   @SPS
        move.l  (sp),d0
        cmpi.l  #$1b7b2,d0
        beq.w   tb_6
        cmpi.l  #$1b818,d0
        beq.w   tb_4
        cmpi.l  #$1b87e,d0
        beq.w   tb_0
        bra.w   tb_go
tb_6:   move.w  6(a1),@SPL
        move.w  #1,@SPS
        bra.w   tb_s
tb_4:   move.w  4(a1),@SPL
        move.w  #1,@SPS
        bra.w   tb_s
tb_0:   move.w  0(a1),@SPL
tb_s:   move.w  #2,@CTX
        move.w  0(a1),@SPA
tb_go:{CNT2.replace('ff4', 'ffa')}  bsr.w   TCORE
        move.w  @AG,$fffff070.l
        move.w  @AI,$fffff072.l
        rts
; ============================================================ rest when idle: d0 = 1 = the Treat command is set
TREATQ: movem.l d1-d7/a0-a1,-(sp)
        move.w  $fffff028.l,d1
        move.w  $fffff02a.l,d2
        move.w  d1,@AX
        move.w  d2,@AY
        jsr     $b550.l
        beq.w   tq_no
        tst.w   d4
        bne.w   tq_no                   ; commanders only
        movea.l a0,a1
        move.w  d3,d6
        move.w  d6,@AG
        clr.w   @AI
        bsr.w   ADJH
        tst.w   d0
        bne.w   tq_no                   ; an enemy next to him
        jsr     @EHP1
        cmpi.w  #10,@EHPV
        bcs.w   tq_y                    ; hurt
        moveq   #0,d5
        moveq   #0,d7
        moveq   #1,d4
tq_s:   move.w  d6,d3
        jsr     $b5c8.l
        beq.w   tq_sn
        addq.w  #1,d5
        moveq   #0,d0
        move.b  3(a0),d0
        add.w   d0,d7
tq_sn:  addq.w  #1,d4
        cmpi.w  #16,d4
        bcs.w   tq_s
        tst.w   d5
        beq.w   tq_no
        mulu.w  #7,d5
        cmp.w   d5,d7
        bcc.w   tq_no                   ; his soldiers lost less than 30% of their HP
tq_y:{CNT3}   move.w  d6,$fffff12a.l
        move.b  $b(a1),$fffff127.l
        move.b  $c(a1),$fffff129.l
        move.w  #$e,$fffff120.l
        bset    #2,$ffffef25.l
        move.w  d6,d3
        moveq   #0,d4
{LG('LOGN')}        moveq   #1,d0
        bra.w   tq_r
tq_no:  moveq   #0,d0
tq_r:   movem.l (sp)+,d1-d7/a0-a1
        rts
; ============================================================ $1A000 (commander without soldiers): a beaten one in
; danger retreats instead of taking the attack next to him ($1ACF0)
RETQ:   movem.l d0-d7/a0-a2,-(sp)
        move.w  $fffff028.l,d1
        move.w  $fffff02a.l,d2
        jsr     $b550.l
        beq.w   rq_spell
        tst.w   d4
        bne.w   rq_spell
        bsr.w   HELPQ                   ; p9: a holder without soldiers may go to help too
        bsr.w   ROLEOF
        cmpi.w  #{R_HOLD},@ROL
        bne.w   rq_spell
        jsr     @EHP0
        cmpi.w  #5,@EHPV
        bhi.w   rq_hold
        bsr.w   HCMD
        movem.l (sp)+,d0-d7/a0-a2
        tst.w   $fffff120.l
        rts
rq_hold:
        movem.l (sp)+,d0-d7/a0-a2
        move.l  #HOLDQ,(sp)
        rts
rq_spell:
        movem.l (sp)+,d0-d7/a0-a2
        jsr     $1b6d6.l                ; spells / rest
        bne.w   rq_x                    ; a command: $1A006
        move.l  #$1a012,(sp)
        movem.l d0-d7/a0-a1,-(sp)
        move.w  $fffff028.l,d1
        move.w  $fffff02a.l,d2
        move.w  d1,@AX
        move.w  d2,@AY
        jsr     $b550.l
        beq.w   rq_n
        tst.w   d4
        bne.w   rq_n
        bsr.w   ROLEOF
        cmpi.w  #{R_HOLD},@ROL
        bne.w   rq_gt
        move.l  #HOLDQ,40(sp)
        bra.w   rq_n
rq_gt:  cmpi.w  #{R_GOTO},@ROL          ; p7: on the way to the goal, the engine's attack in reach ($1ACF0)
        bne.w   rq_hp                   ; only from where he stands (the Herald walked off after Sabra)
        move.l  #GOTOQ,40(sp)
        bra.w   rq_n
rq_hp:
        jsr     @EHP0
        cmpi.w  #5,@EHPV
        bhi.w   rq_n
        move.w  d3,d6
        moveq   #1,d4
rq_s:   move.w  d6,d3
        jsr     $b5c8.l
        bne.w   rq_n                    ; he still has soldiers
        addq.w  #1,d4
        cmpi.w  #16,d4
        bcs.w   rq_s
        move.w  d6,d3
        bsr.w   ROLEOF
        cmpi.w  #{R_HOLD},@ROL
        beq.w   rq_n
        cmpi.w  #{R_GOTO},@ROL
        beq.w   rq_n
        lea     $ff5e7c.l,a0
        add.w   d6,d6
        move.w  (a0,d6.w),@AFAC
        bsr.w   HLISTB
        cmpi.w  #8,d0
        bhi.w   rq_n
        move.l  #$1a034,40(sp)          ; straight to the tactician (which retreats)
rq_n:   movem.l (sp)+,d0-d7/a0-a1
        moveq   #0,d0
rq_x:   rts
GOTOQ:  jsr     $1acf0.l                ; we are at $1A012 now
        beq.w   gq_w
        cmp.w   $fffff028.l,d3
        bne.w   gq_w
        cmp.w   $fffff02a.l,d4
        bne.w   gq_w
        jmp     $1a018.l
gq_w:   jmp     $1a034.l                ; the tactician: walk on to the goal
; ---------------------------------------- p7, after $1AF7C for AI units (a2-2 = the move list, a1 = the attack list)
; MOVEQ: a hurt commander (HP <= 8) who only walks (no attack, no command) and has no enemy next to him stays
; and treats instead: no more stepping towards a fight he declines and back (goto/follow roles keep walking)
MOVEQ:  movem.l d0-d7/a0-a2,-(sp)
        cmpi.w  #$ffff,(a1)
        bne.w   mq_x                    ; he attacks
        btst    #2,$ffffef25.l
        bne.w   mq_x                    ; a spell or a treat is set already
        move.l  a1,d0
        sub.l   a2,d0
        ble.w   mq_x                    ; no move
        cmpi.w  #$ffff,-2(a1)
        bne.w   mq_x
        move.w  $fffff028.l,d1
        move.w  $fffff02a.l,d2
        jsr     $b550.l
        beq.w   mq_x
        tst.w   d4
        beq.w   mq_c
        jsr     @EHP0
        cmpi.w  #3,@EHPV                ; 2026-12-09 (2): a soldier at HP 1-3 stops and treats too
        bhi.w   mq_x
mq_c:   btst    #4,2(a0)
        bne.w   mq_x                    ; confused
        jsr     @EHP0
        cmpi.w  #9,@EHPV
        bhi.w   mq_x                    ; 2026-12-09: HP <= 9 (was 8): a hurt commander never just walks
        move.w  d3,@AG
        clr.w   @AI
        bsr.w   ADJH
        tst.w   d0
        bne.w   mq_x                    ; next to an enemy: stepping away is fine
        tst.w   d4
        bne.w   mq_t                    ; soldiers have no story role
        bsr.w   ROLEOF
        cmpi.w  #{R_GOTO},@ROL
        bne.w   mq_fo
        jsr     @EHP0
        cmpi.w  #4,@EHPV                ; story march: only a badly hurt one stops to treat
        bhi.w   mq_x
mq_fo:  cmpi.w  #{R_FOLLOW},@ROL
        bne.w   mq_t
        jsr     @EHP0
        cmpi.w  #7,@EHPV                ; a VIP at Garett's side treats at HP <= 7
        bhi.w   mq_x
mq_t:
        move.l  #$ffffffff,-2(a2)       ; no move, no attack
        bsr.w   HCMD
mq_x:   movem.l (sp)+,d0-d7/a0-a2
        rts
; STAYQ: a commander who stays and attacks nobody, with no command set, treats when hurt (HP < 10)
STAYQ:  movem.l d0-d7/a0-a2,-(sp)
        cmpi.w  #$ffff,(a1)
        bne.w   sy_x
        btst    #2,$ffffef25.l
        bne.w   sy_x
        move.w  $fffff028.l,d1
        move.w  $fffff02a.l,d2
        jsr     $b550.l
        beq.w   sy_x
        tst.w   d4
        bne.w   sy_x
        btst    #4,2(a0)
        bne.w   sy_x
        jsr     @EHR0                   ; 2026-12-19: raw HP/max, see AIEND
        cmpi.w  #10,@EHPV
        bcc.w   sy_x
        bsr.w   HCMD
sy_x:   movem.l (sp)+,d0-d7/a0-a2
        rts
HOLDQ:  jsr     $1a116.l               ; use the normal stationary hold action, even without soldiers
        movem.l (sp)+,d0-d4/d6-d7/a0-a2
        rts
HLOW:   jsr     @EHP3                   ; 2026-12-17: HP scaled to the commander's own maximum
        cmpi.w  #5,@EHPV
        bls.w   hl_treat
        jsr     @EHP3
        cmpi.w  #7,@EHPV
        bhi.w   hl_position
        moveq   #0,d0
        move.b  9(a3),d0
        move.w  d0,@AG
        clr.w   @AI
        moveq   #0,d1
        moveq   #0,d2
        move.b  $b(a3),d1
        move.b  $c(a3),d2
        bsr.w   ADJH
        tst.w   d0
        beq.w   hl_position
hl_treat:
        move.l  a0,-(sp)
        movea.l a3,a0
        bsr.w   HCMD
        movea.l (sp)+,a0
        rts
hl_position:
        cmpi.b  #5,1(a3)
        beq.w   hl_finish
        cmpi.b  #4,1(a3)
        bne.w   hl_fort
hl_finish:
        jsr     @EHP3
        cmpi.w  #8,@EHPV
        bcs.w   hl_fort
        bsr.w   HFIN
        tst.w   d0
        beq.w   hl_fort
        move.l  #$1a17e,(sp)
        rts
hl_fort:
        jsr     @EHP3
        cmpi.w  #10,@EHPV
        bne.w   hl_spell
        bsr.w   HPICK
        tst.w   d0
        beq.w   hl_spell
        move.l  #$1a17e,(sp)
        rts
hl_spell:
        jsr     $1b6d6.l
        bne.w   hl_done
        move.l  #$1a150,(sp)
hl_done:
        rts
HFIN:   movem.l d1-d7/a0/a3-a5,-(sp)
        moveq   #0,d3
        move.b  9(a3),d3
        move.w  d3,@AG
        clr.w   @AI
        bsr.w   ROLEOF
        cmpi.w  #{R_HOLD},@ROL
        bne.w   hf_no
        move.w  $fffff028.l,d1
        move.w  $fffff02a.l,d2
        bsr.w   ADJH
        tst.w   d0
        bne.w   hf_no
        bsr.w   TDEF
        cmpi.w  #30,d0                  ; do not abandon a strong defensive position
        bcc.w   hf_no
        move.w  d0,@BEST
        jsr     $1acf0.l
        beq.w   hf_no
        move.w  d3,d6
        move.w  d4,d7
        move.w  @HX,d3
        move.w  @HY,d4
        move.w  d6,d1
        move.w  d7,d2
        jsr     $1aa0e.l
        cmpi.w  #2,d0
        bhi.w   hf_no
        bsr.w   TDEF
        cmp.w   @BEST,d0
        blt.w   hf_no
        move.w  d6,d3
        move.w  d7,d4
        move.w  $fffff028.l,d1
        move.w  $fffff02a.l,d2
        jsr     $1a490.l
        cmpa.w  a1,a2
        beq.w   hf_reset
        move.w  -6(a1),d1
        move.w  -4(a1),d2
        jsr     $1af7c.l
        cmpi.w  #$ffff,4(a1)             ; avoid moving into several attack contacts
        bne.w   hf_reset
        tst.w   $fffff088.l              ; engine's predicted enemy HP after combat
        bne.w   hf_reset
        cmpi.w  #9,$fffff08a.l           ; require a strong predicted survival margin
        bcs.w   hf_reset
        movea.l a1,a4
hf_target:
        cmpi.w  #$ffff,(a4)
        beq.w   hf_reset
        move.w  (a4),d1
        move.w  2(a4),d2
        jsr     $b550.l
        beq.w   hf_next
        jsr     @EHP0
        cmpi.w  #3,@EHPV
        bhi.w   hf_next
        move.w  (a4),(a1)+
        move.w  2(a4),(a1)+
        move.w  #$ffff,(a1)
        movem.l (sp)+,d1-d7/a0/a3-a5
        moveq   #1,d0
        rts
hf_next:
        addq.l  #4,a4
        bra.w   hf_target
hf_reset:
        movea.l a2,a1
        subq.l  #2,a1
hf_no:  movem.l (sp)+,d1-d7/a0/a3-a5
        moveq   #0,d0
        rts
HPICK:  movem.l d1-d7/a0/a3-a5,-(sp)
        moveq   #0,d3
        move.b  9(a3),d3
        move.w  d3,@AG
        clr.w   @AI
        bsr.w   ROLEOF
        cmpi.w  #{R_HOLD},@ROL
        bne.w   hp_no
        move.w  $fffff028.l,d1
        move.w  $fffff02a.l,d2
        move.w  d1,@AX
        move.w  d2,@AY
        bsr.w   ADJH
        tst.w   d0
        bne.w   hp_no
        move.w  d1,@BX
        move.w  d2,@BY
        bsr.w   TDEF
        move.w  d0,@BEST
        moveq   #0,d1
        move.b  0(a3),d1
        jsr     $b61e.l
        move.w  $a(a0),@MOV
        move.w  #-2,d5
hp_y:   move.w  #-2,d4
hp_x:   move.w  @AX,d1
        add.w   d4,d1
        move.w  @AY,d2
        add.w   d5,d2
        jsr     $1ac9a.l
        beq.w   hp_next
        moveq   #0,d0
        move.b  (a5),d0
        beq.w   hp_next
        move.w  d0,d3
        andi.w  #$60,d3
        bne.w   hp_next
        andi.w  #$1f,d0
        cmpi.w  #$1f,d0
        beq.w   hp_next
        subq.w  #1,d0
        cmp.w   @MOV,d0
        bhi.w   hp_next
        movem.w d4-d5,-(sp)
        move.w  @HX,d3
        move.w  @HY,d4
        jsr     $1aa0e.l
        movem.w (sp)+,d4-d5
        cmpi.w  #2,d0
        bhi.w   hp_next
        movem.w d4-d5,-(sp)
        jsr     $b550.l
        movem.w (sp)+,d4-d5
        bne.w   hp_next
        bsr.w   ADJH
        tst.w   d0
        bne.w   hp_next
        bsr.w   TDEF
        cmp.w   @BEST,d0
        ble.w   hp_next
        move.w  d0,@BEST
        move.w  d1,@BX
        move.w  d2,@BY
hp_next:
        addq.w  #1,d4
        cmpi.w  #2,d4
        ble.w   hp_x
        addq.w  #1,d5
        cmpi.w  #2,d5
        ble.w   hp_y
        move.w  @BX,d3
        move.w  @BY,d4
        move.w  @AX,d1
        move.w  @AY,d2
        cmp.w   d1,d3
        bne.w   hp_path
        cmp.w   d2,d4
        beq.w   hp_no
hp_path:
        movea.l a2,a1
        subq.l  #2,a1
        jsr     $1a490.l
        cmpa.w  a1,a2
        bne.w   hp_moved
        movea.l a2,a1
        subq.l  #2,a1
        bra.w   hp_no
hp_moved:
        move.l  #$ffffffff,(a1)
        movem.l (sp)+,d1-d7/a0/a3-a5
        moveq   #1,d0
        rts
hp_no:  movem.l (sp)+,d1-d7/a0/a3-a5
        moveq   #0,d0
        rts
HIDLE:  move.l  a0,-(sp)
        movea.l a3,a0
        bsr.w   HCMD
        movea.l (sp)+,a0
        move.l  #$1a17e,(sp)
        rts
HCMD:   move.l  d0,-(sp)
        moveq   #0,d0
        move.b  9(a0),d0
        move.w  d0,$fffff12a.l
        move.l  (sp)+,d0
        move.b  $b(a0),$fffff127.l
        move.b  $c(a0),$fffff129.l
        move.w  #$e,$fffff120.l
        bset    #2,$ffffef25.l
{HLOG}        rts
; Last resort only: no route and no attack remain, so a wounded commander can treat.
LASTQ:  movem.l d0-d4/a0,-(sp)
        move.w  $fffff028.l,d1
        move.w  $fffff02a.l,d2
        jsr     $b550.l
        beq.w   lq_x
        tst.w   d4
        bne.w   lq_x
        jsr     @EHP0
        cmpi.w  #10,@EHPV
        bcc.w   lq_x
        bsr.w   HCMD
lq_x:   movem.l (sp)+,d0-d4/a0
        rts
ENDQ:   cmpi.w  #$ffff,(a1)
        bne.w   eq_x
        bsr.w   LASTQ
        cmpi.w  #$ffff,(a1)             ; preserve the original attack-list condition codes
eq_x:   rts
ENDD:   jsr     $1af7c.l
        bsr.w   ENDQ
        addq.l  #4,sp
        movem.l (sp)+,d0-d4/d6-d7/a0-a2
        rts
ENDM:   jsr     $1af7c.l
        bsr.w   ENDQ
        addq.l  #4,sp
        movem.l (sp)+,d0-d4/a1-a2
        rts
NOPATH: bsr.w   TREATQ                  ; $1A0B4: no route for a commander without soldiers
        tst.w   d0
        bne.w   np_t
        move.w  $fffff028.l,d1
        move.w  $fffff02a.l,d2
        rts
np_t:   addq.l  #4,sp
        move.l  #$ffffffff,(a1)
        movem.l (sp)+,d0-d4/d6-d7/a0-a2
        rts
NOTGT:  bsr.w   TREATQ                  ; $1A0C6: a commander without soldiers has nothing to do
        tst.w   d0
        bne.w   ntg_x
        bsr.w   LASTQ
ntg_x:
        move.l  #$ffffffff,(a1)
        rts
NT0:{CNT2}    bsr.w   TREATQ                  ; $1A2F0: mode 0 stays where it is
        tst.w   d0
        bne.w   n0_t
        move.w  $fffff028.l,d1
        move.w  $fffff02a.l,d2
        rts
n0_t:   addq.l  #4,sp
        move.l  #$ffffffff,(a1)
        movem.l (sp)+,d0-d4/a1-a2
        rts
NT5:    bsr.w   TREATQ                  ; $1A3C8: mode 5 without a target
        tst.w   d0
        bne.w   nt5_x
        bsr.w   LASTQ
nt5_x:
        move.l  #$ffffffff,(a1)
        rts
; When the direct path to a target fails, try the normal long-distance approach.
FAR0:   jsr     $1a640.l
        cmpa.w  a1,a2
        bne.w   far0_x
        movea.l a2,a1
        subq.l  #2,a1
        move.l  #$1a2c0,(sp)
far0_x: rts
; ============================================================ approach ($1B5C0): d1,d2 = actor, d3,d4 = goal, a1 = path
APPR:   movem.l d0-d7/a0/a2-a6,-(sp)
        move.w  d3,@GLX
        move.w  d4,@GLY
        move.w  $fffff028.l,d1
        move.w  $fffff02a.l,d2
        move.w  d1,@AX
        move.w  d2,@AY
        jsr     $b550.l
        beq.w   ap_old
        move.w  d3,@AG                  ; wounded: keep out of the enemy's reach (danger map)
        move.w  d4,@AI
        clr.w   @NHT
        move.w  d3,d0
        bsr.w   WSET
        moveq   #0,d0
        move.b  3(a0),d0
        cmp.w   @DHPV,d0
        bhi.w   ap_nt
        tst.w   d4                      ; 2026-12-24: the player's soldiers keep to their order, wounded or not
        beq.w   ap_th
        move.w  d3,d0
        add.w   d0,d0
        lea     $ff5e7c.l,a2
        tst.w   (a2,d0.w)
        beq.w   ap_nt
ap_th:  bsr.w   TETHR
ap_nt:
        move.w  d3,d0
        lsl.w   #4,d0
        add.w   d4,d0
        addq.w  #1,d0
        move.w  d0,@AKEY
        lea     $ff5e7c.l,a2
        add.w   d3,d3
        move.w  (a2,d3.w),@AFAC
        moveq   #0,d1
        move.b  0(a0),d1
        jsr     $b61e.l
        move.w  $a(a0),@MOV
        move.l  a0,@CREC
        clr.w   @AMODE
        clr.w   @TOL
        move.w  @APG,d0                 ; the tactician's point for this unit: its way of going there
        clr.w   @APG
        cmp.w   @AKEY,d0
        bne.w   ap_m
        move.w  @ATX,d0
        cmp.w   @GLX,d0
        bne.w   ap_m
        move.w  @ATY,d0
        cmp.w   @GLY,d0
        bne.w   ap_m
        move.w  @AMD,@AMODE
        move.w  @ATOL,@TOL
ap_m:   cmpi.w  #1,@AMODE
        beq.w   ap_h
        bsr.w   BFS
        tst.w   @AMODE
        beq.w   ap_sc
ap_h:   bsr.w   HLISTB
ap_sc:  move.w  #$7fff,@BESTS
        move.w  @AX,@BTX
        move.w  @AY,@BTY
        lea     $ffffe91c.l,a5          ; the reach map: 32 x 32 around the unit
        move.w  #-16,d5
ap_y:   move.w  #-16,d4
ap_x:   moveq   #0,d0
        move.b  (a5)+,d0
        beq.w   ap_n
        move.w  d0,d1
        andi.w  #$60,d1
        bne.w   ap_n                    ; somebody stands there
        andi.w  #$1f,d0
        cmpi.w  #$1f,d0
        beq.w   ap_n
        subq.w  #1,d0
        cmp.w   @MOV,d0
        bhi.w   ap_n                    ; not this turn
        move.w  d0,d7
        move.w  @AX,d1
        add.w   d4,d1
        move.w  @AY,d2
        add.w   d5,d2
        bsr.w   TSCORE
        cmp.w   @BESTS,d6
        bge.w   ap_n
        move.w  d6,@BESTS
        move.w  d1,@BTX
        move.w  d2,@BTY
ap_n:   addq.w  #1,d4
        cmpi.w  #16,d4
        blt.w   ap_x
        addq.w  #1,d5
        cmpi.w  #16,d5
        blt.w   ap_y
        move.w  @BTX,d3
        move.w  @BTY,d4
        move.w  @AX,d1
        move.w  @AY,d2
        cmp.w   d1,d3
        bne.w   ap_go
        cmp.w   d2,d4
        bne.w   ap_go
        move.w  #$ffff,(a1)+
        bra.w   ap_x2
ap_go:  jsr     $1a490.l
ap_x2:  {LG('LOGA')}        movem.l (sp)+,d0-d7/a0/a2-a6
        rts
ap_old: movem.l (sp)+,d0-d7/a0/a2-a6    ; no unit at the actor's tile: the original walk
        movem.l d1-d6,-(sp)
        move.w  d1,$fffff0f4.l
        jmp     $1b5ca.l
; score of the tile d1,d2 (d7 = its move cost) -> d6, lower is better
TSCORE: movem.l d0-d5/a0,-(sp)
        cmpi.w  #1,@AMODE
        beq.w   ts_fl
        move.w  d2,d0
        lsl.w   #6,d0
        add.w   d1,d0
        lea     @DMAP,a0
        moveq   #0,d6
        move.b  (a0,d0.w),d6
        bne.w   ts_1
        move.w  @GLX,d3                 ; not on the distance map: Manhattan + 200
        move.w  @GLY,d4
        jsr     $1aa0e.l
        move.w  d0,d6
        addi.w  #200,d6
ts_1:   subq.w  #1,d6
        sub.w   @TOL,d6
        bpl.w   ts_2
        moveq   #0,d6
ts_2:   cmpi.w  #2,@AMODE
        beq.w   ts_sf
        lsl.w   #4,d6
        add.w   d7,d6
        bra.w   ts_x
ts_sf:  lsl.w   #6,d6                   ; follow: near the hero, then away from the enemy
        add.w   d7,d6
        bsr.w   HMIN
        lsl.w   #2,d0
        sub.w   d0,d6
        bra.w   ts_x
ts_fl:  bsr.w   HMIN                    ; retreat: as far as possible from the enemy commanders
        move.w  #1000,d6
        lsl.w   #4,d0
        sub.w   d0,d6
        add.w   d7,d6
ts_x:   tst.w   @NHT
        beq.w   ts_y
        move.w  #-1,@TKX
        move.w  #-1,@TKY
        bsr.w   THREAT
        lsl.w   #4,d0
        add.w   d0,d6
ts_y:   movem.l (sp)+,d0-d5/a0
        rts
; ---------------------------------------- distance map from GLX,GLY for the class CREC (DMAP: 1 = the goal)
BFS:    movem.l d0-d7/a0-a6,-(sp)
        lea     @BKEY,a0
        move.w  @GLX,d0
        cmp.w   (a0),d0
        bne.w   bf_new
        move.w  @GLY,d0
        cmp.w   2(a0),d0
        bne.w   bf_new
        move.l  @CREC,d0
        cmp.l   4(a0),d0
        bne.w   bf_new
        move.w  $ffffaeac.l,d0
        cmp.w   8(a0),d0
        bne.w   bf_new
        move.w  $ffffaeb2.l,d0
        cmp.w   10(a0),d0
        bne.w   bf_new
        cmpi.w  #$5a17,12(a0)
        beq.w   bf_x
bf_new: move.w  @GLX,(a0)
        move.w  @GLY,2(a0)
        move.l  @CREC,4(a0)
        move.w  $ffffaeac.l,8(a0)
        move.w  $ffffaeb2.l,10(a0)
        clr.w   12(a0)
        movea.l @CREC,a2                ; tiles the class can enter
        movea.l $ffffb086.l,a3
        lea     @PASS,a4
        moveq   #0,d0
bf_p:   moveq   #0,d1
        move.b  (a3,d0.w),d1
        andi.w  #$1f,d1
        add.w   d1,d1
        move.w  $28(a2,d1.w),d3         ; PASS = move cost 1..15, 0 = impassable
        cmpi.w  #$ffff,d3
        bne.w   bf_p0
        moveq   #0,d3
        bra.w   bf_p1
bf_p0:  tst.w   d3
        bne.w   bf_pc
        moveq   #1,d3
bf_pc:  cmp.w   $a(a2),d3
        bls.w   bf_pk
        moveq   #0,d3                   ; dearer than a whole move: never enterable
        bra.w   bf_p1
bf_pk:  cmpi.w  #15,d3
        bls.w   bf_p1
        moveq   #15,d3
bf_p1:  move.b  d3,(a4,d0.w)
        addq.w  #1,d0
        cmpi.w  #128,d0
        bcs.w   bf_p
        lea     @DMAP,a0
        move.w  #1023,d0
        moveq   #0,d1
bf_c:   move.l  d1,(a0)+
        dbra    d0,bf_c
        move.w  $ffffb08a.l,d0
        subq.w  #1,d0
        move.w  d0,@BW1
        move.w  $ffffb08c.l,d0
        subq.w  #1,d0
        move.w  d0,@BH1
        move.w  @GLX,d0
        bmi.w   bf_d
        cmp.w   @BW1,d0
        bhi.w   bf_d
        move.w  @GLY,d0
        bmi.w   bf_d
        cmp.w   @BH1,d0
        bhi.w   bf_d
        lea     @DMAP,a0
        lea     @QUE,a5
        lea     $ffffb0e4.l,a6
        move.w  @GLY,d0
        lsl.w   #6,d0
        add.w   @GLX,d0
        move.b  #1,(a0,d0.w)
        moveq   #0,d2                   ; queue head, tail (byte offsets)
        moveq   #0,d3
        move.w  d0,(a5,d3.w)
        addq.w  #2,d3
bf_l:   cmp.w   d2,d3
        beq.w   bf_d
        move.w  (a5,d2.w),d0
        addq.w  #2,d2
        andi.w  #$7fe,d2
        moveq   #0,d1
        move.b  (a0,d0.w),d1
        addq.w  #1,d1
        cmpi.w  #250,d1
        bhi.w   bf_l
        move.w  d0,d4
        andi.w  #63,d4
        move.w  d0,d5
        lsr.w   #6,d5
        tst.w   d4
        beq.w   bf_1
        move.w  d0,d6
        subq.w  #1,d6
        bsr.w   VIS
bf_1:   cmp.w   @BW1,d4
        bcc.w   bf_2
        move.w  d0,d6
        addq.w  #1,d6
        bsr.w   VIS
bf_2:   tst.w   d5
        beq.w   bf_3
        move.w  d0,d6
        subi.w  #64,d6
        bsr.w   VIS
bf_3:   cmp.w   @BH1,d5
        bcc.w   bf_l
        move.w  d0,d6
        addi.w  #64,d6
        bsr.w   VIS
        bra.w   bf_l
bf_d:   lea     @BKEY,a0
        move.w  #$5a17,12(a0)
bf_x:   movem.l (sp)+,d0-d7/a0-a6
        rts
; weighted by terrain: leaving d6 for the current tile d0 costs entering d0 (d1 = its distance + 1)
VIS:    move.l  d4,-(sp)
        moveq   #0,d7
        move.b  (a6,d6.w),d7
        andi.w  #$7f,d7
        tst.b   (a4,d7.w)
        beq.w   vi_x
        moveq   #0,d7
        move.b  (a6,d0.w),d7
        andi.w  #$7f,d7
        moveq   #0,d4
        move.b  (a4,d7.w),d4
        bne.w   vi_c
        moveq   #1,d4                   ; the goal itself may be an impassable tile
vi_c:   add.w   d1,d4
        subq.w  #1,d4
        cmpi.w  #250,d4
        bhi.w   vi_x
        moveq   #0,d7
        move.b  (a0,d6.w),d7
        beq.w   vi_s
        cmp.w   d7,d4
        bcc.w   vi_x                    ; no shorter
vi_s:   move.b  d4,(a0,d6.w)
        move.w  d3,d7
        addq.w  #2,d7
        andi.w  #$7fe,d7
        cmp.w   d2,d7
        beq.w   vi_x                    ; queue full: drop it
        move.w  d6,(a5,d3.w)
        move.w  d7,d3
vi_x:   move.l  (sp)+,d4
        rts
; ============================================================ good ground for the tile d1,d2 a unit moves to ($1AF7C)
TPOS:   movem.l d0/d3-d7/a0/a5,-(sp)
        move.l  32(sp),d0               ; AI callers only (the player's moves also come here)
        cmpi.l  #$19d62,d0
        bcs.w   tp_x
        cmpi.l  #$1a4a0,d0
        bcc.w   tp_x
        bsr.w   PFOL                    ; 2026-12-24: the player's soldier following his hero keeps the chosen tile
        tst.w   d0
        bne.w   tp_x
        cmp.w   $fffff028.l,d1
        bne.w   tp_go
        cmp.w   $fffff02a.l,d2
        beq.w   tp_st                   ; p7: he stays
tp_go:  movem.w d1-d2,-(sp)             ; only a move to an empty tile (attack orders name the enemy's tile)
        jsr     $b550.l
        movem.w (sp)+,d1-d2
        bne.w   tp_x
        bsr.w   TLIST                   ; and the move list a2-2..a1 ends there
        tst.w   d0
        beq.w   tp_x
        move.w  6(sp),@TTX              ; the caller's target (saved d3, d4): keep the attack on it possible
        move.w  10(sp),@TTY
        move.w  @TTX,d3
        move.w  @TTY,d4
        jsr     $1aa0e.l
        move.w  d0,@TTD
        move.w  d1,@CX
        move.w  d2,@CY
        movem.w d1-d2,-(sp)
        move.w  $fffff028.l,d1
        move.w  $fffff02a.l,d2
        jsr     $b550.l
        move.w  d3,@AG
        move.w  d4,@AI
        moveq   #0,d1
        move.b  0(a0),d1
        jsr     $b61e.l
        move.w  $a(a0),@MOV
        movem.w (sp)+,d1-d2
        bsr.w   ADJH
        move.w  d0,@ADJ
        bsr.w   TDEF
        move.w  d0,@BEST
        move.w  d1,@BX
        move.w  d2,@BY
        move.w  $fffff028.l,d3
        move.w  $fffff02a.l,d4
        jsr     $1aa0e.l
        move.w  d0,@DST                 ; how far the planned move goes
{TEV}        cmpi.w  #1,@TTD                 ; an attack from the planned tile
        bne.w   tp_scan
        move.w  @TTX,d1
        move.w  @TTY,d2
        jsr     $b550.l
        beq.w   tp_restore
        move.w  @AG,d5
        move.w  @AI,d6
        jsr     $1a914.l
        bne.w   tp_restore              ; the named target must be hostile
        move.w  $fffff028.l,d1
        move.w  $fffff02a.l,d2
        move.w  @TTX,d3
        move.w  @TTY,d4
        jsr     $1aa0e.l
        cmpi.w  #1,d0
        bne.w   tp_restore              ; the same target must be in reach from here
        bsr.w   TDEF
        cmp.w   @BEST,d0
        ble.w   tp_restore
        move.l  #$ffffffff,-2(a2)       ; stay here and let the normal attack selector run
        movea.l a2,a1
        bra.w   tp_lg
tp_restore:
        move.w  @CX,d1
        move.w  @CY,d2
tp_scan:
        moveq   #3,d7
{nb4('tp_lp', '@CX', '@CY')}        jsr     $1ac9a.l                ; reachable this turn and free
        beq.w   tp_n
        moveq   #0,d0
        move.b  (a5),d0
        beq.w   tp_n
        move.w  d0,d3
        andi.w  #$60,d3
        bne.w   tp_n
        andi.w  #$1f,d0
        cmpi.w  #$1f,d0
        beq.w   tp_n
        subq.w  #1,d0
        cmp.w   @MOV,d0
        bhi.w   tp_n
        movem.w d1-d2,-(sp)
        jsr     $b550.l
        movem.w (sp)+,d1-d2
        bne.w   tp_n
        move.w  $fffff028.l,d3          ; not a step back
        move.w  $fffff02a.l,d4
        jsr     $1aa0e.l
        cmp.w   @DST,d0
        bcs.w   tp_n
        bsr.w   ADJH                    ; the same contact with the enemy as the plan
        cmp.w   @ADJ,d0
        bne.w   tp_n
        move.w  @TTX,d3                 ; still next to the target of an attack; an approach may lose one
        move.w  @TTY,d4                 ; tile of progress for the better ground
        jsr     $1aa0e.l
        move.w  @TTD,d3
        cmpi.w  #3,d3
        bcs.w   tp_t
        addq.w  #1,d3
tp_t:   cmp.w   d3,d0
        bhi.w   tp_n
        bsr.w   TDEF
        cmp.w   @BEST,d0
        ble.w   tp_n
        move.w  d0,@BEST
        move.w  d1,@BX
        move.w  d2,@BY
tp_n:   dbra    d7,tp_lp
        move.w  @CX,d1
        move.w  @CY,d2
        cmp.w   @BX,d1
        bne.w   tp_sw
        cmp.w   @BY,d2
        beq.w   tp_lg
tp_sw:  movea.l a2,a1                   ; rebuild the move list to the better tile
        subq.l  #2,a1
        move.w  @BX,d3
        move.w  @BY,d4
        move.w  $fffff028.l,d1
        move.w  $fffff02a.l,d2
        jsr     $1a490.l
        cmpa.l  a2,a1
        bne.w   tp_ok
        movea.l a2,a1                   ; (cannot happen) the plan again
        subq.l  #2,a1
        move.w  @CX,d3
        move.w  @CY,d4
        jsr     $1a490.l
        move.w  $fffff028.l,d1
        move.w  $fffff02a.l,d2
        cmpa.l  a2,a1
        beq.w   tp_lg
tp_ok:  move.w  -6(a1),d1
        move.w  -4(a1),d2
tp_lg:  move.w  d1,@BX
        move.w  d2,@BY
{LG('LOGP')}{CNT}        movem.l (sp)+,d0/d3-d7/a0/a5    ; p7: an AI move: the original, then MOVEQ
        bsr.w   tp_bd
        bsr.w   MOVEQ
        cmpi.w  #$ffff,(a1)             ; the original's condition codes
        rts
tp_st:  movem.l (sp)+,d0/d3-d7/a0/a5    ; p7: an AI unit stays: the original, then rest if it did nothing
        bsr.w   tp_bd
        bsr.w   STAYQ
        cmpi.w  #$ffff,(a1)
        rts
tp_x:   movem.l (sp)+,d0/d3-d7/a0/a5
tp_bd:  movem.l d0-d7/a1-a4/a6,-(sp)    ; the two instructions replaced at $1AF7C
        movem.w d1-d3,-(sp)
        jmp     $1af84.l
; d0 = 1: the actor is a soldier of the player in the Move order, and either healthy (HP > 3) or away from his hero
PFOL:   movem.l d1-d7/a0-a2,-(sp)
        move.w  $fffff028.l,d1
        move.w  $fffff02a.l,d2
        jsr     $b550.l
        beq.w   pf_no
        tst.w   d4
        beq.w   pf_no
        move.w  d3,d0
        add.w   d0,d0
        lea     $ff5e7c.l,a2
        tst.w   (a2,d0.w)
        bne.w   pf_no
        tst.b   5(a0)
        bne.w   pf_no
        cmpi.b  #3,3(a0)
        bhi.w   pf_y
        moveq   #0,d4
        jsr     $b5c8.l                 ; the hero
        beq.w   pf_no
        moveq   #0,d3
        moveq   #0,d4
        move.b  $b(a0),d3
        move.b  $c(a0),d4
        move.w  $fffff028.l,d1
        move.w  $fffff02a.l,d2
        jsr     $1aa0e.l
        cmpi.w  #2,d0
        bls.w   pf_no                   ; badly hurt and already by him: may stay and treat
pf_y:   movem.l (sp)+,d1-d7/a0-a2
        moveq   #1,d0
        rts
pf_no:  movem.l (sp)+,d1-d7/a0-a2
        moveq   #0,d0
        rts
; ---------------------------------------- 2026-12-24: where a following soldier goes ($1BC2E). The engine takes the
; FIRST free reachable tile of its ring table within the command radius, and the tiles next to the hero come there
; after the far ones: the soldiers stayed behind. For the player's soldiers every tile is now looked at and the
; closest to the hero wins, the ground only breaks ties.
; $1BC94: d3,d4 = the tile, d6,d7 = the hero -> d0, higher is better
FSC:    move.w  d3,d1
        move.w  d4,d2
        jsr     $1bdc4.l
        bsr.w   PSIDE
        bne.w   fs_x
        movem.l d1-d5,-(sp)
        move.w  d0,d5
        move.w  d3,d1
        move.w  d4,d2
        move.w  d6,d3
        move.w  d7,d4
        jsr     $1aa0e.l
        mulu.w  #200,d0
        addi.w  #10000,d5
        sub.w   d0,d5
        move.w  d5,d0
        movem.l (sp)+,d1-d5
fs_x:   rts
; $1BCB0: a tile was kept; the player's soldiers go on through the table
FNEXT:  move.w  d0,$fffff11c.l
        bsr.w   PSIDE
        bne.w   fn_x
        move.l  #$1bc64,(sp)
fn_x:   rts
; $CB9A: the order in which the units of a group act ($1B39C: the commander, then the soldiers 8..1 -> (x, y) pairs at a1).
; 2026-12-26 (2): the rear ones went first and ran into those in front who had not left yet.  The player's soldiers go
; by their way to the hero, the nearest first; the last ones who are still far get a second turn at the end of the list
; (a unit that has acted is skipped there), for the way may be free by then.  The list has room for 16 pairs.
FORD:   jsr     $1b39c.l
        movem.l d0-d7/a0-a4,-(sp)
        move.w  d3,d0
        add.w   d0,d0
        lea     $ff5e7c.l,a2
        tst.w   (a2,d0.w)
        bne.w   fo_x
        movea.l a1,a4
        move.w  (a4),d0
        bmi.w   fo_x
        move.w  d0,@GLX
        move.w  2(a4),@GLY
        move.w  4(a4),d1
        bmi.w   fo_x                    ; no soldiers
        move.w  6(a4),d2
        jsr     $b550.l
        beq.w   fo_x
        moveq   #0,d1
        move.b  (a0),d1
        jsr     $b61e.l
        move.l  a0,@CREC
        bsr.w   BFS
        lea     4(a4),a3
        lea     @SLIST,a2               ; their keys
        moveq   #0,d7
fo_k:   move.w  (a3),d1
        bmi.w   fo_s
        move.w  2(a3),d2
        lsl.w   #6,d2
        add.w   d1,d2
        lea     @DMAP,a0
        moveq   #0,d0
        move.b  (a0,d2.w),d0
        bne.w   fo_k1
        move.w  #255,d0                 ; no way
fo_k1:  move.w  d0,(a2)+
        addq.l  #4,a3
        addq.w  #1,d7
        bra.w   fo_k
fo_s:   move.w  d7,d6                   ; bubble sort of at most 8
fo_o:   subq.w  #1,d6
        ble.w   fo_2
        lea     4(a4),a3
        lea     @SLIST,a2
        move.w  d6,d5
        subq.w  #1,d5
fo_i:   move.w  (a2),d0
        move.w  2(a2),d1
        cmp.w   d1,d0
        bls.w   fo_n
        move.w  d1,(a2)
        move.w  d0,2(a2)
        move.l  (a3),d0
        move.l  4(a3),(a3)
        move.l  d0,4(a3)
fo_n:   addq.l  #2,a2
        addq.l  #4,a3
        dbra    d5,fo_i
        bra.w   fo_o
fo_2:   move.w  d7,d0
        lsl.w   #2,d0
        lea     4(a4),a3
        adda.w  d0,a3                   ; the end of the list
        moveq   #15,d5
        sub.w   d7,d5                   ; room
        lea     4(a4),a0
        lea     @SLIST,a2
        cmp.w   d5,d7
        bls.w   fo_a
        move.w  d7,d0                   ; the farthest ones
        sub.w   d5,d0
        move.w  d5,d7
        add.w   d0,d0
        adda.w  d0,a2
        add.w   d0,d0
        adda.w  d0,a0
fo_a:   subq.w  #1,d7
fo_c:   move.l  (a0)+,d0
        cmpi.w  #4,(a2)+
        bls.w   fo_c1
        move.l  d0,(a3)+
fo_c1:  dbra    d7,fo_c
        move.w  #$ffff,(a3)
fo_x:   movem.l (sp)+,d0-d7/a0-a4
        rts
; Z set when the unit at $FFF028 belongs to the player
PSIDE:  movem.l d0-d4/a0,-(sp)
        move.w  $fffff028.l,d1
        move.w  $fffff02a.l,d2
        jsr     $b550.l
        beq.w   ps_no
        add.w   d3,d3
        lea     $ff5e7c.l,a0
        tst.w   (a0,d3.w)
        bra.w   ps_x
ps_no:  moveq   #1,d0
ps_x:   movem.l (sp)+,d0-d4/a0          ; flags unchanged
        rts
; ---------------------------------------- 2026-12-24: nobody stands doing nothing. The engine leaves out every
; attack its forecast calls unfavourable, so a surrounded commander just stood. $CC7E first asks the AI what the
; unit would do and SKIPS it when the answer is empty (so AIEND below never saw it); the real decision is asked
; again ($A74A, $A9EA). CORNER is applied to both answers.
; The probe: move list, $FFFF, attack list (x, y)*, $FFFF at a1.
EPH:    move.w  d1,@EX
        move.w  d2,@EY
        jsr     $19d62.l
        movem.l d0-d2/a1/a3,-(sp)
        movea.l a1,a3
ep_m:   cmpi.w  #$ffff,(a3)             ; did it really go somewhere?
        beq.w   ep_m2
        move.w  (a3)+,d1
        move.w  (a3)+,d2
        cmpi.w  #$ffff,(a3)
        bne.w   ep_m
        cmp.w   @EX,d1
        bne.w   ep_x
        cmp.w   @EY,d2
        bne.w   ep_x
ep_m2:  lea     2(a3),a1                ; its attack list
        cmpi.w  #$ffff,(a1)
        bne.w   ep_x                    ; it attacks
        move.w  @EX,d1
        move.w  @EY,d2
        bsr.w   CORNER
ep_x:   movem.l (sp)+,d0-d2/a1/a3
        rts
; d1,d2 = a unit that stays and attacks nobody, a1 = its (empty) attack list. A computer unit that has no spell
; and no treat either would do nothing at all: an enemy next to it and HP >= 5 (of 10, bosses scaled) -> attack
; the weakest one; otherwise a hurt one treats. A treat the AI chose itself stays.
CORNER: movem.l d0-d7/a0/a2-a3,-(sp)
        btst    #2,$ffffef25.l
        bne.w   co_x                    ; a spell or a treat
        move.w  d1,@CX
        move.w  d2,@CY
        jsr     $b550.l
        beq.w   co_x
        btst    #4,2(a0)
        bne.w   co_x                    ; confused
        move.w  d3,d0
        add.w   d0,d0
        lea     $ff5e7c.l,a2
        tst.w   (a2,d0.w)
        beq.w   co_x                    ; the player's own soldiers keep their order
        movem.l d3-d4/a0,-(sp)          ; the HP scaling does not keep every register
        jsr     @EHR0
        movem.l (sp)+,d5-d6/a2          ; the actor: group, index, record
        cmpi.w  #5,@EHPV
        bcs.w   co_rest
        move.w  #$7fff,d7               ; the best HP * 2 (+1 for a soldier) of a neighbour
        moveq   #3,d0
co_n:   move.w  d0,-(sp)
        add.w   d0,d0
        add.w   d0,d0
        move.w  @CX,d1
        move.w  @CY,d2
        lea     co_d,a3
        add.w   (a3,d0.w),d1
        add.w   2(a3,d0.w),d2
        jsr     $b550.l
        beq.w   co_nx
        movem.l d5-d6,-(sp)             ; $1A914 doubles d5 and keeps it (as HOSTQ does)
        jsr     $1a914.l
        movem.l (sp)+,d5-d6             ; flags unchanged
        bne.w   co_nx
        moveq   #0,d0
        move.b  3(a0),d0
        beq.w   co_nx
        add.w   d0,d0
        tst.w   d4
        beq.w   co_c
        addq.w  #1,d0
co_c:   cmp.w   d7,d0
        bcc.w   co_nx
        move.w  d0,d7
        move.w  d1,@TBX
        move.w  d2,@TBY
co_nx:  move.w  (sp)+,d0
        dbra    d0,co_n
        cmpi.w  #$7fff,d7
        beq.w   co_rest
        move.w  @TBX,(a1)
        move.w  @TBY,2(a1)
        move.w  #$ffff,4(a1)
        bra.w   co_x
co_rest:
        movea.l a2,a0
        jsr     @EHR0                   ; raw HP/max (a boss at 8/18 standing idle treats)
        cmpi.w  #10,@EHPV
        bcc.w   co_x
        bsr.w   HCMD
co_x:   movem.l (sp)+,d0-d7/a0/a2-a3
        rts
co_d:   dc.w    0,1,0,$ffff,1,0,$ffff,0
; ============================================================ move evaluation (an attack is planned from @CX,@CY)
; Every free tile reachable this turn next to the target or the enemies around it is scored by the engine's own
; combat forecast ($1B258, once per enemy): damage dealt (more for a commander, a bonus for a kill), my HP lost,
; the terrain defence of the tile and the enemies able to reach it next turn (weighted by how hurt I will be).
; A hopeless exchange (no kill, I lose at least twice his loss + 3) is not fought: the least threatened free
; tile away from the enemy is taken. d0 = 1 when @BX,@BY is chosen.
TEVAL:  movem.l d1-d7/a0-a6,-(sp)
        move.w  @AG,d0
        bsr.w   WSET
        move.w  @AG,d3
        bsr.w   ROLEOF
        move.w  @ROL,d0
        cmpi.w  #{R_ATTACK},d0
        beq.w   te_go
        cmpi.w  #{R_DEFEND},d0
        beq.w   te_go
        cmpi.w  #{R_ESCORT},d0
        bne.w   te_no
te_go:  move.w  $fffff028.l,d1
        move.w  $fffff02a.l,d2
        move.w  @TTX,d3
        move.w  @TTY,d4
        jsr     $1aa0e.l
        move.w  @MOV,d3
        addq.w  #1,d3
        cmp.w   d3,d0
        bhi.w   te_no                   ; the target cannot be hit this turn
        move.w  @TTX,d1
        move.w  @TTY,d2
        jsr     $b550.l
        beq.w   te_no
        bsr.w   HOSTQ
        bne.w   te_no
        move.w  $fffff028.l,d1
        move.w  $fffff02a.l,d2
        jsr     $b550.l
        beq.w   te_no
        moveq   #0,d0
        move.b  3(a0),d0
        move.w  d0,@EMH
        bsr.w   TEENE
        tst.w   @NEL
        beq.w   te_no
        bsr.w   TETHR
        move.w  #-32000,@BSC
        lea     @EL,a2
        moveq   #0,d6
te_e:   cmp.w   @NEL,d6
        bcc.w   te_ed
        moveq   #3,d7
{nb4('te_l', '(a2)', '2(a2)')}        bsr.w   TECAND
        beq.w   te_n
        cmp.w   @BSC,d3
        ble.w   te_n
        move.w  d3,@BSC
        move.w  d1,@TBX
        move.w  d2,@TBY
        move.w  @TEK,@BES
te_n:   dbra    d7,te_l
        lea     16(a2),a2
        addq.w  #1,d6
        bra.w   te_e
te_ed:  cmpi.w  #-32000,@BSC
        beq.w   te_no
        move.w  @TBX,@BX
        move.w  @TBY,@BY
        move.w  @BES,d0
        lsl.w   #4,d0
        lea     @EL,a0
        adda.w  d0,a0
        tst.w   6(a0)
        beq.w   te_ok                   ; a kill is always worth it
        tst.w   8(a0)
        beq.w   te_bad                  ; I would die for nothing
        move.w  @EMH,d0
        sub.w   8(a0),d0                ; my loss
        move.w  4(a0),d1
        sub.w   6(a0),d1                ; his loss
        add.w   d1,d1
        addq.w  #3,d1
        cmp.w   d1,d0
        blt.w   te_ok
te_bad: bsr.w   TESAFE
te_ok:  movem.l (sp)+,d1-d7/a0-a6
        moveq   #1,d0
        rts
te_no:  movem.l (sp)+,d1-d7/a0-a6
        moveq   #0,d0
        rts
; d0 = 1 (flags) if d1,d2 is the actor's tile, or free and reachable this turn
TFREE:  movem.l d1-d4/a0/a5,-(sp)
        moveq   #0,d0
        tst.w   d1
        bmi.w   tf_x
        tst.w   d2
        bmi.w   tf_x
        cmp.w   $ffffb08a.l,d1
        bge.w   tf_x
        cmp.w   $ffffb08c.l,d2
        bge.w   tf_x
        cmp.w   $fffff028.l,d1
        bne.w   tf_1
        cmp.w   $fffff02a.l,d2
        beq.w   tf_y
tf_1:   movem.w d1-d2,-(sp)
        jsr     $b550.l
        movem.w (sp)+,d1-d2
        bne.w   tf_no                   ; occupied ($b550 left d0 = 1 here)
        jsr     $1ac9a.l
        beq.w   tf_x
        moveq   #0,d3
        move.b  (a5),d3
        beq.w   tf_x
        move.w  d3,d4
        andi.w  #$60,d4
        bne.w   tf_x
        andi.w  #$1f,d3
        cmpi.w  #$1f,d3
        beq.w   tf_x
        subq.w  #1,d3
        cmp.w   @MOV,d3
        bhi.w   tf_x
tf_y:   moveq   #1,d0
tf_x:   movem.l (sp)+,d1-d4/a0/a5
        tst.w   d0
        rts
tf_no:  moveq   #0,d0
        bra.w   tf_x
; d3,d4 = a unit: Z set when it is hostile to the actor
HOSTQ:  movem.l d5-d6,-(sp)
        move.w  @AG,d5
        move.w  @AI,d6
        jsr     $1a914.l
        movem.l (sp)+,d5-d6
        rts
; the planned target and up to three more enemies within 2 of it, each with a forecast from a free tile -> EL
TEENE:  movem.l d0-d7/a0-a2,-(sp)
        clr.w   @NEL
        lea     @EL,a1
        move.w  @TTX,d1
        move.w  @TTY,d2
        jsr     $b550.l
        beq.w   tn_p2
        bsr.w   TEADD
tn_p2:  moveq   #15,d7
tn_g:   moveq   #15,d6
tn_s:   cmpi.w  #4,@NEL
        bcc.w   tn_x
        move.w  d7,d3
        move.w  d6,d4
        jsr     $b5c8.l
        beq.w   tn_n
        moveq   #0,d1
        moveq   #0,d2
        move.b  $b(a0),d1
        move.b  $c(a0),d2
        cmp.w   @TTX,d1
        bne.w   tn_1
        cmp.w   @TTY,d2
        beq.w   tn_n
tn_1:   movem.w d3-d4,-(sp)
        move.w  @TTX,d3
        move.w  @TTY,d4
        jsr     $1aa0e.l
        movem.w (sp)+,d3-d4
        cmpi.w  #2,d0
        bhi.w   tn_n
        bsr.w   TEADD
tn_n:   dbra    d6,tn_s
        dbra    d7,tn_g
tn_x:   movem.l (sp)+,d0-d7/a0-a2
        rts
; d1,d2 its tile, d3,d4 group/slot, a0 its record, a1 the next EL entry
TEADD:  movem.l d0-d7/a0,-(sp)
        bsr.w   HOSTQ
        bne.w   ta_x
        move.w  d1,(a1)
        move.w  d2,2(a1)
        moveq   #0,d0
        move.b  3(a0),d0
        move.w  d0,4(a1)
        clr.w   12(a1)
        tst.w   d4
        bne.w   ta_0
        move.w  #1,12(a1)
ta_0:   moveq   #3,d7
{nb4('ta_l', '(a1)', '2(a1)')}        bsr.w   TFREE
        bne.w   ta_f
        dbra    d7,ta_l
        bra.w   ta_x
ta_f:   move.w  d2,d0
        sub.w   2(a1),d0
        swap    d0
        move.w  d1,d0
        sub.w   (a1),d0
        move.w  (a1),d1
        move.w  2(a1),d2
        move.w  $fffff028.l,d3
        move.w  $fffff02a.l,d4
        move.l  a1,-(sp)
        jsr     $1b258.l
        movea.l (sp)+,a1
        cmpi.w  #$ffff,d3
        beq.w   ta_x
        cmp.w   4(a1),d3
        bls.w   ta_2
        move.w  4(a1),d3
ta_2:   cmp.w   @EMH,d4
        bls.w   ta_2b
        move.w  @EMH,d4
ta_2b:  move.w  d3,6(a1)
        move.w  d4,8(a1)
        move.w  4(a1),d0
        sub.w   d3,d0                   ; his loss
        move.w  d0,d5
        mulu.w  @WDV,d5
        tst.w   12(a1)
        beq.w   ta_3
        add.w   d0,d5
        add.w   d0,d5
ta_3:   tst.w   d3
        bne.w   ta_4
        addi.w  #16,d5
        tst.w   12(a1)
        beq.w   ta_4
        addi.w  #32,d5
ta_4:   move.w  @EMH,d0
        sub.w   d4,d0                   ; my loss
        mulu.w  @WLV,d0
        sub.w   d0,d5
        move.w  d5,10(a1)
        lea     16(a1),a1
        addq.w  #1,@NEL
ta_x:   movem.l (sp)+,d0-d7/a0
        rts
; hostile units within 16 that can still act -> HT: x, y, reach next turn (move + 1), weight (commander 2)
TETHR:  movem.l d0-d7/a0-a2,-(sp)
        clr.w   @NHT
        lea     @HT,a1
        moveq   #15,d7
th_g:   moveq   #15,d6
th_s:   cmpi.w  #48,@NHT
        bcc.w   th_x
        move.w  d7,d3
        move.w  d6,d4
        jsr     $b5c8.l
        beq.w   th_n
        movea.l a0,a2
        btst    #5,2(a2)
        bne.w   th_n                    ; asleep
        bsr.w   HOSTQ
        bne.w   th_n
        moveq   #0,d1
        moveq   #0,d2
        move.b  $b(a2),d1
        move.b  $c(a2),d2
        move.w  $fffff028.l,d3
        move.w  $fffff02a.l,d4
        jsr     $1aa0e.l
        cmpi.w  #16,d0
        bhi.w   th_n
        move.b  d1,(a1)
        move.b  d2,1(a1)
        movem.l d1-d7/a1,-(sp)
        moveq   #0,d1
        move.b  0(a2),d1
        jsr     $b61e.l
        move.w  $a(a0),d0
        movem.l (sp)+,d1-d7/a1
        addq.w  #1,d0
        move.b  d0,2(a1)
        moveq   #1,d0
        tst.w   d6
        bne.w   th_w
        moveq   #2,d0
th_w:   move.b  d0,3(a1)
        addq.l  #4,a1
        addq.w  #1,@NHT
th_n:   dbra    d6,th_s
        dbra    d7,th_g
th_x:   movem.l (sp)+,d0-d7/a0-a2
        rts
; d1,d2 -> d0 = weight of the HT units able to reach it (the one at @TKX,@TKY is not counted)
THREAT: movem.l d1-d7/a1,-(sp)
        moveq   #0,d7
        lea     @HT,a1
        move.w  @NHT,d6
        bra.w   tr_c
tr_l:   moveq   #0,d3
        moveq   #0,d4
        move.b  (a1),d3
        move.b  1(a1),d4
        cmp.w   @TKX,d3
        bne.w   tr_1
        cmp.w   @TKY,d4
        beq.w   tr_n
tr_1:   jsr     $1aa0e.l
        moveq   #0,d5
        move.b  2(a1),d5
        cmp.w   d5,d0
        bhi.w   tr_n
        move.b  3(a1),d5
        add.w   d5,d7
tr_n:   addq.l  #4,a1
tr_c:   dbra    d6,tr_l
        move.w  d7,d0
        movem.l (sp)+,d1-d7/a1
        rts
; d1,d2 a candidate attack tile -> d0 = 1, d3 = score, @TEK = the EL enemy the engine will attack from it
TECAND: movem.l d1-d2/d4-d7/a0-a1,-(sp)
        bsr.w   TFREE
        beq.w   tk_no
        moveq   #0,d5                   ; hostile neighbours
        moveq   #3,d7
{nb4('tk_l', '2(sp)', '6(sp)')}        movem.w d1-d2,-(sp)
        jsr     $b550.l
        movem.w (sp)+,d1-d2
        beq.w   tk_n
        bsr.w   HOSTQ
        bne.w   tk_n
        addq.w  #1,d5
tk_n:   dbra    d7,tk_l
        tst.w   d5
        beq.w   tk_no                   ; not an attack tile
        move.w  2(sp),d1
        move.w  6(sp),d2
        move.w  #-1,@TMA
        clr.w   @SSC
        lea     @EL,a1
        moveq   #0,d6
tk_e:   cmp.w   @NEL,d6
        bcc.w   tk_ed
        move.w  (a1),d3
        move.w  2(a1),d4
        jsr     $1aa0e.l
        cmpi.w  #1,d0
        bne.w   tk_en
        addq.w  #1,@SSC
        move.w  8(a1),d0                ; the engine attacks the one that leaves me healthiest
        cmp.w   @TMA,d0
        ble.w   tk_en
        move.w  d0,@TMA
        move.w  d6,@TEK
tk_en:  lea     16(a1),a1
        addq.w  #1,d6
        bra.w   tk_e
tk_ed:  cmp.w   @SSC,d5
        bne.w   tk_no                   ; an enemy next to it without a forecast
        move.w  @TEK,d0
        lsl.w   #4,d0
        lea     @EL,a1
        adda.w  d0,a1
        move.w  10(a1),d7
        bsr.w   TDEF
        lsr.w   #2,d0
        add.w   d0,d7
        move.w  #-1,@TKX
        move.w  #-1,@TKY
        tst.w   6(a1)
        bne.w   tk_t
        move.w  (a1),@TKX               ; killed: he will not hit back
        move.w  2(a1),@TKY
tk_t:   bsr.w   THREAT
        move.w  @WTV,d4
        sub.w   8(a1),d4
        mulu.w  d4,d0
        sub.w   d0,d7
        cmp.w   @CX,d1
        bne.w   tk_s
        cmp.w   @CY,d2
        bne.w   tk_s
        addq.w  #1,d7                   ; the planned tile wins a tie
tk_s:   move.w  d7,d3
        moveq   #1,d0
        bra.w   tk_x
tk_no:  moveq   #0,d0
tk_x:   movem.l (sp)+,d1-d2/d4-d7/a0-a1
        tst.w   d0
        rts
; the least threatened free tile in reach that touches no enemy -> @BX,@BY (unchanged if there is none)
TESAFE: movem.l d0-d7,-(sp)
        move.w  #-1,@TKX
        move.w  #-1,@TKY
        move.w  #32000,@SSC
        move.w  @MOV,d6
        neg.w   d6
tz_y:   move.w  @MOV,d7
        neg.w   d7
tz_x:   move.w  $fffff028.l,d1
        add.w   d7,d1
        move.w  $fffff02a.l,d2
        add.w   d6,d2
        bsr.w   TFREE
        beq.w   tz_n
        bsr.w   ADJH
        tst.w   d0
        bne.w   tz_n
        bsr.w   THREAT
        cmp.w   @SSC,d0
        bcc.w   tz_n
        move.w  d0,@SSC
        move.w  d1,@BX
        move.w  d2,@BY
tz_n:   addq.w  #1,d7
        cmp.w   @MOV,d7
        ble.w   tz_x
        addq.w  #1,d6
        cmp.w   @MOV,d6
        ble.w   tz_y
        movem.l (sp)+,d0-d7
        rts
; d0 = 1 if a2-2 .. a1 is the move list that ends at d1,d2
TLIST:  move.l  a1,d0
        sub.l   a2,d0
        ble.w   tl_no
        cmpi.l  #256,d0
        bhi.w   tl_no
        andi.w  #3,d0
        bne.w   tl_no
        cmpi.w  #$ffff,-2(a1)
        bne.w   tl_no
        cmp.w   -6(a1),d1
        bne.w   tl_no
        cmp.w   -4(a1),d2
        bne.w   tl_no
        moveq   #1,d0
        rts
tl_no:  moveq   #0,d0
        rts
; terrain defence of tile d1,d2 -> d0
TDEF:   movem.l d1-d2/a0-a1,-(sp)
        jsr     $8ed8.l
        move.w  d0,d1
        jsr     $900a.l
        movem.l (sp)+,d1-d2/a0-a1
        rts
; d0 = 1 if a unit hostile to the actor (AG, AI) stands next to tile d1,d2
ADJH:   movem.l d1-d7/a0,-(sp)
        moveq   #3,d7
ah_lp:  move.w  2(sp),d1                ; the tile (saved d1, d2)
        move.w  6(sp),d2
        cmpi.w  #0,d7
        bne.w   ah_1
        addq.w  #1,d1
ah_1:   cmpi.w  #1,d7
        bne.w   ah_2
        subq.w  #1,d1
ah_2:   cmpi.w  #2,d7
        bne.w   ah_3
        addq.w  #1,d2
ah_3:   cmpi.w  #3,d7
        bne.w   ah_4
        subq.w  #1,d2
ah_4:   jsr     $b550.l
        beq.w   ah_n
        move.w  @AG,d5
        move.w  @AI,d6
        jsr     $1a914.l
        bne.w   ah_n
        moveq   #1,d0
        bra.w   ah_x
ah_n:   dbra    d7,ah_lp
        moveq   #0,d0
ah_x:   movem.l (sp)+,d1-d7/a0
        rts
; ============================================================ p8: forecast guard at $1B258
; The engine forecast reads both units through the tile map ($FF317C). A unit whose record is still listed but
; is not on the map (S37: flag $40) gave 0 soldiers, and $EC96 then counted down from -1: 65536 rounds per call,
; the enemy phase never ended. Both tiles must hold a unit with HP > 0, else "no forecast" (d3 = d4 = $FFFF).
FCG:    movem.l d5-d6,-(sp)             ; the two instructions replaced at $1B258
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
;  ============================================================ p9: the last word on an AI unit's turn
; $A74A: the engine asks the AI ($19D62) for the move list at $FFAF80; remember whether the unit stays.
AIDEC:  jsr     $19d62.l
{LG('LOGD')}        clr.w   @NOMV
        tst.w   (a1)
        bpl.w   ad_x
        move.w  #1,@NOMV
ad_x:   rts
; $A9EA: the attack list from the final tile ($1AF7C). A computer unit that stayed and attacks nobody: CORNER.
AIEND:  jsr     $1af7c.l
{LG('LOGE')}        movem.l d0-d4/a0,-(sp)
        tst.w   @NOMV
        beq.w   ae_x
        clr.w   @NOMV
        cmpi.w  #$ffff,(a1)
        bne.w   ae_x                    ; he attacks
        bsr.w   CORNER                  ; d1,d2 = the unit's tile, as passed to $1AF7C ($FFF028 may hold another)
ae_x:   movem.l (sp)+,d0-d4/a0
        rts
{LOGSRC if LOG else ''}'''
    code, L = assemble(asm(src), a)
    assert len(code) <= 0x3000, hex(len(code))
    r.put(a, code)
    r.add(b'SAGANN01' + L['NEVAL'].to_bytes(4, 'big'))
    J = lambda lab: bytes.fromhex('4ef9') + L[lab].to_bytes(4, 'big')
    JS = lambda lab: bytes.fromhex('4eb9') + L[lab].to_bytes(4, 'big')
    r.patch(0x1AAE8, J('TA'), bytes.fromhex('48a79f003238'), 'AI: target by the tactician (path)')
    r.patch(0x1AB5E, J('TB'), bytes.fromhex('48a71f003238'), 'AI: target by the tactician (distance, spells)')
    r.patch(0x1A0B4, JS('NOPATH') + bytes.fromhex('4e71'), bytes.fromhex('3238f0283438f02a'), 'AI: rest when a lone commander cannot move')
    r.patch(0x1A0C6, JS('NOTGT'), bytes.fromhex('22bcffffffff'), 'AI: rest when idle (no soldiers)')
    r.patch(0x1A2F0, JS('NT0') + bytes.fromhex('4e71'), bytes.fromhex('3238f0283438f02a'), 'AI: rest when idle (mode 0)')
    r.patch(0x1A290, JS('FAR0'), bytes.fromhex('610003aeb4c9'), 'AI: approach when the direct path fails (mode 0)')
    r.patch(0x1A3C8, JS('NT5'), bytes.fromhex('22bcffffffff'), 'AI: rest when idle (mode 5)')
    r.patch(0x19FDC, JS('ENDD') + bytes.fromhex('4e71'), bytes.fromhex('61000f9e4cdf07df'), 'AI: treat after failed movement and attack')
    r.patch(0x1A0BC, JS('ENDD') + bytes.fromhex('4e71'), bytes.fromhex('61000ebe4cdf07df'), 'AI: treat after failed lone commander attack')
    r.patch(0x1A2F8, JS('ENDM') + bytes.fromhex('4e71'), bytes.fromhex('61000c824cdf061f'), 'AI: treat after failed mode 0 attack')
    r.patch(0x1A3BE, JS('ENDM') + bytes.fromhex('4e71'), bytes.fromhex('61000bbc4cdf061f'), 'AI: treat after failed mode 5 attack')
    r.patch(0x1A13E, JS('HLOW'), bytes.fromhex('61001596670c'), 'AI: wounded hold commander treats before attacking')
    r.patch(0x1A166, JS('HIDLE'), bytes.fromhex('11eb000bf127'), 'AI: idle hold treatment selects its commander')
    r.patch(0x1A0E4, JS('MODE'), bytes.fromhex('700010280005'), 'AI: mode by role (hold)')
    r.patch(0x1A000, JS('RETQ'), bytes.fromhex('610016d4670c'), 'AI: a beaten lone commander retreats')
    r.patch(0x1B5C0, J('APPR'), bytes.fromhex('48e77e0033c1'), 'AI: approach by distance map')
    r.patch(0x1B258, J('FCG') + bytes.fromhex('4e714e71'), bytes.fromhex('48e7060042b9fffff0be'), 'AI: forecast only for units on the map')
    r.patch(0x1B76E, bytes.fromhex('0c430008'), bytes.fromhex('0c430006'), 'AI: heal a friend at HP <= 8')
    if not os.environ.get('SAGA_NOAIEND'): r.patch(0xA74A, JS('AIDEC'), bytes.fromhex('4eb900019d62'), 'AI: remember a unit that stays (p9)')
    if not os.environ.get('SAGA_NOAIEND'): r.patch(0xA9EA, JS('AIEND'), bytes.fromhex('4eb90001af7c'), 'AI: a hurt commander who does nothing treats (p9)')
    r.patch(0xCC7E, JS('EPH'), bytes.fromhex('4eb900019d62'), 'AI: a cornered unit fights (2026-12-24)')
    r.patch(0xCB9A, JS('FORD'), bytes.fromhex('4eb90001b39c'), 'orders: the soldiers nearest to the hero go first')
    r.patch(0x1BC94, JS('FSC') + bytes.fromhex('4e71'), r.orig[0x1BC94:0x1BC9C], 'Move order: soldiers keep close to their hero')
    r.patch(0x1BCB0, JS('FNEXT'), bytes.fromhex('33c0fffff11c'), 'Move order: look at every tile around the hero')
    if not os.environ.get('SAGA_NOTPOS'): r.patch(0x1AF7C, J('TPOS') + bytes.fromhex('4e71'), bytes.fromhex('48e7ff7a48a77000'), 'AI: good ground')
