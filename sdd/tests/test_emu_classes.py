"""CLS-11, CLS-12, CMB-16 in a real emulator: a battle with every new class, on the map and in the combat scene."""
import os, unittest
from concurrent.futures import ProcessPoolExecutor
from .req import covers
from . import arena
from .emu import SHOTS

COMMANDERS = list(range(91, 113)) + [123]           # as the enemy commander
MERCS = list(range(113, 123)) + [124]               # as his troops
HEROES = list(range(91, 104))                       # as Garett
PAIRS = [(c, HEROES[i % len(HEROES)], MERCS[i % len(MERCS)]) for i, c in enumerate(COMMANDERS)]


def one(p):
    os.environ['RETRO_FAST'] = '1'
    return p, arena.run(*p, shots=os.path.join(SHOTS, 'arena', str(p[0])))


FLYERS = (116, 122)                                 # their troops stand elsewhere: the commander two to the right


def troop(merc):
    os.environ.pop('RETRO_FAST', None)                  # without rendering the troops are placed differently
    x, y = arena.GARETT_SLOT
    at = (x + 2, y) if merc in FLYERS else (x, y + 1)
    return merc, arena.run(91, 91, merc, shots=os.path.join(SHOTS, 'troop', str(merc)), aim='RIGHT', at=at)


class EveryClassFights(unittest.TestCase):
    @covers('CLS-11', 'CLS-12', 'CMB-16')
    def test_every_class_fights_without_crash(self):
        with ProcessPoolExecutor(max_workers=min(4, os.cpu_count() or 1)) as ex:
            results = list(ex.map(one, PAIRS))
        bad = [(p, r) for p, r in results if not r['ok'] or r['enemy_class'] != p[0] or r['hero_class'] != p[1]]
        self.assertEqual(bad, [])
        self.assertEqual({p[2] for p, _ in results}, set(MERCS))

    @covers('CLS-11', 'CMB-16')
    def test_every_mercenary_troop_fights(self):
        with ProcessPoolExecutor(max_workers=min(4, os.cpu_count() or 1)) as ex:
            results = list(ex.map(troop, MERCS))
        self.assertEqual([(m, r) for m, r in results if not r['ok']], [])
