"""Specification 09: Cyrillic fonts, names, interface and picture labels (RU-01..RU-05).

Data: sdd/data/ui_ru.toml (interface), sdd/data/names_ru.toml (names), sdd/assets/russian.json (the approved
glyphs and picture labels).  Story texts belong to the campaign (specification 06).
"""
import json, os, re, struct
from functools import lru_cache
from . import core
from gfxenc import encode2

FONT_RES, TALL_RES, FONT_LOADER, CHAR_TILE = 2, 126, 0x53B4, 0x6316
TILE0, CODE0 = 0xD1, 0x81                   # own 8x8 letters: VRAM tiles and byte codes
BAD_CODES = (0x85, 0xA0)                    # 0x85 is white space to text tools, 0xA0 is not drawn by the engine
LOOKALIKE = {'А': 'A', 'В': 'B', 'Е': 'E', 'Ё': 'E', 'К': 'K', 'М': 'M', 'Н': 'H', 'О': 'O', 'Р': 'P', 'С': 'C',
             'Т': 'T', 'Х': 'X', 'а': 'a', 'е': 'e', 'ё': 'e', 'о': 'o', 'р': 'p', 'с': 'c', 'х': 'x', 'у': 'y'}
ALPHA = [chr(97 + i) for i in range(26)] + [chr(65 + i) for i in range(26)]     # glyphs of the tall font
BLANK = 0x65                                # empty tile of a tall menu block
PANEL = 0xC74A                              # tile words of the map status line
PRESS_START = 0x215A2
CREDITS = (0x204E0, 0x20960)


@lru_cache(maxsize=1)
def art():
    with open(os.path.join(core.ROOT, 'sdd', 'assets', 'russian.json'), encoding='utf-8') as f:
        return json.load(f)


@lru_cache(maxsize=1)
def codes():
    """{Cyrillic letter: byte code}"""
    own = list(art()['small'])
    free = [c for c in range(CODE0, CODE0 + len(own) + len(BAD_CODES)) if c not in BAD_CODES]
    out = {ch: free[i] for i, ch in enumerate(own)}
    out.update({k: ord(v) for k, v in LOOKALIKE.items()})
    return out


def encode(s):
    """text -> the bytes the game prints"""
    s = s.replace("'", '`').replace('—', '-').replace('…', '...').replace('«', '"').replace('»', '"')
    table, out = codes(), bytearray()
    for ch in s:
        if ch in table:
            out.append(table[ch])
        elif 0x20 <= ord(ch) < 0x7F or ch in '\r\n':
            out.append(ord(ch))
        else:
            raise core.BuildError(f'RU-02: no letter {ch!r} in {s!r}')
    return bytes(out)


def tile_of(ch):
    """the 8x8 font tile that shows this character"""
    code = encode(ch)[0]
    own = sorted(c for k, c in codes().items() if k not in LOOKALIKE)
    if code in own:
        return TILE0 + own.index(code)
    with open(core.ORIGINAL, 'rb') as f:
        f.seek(CHAR_TILE + code)
        return f.read(1)[0]


@lru_cache(maxsize=1)
def names():
    return core.data('names_ru')['name']


def name(english, width, what):
    """the Russian name for an English one, padded to the field width (RU-03)"""
    ru = names().get(english)
    if ru is None:
        raise core.BuildError(f'RU-01: {what} {english!r} has no Russian name')
    return field(ru, width, what)


def field(ru, width, what):
    if len(ru) > width:
        raise core.BuildError(f'RU-03: {what} {ru!r} is longer than {width}')
    return encode(ru.ljust(width))


def tiles4(rows, ink=15, paper=13):
    """rows of 8 '#'/'.' -> 4bpp tiles"""
    out = bytearray()
    for row in rows:
        px = [ink if c == '#' else paper for c in row]
        out += bytes(px[x] << 4 | px[x + 1] for x in range(0, 8, 2))
    return bytes(out)


def small_font(b):
    """the own letters: a tile resource loaded together with the game's font, and their codes in its table"""
    extra = b.resource(encode2(b''.join(tiles4(rows) for rows in art()['small'].values())), 'RU-02')
    L = b.code(f'''
hook:   cmpi.w  #{FONT_RES},d1
        bne.b   orig
        tst.w   d2
        bne.b   orig
        movem.l d1-d2/a1,-(sp)
        move.w  #{extra},d1
        move.w  #{TILE0 * 32},d2
        jsr     ${FONT_LOADER:x}.l
        movem.l (sp)+,d1-d2/a1
orig:   movem.l d1-d2/a1,-(sp)
        jsr     $58e2.l
        jmp     $53be.l''', 'RU-02')
    b.hook(FONT_LOADER, L['start'], '48e760404eb9000058e2', 'RU-02', call=False)
    for ch, code in codes().items():
        if ch not in LOOKALIKE:
            a = CHAR_TILE + code
            b.patch(a, bytes([tile_of(ch)]), b.orig[a:a + 1], 'RU-02')


def tall_menus(b, ui):
    """8x16 menu font: Cyrillic letters take the places of Latin ones the menus no longer use; then the menus"""
    strings = [s for m in ui['menu'] for s in m['new']]
    letters = sorted({c for s in strings for c in s if c not in LOOKALIKE and c != ' '})
    used = {ALPHA.index(LOOKALIKE[c]) for s in strings for c in s if c in LOOKALIKE}
    free = [g for g in range(52) if g not in used]
    if len(letters) > len(free):
        raise core.BuildError('RU-02: the tall font is full')
    glyph = {k: ALPHA.index(v) for k, v in LOOKALIKE.items()}
    glyph.update(zip(letters, free))
    top = lambda g: g // 16 * 32 + g % 16

    a = b.u32(b.RES_TABLE + 4 * TALL_RES)
    if b.u16(a) != 1:
        raise core.BuildError('RU-02: the tall font is stored raw in the original')
    size = 128 * 32
    font = bytearray(b.orig[a + 4:a + 4 + size])
    for c in letters:
        rows = art()['tall'][c]
        t = top(glyph[c])
        font[t * 32:t * 32 + 32] = tiles4(rows[:8])
        font[(t + 16) * 32:(t + 16) * 32 + 32] = tiles4(rows[8:])
    b.replace_resource(TALL_RES, b.orig[a:a + 4] + bytes(font), 'RU-02')   # raw: copied without the unpacker

    for m in ui['menu']:
        rec = m['at']
        kind, width, height = struct.unpack('>HHH', b.orig[rec:rec + 6])
        if kind != 2 or height != 2 * len(m['old']):
            raise core.BuildError(f'RU-04: no menu block at ${rec:X}')
        end = b.orig.index(b'\xff', rec + 6)
        grid = []
        for s in m['new']:
            if len(s) > width:
                raise core.BuildError(f'RU-03: menu entry {s!r} is wider than {width}')
            grid.append([(BLANK, BLANK) if c == ' ' else (top(glyph[c]), top(glyph[c]) + 16) for c in s.ljust(width)])
        cells = [t for x in range(width) for row in grid for t in row[x]]      # column by column
        data = bytearray([0xFA])
        i = 0
        while i < len(cells):
            j = i
            while j < len(cells) and cells[j] == cells[i] and j - i < 255:
                j += 1
            data += bytes([0xFE, j - i, cells[i]]) if j - i >= 3 else bytes(cells[i:j])
            i = j
        data.append(0xFF)
        room = end + 1 - (rec + 6)
        if len(data) > room:
            raise core.BuildError(f'RU-03: menu block ${rec:X} does not fit')
        b.patch(rec + 6, data + bytes(room - len(data)), b.orig[rec + 6:end + 1], 'RU-04')


def interface(b, ui):
    """plain strings of the original, rewritten where they are"""
    for s in ui['string']:
        old, new = s['old'].encode('latin1'), encode(s['new'])
        if len(new) > len(old):
            raise core.BuildError(f'RU-03: {s["new"]!r} is longer than {s["old"]!r}')
        if old.endswith(b'\r') and len(new) < len(old):     # a boxed text: end it here, spaces would wipe the frame
            new += b'\xff'
        b.patch(s['at'], new.ljust(len(old)), old, 'RU-04')
    w = ui['words']

    # the title prompt is printed as tile = code - $20, without the character table
    prompt = bytes(0x20 + tile_of(c) if c in codes() and c not in LOOKALIKE else encode(c)[0] for c in w['press_start'])
    b.patch(PRESS_START, prompt, b'PRESS START', 'RU-01')

    goals = b.add(encode(w['goals']) + b'\xff', 'RU-04')            # one byte longer than "Win / Lose": moved
    b.repoint([0x10CAA], 0x30FA6, goals, 'RU-04')

    # the soldier list prints "A20 D14 M 6" letter by letter (d6 = letter, d1 = column): D and M become pairs
    for at, old, pair in ((0x13788, 'D', w['soldier_df']), (0x137BA, 'M', w['soldier_mv'])):
        first, second = encode(pair)
        L = b.code(f'move.w #${first:x},d6\n jsr $5efe.l\n addq.w #1,d1\n move.w #${second:x},d6\n jmp $5efe.l', 'RU-04')
        b.patch(at + 4, bytes.fromhex('4eb9') + struct.pack('>I', L['start']),
                bytes.fromhex('4eb900005efe'), 'RU-04')
        if b.orig[at:at + 4] != bytes.fromhex('3c3c') + ord(old).to_bytes(2, 'big'):
            raise core.BuildError(f'RU-04: no letter {old} at ${at:X}')
    # the line below, "A+2 D+2": the longer "ЗЩ+" needs one more column, taken from the left half
    df = b.add(encode(w['correction_df']) + b'\xff', 'RU-04')
    for at, new, old in ((0x12A00, '4e71', '5241'), (0x12A14, f'{df:08x}', '00031b0c'), (0x12A1E, '5f41', '5141'),
                         (0x12A5A, '5a41', '5c41'), (0x12A7C, '5a41', '5841')):
        b.patch(at, bytes.fromhex(new), old, 'RU-04')

    staff = b.orig[CREDITS[0]:CREDITS[1]]               # staff roll: headers only, the names stay
    for en, ru in ui['credits'].items():
        found = [m for m in re.finditer(rb'(?<![ -~])( *)' + re.escape(en.encode()) + rb'( *)(?![ -~])', staff)
                 if m.end() - m.start() == 23]
        if len(found) != 1:
            raise core.BuildError(f'RU-05: credit header {en!r} not found')
        b.patch(CREDITS[0] + found[0].start(), field(ru.center(23).rstrip(), 23, 'credit'), found[0].group(), 'RU-05')


def pictures(b, ui):
    """labels the game draws as tiles: the approved redrawn tiles under the same numbers, and the status line"""
    for res, hexed in art()['labels'].items():
        data, res = bytes.fromhex(hexed), int(res)
        a = b.u32(b.RES_TABLE + 4 * res)
        if b.u16(a) == 1:                       # stored raw: the panel code copies it without the unpacker
            body = b'\x00\x01' + bytes([len(data) // 32 & 255, 0]) + data
        else:
            body = encode2(data)
        b.replace_resource(res, body, 'RU-01')
    for i, (old, new) in ui['panel'].items():
        was = 0x8065 if old == ' ' else 0x8000 | tile_of(old)
        b.patch(PANEL + 2 * int(i), struct.pack('>H', 0x8000 | tile_of(new)), struct.pack('>H', was), 'RU-01')


def apply(b):
    ui = core.data('ui_ru')
    small_font(b)
    tall_menus(b, ui)
    interface(b, ui)
    pictures(b, ui)
