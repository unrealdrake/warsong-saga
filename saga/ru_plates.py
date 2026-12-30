"""Russian for the labels the original game draws as pictures (tiles), in the style of each original label.

Every label keeps its tile layout: only the pixels of its tiles are redrawn, so no layout record changes.
  res 125  combat panel plates (10x3): Basic Ability, revise the Order, revise the Grade, Geography
  res 122  combat panel: LV, DF, OUT OF RANGE
  res 129  briefing and hire screens: Prologue, Win, Lose, Select a Leader / Soldier / Item
  res 131  bottom panel: Move to ?, Fight with, Can't move, Can't attack
  res 130  bottom panel: Who?, Where?, END
  res 179  GAMEOVER (8 letter sprites)
Also the status line template of the map panel (L A D HP MP, tile words at $C74A).
`python saga/ru_plates.py` draws out/ru/plates.png (every label, the original beside it).
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, '..', 'tools'))
import gfx
import ru_font


def glyphs(spec):
    """'a:row|row|row' blocks -> {char: [rows]}"""
    out = {}
    for block in spec.split():
        ch, rows = block.split(':')
        rows = rows.split('|')
        assert len({len(r) for r in rows}) == 1, (ch, rows)
        out[ch] = rows
    return out


# ---- the serif font of the plates: capitals 10 rows, small letters 7 rows (б 10), descenders 2 rows more
SERIF_CAPS = glyphs('''
П:#########|.##...##.|.##...##.|.##...##.|.##...##.|.##...##.|.##...##.|.##...##.|.##...##.|####.####
В:######.|.##..##|.##..##|.##..##|.#####.|.##..##|.##..##|.##..##|.##..##|######.
К:####.##.|.##..#..|.##.##..|.####...|.###....|.####...|.##.##..|.##..##.|.##..##.|####.###
Н:####.####|.##...##.|.##...##.|.##...##.|.#######.|.##...##.|.##...##.|.##...##.|.##...##.|####.####
Ц:####.###.|.##...##.|.##...##.|.##...##.|.##...##.|.##...##.|.##...##.|.##...##.|.##...##.|#########|........#|........#
?:.###.|##.##|...##|...##|..##.|.##..|.##..|.....|.##..|.##..
''')
SERIF_LOW = glyphs('''
а:.####.|....##|.#####|##..##|##..##|##.###|.##.##
б:....##.|..###..|.##....|.#####.|.##..##|##...##|##...##|##...##|.##..##|..###..
в:#####.|.##.##|.##.##|.####.|.##.##|.##.##|#####.
г:######|.##..#|.##...|.##...|.##...|.##...|####..
д:..#####.|..##.##.|..##.##.|..##.##.|.##..##.|.##..##.|########|##....##
е:..###..|.##.##.|##...##|#######|##.....|.##..##|..####.
и:###..##|.##..##|.##.###|.######|.###.##|.##..##|.##..##
л:..#####|..##.##|..##.##|..##.##|..##.##|.##..##|##..###
о:..###..|.##.##.|##...##|##...##|##...##|.##.##.|..###..
р:###.##.|.###.##|.##..##|.##..##|.##..##|.###.##|.##.##.|.##....|####...
с:..####|.##.##|##...#|##....|##....|.##..#|..###.
т:######|#.##.#|..##..|..##..|..##..|..##..|.####.
у:###.###|.##..#.|.##..#.|..##.#.|..###..|...##..|...#...|..##...|###....
х:###.###|.##.##.|..###..|..###..|..###..|.##.##.|###.###
щ:##.##.##.|##.##.##.|##.##.##.|##.##.##.|##.##.##.|##.##.##.|#########|........#|........#
ь:###...|.##...|.##...|.#####|.##.##|.##.##|#####.
ы:###...###|.##....##|.##....##|.#####.##|.##.##.##|.##.##.##|#####.###
я:..#####|.##..##|.##..##|..#####|..##.##|.##..##|###..##
''')
TALL = set('б')                       # ascender: starts on the capital line

# ---- the bold font of the combat plates: white with a shadow; capitals 9 rows, small letters 7 rows
BOLD_CAPS = glyphs('''
П:#######|##...##|##...##|##...##|##...##|##...##|##...##|##...##|##...##
К:##...##|##..##.|##.##..|####...|###....|####...|##.##..|##..##.|##...##
Т:########|########|...##...|...##...|...##...|...##...|...##...|...##...|...##...
М:##.....##|###...###|####.####|#########|##.###.##|##..#..##|##.....##|##.....##|##.....##
У:##....##|##....##|.##..##.|.##..##.|..####..|...##...|...##...|..##....|###.....
''')
BOLD_LOW = glyphs('''
а:.####.|....##|....##|.#####|##..##|##.###|.##.##
в:#####.|##..##|##..##|#####.|##..##|##..##|#####.
д:..####.|..#.##.|.##.##.|.##.##.|.##.##.|.##.##.|#######|##...##
е:.####.|##..##|##..##|######|##....|##...#|.####.
и:##..##|##..##|##.###|######|###.##|##..##|##..##
к:##..##|##.##.|####..|###...|####..|##.##.|##..##
м:##...##|###.###|#######|#######|##.#.##|##...##|##...##
н:##..##|##..##|##..##|######|##..##|##..##|##..##
о:.####.|##..##|##..##|##..##|##..##|##..##|.####.
п:######|##..##|##..##|##..##|##..##|##..##|##..##
р:##.##.|###.##|##..##|##..##|##..##|###.##|##.##.|##....|##....
с:.####|##..#|##...|##...|##...|##..#|.####
т:######|######|..##..|..##..|..##..|..##..|..##..
ы:##.....##|##.....##|##.....##|####...##|##.##..##|##.##..##|####...##
ь:##....|##....|##....|#####.|##..##|##..##|#####.
''')
BREVE = ['.#..#.', '..##..']


def bold(ch):
    """(rows, lines above the small-letter line)"""
    if ch in BOLD_CAPS:
        return BOLD_CAPS[ch], 2
    if ch == 'й':
        return BREVE + BOLD_LOW['и'], 2
    return BOLD_LOW[ch], 0


def serif(ch):
    if ch in SERIF_CAPS:
        return SERIF_CAPS[ch], 3 if ch != '?' else 3
    return SERIF_LOW[ch], 3 if ch in TALL else 0


def measure(text, font, space):
    return sum(space if c == ' ' else len(font(c)[0][0]) + 1 for c in text) - 1


def write(g, text, x0, x1, top_low, font, ink=15, space=5, align='center'):
    """text into the pixel grid g between columns x0..x1; top_low = first row of the small letters"""
    w = measure(text, font, space)
    assert w <= x1 - x0, (text, w, x1 - x0)
    x = x0 if align == 'left' else x1 - w if align == 'right' else x0 + (x1 - x0 - w) // 2
    for c in text:
        if c == ' ':
            x += space
            continue
        rows, up = font(c)
        for j, row in enumerate(rows):
            for i, p in enumerate(row):
                if p == '#':
                    y = top_low - up + j
                    assert 0 <= y < len(g), (text, c, y)
                    g[y][x + i] = ink
        x += len(rows[0]) + 1


def shadow(g, ink, colour, bg):
    """one-pixel drop shadow right / below"""
    H, W = len(g), len(g[0])
    for y in range(H - 1, -1, -1):
        for x in range(W - 1, -1, -1):
            if g[y][x] == bg and ((x and g[y][x - 1] in ink) or (y and g[y - 1][x] in ink)
                                  or (x and y and g[y - 1][x - 1] in ink)):
                g[y][x] = colour


class Sheet:
    """the tiles of one resource; a label is a grid of tile numbers"""

    def __init__(self, res):
        self.data = bytearray(gfx.decode_res(res))

    def get(self, rows):
        g = [[0] * (8 * len(rows[0])) for _ in range(8 * len(rows))]
        for ty, row in enumerate(rows):
            for tx, t in enumerate(row):
                for k, v in enumerate(gfx.tile_px(self.data, t)):
                    g[ty * 8 + k // 8][tx * 8 + k % 8] = v
        return g

    def put(self, rows, g):
        for ty, row in enumerate(rows):
            for tx, t in enumerate(row):
                for y in range(8):
                    line = g[ty * 8 + y][tx * 8:tx * 8 + 8]
                    self.data[t * 32 + y * 4:t * 32 + y * 4 + 4] = bytes(line[i] << 4 | line[i + 1] for i in range(0, 8, 2))


def span(a, n):
    return list(range(a, a + n))


def blank(rows, bg=13):
    return [[bg] * (8 * len(rows[0])) for _ in range(8 * len(rows))]


# ---------------------------------------------------------------- the labels
# Basic Ability, revise the Order / Grade, Geography. 2026-12-30: 'Grade' is the level of the commander (10% a level),
# it was 'Тип войск'
COMBAT = ['Параметры', 'Командир', 'Уровень', 'Местность']
COMBAT_AT = [[span(30 * k + 10 * r, 10) for r in range(3)] for k in range(4)]

PROLOGUE_AT = [span(98, 10), span(114, 10)]
WINLOSE_AT = [span(74, 4), span(78, 4), span(82, 4), span(86, 4), span(90, 4)]   # the last row: the foot of 'Lose'
SELECT_AT = [span(170, 7) + [184], span(177, 7) + [185]]          # "Select a"
SELECT_N = [[186], [187]]                                         # the "n" of "Select an" (Item)
LEADER_AT = [[110, 111] + span(128, 5), [126, 127] + span(144, 5)]
SOLDIER_AT = [span(53, 7), span(60, 7)]
ITEM_AT = [span(138, 5), span(154, 5)]

BOTTOM_AT = [[span(k * 20, 10), span(k * 20 + 10, 10)] for k in range(4)]
BOTTOM = ['Куда идти?', 'Кого бить?', 'Нет хода', 'Не достать']   # Move to ?, Fight with, Can't move, Can't attack
WHO_AT = [span(0, 8), span(8, 8)]
WHERE_AT = [span(16, 8), span(24, 8)]
END_AT = [[32, 34], [33, 35]]

RANGE_AT = [span(183, 6), span(189, 6)]


def combat_plate(s, rows, word):
    g = s.get(rows)
    for y in range(5, 19):                      # inside of the frame
        for x in range(5, 75):
            g[y][x] = 2
    write(g, word, 5, 75, 9, bold, space=5)
    for y in range(5, 19):                      # the original's shading: light top and bottom, white middle
        for x in range(5, 75):
            if g[y][x] == 15 and not 10 <= y <= 12:
                g[y][x] = 7
    shadow(g, (7, 15), 14, 2)
    s.put(rows, g)


def serif_plate(s, rows, word, top_low=6, align='center'):
    g = blank(rows)
    write(g, word, 0, len(g[0]), top_low, serif, align=align)
    s.put(rows, g)


def small_letters(s, tiles, rows7):
    """8x8 letters in the colours of the panel labels (15 on 13)"""
    for t, rows in zip(tiles, rows7):
        g = blank([[t]])
        for y, row in enumerate(rows.split('|')):
            for x, p in enumerate(row):
                if p == '#':
                    g[1 + y][1 + x] = 15
        s.put([[t]], g)


def text8(g, word, width):
    """a word in the 8x8 text font, centred"""
    cols = []
    for c in word:
        rows = ru_font.UP.get(c)
        if rows is None:                        # a letter shared with Latin: take the game's own glyph
            t = gfx.R[ru_font.TAB + ru_font.CODE[c]]
            px = gfx.tile_px(gfx.decode_res(ru_font.FONT_RES), t)
            rows = [''.join('#' if px[y * 8 + x] == 15 else '.' for x in range(8)) for y in range(8)]
        cols.append(rows)
    x0 = (width - 8 * len(cols)) // 2
    for i, rows in enumerate(cols):
        for y in range(8):
            for x in range(8):
                if rows[y][x] == '#':
                    g[y][x0 + 8 * i + x] = 15


def game_over_letter(mask):
    """16x16 gold letter like the original: colour by row, shadow 14 right / below"""
    colour = [3, 7, 7] + [15] * 9 + [7, 7, 3]
    g = [[0] * 16 for _ in range(16)]
    for y, row in enumerate(mask):
        for x, p in enumerate(row):
            if p == 'X':
                g[y][x] = colour[y]
    for y in range(15, -1, -1):
        for x in range(15, -1, -1):
            if g[y][x] == 0 and ((x and g[y][x - 1] not in (0, 14)) or (y and g[y - 1][x] not in (0, 14))):
                g[y][x] = 14
    return g


def rows(*parts):
    return [r for n, r in parts for _ in range(n)]


GAME_OVER = {                                           # ПРОИГРЫШ: one letter a sprite, like GAMEOVER
    'П': rows((3, 'XXXXXXXXXXXXXXX'), (12, 'XXXXX.....XXXXX')),
    'Р': rows((3, 'XXXXXXXXXXXXX..'), (3, 'XXXXX....XXXXX.'), (3, 'XXXXXXXXXXXXX..'), (6, 'XXXXX..........')),
    'О': rows((1, '...XXXXXXXXX...'), (1, '.XXXXXXXXXXXXX.'), (1, 'XXXXXX...XXXXXX'), (9, 'XXXXX.....XXXXX'),
              (1, 'XXXXXX...XXXXXX'), (1, '.XXXXXXXXXXXXX.'), (1, '...XXXXXXXXX...')),
    'И': rows((3, 'XXXXX.....XXXXX'), (1, 'XXXXX....XXXXXX'), (1, 'XXXXX...XXXXXXX'), (1, 'XXXXX..XXXXXXXX'),
              (1, 'XXXXX.XXXXXXXXX'), (1, 'XXXXXXXXX.XXXXX'), (1, 'XXXXXXXX..XXXXX'), (1, 'XXXXXXX...XXXXX'),
              (1, 'XXXXXX....XXXXX'), (4, 'XXXXX.....XXXXX')),
    'Г': rows((3, 'XXXXXXXXXXXXXX.'), (12, 'XXXXX..........')),
    'Ы': rows((5, 'XXXX.......XXXX'), (3, 'XXXXXXXX...XXXX'), (4, 'XXXX..XX...XXXX'), (3, 'XXXXXXXX...XXXX')),
    'Ш': rows((12, 'XXXX..XXX..XXXX'), (3, 'XXXXXXXXXXXXXXX')),
}

END_LETTERS = [('##.##|####.|###..|####.|##.##', 0, 0),          # К О Н on the diagonal of E N D
               ('.###.|##.##|##.##|##.##|.###.', 5, 5),
               ('##.##|##.##|#####|##.##|##.##', 11, 10)]

PANEL = 0xC74A                                                   # 24 tile words of the status line
# 'D' becomes 'ЗЩ' with the free cell before it: a lone 'З' before the digits read as a 3
PANEL_PATCH = {0: ('L', 'У'), 8: (' ', 'З'), 9: ('D', 'Щ'), 15: ('H', 'З'), 16: ('P', 'Д'), 21: ('P', 'П')}


def sheets():
    """resource number -> redrawn tiles"""
    s = {k: Sheet(k) for k in (122, 125, 129, 130, 131, 179)}

    for rows_, word in zip(COMBAT_AT, COMBAT):
        combat_plate(s[125], rows_, word)

    small_letters(s[122], (34, 35), ('#...##|#...##|##.###|.#####|....##|#####.', '#####.|##..##|##..##|#####.|##....|##....'))
    small_letters(s[122], (82, 83), ('#####.|....##|..###.|....##|....##|#####.', '#.#.#.|#.#.#.|#.#.#.|#.#.#.|#.#.#.|######|.....#'))
    for rows_, word in zip(([RANGE_AT[0]], [RANGE_AT[1]]), ('ВНЕ', 'ЗОНЫ')):
        g = blank(rows_)
        text8(g, word, len(g[0]))
        s[122].put(rows_, g)

    r = s[129]
    serif_plate(r, PROLOGUE_AT, 'Пролог')
    g = blank(WINLOSE_AT)                       # one block: the two words share tile rows
    write(g, 'Цель', 0, 32, 10, serif, align='left')
    write(g, 'Крах', 0, 32, 26, serif, align='left')
    r.put(WINLOSE_AT, g)
    serif_plate(r, SELECT_AT, 'Выберите', align='right')
    serif_plate(r, SELECT_N, ' ')
    serif_plate(r, LEADER_AT, 'героя', align='left')
    serif_plate(r, SOLDIER_AT, 'солдат', align='left')
    serif_plate(r, ITEM_AT, 'вещь', align='left')

    for rows_, word in zip(BOTTOM_AT, BOTTOM):
        serif_plate(s[131], rows_, word)
    serif_plate(s[130], WHO_AT, 'Кого?')
    serif_plate(s[130], WHERE_AT, 'Куда?')
    g = blank(END_AT)
    for letter, x0, y0 in END_LETTERS:
        for y, row in enumerate(letter.split('|')):
            for x, p in enumerate(row):
                if p == '#':
                    g[y0 + y][x0 + x] = 15
    shadow(g, (15,), 14, 13)
    s[130].put(END_AT, g)

    for i, ch in enumerate('ПРОИГРЫШ'):
        s[179].put([[4 * i, 4 * i + 2], [4 * i + 1, 4 * i + 3]], game_over_letter(GAME_OVER[ch]))
    return s


def panel_words():
    """{index: (old tile word, new tile word)} of the status line template"""
    out = {}
    for i, (old, new) in PANEL_PATCH.items():
        code = ru_font.CODE[new]
        tile = ru_font.TILE0 + ru_font.CODES.index(code) if code in ru_font.CODES else gfx.R[ru_font.TAB + code]
        out[i] = (0x8065 if old == ' ' else 0x8000 | gfx.R[ru_font.TAB + ord(old)], 0x8000 | tile)
    return out


def apply(b):
    from gfxenc import encode2
    r = b.rom
    for res, sheet in sheets().items():
        data = bytes(sheet.data)
        if gfx.w(gfx.res_ptr(res)) == 1:        # stored raw (131): the panel code copies it without the unpacker
            assert gfx.R[gfx.res_ptr(res) + 3] == 0, res
            body = b'\x00\x01' + bytes([len(data) // 32 & 255, 0]) + data
        else:
            body = encode2(data)
        b.RES.ptr[res] = r.add(body)
    for i, (old, new) in panel_words().items():
        r.patch(PANEL + 2 * i, new.to_bytes(2, 'big'), old.to_bytes(2, 'big'), 'status line in Russian')


# ---------------------------------------------------------------- preview
def preview(path):
    from PIL import Image, ImageDraw
    new, old = sheets(), {k: Sheet(k) for k in (122, 125, 129, 130, 131, 179)}
    colours = {0: (90, 90, 90), 2: (20, 20, 60), 3: (150, 80, 20), 7: (220, 160, 40), 13: (0, 0, 96), 14: (0, 0, 0), 15: (236, 236, 236)}
    over = [[4 * i + j for i in range(8) for j in (0, 2)], [4 * i + j for i in range(8) for j in (1, 3)]]
    labels = [(125, a) for a in COMBAT_AT]
    labels += [(129, PROLOGUE_AT), (129, [SELECT_AT[k] + LEADER_AT[k] for k in (0, 1)]),
               (129, [SELECT_AT[k] + SOLDIER_AT[k] for k in (0, 1)]), (129, [SELECT_AT[k] + SELECT_N[k] + ITEM_AT[k] for k in (0, 1)]),
               (129, WINLOSE_AT)]
    labels += [(131, a) for a in BOTTOM_AT] + [(130, WHO_AT), (130, WHERE_AT), (130, END_AT)]
    labels += [(122, [[34, 35, 82, 83]]), (122, RANGE_AT), (179, over)]
    Z = 4
    W = max(len(a[0]) for _, a in labels) * 8 * Z
    H = sum(len(a) * 8 * Z + 8 for _, a in labels)
    im = Image.new('RGB', (W * 2 + 24, H), (48, 48, 48))
    d = ImageDraw.Draw(im)
    y0 = 0
    for res, at in labels:
        for col, src in enumerate((old, new)):
            g = src[res].get(at)
            for y, row in enumerate(g):
                for x, v in enumerate(row):
                    x0 = col * (W + 24) + x * Z
                    d.rectangle([x0, y0 + y * Z, x0 + Z - 1, y0 + y * Z + Z - 1], fill=colours.get(v, (v * 17,) * 3))
        y0 += len(at) * 8 * Z + 8
    im.save(path)
    return im.size


if __name__ == '__main__':
    os.chdir(os.path.join(HERE, '..'))
    os.makedirs('out/ru', exist_ok=True)
    print(preview('out/ru/plates.png'))
