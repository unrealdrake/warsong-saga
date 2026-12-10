"""Verify that the embedded 68000 evaluator matches the trained model."""
import os
import random
import struct
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'tools'))
from emu import Emu
from tactical_model import evaluate
from unicorn.m68k_const import UC_M68K_REG_A0


class TacticalModel(unittest.TestCase):
    def test_rom_inference_matches_reference(self):
        rom_path = os.environ.get(
            'WARSONG_TEST_ROM',
            os.path.join(os.path.dirname(__file__), '..', 'out', 'Warsong Saga.gen'),
        )
        with open(rom_path, 'rb') as f:
            rom = f.read()
        marker = rom.index(b'SAGANN01')
        self.assertEqual(rom.find(b'SAGANN01', marker + 1), -1)
        entry = struct.unpack_from('>I', rom, marker + 8)[0]
        e = Emu(rom)
        rng = random.Random(20261201)
        for _ in range(256):
            features = [rng.randrange(16) for _ in range(10)]
            e.uc.mem_write(0xFF7000, struct.pack('>10H', *features))
            result = e.call(entry, regs={UC_M68K_REG_A0: 0xFF7000})['d0'] & 0xFFFF
            actual = result - 0x10000 if result & 0x8000 else result
            self.assertEqual(actual, evaluate(features), features)


if __name__ == '__main__':
    unittest.main()
