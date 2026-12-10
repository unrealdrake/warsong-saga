"""Catch-up experience and healing experience (saga/xpcatch.py)."""
import os
import struct
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'tools'))
from emu import Emu
from unicorn.m68k_const import UC_M68K_REG_A0, UC_M68K_REG_A1, UC_M68K_REG_A3

HERO_A, HERO_B, ENEMY = 0xFF7000, 0xFF7040, 0xFF7080
XP = 0xFF8000


class CatchUp(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        rom_path = os.environ.get('WARSONG_TEST_ROM',
                                  os.path.join(os.path.dirname(__file__), '..', 'out', 'Warsong Saga.gen'))
        with open(rom_path, 'rb') as f:
            cls.rom = f.read()
        cls.classes = struct.unpack_from('>I', cls.rom, 0xB620)[0]

    def party(self, lvl_a, cls_b, lvl_b):
        e = Emu(self.rom)
        e.uc.mem_write(HERO_A, bytes([1, 0, 0, 10, 0, 0, 0, 0, lvl_a]))          # Garett, Fighter
        e.uc.mem_write(HERO_B, bytes([cls_b, 1, 0, 10, 0, 0, 0, 0, lvl_b]))
        e.uc.mem_write(ENEMY, bytes([34, 20, 0, 10, 0, 0, 0, 0, 3]))
        e.setl(0xFF517C, HERO_A); e.setl(0xFF517C + 64, HERO_B); e.setl(0xFF517C + 128, ENEMY)
        e.setw(0xFF5E7C, 0); e.setw(0xFF5E7E, 0); e.setw(0xFF5E80, 2)
        return e

    def kill(self, e, unit, victim_cls):
        e.setw(XP, 0)
        e.call(0xF104, until=0xF10C, regs={UC_M68K_REG_A0: self.classes + 128 * victim_cls,
                                            UC_M68K_REG_A1: unit, UC_M68K_REG_A3: XP})
        return e.w(XP)

    def test_kill_experience(self):
        base = struct.unpack_from('>H', self.rom, self.classes + 128 * 34 + 0x66)[0]
        e = self.party(5, 1, 5)                      # equal
        self.assertEqual(self.kill(e, HERO_A, 34), base)
        e = self.party(2, 1, 9)                      # behind by 7 ranks of avg 5.5 -> 3.5 behind -> x1.5
        self.assertEqual(self.kill(e, HERO_A, 34), base * 150 // 100)
        self.assertEqual(self.kill(e, HERO_B, 34), base)
        e = self.party(1, 92, 5)                     # High King (tier 4) far ahead -> x2
        self.assertEqual(self.kill(e, HERO_A, 34), base * 2)
        self.assertEqual(self.kill(e, ENEMY, 1), struct.unpack_from('>H', self.rom, self.classes + 128 + 0x66)[0])

    def test_heal_experience(self):
        e = self.party(5, 1, 5)
        e.setw(0xFFE36E, 4)
        heal = 9
        e.setw(0xFFF120, heal)
        for k, v in enumerate([3, 4, 5, 4, 0xFFFF]):
            e.setw(0xFFF326 + 4 * k, v); e.setw(0xFFF328 + 4 * k, v)
        e.call(0xD430, until=0xD43A, regs={UC_M68K_REG_A1: HERO_A})
        self.assertEqual(e.rd(HERO_A + 7, 1)[0], 4 + 3 * 4)
        e.uc.mem_write(HERO_A + 7, bytes([0]))
        e.setw(0xFFF120, 1)                          # attack spell: engine value only
        e.call(0xD430, until=0xD43A, regs={UC_M68K_REG_A1: HERO_A})
        self.assertEqual(e.rd(HERO_A + 7, 1)[0], 4)


if __name__ == '__main__':
    unittest.main()
