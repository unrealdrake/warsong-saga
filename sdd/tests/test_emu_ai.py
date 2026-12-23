"""Specification 05 in the real emulator: enemy phases of the original scenarios with the new tactician."""
import multiprocessing, os, struct, tempfile, unittest
from .req import covers
from .emu import debug_build, rom_path, start, shot


MAP_CURSOR = bytes.fromhex('00006bea')
HIRE_SCREEN = bytes.fromhex('000139f8')


def phase(h, keep_alive=False, probe=None):
    """end the player's turn and wait for it to come back; True if it did.  keep_alive: the player's heroes
    are healed all the time (a lost battle would put the game back on the preparation screen)"""
    t0 = h.turn()
    h.tokens('B w40 B w40 START w60 C w60 C w60')
    for k in range(1, 1200):
        h.r.run(30)
        if keep_alive: h.protect()
        if probe and probe(): break                         # seen enough
        if h.exception() or h.turn() != t0: break
        if bytes(h.ram()[0x8010:0x8014]) == HIRE_SCREEN:         # a hero joins mid-battle (S12): finish hiring
            h.tokens('START w60')
        elif h.in_dialog(): h.finish_dialogs()
        if k % 80 == 0:                                     # a stray key opened a screen of the player's: leave it
            h.tokens('B w40 B w40 B w40')
            if bytes(h.ram()[0x8010:0x8014]) == MAP_CURSOR: h.tokens('START w60 C w60 C w60')
    h.finish_dialogs()
    return h.turn() != t0 and not h.exception()


def address(h, group, index=0):
    p = h.l(0xFF517C + 64 * group + 4 * index)
    return 0xFF0000 | p & 0xFFFF if p else 0


def unit(h, group):
    return next(u for u in h.units() if u['g'] == group)


def lonely_wounded(path):
    """the commander of enemy group 9, far from everyone, without soldiers and at 3 HP: what does it do with its turn?"""
    h = start(path, 1)
    h.finish_dialogs()
    for i in range(1, 16):
        a = address(h, 9, i)
        if a: h.r.poke(a + 2, bytes([2]))
    h.r.poke(address(h, 9) + 3, bytes([3]))
    before = unit(h, 9)
    ok = phase(h)
    shot(h, 'ai_wounded')
    return dict(ok=ok, before=before, after=unit(h, 9))


def next_to_the_hero(path):
    """enemy group 10 put beside a wounded Garett (6 HP), the computer allies taken away: does it strike?"""
    h = start(path, 1)
    h.finish_dialogs()
    for g in range(1, 8):                                   # no ally gets to it first
        for i in range(16):
            u = address(h, g, i)
            if u: h.r.poke(u + 2, bytes([2]))
    hero = unit(h, 0)
    a = address(h, 10)
    old = unit(h, 10)
    taken = {(u['x'], u['y']) for u in h.units()}
    x, y = next((hero['x'] + dx, hero['y'] + dy) for dx, dy in ((0, 1), (1, 0), (-1, 0), (0, -1))
                if h.ram()[0x317C + 2 * (64 * (hero['y'] + dy) + hero['x'] + dx)] == 0xFF
                and (hero['x'] + dx, hero['y'] + dy) not in taken)
    h.r.poke(0xFF317C + 2 * (64 * old['y'] + old['x']), b'\xff\xff')
    h.r.poke(0xFF317C + 2 * (64 * y + x), bytes([10, 0]))
    h.r.poke(a + 0xB, bytes([x, y]))
    h.r.poke(address(h, 0) + 3, bytes([6]))
    h.r.poke(a + 6, bytes([0]))                             # no magic points: it has to use its weapon
    seen = [6]

    def probe():
        u = address(h, 0)
        if u: seen.append(h.ram()[(u + 3) & 0xFFFF])
        if seen[-1] < 6: shot(h, 'ai_struck')
        return seen[-1] < 6
    phase(h, probe=probe)
    return dict(lowest=min(seen))


class MonsterCommander:
    """test patch: the first enemy group of scenario 1 is led by a monster (character 80)"""
    def apply(self, b):
        old = b.orig[0x31C6A:0x31C6C]
        b.patch(0x31C6A, struct.pack('>H', 80), old, 'TEST monster')


def monster_side(path):
    with tempfile.TemporaryDirectory() as d:
        rom = os.path.join(d, 'm.gen')
        with open(rom, 'wb') as f:
            f.write(debug_build([MonsterCommander()]))
        h = start(rom, 1)
        h.finish_dialogs()
        sides = {u['g']: (u['char'], h.w(0x5E7C + 2 * u['g'])) for u in h.units() if u['g'] >= 8}
    return dict(sides=sides)


def some_phases(path, scenario):
    h = start(path, scenario)
    h.finish_dialogs()
    start_at = {u['g']: (u['x'], u['y']) for u in h.units() if u['g'] >= 8}
    h.protect_heroes = True
    done = 0
    for _ in range(3):
        h.protect()
        if not phase(h, keep_alive=True): break
        done += 1
    moved = sum(1 for u in h.units() if u['g'] >= 8 and (u['x'], u['y']) != start_at.get(u['g'], (u['x'], u['y'])))
    return dict(scenario=scenario, done=done, moved=moved, exception=h.exception())


def job(args):
    os.environ.pop('RETRO_FAST', None)                      # without rendering the game drifts off the script
    return args[0](*args[1:])


class Phases(unittest.TestCase):
    SCENARIOS = (1, 2, 3, 5, 7, 9, 12, 16)

    @classmethod
    def setUpClass(cls):
        path = rom_path()
        jobs = [(lonely_wounded, path), (next_to_the_hero, path), (monster_side, path)]
        jobs += [(some_phases, path, n) for n in cls.SCENARIOS]
        with multiprocessing.Pool() as pool:
            out = pool.map(job, jobs)
        cls.wounded, cls.near, cls.monster, cls.phases = out[0], out[1], out[2], out[3:]

    @covers('AI-09', missing={'AI-09': '40 сценариев кампании (M7) не прогонялись: 8 оригинальных по 3 хода'})
    def test_enemy_phases_run_without_crash(self):
        for r in self.phases:
            self.assertEqual((r['done'], r['exception']), (3, False), r)
        self.assertGreater(sum(r['moved'] for r in self.phases), 8)

    @covers('AI-01')
    def test_monsters_are_on_the_enemy_side(self):
        sides = self.monster['sides']
        self.assertIn(80, [char for char, _ in sides.values()])
        self.assertEqual(len({side for _, side in sides.values()}), 1, sides)

    @covers('AI-06')
    def test_a_wounded_commander_treats(self):
        r = self.wounded
        self.assertTrue(r['ok'])
        self.assertEqual((r['after']['x'], r['after']['y']), (r['before']['x'], r['before']['y']))
        self.assertGreater(r['after']['hp'], r['before']['hp'])

    @covers('AI-05', missing={'AI-05': 'отказ от безнадёжного обмена в эмуляторе не проверен'})
    def test_an_adjacent_enemy_strikes(self):
        self.assertLess(self.near['lowest'], 6)


if __name__ == '__main__':
    unittest.main()
