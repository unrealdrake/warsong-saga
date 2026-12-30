"""Russian for the 'tall' 8x16 font (graphics resource 126) used by menu tile blocks.
The 53 Latin tall glyphs are replaced: Cyrillic letters that look like Latin ones keep the Latin glyph,
the others get their own (stretched from the 8x8 glyphs of ru_font) in the slots of Latin letters that are no longer used.
Tile block record: header (word type=2 -> column major, w, h) + $FA ... tiles ($FE n t = n x t) ... $FF;
each letter = two tiles (top t, bottom t+16), blank = $65."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import ru_font

TALL_RES = 126
ALPHA = [chr(97 + i) for i in range(26)] + [chr(65 + i) for i in range(26)] + ['-']
BLANK = 0x65
LAT = {'А': 'A', 'В': 'B', 'Е': 'E', 'К': 'K', 'М': 'M', 'Н': 'H', 'О': 'O', 'Р': 'P', 'С': 'C', 'Т': 'T', 'Х': 'X',
       'а': 'a', 'е': 'e', 'о': 'o', 'р': 'p', 'с': 'c', 'х': 'x', 'у': 'y', 'Ё': 'E', 'ё': 'e'}
TAILS = set('ЦЩцщ')

# (address of the record header, old lines (check), new lines)
RECORDS = [
    (0x30d68, ['Move', 'Attack', 'Magic', 'Treat', 'Command'], ['Ход', 'Атака', 'Магия', 'Лечить', 'Приказ']),
    (0x30db8, ['Move', 'Attack'], ['Ход', 'Атака']),
    (0x30eee, ['Move', 'Defence', 'Attack', 'Manual'], ['Ход', 'Защита', 'Атака', 'Вручную']),
    (0x310b4, ['Slow', 'Normal', 'Fast'], ['Медленно', 'Норма', 'Быстро']),     # wider than the original: WIDER
    (0x310f6, ['On', 'Off'], ['Да', 'Нет']),
    (0x3151a, ['Soldier', 'Item', 'Start'], ['Солдат', 'Вещи', 'Старт']),
    (0x30fce, ['End of Phase', 'Full Size Map', 'Winning Condition', 'Semi-automatic', 'Game Speed', 'B G M', 'Interruption'],
     ['Конец хода', 'Вся карта', 'Условие победы', 'Полуавтомат', 'Скорость игры', 'Музыка', 'Сохранить']),
]


# 2026-12-30: records that are moved and get more columns: record header -> (new width, address of the window header
# (word 0 = width of the frame), address of the pointer to the block; the block starts 8 bytes before the record)
WIDER = {0x310b4: (8, 0x3109E, 0x310A6)}


def top_of(g):
    return (g // 16) * 32 + g % 16


def needed(strings):
    return sorted({c for s in strings for c in s if c not in LAT and c != ' '})


def assign(strings):
    """char -> glyph index (0..52)"""
    own = needed(strings)
    used = {ALPHA.index(LAT[c]) for s in strings for c in s if c in LAT}
    free = [g for g in range(52) if g not in used]
    assert len(own) <= len(free), (own, free)
    m = {c: ALPHA.index(LAT[c]) for c in LAT}
    for c, g in zip(own, free):
        m[c] = g
    return m


def glyph_rows(ch):
    """16 rows of 8 chars ('#'/'.') for a Cyrillic letter"""
    g8 = ru_font.UP.get(ch) or ru_font.LO.get(ch)
    cap = ch in ru_font.UP
    first = next(i for i, r in enumerate(g8) if '#' in r)
    rows = g8[first:]
    tail = []
    if ch in TAILS:
        tail = [rows[-1]] * 2
        rows = rows[:-1]
    h = 10 if cap or ch == 'б' else 7       # б has an ascender
    n = len(rows)
    body = [rows[min(n - 1, i * n // h)] for i in range(h)]
    top = 12 - h if not tail else 12 - h        # baseline row 11 -> body occupies rows 12-h .. 11
    out = ['........'] * 16
    for i, r in enumerate(body):
        out[top + i] = r
    for i, r in enumerate(tail):
        out[12 + i] = r
    return out


def put_tile(buf, t, rows8):
    for y, row in enumerate(rows8):
        px = [15 if c == '#' else 13 for c in row]
        for x in range(0, 8, 2):
            buf[t * 32 + y * 4 + x // 2] = px[x] << 4 | px[x + 1]


def encode_block(tiles):
    """tile list -> bytes with $FE runs"""
    out = bytearray(); i = 0
    while i < len(tiles):
        j = i
        while j < len(tiles) and tiles[j] == tiles[i] and j - i < 255: j += 1
        n = j - i
        if n >= 3:
            out += bytes([0xFE, n, tiles[i]]); i = j
        else:
            out.append(tiles[i]); i += 1
    return bytes(out)


def apply(b):
    import gfx
    from gfxenc import encode2
    r = b.rom
    strings = [s for _, _, new in RECORDS for s in new]
    m = assign(strings)
    res = bytearray(gfx.decode_res(TALL_RES))
    for c, g in m.items():
        if c in LAT: continue
        rows = glyph_rows(c)
        t = top_of(g)
        put_tile(res, t, rows[:8]); put_tile(res, t + 16, rows[8:])
    # the original is a RAW resource (type 1, 128 tiles): the hire/prep screen copies it without the type-2 decoder,
    # so a packed replacement showed up there as a white blot of garbage in the Soldier/Item/Start window
    assert len(res) == 128 * 32
    new_res = b.rom.add(b'\x00\x01\x80\x00' + bytes(res))
    b.RES.ptr[TALL_RES] = new_res
    # records
    for a, old, new in RECORDS:
        typ, w, h = r.o16(a), r.o16(a + 2), r.o16(a + 4)
        assert typ == 2 and h == 2 * len(old), (hex(a), typ, w, h)
        w0 = w
        w = WIDER[a][0] if a in WIDER else w
        p = a + 6
        assert r.orig[p] == 0xFA
        end = p
        while r.orig[end] != 0xFF: end += 1
        # check old text
        cells = [[BLANK, BLANK] for _ in range(w * len(new))]
        grid = [[(BLANK, BLANK)] * w for _ in range(len(new))]
        for i, s in enumerate(new):
            assert len(s) <= w, (s, w)
            row = [(BLANK, BLANK)] * w
            for c, ch in enumerate(s):
                if ch == ' ': continue
                t = top_of(m[ch]); row[c] = (t, t + 16)
            grid[i] = row
        tiles = []
        for c in range(w):
            for i in range(len(new)):
                tiles += [grid[i][c][0], grid[i][c][1]]
        data = bytes([0xFA]) + encode_block(tiles) + bytes([0xFF])
        if a in WIDER:
            _, frame, ptr = WIDER[a]
            assert r.o16(frame) == w0 + 4 and r.orig[ptr:ptr + 4] == (a - 8).to_bytes(4, 'big'), hex(a)
            new_block = r.add(bytes(r.orig[a - 8:a + 2]) + w.to_bytes(2, 'big') + h.to_bytes(2, 'big') + data)
            r.put(frame, (w + 4).to_bytes(2, 'big'))
            r.put(ptr, new_block.to_bytes(4, 'big'))
            continue
        room = end + 1 - p
        if len(data) > room:
            raise ValueError(f'tall record {hex(a)}: {len(data)} > {room} bytes {new}')
        r.put(p, data + r.orig[p + len(data):end + 1][:0] + bytes(room - len(data)))
    return m
