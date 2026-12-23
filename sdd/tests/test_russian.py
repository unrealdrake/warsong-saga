"""Specification 09 against the built ROM.  How the screens look was checked by eye on emulator screenshots."""
import struct, unittest
from unittest import mock
from .req import covers
from . import rom as R
from sdd.build import core, russian, classes

SCREEN = 'вид на экране проверен глазами по снимкам эмулятора, не тестом'


def record(a, width):
    return R.built()[1][a:a + width]


class Russian(unittest.TestCase):
    def setUp(self):
        self.b, self.rom = R.built()
        self.ui = core.data('ui_ru')

    @covers('RU-02', missing={'RU-02': SCREEN})
    def test_letters(self):
        codes = russian.codes()
        self.assertEqual(russian.encode('ЁЖё'), russian.encode('ЕЖе'))
        self.assertFalse(set(codes.values()) & set(russian.BAD_CODES))
        self.assertNotIn(0xFF, codes.values())
        for ch in 'АБВГДЕЖЗИЙКЛМНОПРСТУФХЦЧШЩЪЫЬЭЮЯабвгдежзийклмнопрстуфхцчшщъыьэюя':
            self.assertIn(ch, codes)
        for ch, code in codes.items():                                  # the engine's table gives each its tile
            self.assertEqual(self.rom[russian.CHAR_TILE + code], russian.tile_of(ch), ch)
        # З must not look like 8: compare with the game's own digit
        import gfx
        eight = gfx.decode_res(2)
        t = russian.tile_of('8')
        digit = {(x, y) for y in range(8) for x in range(8)
                 if (eight[t * 32 + 4 * y + x // 2] >> (4 if x % 2 == 0 else 0)) & 15 == 15}
        ze = {(x, y) for y, row in enumerate(russian.art()['small']['З']) for x, p in enumerate(row) if p == '#'}
        self.assertGreaterEqual(len(digit ^ ze), 6)

    @covers('RU-01', missing={'RU-01': 'сюжет, цели и эпилоги появятся с кампанией (M7); ' + SCREEN})
    def test_names_in_the_tables(self):
        names = russian.names()
        orig = self.b.orig
        for c in range(79):                                             # characters
            english = orig[0x2B33A + 16 * c:0x2B33A + 16 * c + 16].split(b'\xff')[0].decode('latin1').strip()
            english = core.data('characters')['name'].get(str(c), english)
            if english.strip('\x00'):
                self.assertEqual(record(0x2B33A + 16 * c, 15), russian.encode(names[english].ljust(15)), english)
        new = classes.new_classes()
        for c in range(128):
            if c in new:
                want = new[c]['name_ru']
            else:
                english = orig[0x2B80A + 16 * c:0x2B80A + 16 * c + 16].split(b'\xff')[0].decode('latin1').strip()
                if c >= 91 or not english.strip('\x00'):
                    continue
                want = names[english]
            self.assertEqual(record(self.b.shared['class_names'] + 16 * c, 15), russian.encode(want.ljust(15)), c)
        for k, i in core.data('items')['item'].items():
            self.assertEqual(record(self.b.shared['item_names'] + 16 * int(k), 8), russian.encode(i['name_ru'].ljust(8)))
        for k, s in core.data('spells')['spell'].items():
            self.assertEqual(record(self.b.shared['spell_names'] + 16 * int(k), 12),
                             russian.encode(s['name_ru'].ljust(12)))

    @covers('RU-03', missing={'RU-03': 'реплики 22×4 проверит кампания (M7)'})
    def test_too_long_names_stop_the_build(self):
        for width in (15, 8, 12):
            russian.field('ы' * width, width, 'x')
            self.assertRaises(core.BuildError, russian.field, 'ы' * (width + 1), width, 'x')

    @covers('RU-04', missing={'RU-04': SCREEN})
    def test_strings_and_menus(self):
        for s in self.ui['string']:
            new = russian.encode(s['new'])
            self.assertEqual(record(s['at'], len(new)), new, s['old'])
        # read the menu blocks back: every letter is a top tile and the tile 16 below it
        for m in self.ui['menu']:
            at = m['at']
            width, height = struct.unpack('>HH', record(at + 2, 4))
            p, cells = at + 7, []
            while self.rom[p] != 0xFF:
                if self.rom[p] == 0xFE:
                    cells += [self.rom[p + 2]] * self.rom[p + 1]
                    p += 3
                else:
                    cells.append(self.rom[p])
                    p += 1
            self.assertEqual(len(cells), width * height, hex(at))
            letter = {}
            for row, word in enumerate(m['new']):
                for x, ch in enumerate(word.ljust(width)):
                    top = cells[x * height + 2 * row]
                    bottom = cells[x * height + 2 * row + 1]
                    if ch == ' ':
                        self.assertEqual((top, bottom), (russian.BLANK,) * 2)
                    else:
                        self.assertEqual(bottom, top + 16, (word, ch))
                        self.assertEqual(letter.setdefault(top, ch), ch, 'one tile, one letter')

    @covers('RU-05', missing={'RU-05': 'тексты оригинальных сцен заменит кампания (M7)'})
    def test_logo_and_copyright_stay(self):
        a, b = russian.PRESS_START + 11, russian.PRESS_START + 64
        self.assertEqual(self.rom[0x21500:russian.PRESS_START], self.b.orig[0x21500:russian.PRESS_START])
        self.assertEqual(self.rom[a:b], self.b.orig[a:b])
