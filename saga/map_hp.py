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


OUTLINE = 14                                  # black in both team palettes


def outlined(pixels):
    """2026-12-30: a dark rim around the digit (the originals only have a shadow below: unreadable on snow and marble)"""
    face = {(x, y) for y in range(8) for x in range(8) if pixels[y][x] not in (0, OUTLINE)}
    return [[OUTLINE if not pixels[y][x] and any((x + dx, y + dy) in face for dx in (-1, 0, 1) for dy in (-1, 0, 1))
             else pixels[y][x] for x in range(8)] for y in range(8)]


def pack(pixels):
    return bytes(row[x] * 16 + row[x + 1] for row in pixels for x in range(0, 8, 2))


def number(hp, colours=(15,) * 5):
    """the digits of `hp` as 8 rows of 8 pixels; colours: of the five rows"""
    digits = [int(c) for c in str(hp)]
    if len(digits) == 2: shapes = [(NARROW, 2) if d == 1 and k == 0 else (DIGITS, 3) for k, d in enumerate(digits)]
    else: shapes = [(NARROW, 2)] * len(digits)
    width = sum(w for _, w in shapes) + len(shapes) - 1
    x0 = min(1, 8 - width)                    # a free column on the left for the rim
    pixels = [[0] * 8 for _ in range(8)]
    for d, (font, w) in zip(digits, shapes):
        for y, row in enumerate(font[d]):
            for bit in range(w):
                if row & (1 << (w - 1 - bit)): pixels[y + 1][x0 + bit] = colours[y]
        x0 += w + 1
    return outlined(pixels)


def map_digits():
    return b''.join(pack(number(hp)) for hp in range(11, 256))


def outline_labels(b):
    """the original digits 1..10 of the map: resource 3, tiles 0-9 (player) and 16-25 (enemy)"""
    from gfxenc import encode2, gfx
    data = bytearray(gfx.decode_res(3))
    assert b.RES.ptr[3] == gfx.res_ptr(3), 'resource 3 was already replaced'
    for first, ten in ((0, (7, 15, 15, 7, 3)), (16, (5, 15, 15, 15, 5))):
        for hp in range(1, 11):
            at = 32 * (first + hp - 1)
            old = [[data[at + 4 * y + x // 2] >> (0 if x & 1 else 4) & 15 for x in range(8)] for y in range(8)]
            if hp == 10: new = number(10, ten)                       # eight pixels wide: no room for the rim
            else:                                                    # one pixel right and down, away from the edge
                face = [[0 if v == OUTLINE else v for v in row] for row in old]
                assert not any(row[7] for row in face) and not any(face[7]), hp
                new = outlined([[0] * 8] + [[0] + row[:7] for row in face[:7]])
            data[at:at + 32] = pack(new)
    for t in (*range(10, 16), *range(26, 32)):                       # the marks beside the digits: E, movement, ally
        at = 32 * t
        old = [[data[at + 4 * y + x // 2] >> (0 if x & 1 else 4) & 15 for x in range(8)] for y in range(8)]
        data[at:at + 32] = pack(outlined(old))
    b.RES.ptr[3] = b.rom.add(encode2(bytes(data)))


SLEEP = ('........', '.######.', '....##..', '...##...', '..##....', '.######.', '........', '........')
CONFUSED = ('........', '..####..', '.##..##.', '....##..', '...##...', '........', '...##...', '........')
MARKS = 0x1100                                # VRAM of the two tiles: never used (700 savestates of a full game)


def status_icons(rom):
    """2026-12-30: the original marks a sleeping or confused unit with the same E as one that has already acted"""
    art = rom.add(b''.join(pack(outlined([[15 if c == '#' else 0 for c in row] for row in g])) for g in (SLEEP, CONFUSED)))
    word = (((MARKS & 0x3FFF) | 0x4000) << 16) | (MARKS >> 14)
    code, _ = assemble(f'''
            btst    #5,2(a0)                 ; asleep (bit 2 = turned to stone: keeps the E)
            bne.w   sleep
            btst    #4,2(a0)
            bne.w   confused
            move.w  #$10a,d1                 ; original: E, faction variant
            add.w   d2,d1
            rts
sleep:      moveq   #0,d1
            bra.w   mark
confused:   moveq   #1,d1
mark:       movem.l d0/d3/a1,-(sp)
            lsl.w   #5,d1
            lea     ${art:x}.l,a1
            adda.w  d1,a1
            move.w  d1,d0
            swap    d0
            clr.w   d0
            addi.l  #${word:x},d0
            dc.w    $40e7,$46fc,$2700
            move.l  d0,$c00004.l
            moveq   #7,d3
copy:       move.l  (a1)+,$c00000.l
            dbra    d3,copy
            dc.w    $46df
            lsr.w   #5,d1
            addi.w  #${MARKS // 32:x},d1
            movem.l (sp)+,d0/d3/a1
            rts
    ''', 0)
    at = rom.add(code)
    rom.patch(0x9E36, bytes.fromhex('4eb9') + at.to_bytes(4, 'big'), bytes.fromhex('323c010ad242'), 'Z and ? marks')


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
