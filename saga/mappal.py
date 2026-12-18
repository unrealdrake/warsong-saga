"""Own map palette for each tileset (2026-12-17).

The original engine has ONE map palette: four 16-colour lines at $23DF4 (normal), $23E14 (bright: the tiles of the
movement range), $23E34 (second frame of the water animation) and $23E54 (grey).  Six places load them:

  $927E lea $23DF4 / $9290 lea $23E34   water animation (line 3)
  $95B4 lea $95C4 -> table (line 2 normal, line 3 grey)
  $95D6, $95E6 lea $23DF4               lines 2 and 3 normal
  $9600 lea $23DF4                      line 3 normal
  $961A lea $23E14                      line 2 bright  (and $9624 lea $23E54 line 3 grey, left as is: see below)

Each of these now calls a small routine that looks the current tileset up ($FFB084, set at $8C62) in a 64-entry
table of block addresses; a block is the same four lines.  Tilesets without their own palette point at $23DF4, so the
original tilesets and maps look exactly as before.  New palettes: PALETTES[tileset id] = 16 (r, g, b) colours, 0..255;
bright and grey lines are derived the way the original ones are (bright = +2 per channel, grey = dark luminance, white -> level 3 of 7;
already light colours, where +2 would vanish, get a warm tint instead), the
water-animation line repeats the normal one (new tilesets do not animate).
"""
from asm68k import assemble

ORIG = 0x23DF4
N_IDS = 64

# tileset id -> 16 colours (index 0 is transparent / black)
PALETTES = {}


def md(rgb):
    """(r, g, b) 0..255 -> Mega Drive colour word (3 bits per channel, even values)"""
    r, g, b = (min(7, (v + 18) // 36) for v in rgb)
    return (b << 9) | (g << 5) | (r << 1)


def lines(cols):
    base = [md(c) for c in cols]
    bright = []
    for w in base:
        r, g, b = (w >> 1) & 7, (w >> 5) & 7, (w >> 9) & 7
        if min(r, g, b) >= 5: b -= 2             # already light (snow): a warm tint, white cannot get brighter
        else: r, g, b = min(7, r + 1), min(7, g + 1), min(7, b + 1)
        bright.append((b << 9) | (g << 5) | (r << 1))
    grey = []
    for w in base:
        r, g, b = (w >> 1) & 7, (w >> 5) & 7, (w >> 9) & 7
        L = min(7, (3 * r + 6 * g + b + 5) // 10)
        v = 0 if L == 0 else min(3, (3 * L + 4) // 7)   # dark like the original grey line (white -> 3)
        grey.append((v << 9) | (v << 5) | (v << 1))
    bright[0], grey[0] = base[0], base[0]
    out = bytearray()
    for line in (base, bright, base, grey):
        for w in line: out += w.to_bytes(2, 'big')
    return bytes(out)


SRC = '''
BASE:   move.w  d0,-(sp)
        move.w  $ffffb084.l,d0
        andi.w  #$3f,d0
        lsl.w   #2,d0
        lea     TABLE,a1
        movea.l (a1,d0.w),a1
        move.w  (sp)+,d0
        rts
P20:    bsr.w   BASE
        adda.w  #$20,a1
        rts
P40:    bsr.w   BASE
        adda.w  #$40,a1
        rts
P60:    bsr.w   BASE
        adda.w  #$60,a1
        rts
PALT:   movem.l d1/a3-a4,-(sp)
        movea.l a1,a3
        adda.w  #$40,a3
        move.l  a1,-(sp)
        bsr.w   BASE
        movea.l a1,a4
        movea.l (sp)+,a1
        moveq   #7,d1
pl1:    move.l  (a4)+,(a3)+
        dbra    d1,pl1
        adda.w  #$40,a4
        moveq   #7,d1
pl2:    move.l  (a4)+,(a3)+
        dbra    d1,pl2
        lea     PEND,a2
        movem.l (sp)+,d1/a3-a4
        rts
PEND:   dc.w    $ffff
TABLE:
'''


def orig_rgb(rom):
    """the original map palette as 16 (r, g, b)"""
    out = []
    for k in range(16):
        w = rom.o16(ORIG + 2 * k)
        out.append((((w >> 1) & 7) * 36, ((w >> 5) & 7) * 36, ((w >> 9) & 7) * 36))
    return out


def apply(b):
    import os
    r = b.rom
    import snow_art, desert_art, ember_art, harbour_art, crystal_art, marble_art, chaos_art, stone_art, cinder_art, deadwood_art, crypt_art, autumn_art, summer_art
    for art in (snow_art, desert_art, ember_art, harbour_art, crystal_art, marble_art, chaos_art, stone_art, cinder_art, deadwood_art, crypt_art, autumn_art): PALETTES.setdefault(art.TID, art.PAL)
    if os.environ.get('SAGA_PALTEST'):          # test build: sky tileset 14 with a pale sky blue in place of index 10
        cols = orig_rgb(r); cols[10] = (108, 180, 252)
        PALETTES[14] = cols
    blocks = {tid: r.add(lines(cols)) for tid, cols in sorted(PALETTES.items())}
    a = r.alloc(0x100 + 4 * N_IDS)
    code, L = assemble(SRC, a)
    table = b''.join((blocks.get(t, ORIG)).to_bytes(4, 'big') for t in range(N_IDS))
    r.put(a, code + table)
    assert L['TABLE'] == a + len(code)
    jsr = lambda lab: bytes.fromhex('4eb9') + L[lab].to_bytes(4, 'big')
    lea = lambda addr: bytes.fromhex('43f9') + addr.to_bytes(4, 'big')
    r.patch(0x927E, jsr('BASE'), lea(0x23DF4), 'map palette per tileset: water animation, frame 1')
    r.patch(0x9290, jsr('P40'), lea(0x23E34), 'map palette per tileset: water animation, frame 2')
    r.patch(0x95B4, jsr('PALT'), bytes.fromhex('45f9000095c4'), 'map palette per tileset: lines 2 normal + 3 grey')
    r.patch(0x95D6, jsr('BASE'), lea(0x23DF4), 'map palette per tileset: line 2')
    r.patch(0x95E6, jsr('BASE'), lea(0x23DF4), 'map palette per tileset: line 3')
    r.patch(0x9600, jsr('BASE'), lea(0x23DF4), 'map palette per tileset: line 3')
    r.patch(0x961A, jsr('P20'), lea(0x23E14), 'map palette per tileset: line 2 bright')
    r.patch(0x9624, jsr('P60'), lea(0x23E54), 'map palette per tileset: line 3 grey')
    return L
