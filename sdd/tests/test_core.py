import unittest
from .req import covers
from sdd.build import core


class CoreTest(unittest.TestCase):
    @covers('NFR-02')
    def test_overlaps_and_wrong_bytes_stop_the_build(self):
        b = core.Build()
        b.patch(0x1000, b.orig[0x1000:0x1006], b.orig[0x1000:0x1006], 'T')
        with self.assertRaises(core.BuildError):
            b.patch(0x1004, b.orig[0x1004:0x1006], b.orig[0x1004:0x1006], 'T2')
        with self.assertRaises(core.BuildError):
            b.patch(0x2000, b'\0\0', b'\x12\x34' if b.orig[0x2000:0x2002] != b'\x12\x34' else b'\0\1', 'T3')
        with self.assertRaises(core.BuildError):
            b.patch(0x3000, b'\0\0\0\0', b.orig[0x3000:0x3002], 'length differs')
        b.reserve_ram(0xFF0800, 0x100, 'a')
        with self.assertRaises(core.BuildError):
            b.reserve_ram(0xFF08FF, 2, 'b')

    @covers('NFR-03')
    def test_silent_zero_forms_are_refused(self):
        for src in ('move.w #0x10,d0', 'lp: move.w #lp,d0'):
            with self.assertRaises(core.BuildError):
                core.asm(src, 0x80000)

    @covers('NFR-02')
    def test_code_gets_exactly_its_size(self):
        b = core.Build()
        x = b.code('moveq #1,d0\n rts', 'T')
        y = b.code('lp: bra.w lp', 'T')
        self.assertEqual(y['start'], x['start'] + 4)

    @covers('NFR-01', missing={'NFR-01': 'сборка из чистого клона не проверяется тестом'})
    def test_empty_build_is_the_original_game(self):
        rom = core.Build().finish()
        self.assertEqual(rom[0x200:0x80000], core.Build().orig[0x200:])

    @covers('CAM-09')
    def test_full_build_fits_the_cartridge(self):
        from sdd.build.__main__ import build
        rom = build().finish()
        self.assertLessEqual(len(rom), 0x200000)
        self.assertEqual(int.from_bytes(rom[0x1A4:0x1A8], 'big'), len(rom) - 1)
        self.assertEqual(int.from_bytes(rom[0x18E:0x190], 'big'),
                         sum(int.from_bytes(rom[i:i + 2], 'big') for i in range(0x200, len(rom), 2)) & 0xFFFF)
        self.assertEqual(rom[0x1B0:0x1B2], b'RA')                       # save RAM stays where the game has it
        self.assertEqual(int.from_bytes(rom[0x1B4:0x1B8], 'big'), 0x200001)
