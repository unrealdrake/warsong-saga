"""Exercise the actual 68000 victory conditions in a built campaign ROM."""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
from emu import Emu


class StoryBranches(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rom = (ROOT / 'out' / 'Warsong Saga.gen').read_bytes()

    def check_route(self, chapter, turn, expected):
        e = Emu(self.rom)
        event = e.l(e.l(0x33156) + 4 * (chapter - 1))
        e.setw(0xffaeb2, turn)
        # One enemy group. First alive, then dead. Each condition fires once.
        e.setl(0xff517c + 8 * 64, 0xff6000)
        checks = []
        while e.l(event) != 0xffffffff:
            stub = e.l(event)
            desc = e.l(stub + 2)
            if e.w(desc) == 2:  # C_ALL_ENEMIES_DEAD
                checks.append((stub, (e.w(desc + 4), e.w(desc + 6))))
            event += 8

        def fired():
            return [bounds for stub, bounds in checks if e.call(stub)['d0']]

        self.assertEqual(fired(), [])
        e.setw(0xff6002, 0x0200)
        self.assertEqual(fired(), [expected] if expected else [])
        self.assertEqual(fired(), [])

    def test_arrival(self):
        for turn in (1, 3, 4, 5):
            with self.subTest(turn=turn):
                self.check_route(4, turn, (0, 4) if turn < 4 else (4, 0))

    def test_moonrise(self):
        self.check_route(14, 1, None)  # pack has not arrived
        for turn in (2, 7, 8, 10):
            with self.subTest(turn=turn):
                self.check_route(14, turn, (2, 8) if turn < 8 else (8, 0))

    def test_original_minimum(self):
        self.check_route(2, 4, None)
        self.check_route(2, 5, (5, 0))


if __name__ == '__main__':
    unittest.main()
