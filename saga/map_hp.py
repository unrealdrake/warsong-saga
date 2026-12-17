"""Fit extra commander HP into the map's single 8×8 label tile."""
from asm68k import assemble


VRAM = 0xFC20  # map labels use one slot per commander group; the battle font uses this space in combat
DIGITS = (
    (7, 5, 5, 5, 7), (2, 6, 2, 2, 7), (7, 1, 7, 4, 7), (7, 1, 7, 1, 7),
    (5, 5, 7, 1, 1), (7, 4, 7, 1, 7), (7, 4, 7, 5, 7), (7, 1, 1, 2, 2),
    (7, 5, 7, 5, 7), (7, 5, 7, 1, 7),
)
NARROW = (
    (3, 3, 3, 3, 3), (1, 3, 1, 1, 1), (3, 1, 3, 2, 3), (3, 1, 3, 1, 3),
    (2, 2, 3, 1, 1), (3, 2, 3, 1, 3), (3, 2, 3, 3, 3), (3, 1, 1, 1, 1),
    (3, 3, 0, 3, 3), (3, 3, 3, 1, 3),
)


def map_digits():
    data = bytearray()
    for hp in range(11, 256):
        digits = str(hp)
        shapes, width = (DIGITS, 3) if len(digits) == 2 else (NARROW, 2)
        face = {(i * (width + 1) + bit, y) for i, digit in enumerate(digits)
                for y, row in enumerate(shapes[int(digit)], start=1)
                for bit in range(width) if row & (1 << (width - 1 - bit))}
        pixels = [[0] * 8 for _ in range(8)]
        for x, y in face:
            pixels[y + 1][min(x + 1, 7)] = 14
        for x, y in face:
            pixels[y][x] = 15
        for row in pixels:
            data.extend(row[x] * 16 + row[x + 1] for x in range(0, 8, 2))
    return data


def apply(rom):
    font = rom.add(map_digits())
    vdp_write = (((VRAM & 0x3FFF) | 0x4000) << 16) | (VRAM >> 14)
    code, _ = assemble(f'''
            cmpi.w  #10,d1
            bhi.w   decimal
            addi.w  #$ff,d1          ; original glyph and faction variant
            add.w   d2,d1
            rts
decimal:    movem.l d0/d3/a1,-(sp)   ; d1 is the unit record's unsigned HP byte
            subi.w  #11,d1
            lsl.w   #5,d1
            lea     ${font:x}.l,a1
            adda.w  d1,a1
            moveq   #0,d1
            move.b  $9(a0),d1       ; group 0..15
            move.l  d1,d0
            lsl.l   #8,d0
            lsl.l   #8,d0
            lsl.l   #5,d0
            addi.l  #${vdp_write:x},d0
            dc.w    $40e7,$46fc,$2700
            move.l  d0,$c00004.l
            moveq   #7,d3
copy:       move.l  (a1)+,$c00000.l
            dbra    d3,copy
            dc.w    $46df
            addi.w  #${VRAM // 32:x},d1
            movem.l (sp)+,d0/d3/a1
            rts
    ''', 0)
    draw = rom.add(code)
    rom.patch(0x9DE4, bytes.fromhex('4eb9') + draw.to_bytes(4, 'big'),
              bytes.fromhex('064100ffd242'), 'map HP above 10')
