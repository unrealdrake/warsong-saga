"""Regression tests for the second scenario's victory conditions."""
import os
import struct
import tempfile
import unittest

from harness import Harness


class SecondScenarioConditions(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        rom = os.environ.get(
            'WARSONG_TEST_ROM',
            os.path.join(os.path.dirname(__file__), '..', 'out', 'Warsong Saga.gen'),
        )
        cls.h = Harness(rom)
        cls.h.start_scenario(2)
        cls.h.r.run(300)
        if not cls.h.finish_dialogs() or cls.h.scenario() != 1:
            raise RuntimeError('second scenario did not start')
        cls.tmp = tempfile.TemporaryDirectory()
        cls.start = os.path.join(cls.tmp.name, 'start.st')
        cls.h.r.save(cls.start)

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def setUp(self):
        self.h.r.load(self.start)

    def advance_events(self):
        for _ in range(250):
            self.h.r.run(4, 'C') if self.h.in_dialog() else self.h.r.run(4)
            self.h.r.run(16)
            if self.h.w(0xAEC8) or self.h.scenario() != 1:
                break

    def test_objective_displays_both_victory_options(self):
        rom = self.h.r._rom.raw
        for site in (0x10CBE, 0x18E62):
            table = struct.unpack_from('>I', rom, site)[0]
            objective = struct.unpack_from('>I', rom, table + 4)[0]
            end = rom.index(b'\xff', objective)
            self.assertEqual(rom[objective:end], b'Mina reaches Sulras gate\ror rout enemies (turn 5+)\rGarett/Baldarov/Mina/Carleon')

    def test_destroying_enemies_waits_for_ambush_then_wins(self):
        self.h.kill_enemies()
        self.advance_events()
        self.assertEqual(self.h.scenario(), 1)

        self.h.set_turn(5)
        self.advance_events()
        self.assertEqual(self.h.scenario(), 1)
        ambush = [u for u in self.h.units() if u['g'] >= 8 and not u['flags'] & 6]
        self.assertTrue(ambush)

        self.h.kill_enemies()
        self.advance_events()
        self.assertEqual(self.h.scenario(), 2)
        self.assertEqual(self.h.w(0xAEC8), 0)

    def test_gate_still_wins_with_enemies_alive(self):
        self.assertTrue(self.h.move_char(3, 16, 2))
        self.advance_events()
        self.assertEqual(self.h.scenario(), 2)
        self.assertEqual(self.h.w(0xAEC8), 0)

    def test_hero_death_takes_priority_over_rout(self):
        for char in (0, 1, 3):
            with self.subTest(char=char):
                self.h.r.load(self.start)
                self.h.set_turn(6)
                self.h.kill_enemies()
                ram = self.h.ram()
                unit = next(u for u in self.h.units() if u['char'] == char)
                ptr = self.h.group_ptr(unit['g'], ram) & 0xFFFF
                self.h.r.poke(0xFF0000 + ptr + 2, bytes([ram[ptr + 2] | 2, 0]))
                self.advance_events()
                self.assertEqual(self.h.w(0xAEC8), 1)
                self.assertEqual(self.h.scenario(), 1)

    def test_carleon_death_takes_priority_over_rout(self):
        self.h.set_turn(7)
        self.advance_events()
        ram = self.h.ram()
        carleon = next(u for u in self.h.units() if u['char'] == 8)
        ptr = self.h.group_ptr(carleon['g'], ram) & 0xFFFF
        self.h.kill_enemies()
        self.h.r.poke(0xFF0000 + ptr + 2, bytes([ram[ptr + 2] | 2, 0]))
        self.advance_events()
        self.assertEqual(self.h.w(0xAEC8), 1)
        self.assertEqual(self.h.scenario(), 1)


if __name__ == '__main__':
    unittest.main()
