"""Regression tests for automatic deployment."""
import os
import struct
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'tools'))
from emu import Emu


class AutomaticDeployment(unittest.TestCase):
    def test_positions_match_scenario_deployment_slots(self):
        rom_path = os.environ.get(
            'WARSONG_TEST_ROM',
            os.path.join(os.path.dirname(__file__), '..', 'out', 'Warsong Saga.gen'),
        )
        with open(rom_path, 'rb') as f:
            rom = f.read()
        long_at = lambda addr: struct.unpack_from('>I', rom, addr)[0]
        deploy_table = long_at(0x1104E)
        for scenario, count in ((3, 2), (7, 6), (12, 2)):
            with self.subTest(scenario=scenario):
                deploy = long_at(deploy_table + 4 * (scenario - 1))
                expected = struct.unpack_from(f'>{2 * count}H', rom, deploy)
                if scenario == 7:
                    # Keep two slots south of the gate (31..32, 17) within six tiles.
                    slots = list(zip(expected[::2], expected[1::2]))
                    self.assertEqual(len(set(slots)), count)
                    self.assertGreaterEqual(sum(17 < y and min(abs(x - 31), abs(x - 32)) + y - 17 <= 6
                                                for x, y in slots), 2)
                e = Emu(rom)
                e.setw(0xFFAEAC, scenario - 1)
                e.setw(0xFF3158, count)
                for group in range(count):
                    e.setl(0xFF517C + 64 * group, 0xFF7000 + 0x20 * group)
                e.uc.mem_write(0x14E5E, bytes.fromhex('4e75'))
                e.uc.mem_write(0x963A, bytes.fromhex('4e75'))
                e.call(0x14DE4)
                actual = tuple(
                    e.uc.mem_read(0xFF700B + 0x20 * group, 2)[axis]
                    for group in range(count) for axis in range(2)
                )
                self.assertEqual(actual, expected)


if __name__ == '__main__':
    unittest.main()
