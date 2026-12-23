"""Specification 03 in the game itself.  The original has 20 scenarios, so the checks that need S21 or S36 wait
for the campaign (M7); here the same code runs with what exists."""
import os, struct, unittest
from concurrent.futures import ProcessPoolExecutor
from .req import covers
from . import arena
from .emu import debug_build, start
from .test_emu_magic import save

GARETT, HERO, TROOP, GRAVE_LORD, VICTIM = 0, 91, 117, 112, 100       # the Archsage is worth 10 experience


def kill_commander(scenario_index):
    """Garett kills an enemy commander left with 1 HP; returns his experience"""
    os.environ['RETRO_FAST'] = '1'
    h = start(save(debug_build([arena.NearEnemy(VICTIM, TROOP)]), 'xp'), 1, {GARETT: HERO})
    h.finish_dialogs()
    p, e = h.group_ptr(0) & 0xFFFF, h.group_ptr(8) & 0xFFFF
    h.r.poke(0xFF0000 + e + 3, bytes([1]))
    h.r.poke(0xFFAEAC, struct.pack('>H', scenario_index))
    h.tokens('C w60 DOWN w30 C w60 DOWN w30 C w60 C w60')
    for _ in range(200):
        h.r.run(10)
        h.protect()
        if h.in_dialog():
            h.r.run(4, 'C')
            h.r.run(20)
    return h.ram()[p + 7], h.ram()[e + 3], bool(h.exception())


def enemy_hp_after_the_turn_change():
    """the enemy's undead commander is held at 5 HP (the allies would finish him off) until the turn ends;
    returns (his HP just after the new turn began, whether the game crashed)"""
    os.environ['RETRO_FAST'] = '1'
    h = start(save(debug_build([arena.NearEnemy(GRAVE_LORD, TROOP)]), 'turn'), 1, {GARETT: HERO})
    h.finish_dialogs()
    e = h.group_ptr(8) & 0xFFFF
    turn = h.turn()
    h.tokens('B w40 B w40 START w60 C w60 C w60')       # End of Phase
    for k in range(72000):                               # scenario 1 has long ally and enemy phases
        h.r.run(1)
        if h.turn() != turn:
            h.r.run(2)
            return h.ram()[e + 3], bool(h.exception())
        h.r.poke(0xFF0000 + e + 2, bytes([h.ram()[e + 2] & ~6 & 0xFF, 5]))
        if k % 30 == 0:
            h.protect()
            if h.exception():
                break
            if h.in_dialog():
                h.r.run(4, 'C')
    raise AssertionError('the turn did not end')


class InGame(unittest.TestCase):
    @covers('BAL-01', missing={'BAL-01': 'в игре проверены 100% и 110%; 130% в S21 — после M7 (в оригинале 20 сценариев)'})
    def test_scenario_percent_in_battle(self):
        with ProcessPoolExecutor(2) as ex:
            first, eleventh = ex.map(kill_commander, (0, 10))
        self.assertEqual(first, (10, 0, False))
        self.assertEqual(eleventh, (11, 0, False))

    @covers('BAL-05')
    def test_the_undead_regain_one_each_turn(self):
        self.assertEqual(enemy_hp_after_the_turn_change(), (6, False))
