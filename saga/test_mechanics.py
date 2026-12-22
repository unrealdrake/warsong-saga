"""Regression tests for combat text."""
import os
import struct
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'tools'))
from emu import Emu
from unicorn import UC_HOOK_CODE
from unicorn.m68k_const import UC_M68K_REG_A1, UC_M68K_REG_A3, UC_M68K_REG_A4, UC_M68K_REG_D1


class CombatText(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        rom_path = os.environ.get(
            'WARSONG_TEST_ROM',
            os.path.join(os.path.dirname(__file__), '..', 'out', 'Warsong Saga.gen'),
        )
        with open(rom_path, 'rb') as f:
            cls.rom = f.read()

    def test_combat_exit_clears_live_text_and_runs_original_transition(self):
        e = Emu(self.rom)
        for i in range(4):
            e.setw(0xFF0E28 + 16 * i, 50 + i)
        e.uc.mem_write(0x8A4C, bytes.fromhex('4e75'))
        calls = []

        def transition(uc, address, size, data):
            if address == 0x8A4C:
                calls.append(address)

        e.uc.hook_add(UC_HOOK_CODE, transition)
        entry = struct.unpack_from('>I', self.rom, 0xD764)[0]
        e.call(entry)
        self.assertEqual(calls, [0x8A4C])
        self.assertEqual([e.w(0xFF0E28 + 16 * i) for i in range(4)], [0] * 4)

    def test_text_follows_attacking_side_or_striker(self):
        signature = bytes.fromhex('322b000a5041342b000c')
        offset = self.rom.find(signature)
        self.assertGreaterEqual(offset, 4)
        self.assertEqual(self.rom.find(signature, offset + 1), -1)
        who = offset - 4
        for victim_side, commander_present, expected in (
            (1, True, (108, 93)),
            (0, True, (248, 98)),
            (1, False, (78, 90)),
        ):
            with self.subTest(victim_side=victim_side, commander_present=commander_present):
                e = Emu(self.rom)
                attacker, victim = 0xFF8000, 0xFF8100
                e.setw(attacker + 10, 70)
                e.setw(attacker + 12, 12)
                e.uc.mem_write(victim + 0x22, bytes([victim_side]))
                if commander_present:
                    for side, x, y in ((0, 100, 15), (1, 240, 20)):
                        sprite = 0xFF9D12 + side * 0x4A
                        e.setw(sprite, 1)
                        e.setw(sprite + 0x36, 1)
                        e.setw(sprite + 10, x)
                        e.setw(sprite + 12, y)
                        e.uc.mem_write(sprite + 0x22, bytes([side, 0x10]))
                result = e.call(who, regs={UC_M68K_REG_A3: attacker, UC_M68K_REG_A4: victim})
                self.assertEqual((result['d1'], result['d2']), expected)


class BaldarovProgression(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        rom_path = os.environ.get(
            'WARSONG_TEST_ROM',
            os.path.join(os.path.dirname(__file__), '..', 'out', 'Warsong Saga.gen'),
        )
        with open(rom_path, 'rb') as f:
            cls.rom = f.read()

    def test_existing_capped_experience_can_level_up(self):
        e = Emu(self.rom)
        unit = 0xFF7000
        classes = struct.unpack_from('>I', self.rom, 0xB620)[0]
        sword_master = classes + 7 * 128
        threshold = struct.unpack_from('>H', self.rom, sword_master + 0x7C)[0] * 8
        e.uc.mem_write(unit, bytes([7, 1, 0, 10, 0, 0, 0, threshold, 9]))
        e.setl(0xFFE2DC, sword_master)
        e.setw(0xFFE36E, 1)
        e.uc.mem_write(0x4878, bytes.fromhex('4e75'))

        def stop_at_cap(uc, address, size, data):
            if address == 0xD4B0:
                uc.emu_stop()

        e.uc.hook_add(UC_HOOK_CODE, stop_at_cap)
        e.call(0xD420, until=0xD482, regs={UC_M68K_REG_A1: unit, UC_M68K_REG_D1: 7})
        self.assertEqual(e.rd(unit + 7, 2), bytes([1, 10]))

    def test_level_up_and_sword_saint_promotion(self):
        e = Emu(self.rom)
        unit, xp = 0xFF7000, 0xFF8000
        e.uc.mem_write(unit, bytes([7, 1, 0, 10, 0, 0, 0, 0, 9]))
        classes = struct.unpack_from('>I', self.rom, 0xB620)[0]
        threshold = struct.unpack_from('>H', self.rom, classes + 7 * 128 + 0x7C)[0] * 8

        def stop_at_cap(uc, address, size, data):
            if address == 0xF186:
                uc.emu_stop()

        e.uc.hook_add(UC_HOOK_CODE, stop_at_cap)
        for points, level in ((threshold - 1, 9), (threshold, 10)):
            with self.subTest(points=points):
                e.setw(xp, points)
                e.call(0xF10C, until=0xF154, regs={UC_M68K_REG_A1: unit, UC_M68K_REG_A3: xp})
                self.assertEqual(e.rd(unit + 8, 1)[0], level)

        e.setw(0xFFE8B0, 1)
        e.setl(0xFF311A + 4, unit)
        e.setw(0xFF3004 + 2, 7)
        e.call(0x150D2, until=0x15112)
        self.assertEqual(e.rd(unit, 1)[0], 91)
        self.assertEqual(e.rd(unit + 8, 1)[0], 1)
        self.assertEqual(e.w(0xFF3004 + 2), 91)

        threshold = struct.unpack_from('>H', self.rom, classes + 91 * 128 + 0x7C)[0] * 8
        e.setw(xp, threshold)
        e.call(0xF10C, until=0xF154, regs={UC_M68K_REG_A1: unit, UC_M68K_REG_A3: xp})
        self.assertEqual(e.rd(unit + 8, 1)[0], 2)


class HighKingIsGarett(unittest.TestCase):
    """2026-12-22: of all Kings only Garett (char 0) is offered the High King (saga/promotion.py)"""
    @classmethod
    def setUpClass(cls):
        rom_path = os.environ.get(
            'WARSONG_TEST_ROM',
            os.path.join(os.path.dirname(__file__), '..', 'out', 'Warsong Saga.gen'),
        )
        with open(rom_path, 'rb') as f:
            cls.rom = f.read()

    def options(self, char, cls):
        """what every site of the promotion screen reads for this hero"""
        e = Emu(self.rom)
        unit = 0xFF7000
        e.setw(0xFFE8B0, char)
        e.setw(0xFF3004 + 2 * char, cls)
        e.setl(0xFF311A + 4 * char, unit)
        any_option = struct.unpack('>h', struct.pack('>H', e.call(0x14EA8, until=0x14EC6)['d1'] & 0xFFFF))[0]
        r = e.call(0x14F14, until=0x14F36)
        pair = tuple(struct.unpack('>h', struct.pack('>H', r[k] & 0xFFFF))[0] for k in ('d1', 'd2'))
        self.assertEqual(any_option, pair[0])
        for k in range(2 if pair[1] >= 0 else 1):
            e.setw(0xFFE77E, k)
            self.assertEqual(e.call(0x1515E, until=0x15184)['d2'] & 0xFFFF, pair[k])
        self.assertEqual(e.call(0x15360, until=0x15378)['d1'] & 0xFFFF, pair[0])
        self.assertEqual(e.call(0x152EC, until=0x1530A)['d1'] & 0xFFFF, pair[0])
        e.uc.mem_write(unit, bytes([cls, char, 0, 10, 0, 0, 0, 0, 10]))
        e.call(0x150D2, until=0x15112)
        self.assertEqual(e.rd(unit, 1)[0], pair[0])
        self.assertEqual(e.w(0xFF3004 + 2 * char), pair[0])
        return pair

    def test_only_garett_is_offered_the_high_king(self):
        self.assertEqual(self.options(0, 8), (92, 93))
        for char in range(1, 10):
            with self.subTest(char=char):
                self.assertEqual(self.options(char, 8), (93, -1))

    def test_other_classes_keep_their_options(self):
        table = struct.unpack_from('>I', self.rom, 0xD422)[0]
        for char in (0, 3, 7):
            for cls in range(1, 34):
                pair = struct.unpack_from('>hh', self.rom, table + 4 * cls)
                if cls != 8 and pair[0] > 0:
                    with self.subTest(char=char, cls=cls):
                        self.assertEqual(self.options(char, cls), pair)


if __name__ == '__main__':
    unittest.main()
