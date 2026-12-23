"""CAM-08: crashes of the original engine that the campaign runs into (needed from M1 on: big parties)."""
import struct
from . import core

SPIRAL = sorted(((x, y) for x in range(-3, 4) for y in range(-3, 4) if x or y),
                key=lambda c: (max(abs(c[0]), abs(c[1])), abs(c[0]) + abs(c[1])))


def apply(b):
    reinforcement_commander(b)
    reinforcement_troops(b)
    battle_start_troops(b)
    character_table(b)


def reinforcement_commander(b):
    """$145A4 walks a 24-step offset table with no end check: a crowded entry hangs the game.  Walk a 7x7
    spiral and fall back to the entry tile."""
    steps, px, py = [], 0, 0
    for x, y in SPIRAL:
        steps.append((x - px, y - py)); px, py = x, y
    a_steps = b.add(struct.pack(f'>{len(steps)}h', *[s[0] for s in steps]) +
                    struct.pack(f'>{len(steps)}h', *[s[1] for s in steps]), 'CAM-08')
    n = 2 * len(steps)
    L = b.code(f'''
        cmpi.w  #{n},d6
        bcc.w   sp_end
        movem.l a0,-(sp)
        lea     ${a_steps:x}.l,a0
        add.w   (a0,d6.w),d1
        add.w   {n}(a0,d6.w),d2
        movem.l (sp)+,a0
        addq.w  #2,d6
        moveq   #1,d0                    ; Z=0: try this tile
        rts
sp_end: subi.w  #{px},d1                 ; back to the entry tile
        subi.w  #{py},d2
        moveq   #0,d0                    ; Z=1: use it
        rts''', 'CAM-08')
    new = bytes.fromhex('4cdf0006') + bytes.fromhex('4eb9') + struct.pack('>I', L['start'])
    new += bytes([0x66, (0x145A4 - (0x145D8 + len(new) + 2)) & 0xFF])         # bne.b retry
    new += bytes.fromhex('1741000b' '1742000c')                              # move.b d1,$b(a3) / d2,$c(a3)
    new += bytes([0x60, (0x145F2 - (0x145D8 + len(new) + 2)) & 0xFF])         # bra.b placed
    new += bytes.fromhex('4e71') * ((26 - len(new)) // 2)
    b.patch(0x145D8, new, '4cdf000641f900031b92363060003830 6030d243d444544660b2'.replace(' ', ''), 'CAM-08')


def reinforcement_troops(b):
    """the same runaway for the soldiers around a reinforcement commander ($146EE): a soldier who does not fit
    stays out."""
    L = b.code('''
        addq.w  #2,d7
        cmpi.w  #48,d7
        bcc.w   tp_out
        move.l  (sp)+,d2
        jmp     $146ee.l
tp_out: movea.l (a1),a3
        bset    #1,2(a3)
        move.b  #0,3(a3)
        move.b  d3,$b(a3)
        move.b  d4,$c(a3)
        adda.w  #4,a1
        clr.w   d7
        move.l  (sp)+,d2
        dbra    d2,tp_nx
        jmp     $14754.l
tp_nx:  jmp     $146ee.l''', 'CAM-08')
    b.hook(0x1475A, L['start'], '5447241f6000ff8e', 'CAM-08', call=False)


def battle_start_troops(b):
    """and the third copy, the animated placement at the start of a battle ($14BDC)"""
    L = b.code('''
        addq.w  #2,$ffffe89c.w
        cmpi.w  #48,$ffffe89c.w
        bcc.w   ap_out
        jmp     $14bdc.l
ap_out: movea.l (a1),a3
        bset    #1,2(a3)
        move.b  #0,3(a3)
        move.w  $ffffe8a4.w,d0          ; the commander's tile
        move.b  d0,$b(a3)
        move.w  $ffffe8a6.w,d0
        move.b  d0,$c(a3)
        jmp     $14c4c.l''', 'CAM-08')
    b.hook(0x14CA2, L['start'], '5479ffffe89c6000ff32', 'CAM-08', call=False)


def character_table(b):
    """the character -> unit table $FF311A has 16 entries; guests with character numbers >= 16 overwrote the
    troop counts after it."""
    for site, reg, op in ((0x1451C, 'a0', '218b'), (0x1498A, 'a5', '2b8b')):
        L = b.code(f'''
        lea     $ff311a.l,{reg}
        clr.w   d2
        move.b  1(a3),d2
        cmpi.w  #16,d2
        bcc.w   ct_skip
        lsl.w   #2,d2
        move.l  a3,({reg},d2.w)
        rts
ct_skip: lsl.w  #2,d2
        rts''', 'CAM-08')
        lea = '41f9' if reg == 'a0' else '4bf9'
        b.hook(site, L['start'], lea + '00ff311a4242142b0001e54a' + op + '2000', 'CAM-08')
