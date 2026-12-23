"""Specification 04: the bespoke attack animations (CMB-09..CMB-14) and the attack budget of bosses (BAL-07).

CARRIED OVER, not regenerated: these routines drive undocumented engine objects frame by frame.  The one-line
requirements of the specification do not determine them, so the assembly of the previous build is reused here
(only its Python surroundings are new: every patch goes through the registry).  See sdd/REPORT.md.
"""
# flake8: noqa
import json, os, random, struct
from functools import lru_cache
from . import core, combat
from .combat import KINDS

STAR_HANDLER, ARCH_HANDLER = 0x2436, 0x24EC      # class attack handlers placed in dead code of the engine
NATIVE = {92, 94, 100, 101, 104, 123}            # their attack is not a scripted pose sequence
POSE_TILE = {0: 10, 3: 19, 1: 28, 2: 37, 4: 46, 5: 55}      # stand, wind-up, advance, strike, follow, recover
GIANT_RESOURCE_TILES = 10


def asset(name):
    with open(os.path.join(core.ROOT, 'sdd', 'assets', name), encoding='utf-8') as f:
        return json.load(f)


@lru_cache(maxsize=1)
def giant_assets():
    return asset('giant104.json')


def scripts():
    """CMB-13: tables of the pose interpreter from the approved timelines: per class a list of
    (frame tile, dx, dy, flags) a tick, and the point of its weapon where the shot leaves"""
    lines = {int(c): u for c, u in asset('attack_timelines.json').items() if int(c) not in NATIVE}
    poses = asset('sprites.json')
    ids = sorted(lines)
    offsets, sockets, steps = bytearray(), bytearray(), bytearray()
    for cid in ids:
        unit = lines[cid]
        offsets.extend(struct.pack('>H', len(steps)))
        event = next(p for p in unit['timeline'] if p.get('release'))
        x, y = unit['socket']
        left, top = (4, 7) if len(poses[str(cid)]['battle'][0]) == 16 else (0, 0)
        sockets.extend(struct.pack('bb', x - 12 + left + event['x'], y - 24 + top + event['y']))
        for phase in unit['timeline']:
            for tick in range(phase['ticks']):
                flag = int(tick == 0 and phase.get('release', False))
                steps.extend(struct.pack('BbbB', POSE_TILE[phase['pose']], phase['x'], phase['y'], flag))
        steps.extend(bytes((POSE_TILE[0], 0, 0, 2)))
    indices = bytes(ids.index(c) if c in ids else 255 for c in range(ids[0], ids[-1] + 1))
    return ids[0], indices, bytes(offsets), bytes(sockets), bytes(steps), len(ids)


class Registry:
    """the previous build's patch calls, checked by core.Build"""
    def __init__(self, b):
        self.b_, self.orig, self.b = b, b.orig, b.rom
        self.req = 'CMB-09'

    def patch(self, a, new, old, note=''):
        self.b_.patch(a, bytes(new), bytes(old), self.req)

    def add(self, blob):
        return self.b_.add(bytes(blob), self.req)

    def alloc(self, n):
        return self.b_.alloc(n, self.req)

    def put(self, a, code):
        self.b[a:a + len(code)] = code


def attack_budget(b):
    """BAL-07: HP above 10 keep a commander alive longer, they do not give him more strikes"""
    budget = bytes.fromhex('302e002ce2485a40')                 # move.w $2c(a6),d0; lsr.w #1; addq.w #5
    L = b.code('''
budget: move.w  $2c(a6),d0
        bsr.w   cap
        lsr.w   #1,d0
        addq.w  #5,d0
        rts
forecast:
        move.w  $ffffe3a4.l,d0
        bsr.w   cap
        subq.w  #1,d0
        move.w  d0,$ffffe3a4.l
        move.w  $ffffe3a6.l,d0
        bsr.w   cap
        subq.w  #1,d0
        move.w  d0,$ffffe3a6.l
        rts
cap:    cmpi.w  #10,d0
        bls.w   capped
        move.w  #10,d0
capped: rts''', 'BAL-07')
    call = bytes.fromhex('4eb9') + struct.pack('>I', L['budget']) + bytes.fromhex('4e71')
    for site in (0x15BC, 0x166A, 0x1D50, 0x1DFE, 0x2156, 0x21C0, 0x2332, 0x277A, 0x2FBA, 0x34D2, 0x3640):
        b.patch(site, call, budget, 'BAL-07')
    # the AI's forecast rolls once per HP: cap the rolls, keep the HP of the target
    b.patch(0xECD8, bytes.fromhex('4eb9') + struct.pack('>I', L['forecast']) + bytes.fromhex('4e71') * 3,
            '5379ffffe3a45379ffffe3a6', 'BAL-07')
    return budget, call


def animations(b, budget, budget_call, LF):
    r = Registry(b)
    assemble = core.asm
    FXV = combat.FX_VRAM
    FT = 0x8000 | FXV // 32
    SIZE = [0]
    SIRT, CASTP = 0xFF0EA0, 0xFF0EA2
    SNDT = combat.SOUND + 6                      # frames since the last effect: cleared to repeat one at once
    FLS, SAVE, FLASHED = combat.FLASH_STATE, combat.PALETTE_SAVE, combat.PALETTE_FLASHED
    r.b_.reserve_ram(SIRT, 2, 'siren watchdog')
    r.b_.reserve_ram(CASTP, 2, 'Archsage caster')
    r.b_.reserve_ram(0xFF0EA4, 2, 'giant palette flag')
    # the main loop: silence the PSG if the charge of the Archsage stopped feeding its siren
    quiet = b.code(f'''
        tst.w   ${SIRT:x}.l
        beq.w   q_x
        subq.w  #1,${SIRT:x}.l
        bne.w   q_x
        move.b  #$ff,$c00011.l
        move.b  #$bf,$c00011.l
        move.b  #$df,$c00011.l
q_x:    rts''', 'CMB-10')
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
    assert STAR_HANDLER == A_INIT
    i_flame = KINDS.index('flame')
    SIZE[0] = 0x600; a = r.alloc(0x600)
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
    hitl = bytearray(r.orig[0x2564:0x2654])                                              # the hitter's loop
    sub(hitl, bytes.fromhex('32bc1954'), bytes.fromhex('32bc') + w(A_FLO))               # tongues of fire behind
    hend = hitl.find(bytes.fromhex('08e900040022')); assert hend >= 0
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
        move.w  $e(a6),d0
        lsr.w   #3,d0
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
; the column has run out: the commander's strike is over and a new star is in his hand
HEND:   bset.b  #4,$22(a1)
        bclr.b  #7,$20(a1)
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
    a_hit = LS['ORIG'] + 2 * len(blk0) + 4
    a_init = a_hit + len(hitl)
    hitl[hend:hend + 6] = bytes.fromhex('4eb9') + LS['HEND'].to_bytes(4, 'big')        # ... and the hand fills
    code = code + blk0 + bytes.fromhex('4e75') + bytes(fire) + bytes.fromhex('4e75') + bytes(hitl) + bytes(init)
    r.put(a, code); assert len(code) <= SIZE[0], len(code)
    jmp = lambda t: bytes.fromhex('4ef9') + t.to_bytes(4, 'big')
    r.patch(LOW, jmp(LS['FTILE']) + bytes([0xE0, 0x0F, 0xF0, 0, 0xC0, 0x0F, 0xF0, 0, 0xA0, 0x0F, 0xF0, 0]) +
            jmp(LS['FTILE2']), b'\xff' * 24, 'Star Ranger fire column: frames + sprite lists')
    t94 = bytearray(r.orig[0x2094:0x2094 + 54]); t94[6:8] = w(0x2392)                 # attack: Ganelon's
    t94[2:4] = w(A_SRI); t94[8:10] = w(A_SRA)                                          # his own frames
    def lst(*e): return b''.join(bytes([y & 255, s, x & 255, 1]) for y, s, x in e)[:-1] + b'\0'
    cap = lambda top: lst((top + 16, 1, -16), (top, 7, -8), (top + 16, 1, 8))
    low2 = (bytes(t94) + jmp(a_init) + jmp(a_hit) + jmp(LS['FLOBJ']) + jmp(LS['FLF']) + jmp(LS['SRFI']) +
            jmp(LS['SRFA']) + b''.join(lst((y, 15, -16)) for y in PY) + b''.join(cap(y) for y in CY) +
            lst((-22, 0, -4)) + lst((-16, 1, -4)) + lst((-8, 0, -4)))
    assert D + len(low2) == FL2 + 4 <= 0x2546, hex(D + len(low2))
    r.patch(D, low2, r.orig[D:D + len(low2)], 'Star Ranger: big-class table with Ganelon attack, trampolines, lists')
    r.patch(0x23F4, bytes.fromhex('4eb9') + LS['SWEEP'].to_bytes(4, 'big') + bytes.fromhex('6000') +
            (0x2546 - 0x23FA - 2).to_bytes(2, 'big'), r.orig[0x23F4:0x23FE], 'sweeping column: fire for the Star Ranger')

    r.req = 'CMB-10'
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
    assert ARCH_HANDLER == A_INIT100 and A_ARFI + 6 <= 0x2546
    i_arch = KINDS.index('arch')
    CHG, PER, HITF, NB = 54, 13, 2, 10
    PALMX, PALMY = 10, 14
    sir = b''
    for i in range(CHG):
        u = i / CHG
        N = max(1, int(63 / (6.3 ** u))); N2 = min(1023, round(N * 16 / 1.06)); att = round((1 - u) * 5)
        sir += bytes([0xC0 | (N & 15), (N >> 4) & 0x3F, 0xDF, 0xA0 | (N2 & 15), (N2 >> 4) & 0x3F, 0xF0 | att,
                      0xB0 | min(15, att + 2), 0])
    a_sir = r.add(sir)
    a_l16 = r.add(bytes([0, 0x05, 0, 0]))
    r.req = 'CMB-11'
    # 2026-12-11 Hierophant (101) shares this handler, table and trampolines (his frames are laid out the same: stand,
    # strike = the shot, rear = the charge); ATK100 / ATKST / CAST / BDRAW tell him apart by the class of the
    # combatant on his side ($FFE3DA side 0, $FFE422 side 1 - the words $E27A spawns the two commanders from).
    # Charge: BUZZ writes the PSG every frame - the noise channel's periodic buzz clocked by tone 3, climbing
    # 60 -> 230 Hz and swelling, every 5th frame a white crackle (a live wire, "тзззз"). Then BEAMGO spawns the beam
    # (the caster object with $42 = 1): it grows from the orb BSPD px a frame to the edge of the field, every enemy the
    # front passes gets a roll $ED54 (a kill as in $2564), then it burns HOLD frames, rolling against every enemy
    # still standing every BREP frames, flickering thin / thick. Its squeal (SQUEAL): tone 2 near 3.1 kHz jittered
    # +-14% every frame over a 1.1 kHz periodic buzz, a white crack for the first frames, fading as it burns out.
    i_beam = KINDS.index('beam')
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
    r.req = 'CMB-12'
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
    giant = giant_assets()
    T104, GFRT, GCP = 0x2510, 0x5A, 0xFF0EA4
    G_NB, G_CHG, G_BOLTF, G_DEND, G_ROARN = 10, 54, 12, 100, 90
    ginfo = giant
    GT = {k: r.add(bytes.fromhex(v)) for k, v in giant['tables'].items()}
    a_gorbp = r.add(b''.join(GT['orb%d' % s].to_bytes(4, 'big') for s in range(5)))
    a_gopos = r.add(b''.join(struct.pack('>hhh', *p) for p in ginfo['orbpos']))
    a_gcsz = r.add(bytes.fromhex(giant['charge']))
    a_gdsz = r.add(bytes([4, 4, 4, 4, 3, 3, 3, 3, 2, 2, 2, 2]))
    a_gssz = r.add(bytes([3, 3, 3, 2, 2, 2, 1, 1, 1, 0, 0, 0]))
    a_gbuzz = r.add(bytes.fromhex(giant['buzz']))
    a_groar = r.add(bytes.fromhex(giant['roar']))
    a_gpi = r.add(bytes([3, 7, 11, 12, 15, 0]))
    a_glp = r.add(bytes([0xF0, 0x07, 0xF8, 0]))       # a 16x32 bolt piece, centred
    a_gly = r.add(bytes([0xF0, 0x0F, 0xF0, 0]))       # a 32x32 gold piece, centred
    a_gqb = r.add(bytes([0xF0, 0x05, 0xF0, 0]))       # a 16x16 quarter of the purple burst
    a_gqy = r.add(bytes([0xE0, 0x0F, 0xE0, 0]))       # a 32x32 quarter of the gold burst
    a_gsp = r.add(bytes([0xF8, 0x05, 0xF8, 0]))       # the 16x16 spark
    G_SPARK = ginfo['spark']; G_SKX, G_SKY = ginfo['skull']
    i_rev, i_revy = KINDS.index('rev'), KINDS.index('revy')
    PAL = 0xFFFF8F92
    G_MINY = 86
    G_ST0 = 0x1E58
    G_HP = 'move.w  $2c(a6),$2c(a1)'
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
    r.req = 'CMB-13'
    # Scripted commander attacks. The interpreter consumes one entry per tick:
    # frame tile, sprite displacement, shot flag, and end flag.
    xfirst, xindices, xoffsets, xsockets, xsteps, xcount = scripts()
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
        jmp     $23ac.l
at_bz:  bsr.w   BUZZ
        jmp     $23ac.l
at_go:  movem.l d1-d7/a1-a6,-(sp)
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
        tst.w   $2e(a6)
        beq.w   cs_end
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
        move.w  a1,$28(a6)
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

    # class attack handlers in the combat scene; the giant's own graphics
    anim = b.shared['anim_table']
    for c in sorted(set(scripts_ids()) | {100, 101, 104}):
        b.rom[anim + 2 * c:anim + 2 * c + 2] = struct.pack('>H', ARCH_HANDLER)
    b.rom[anim + 2 * 94:anim + 2 * 94 + 2] = struct.pack('>H', STAR_HANDLER)
    return quiet['start']


def scripts_ids():
    return [int(c) for c in asset('attack_timelines.json') if int(c) not in NATIVE]


def apply(b):
    budget, budget_call = attack_budget(b)
    strike, sound, flash = (b.shared['combat'][k] for k in ('strike', 'sound', 'flash'))
    LF = {'FXUP': strike['UPLOAD'], 'SFX': sound['SFX'], 'FLASH': flash['FLASH']}
    b.shared['quiet'] = animations(b, budget, budget_call, LF)
