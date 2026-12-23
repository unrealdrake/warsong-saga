"""CLS-13..CLS-15: names and portraits of the new characters."""
import json, os, struct
from . import core, russian
from gfxenc import encode2

CHAR_NAMES, N_CHARS, PORTRAIT_TABLE = 0x2B33A, 79, 0x2AC8C   # 16-byte names; (resource.w, palette.l)
BALDAROV, GHOST_SCENARIOS = 1, (26, 33)


def approved_portraits():
    with open(os.path.join(core.ROOT, 'sdd', 'assets', 'portraits.json')) as f:
        return {int(c): (bytes.fromhex(v['tiles']), bytes.fromhex(v['palette'])) for c, v in json.load(f).items()}


def grey_blue(palette):
    """CLS-15: the ghost of a portrait - every colour but 0 becomes pale blue-grey"""
    out = bytearray(palette)
    for k in range(1, 16):
        v = struct.unpack_from('>H', palette, 2 * k)[0]
        lum = (((v >> 1) & 7) + ((v >> 5) & 7) + ((v >> 9) & 7)) // 3
        r, g, b = (min(7, lum + d) for d in (1, 2, 3))
        struct.pack_into('>H', out, 2 * k, (b << 9) | (g << 5) | (r << 1))
    return bytes(out)


def apply(b):
    d = core.data('characters')
    new = {int(c): name for c, name in d['name'].items()}
    for c in range(N_CHARS):
        a = CHAR_NAMES + 16 * c
        english = new.get(c, b.orig[a:a + 16].split(b'\xff')[0].decode('latin1').strip())
        if english.strip('\x00'):
            b.patch(a, russian.name(english, 15, 'character') + b'\xff', b.orig[a:a + 16], 'CLS-13')

    entry = {}
    for c, (tiles, palette) in approved_portraits().items():
        entry[c] = struct.pack('>HI', b.resource(encode2(tiles), 'CLS-14'), b.add(palette, 'CLS-14'))
    for c, src in d['portrait_copy'].items():
        if int(c) not in entry:
            entry[int(c)] = bytes(b.orig[PORTRAIT_TABLE + 6 * src:PORTRAIT_TABLE + 6 * src + 6])
    for c, e in sorted(entry.items()):
        a = PORTRAIT_TABLE + 6 * c
        b.patch(a, e, b.orig[a:a + 6], 'CLS-14')

    # CLS-15: Baldarov as the Pale King's Death Knight speaks with a ghost palette ($C036 loads the palette of
    # the portrait of character d2)
    pal = b.u32(PORTRAIT_TABLE + 6 * BALDAROV + 2)
    ghost = b.add(grey_blue(b.orig[pal:pal + 32]), 'CLS-15')
    s1, s2 = (n - 1 for n in GHOST_SCENARIOS)
    L = b.code(f'''
        lea     $2ac8c.l,a1
        move.w  d2,d0
        add.w   d2,d0
        add.w   d2,d0
        add.w   d0,d0
        movea.l 2(a1,d0.w),a1
        cmpi.w  #{BALDAROV},d2
        bne.w   pp_x
        cmpi.w  #{s1},$ffffaeac.w
        beq.w   pp_g
        cmpi.w  #{s2},$ffffaeac.w
        bne.w   pp_x
pp_g:   lea     ${ghost:x}.l,a1
pp_x:   rts''', 'CLS-15')
    b.hook(0xC03C, L['start'], '43f90002ac8c3002d042d042d04022710002', 'CLS-15')
