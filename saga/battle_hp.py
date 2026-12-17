"""Gold decimal numerals for values beyond the original eleven battle HP pictures."""
from asm68k import assemble


VRAM = 0xFC20  # after the spell effect tiles, three tiles per digit
BLANK = 0x84D7
DIGITS = (
    (14, 27, 27, 27, 27, 27, 14),
    (4, 12, 4, 4, 4, 4, 14),
    (14, 27, 3, 6, 12, 24, 31),
    (30, 3, 3, 14, 3, 3, 30),
    (6, 14, 30, 22, 31, 6, 6),
    (31, 24, 24, 30, 3, 3, 30),
    (14, 24, 24, 30, 27, 27, 14),
    (31, 3, 6, 6, 12, 12, 12),
    (14, 27, 27, 14, 27, 27, 14),
    (14, 27, 27, 15, 3, 3, 14),
)


def gold_digits():
    """Make a tall narrow font with the battle panel's gold, highlight and shadow colors."""
    data = bytearray()
    for digit in DIGITS:
        columns = (0, 0, 1, 2, 2, 3, 4)
        face = {(x, 1 + y * 3 + dy) for y, row in enumerate(digit)
                for x, bit in enumerate(columns) if row & (16 >> bit) for dy in range(3)}
        pixels = [[13] * 8 for _ in range(24)]
        for x, y in face:
            pixels[y + 1][x + 1] = 14
        for x, y in face:
            pixels[y][x] = 4 if (x - 2, y) in face and (x + 1, y) not in face else 3
            if (x - 1, y) not in face:
                pixels[y][x] = 7
            if (x, y - 1) not in face:
                pixels[y][x] = 15
        for row in pixels:
            data.extend(row[x] * 16 + row[x + 1] for x in range(0, 8, 2))
    return data


def apply(rom):
    font = gold_digits()
    assert VRAM + len(font) <= 0x10000
    address = rom.add(font)
    vdp_write = (((VRAM & 0x3FFF) | 0x4000) << 16) | (VRAM >> 14)
    code, labels = assemble(f'''
init:       movem.l d0/a0,-(sp)      ; upload once when the first battle panel is initialized
            lea     ${address:x}.l,a0
            move.w  #{len(font) // 4 - 1},d0
            dc.w    $40e7,$46fc,$2700
            move.l  #${vdp_write:x},$c00004.l
upload:     move.l  (a0)+,$c00000.l
            dbra    d0,upload
            dc.w    $46df
            movem.l (sp)+,d0/a0
draw:       cmpi.w  #10,d4
            bhi.w   decimal
            jmp     $f90c.l          ; use the original large numerals from 0 to 10
decimal:    movem.l d1-d7/a1,-(sp)
            moveq   #0,d1
            move.w  d4,d1
            jsr     $6672.l          ; decimal digits packed as BCD
            move.w  d0,d4
            movem.l (sp),d1         ; original tile column
            jsr     $665e.l
            move.w  d0,d1
            jsr     $4a6c.l
            movea.l a0,a1
            bsr.w   digit
            move.w  d0,d7
            bsr.w   digit
            move.w  d0,d6
            moveq   #1,d3
            tst.w   d4               ; leave the third column blank for two digits
            bne.w   three
            move.w  d6,d5
            move.w  d7,d6
            move.w  #${BLANK:x},d7
            moveq   #0,d3
            bra.w   rows
three:      bsr.w   digit
            move.w  d0,d5
rows:       moveq   #2,d2
row:        move.w  d1,(a1)+
            move.w  d5,(a1)+
            addq.w  #2,d1
            move.w  d1,(a1)+
            move.w  d6,(a1)+
            addq.w  #2,d1
            move.w  d1,(a1)+
            move.w  d7,(a1)+
            addi.w  #124,d1
            addq.w  #1,d5
            addq.w  #1,d6
            add.w   d3,d7
            dbra    d2,row
            jsr     $4a74.l
            movem.l (sp)+,d1-d7/a1
            move.w  d4,d0
            rts
digit:      move.w  d4,d0
            andi.w  #15,d0
            mulu.w  #3,d0
            addi.w  #${0x8000 | (VRAM // 32):x},d0
            lsr.w   #4,d4
            rts
loss_left:  cmpi.w  #11,d1           ; ten marks in columns 2–11
            bhi.w   skip_mark
            jmp     $5eb0.l
loss_right: cmpi.w  #28,d1           ; ten marks in columns 37–28
            blt.w   skip_mark
            jmp     $5eb0.l
skip_mark:  rts
    ''', 0)
    base = rom.add(code)
    rom.repoint([0xD674], 0xF90C, base + labels['init'], 'upload gold battle HP numerals')
    rom.repoint([0xD68C, 0xD70C, 0xD724], 0xF90C, base + labels['draw'], 'battle HP above 10')
    rom.repoint([0xEFE2], 0x5EB0, base + labels['loss_left'], 'keep left loss marks inside the panel')
    rom.repoint([0xF076], 0x5EB0, base + labels['loss_right'], 'keep right loss marks inside the panel')
