"""Specification 06 in the real game: every scenario loads, and every event that changes the battlefield is made
to happen and looked at."""
import multiprocessing, os, unittest
from .req import covers
from . import emu
from sdd.build import campaign
from sdd.tools.playthrough import Game, LIVING

CHANGES = ('reinf', 'betray', 'transform', 'revive', 'sethp', 'unpetrify')


def game(path, n):
    os.environ.pop('RETRO_FAST', None)                  # without rendering the game drifts off the script
    h = emu.start(path, n)
    h.__class__ = Game
    h.protect_heroes = True
    h.finish_dialogs()
    return h


def soldiers_too(h):
    """classes of every living enemy unit, commanders and soldiers"""
    ram, out = h.ram(), []
    for g in range(8, 16):
        for k in range(16):
            q = h.l(0xFF517C + 64 * g + 4 * k, ram) & 0xFFFF
            if q and not ram[q + 2] & 2: out.append(ram[q])
    return out


def load(a):
    """the scenario as placed -> problems"""
    path, n = a
    h = game(path, n)
    units, s = h.units(), campaign.content()['scenarios'][n - 1]
    bad = []
    if h.exception() or h.scenario() != n - 1 or h.turn() != 1: bad.append('did not start')
    for side, first, records in (('enemy', 8, s['enemies']), ('ally', 0, s['allies'])):
        for r in records:
            if not any(u['char'] == r[0] and u['cls'] == r[1] and (u['g'] >= 8) == bool(first) for u in units):
                bad.append(f'{side} {r[0]} of class {r[1]} is missing')
    return n, bad


def happen(a):
    """make event k of scenario n happen -> problems"""
    path, n, k = a
    data = campaign.content()
    (kind, _, *p), ops = data['scenarios'][n - 1]['events'][k]
    name = campaign.CONDITIONS[kind]
    h = game(path, n)
    fallen = []
    if any(op[0] == 'revive' for op in ops):                # soldiers to rise again
        for g in range(8, 16):
            for k in range(1, 16):
                q = h.l(0xFF517C + 64 * g + 4 * k) & 0xFFFF
                if q:
                    h.r.poke(0xFF0000 + q + 2, bytes([h.ram()[q + 2] | 2]))
                    fallen.append(q)
    before = soldiers_too(h)
    turn = None
    if name in ('turn', 'turn_alive', 'turn_from'):
        turn = p[0]
        h.set_turn(turn - 1)
    elif name == 'char_dead': h.kill(lambda c: c == p[0])
    elif name == 'all_dead': h.kill_enemies()
    elif name == 'hero_in': h.move_char(0, (p[0] + p[2]) // 2, (p[1] + p[3]) // 2)
    else: return n, k, [f'no way to force {name}']
    for _ in range(3):
        h.end_phase()                       # an event of the turn set by hand may eat the first "end turn"
        h.r.run(120)
        h.finish_dialogs()
        if turn is None or h.turn() >= turn or h.scenario() != n - 1: break
    units, bad = h.units(), []
    if h.exception(): return n, k, ['CPU exception']
    for op in ops:
        if op[0] == 'reinf':
            for r in data['reinforcements'][op[1]]:
                if not any(u['char'] == r[0] and (u['g'] >= 8) == (r[0] >= 15) for u in units):
                    bad.append(f'reinforcement {r[0]} did not come')
        elif op[0] == 'betray':
            if not any(u['char'] == op[1] and u['g'] >= 8 for u in units):
                bad.append(f'{op[1]} did not change sides')
        elif op[0] == 'transform':
            if op[1] not in before: bad.append(f'nobody of class {op[1]} to begin with')
            if op[1] in soldiers_too(h): bad.append(f'class {op[1]} is still there')
        elif op[0] == 'revive':
            risen = sum(not h.ram()[q + 2] & 2 for q in fallen)      # some may fall again the same turn
            if not fallen or risen * 2 < len(fallen): bad.append(f'{risen} of {len(fallen)} fallen rose')
        elif op[0] == 'sethp':
            hp = [u['hp'] for u in units if u['char'] == op[1] and u['g'] >= 8]
            if not hp or max(hp) <= 10: bad.append(f'HP of {op[1]} is {hp}')
        elif op[0] == 'unpetrify':
            if h.w(0xE8E0) != 1 and h.scenario() == n - 1: bad.append('no immunity to stone')
    return n, k, bad


def each(job, jobs):
    with multiprocessing.get_context('spawn').Pool(os.cpu_count()) as pool:
        return pool.map(job, jobs, chunksize=1)


def events(*ops):
    for s in campaign.content()['scenarios']:
        for k, (_, actions) in enumerate(s['events']):
            if any(a[0] in ops for a in actions):
                yield s['n'], k


class Campaign(unittest.TestCase):
    def check(self, *ops):
        path = emu.rom_path()
        jobs = [(path, n, k) for n, k in events(*ops)]
        self.assertTrue(jobs)
        self.assertEqual([r for r in each(happen, jobs) if r[2]], [])

    @covers('CAM-01', 'NFR-04', missing={'CAM-01': 'прогон S1→S40 одной игрой — отдельно (sdd/tools/playthrough.py), победы в нём приближаются подменой состояния'})
    def test_every_scenario_loads(self):
        path = emu.rom_path()
        self.assertEqual([r for r in each(load, [(path, n) for n in range(1, 41)]) if r[1]], [])

    @covers('CAM-02', 'CAM-08')
    def test_reinforcements_arrive(self):
        self.check('reinf')

    @covers('CAM-03')
    def test_betrayals(self):
        self.check('betray')

    @covers('BAL-07', 'CAM-02')
    def test_bosses_get_their_hit_points(self):
        self.check('sethp')

    @covers('BAL-06')
    def test_a_great_boss_regains_two_in_the_last_scenario(self):
        path = emu.rom_path()
        h = game(path, 40)
        h.end_phase()                                       # turn 1: the scenario gives him his hit points
        h.finish_dialogs()
        boss = next(q for g in range(8, 16) for q in [h.group_ptr(g) & 0xFFFF] if q and h.ram()[q + 1] == 23)
        self.assertGreater(h.ram()[boss + 3], 10)
        h.r.poke(0xFF0000 + boss + 3, bytes([15]))
        turn = h.turn()
        h.end_phase()
        h.finish_dialogs()
        self.assertEqual((h.turn(), h.ram()[boss + 3]), (turn + 1, 17))

    @covers('CAM-04')
    def test_the_fallen_rise_the_beasts_change_and_the_mirror(self):
        self.check('revive', 'transform', 'unpetrify')


if __name__ == '__main__':
    unittest.main()
