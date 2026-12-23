"""Specification 04, the routines alone: chances, who strikes critically, how many fall, the draw order,
the look of the status spells and the sounds that give way.  Engine routines and outputs are stubbed."""
import struct, unittest
from .req import covers
from . import rom as R
from .m68k import Machine
from sdd.build import combat

COUNT = 0xFF1000                    # stubs count their calls here
OBJECTS, SIZE = 0xFF9D12, 0x4A      # the combat scene's fighters


def stub(m, address):
    """replace a routine by one that counts its calls in the word at COUNT + 2*n"""
    m.stubs = getattr(m, 'stubs', 0)
    where = COUNT + 2 * m.stubs
    m.stubs += 1
    m.write(address, bytes.fromhex('5279') + struct.pack('>I', where) + bytes.fromhex('4e75'))
    return lambda: struct.unpack('>H', m.read(where, 2))[0]


class Combat(unittest.TestCase):
    def setUp(self):
        b, self.rom = R.built()
        self.L = b.shared['combat']
        self.m = Machine(self.rom)

    def fighter(self, n, side, flags=0, hp=10, x=100, cls=None):
        a = OBJECTS + SIZE * n
        o = bytearray(SIZE)
        struct.pack_into('>H', o, 0, 1)
        struct.pack_into('>H', o, 0xE, x)
        struct.pack_into('>H', o, 0x2C, hp)
        o[0x22], o[0x23] = side, flags
        struct.pack_into('>HH', o, 0x36, 0x2000 if cls is None else cls, 0)
        self.m.write(a, o)
        return a

    @covers('CMB-02', 'CMB-01')
    def test_chances_grow_with_the_level(self):
        chance = self.L['blow']['CHANCE']
        for level in range(10):
            got = [self.m.call(chance, d6=level, d0=roll)['d7'] & 0xFFFF for roll in range(1000)]
            self.assertEqual(got.count(2), 12 + 2 * level, level)         # deadly: 1.2% + 0.2% a level
            self.assertEqual(got.count(1), 45 + 4 * level, level)         # critical: 4.5% + 0.4% a level

    @covers('CMB-01')
    def test_only_commanders(self):
        for cls in range(128):
            want = cls < 65 or 91 <= cls <= 112 or cls == 123
            got = self.m.call(self.L['blow']['ISCMD'], d0=cls)['d0'] & 0xFFFF
            self.assertEqual(got, int(want), cls)

    @covers('CMB-01')
    def test_how_many_fall(self):
        """EXTRA takes exactly as many further soldiers of the victim's side as the kind of blow says"""
        for d7, fall in ((1, 1), (2, 2)):
            m = Machine(self.rom)
            fell = stub(m, 0xF4D4)
            self.m = m
            victim = self.fighter(0, 1)
            striker = self.fighter(1, 0)
            for k in range(5):
                self.fighter(2 + k, 1, x=100 + 8 * k)
            m.call(self.L['blow']['EXTRA'], a3=striker, a4=victim, d7=d7)
            self.assertEqual(fell(), fall)

    @covers('CMB-01')
    def test_a_commander_is_wounded_but_not_killed_by_the_bonus(self):
        booked = stub(self.m, 0xEF48)
        for hp, d7, left, hits in ((10, 1, 9, 1), (10, 2, 8, 2), (10, 3, 7, 3), (1, 3, 1, 0), (2, 3, 1, 1)):
            a = self.fighter(0, 1, flags=0x10, hp=hp)
            before = booked()
            self.m.call(self.L['blow']['WOUND'], a4=a, d7=d7)
            self.assertEqual((struct.unpack('>H', self.m.read(a + 0x2C, 2))[0], booked() - before), (left, hits))

    @covers('CMB-15')
    def test_fighters_are_drawn_before_effects(self):
        compare = self.L['order']['COMPARE']
        soldier = self.fighter(0, 0)
        blast = self.fighter(1, 0, flags=0x20, cls=0)
        dust = self.fighter(2, 0, cls=0)
        swap = lambda a, b: self.m.call(compare, a4=a, a5=b)['d0'] & 1
        for first, later in ((soldier, blast), (soldier, dust), (blast, dust)):
            self.assertEqual((swap(first, later), swap(later, first)), (0, 1))

    @covers('CMB-07', missing={'CMB-07': 'отдых и надписи проверены по снимкам эмулятора, не тестом'})
    def test_sleeping_and_confused_units_look_different(self):
        unit = 0xFF2000
        for flags, group, grey, left in ((0, 0, False, False), (1, 0, True, False), (4, 0, True, False),
                                         (0x20, 0, True, False), (0x10, 0, False, True), (0x10, 8, False, False),
                                         (0, 8, False, True)):
            o = bytearray(16)
            o[2], o[9] = flags, group
            self.m.write(unit, o)
            r = self.m.call(self.L['status']['LOOK'], a0=unit, d1=0x100)
            self.assertEqual((bool(r['d1'] & 0x2000), bool(r['d0'] & 0xFFFF)), (grey, left), (flags, group))

    @covers('CMB-06', missing={'CMB-06': 'запись звука не делалась: проверены номера команд и защита канала'})
    def test_our_sound_is_not_cut_by_the_engine(self):
        put = stub(self.m, self.L['sound']['PUT'])
        engine = self.L['sound']['ENGINE']
        self.m.write(0xFF8008, b'\x00\x01')                       # sound on
        self.m.write(combat.SOUND, bytes(12))
        self.m.call(engine, d1=0x28)
        self.assertEqual(put(), 1)
        self.m.write(combat.SOUND, b'\x00\x05')                   # our effect on channel A
        self.m.call(engine, d1=0x28)
        self.assertEqual(put(), 1)                                # the clash gives way
        self.m.call(engine, d1=0x21)                              # a death cry uses channel B
        self.assertEqual(put(), 2)
