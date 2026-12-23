"""Specification 02 against the built ROM; the item and AI routines run in a 68000 emulator."""
import struct, unittest
from unittest import mock
from .req import covers
from . import rom as R
from .m68k import Machine
from sdd.build import core, items, magic, classes, russian

UNIT, CLASS = 0xFF9000, 0xFF9100                  # a unit record and a class record made for a routine call


def data_items():
    return {int(k): v for k, v in core.data('items')['item'].items()}


def words(a, n=16):
    return list(struct.unpack(f'>{n}h', R.built()[1][a:a + 2 * n]))


class Items(unittest.TestCase):
    def setUp(self):
        self.b, self.rom = R.built()
        self.m = Machine(self.rom)

    def unit(self, item):
        self.m.write(UNIT, bytes([0, 0, 0, 10, item]) + bytes(27))

    @covers('ITM-01', 'ITM-02', 'ITM-03')
    def test_tables_hold_the_data(self):
        t = self.b.shared['item_tables']
        for n, i in data_items().items():
            for key in ('at', 'df', 'radius', 'troops_at', 'troops_df'):
                self.assertEqual(words(t[key])[n], i[key], (i['name'], key))
            for key in ('half_mp', 'range', 'bonus'):
                self.assertEqual(self.rom[t[key] + n], i[key], (i['name'], key))
        # the game reads AT and DF through the new tables everywhere it used the old ones
        for sites, key in (((0xC5A4, 0xDA36, 0xDA94), 'at'), ((0xC626, 0xDA3C, 0xDA9A), 'df')):
            for s in sites:
                self.assertEqual(R.u32(s), t[key], hex(s))

    @covers('ITM-01', 'ITM-02', 'ITM-03')
    def test_routines_apply_the_item(self):
        L = self.b.shared['item_code']
        self.m.write(CLASS, bytes(0x78) + struct.pack('>hh', 4, 5) + bytes(4))       # troops bonus of the class
        for n, i in data_items().items():
            self.unit(n)
            self.assertEqual(self.m.call(L['RAD0'], d0=5, a1=UNIT)['d0'], 5 + i['radius'], i['name'])
            self.assertEqual(self.m.call(L['RAD5'], d5=5, a1=UNIT)['d5'], 5 + i['radius'], i['name'])
            for label, at in (('LEADA', 0xFFFFE3EC), ('LEADB', 0xFFFFE434)):
                self.m.call(L[label], a0=CLASS, a1=UNIT)
                self.assertEqual(struct.unpack('>hh', self.m.read(at, 4)),
                                 (4 + i['troops_at'], 5 + i['troops_df']), (i['name'], label))
            self.assertEqual(self.m.call(L['MPH'], d1=8, a0=UNIT)['d1'], 4 if i['half_mp'] else 8, i['name'])
            self.assertEqual(self.m.call(L['RNG'], d1=6, a0=UNIT)['d1'], 6 + i['range'], i['name'])
            self.assertEqual(self.m.call(L['SPB'], d1=3, a0=UNIT)['d1'], 3 + i['bonus'], i['name'])

    @covers('ITM-04')
    def test_nine_items(self):
        a = self.b.shared['item_names']
        names = [self.rom[a + 16 * n:a + 16 * n + 8] for n in range(1, items.N_ITEMS + 1)]
        self.assertEqual(names, [russian.encode(data_items()[n]['name_ru'].ljust(8)) for n in range(1, 10)])
        ten = core.data('items')
        ten['item']['10'] = ten['item']['9']
        with mock.patch.object(core, 'data', lambda name: ten):
            self.assertRaises(core.BuildError, items.items)


class Spells(unittest.TestCase):
    def setUp(self):
        self.b, self.rom = R.built()

    @covers('MAG-01')
    def test_records_and_costs(self):
        ptr, mp = self.b.shared['spell_records'], self.b.shared['spell_mp']
        for sid, s in magic.spells().items():
            a = R.u32(ptr + 4 * sid)
            rec, base = self.rom[a:a + 14], self.b.u32(magic.RECORDS + 4 * s['base'])
            want = bytearray(self.b.orig[base:base + 14])
            want[9], want[10] = s['area'], s['range']
            want[12] = s.get('mask', want[12])
            self.assertEqual(rec, bytes(want), s['name'])
            self.assertEqual(R.s16(mp + 2 * sid), s['mp'], s['name'])

    @covers('MAG-02')
    def test_no_class_has_four_spells(self):
        for c in range(1, 128):                             # class 0 is the original's unused dummy
            self.assertIn(-1, [R.class_field(c, classes.SPELLS + 2 * k) for k in range(4)], c)
        bad = {91: dict(base=7, spells=[1, 2, 3, 4])}
        with mock.patch.object(classes, 'new_classes', lambda: bad):
            self.assertRaises(core.BuildError, classes.records, core.Build())

    @covers('MAG-03')
    def test_ai_category(self):
        m = Machine(self.rom)
        call = lambda sid: m.call(self.b.shared['spell_category'], d1=sid)['d0'] & 0xFFFF
        for sid, s in magic.spells().items():
            self.assertEqual(call(sid), magic.category(s['base']), s['name'])
        self.assertEqual(call(16), magic.ATTACK)
        self.assertEqual(call(15), 0xFFFF)
        self.assertEqual(call(28), 0xFFFF)
