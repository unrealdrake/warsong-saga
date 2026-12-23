"""Specification 05: the tactician's routines on a made-up battlefield (unicorn)."""
import struct, unittest
from functools import lru_cache
from .req import covers
from . import rom as R
from .m68k import Machine
from .test_balance import Field

TILEMAP, REACH, TERRAIN_PTR, TERRAIN, WIDTH, HEIGHT = 0xFF317C, 0xFFE91C, 0xFFB086, 0xFFC000, 0xFFB08A, 0xFFB08C
W = 24
PLAIN, WALL = 0, 1
FOOT = 1                                                      # a foot soldier class of the original


@lru_cache(maxsize=1)
def built_with_roles():
    from sdd.build.__main__ import MODULES, build
    from sdd.build import ai, core

    class Roles:
        def apply(self, b):
            b.shared['roles'] = {0: [(20, True, 'defend', 4, 5, 5, None), (21, True, 'hold', 8, 12, 12, 30),
                                     (22, False, 'follow', 2, 1, 1, None)]}
    b = core.Build()
    for m in [m for m in MODULES if m is not ai] + [Roles(), ai]:
        m.apply(b)
    return b, b.finish()


class Ground(Field):
    """a battlefield with a tile map, plain ground everywhere and nothing reachable"""
    def __init__(self, roles=False):
        super().__init__()
        if roles:
            self.b, rom = built_with_roles()
            self.m = Machine(rom)
        self.ai = self.b.shared['ai']
        self.m.write(TILEMAP, b'\xff' * (2 * 64 * 64))
        self.m.write(WIDTH, struct.pack('>HH', W, W))
        self.m.write(TERRAIN_PTR, struct.pack('>I', TERRAIN))
        self.m.write(TERRAIN, bytes(W * W))
        self.scenario(1)

    def at(self, group, x, y, char=None, cls=FOOT, hp=10, flags=0):
        a = self.unit(group, cls, group + 40 if char is None else char, hp=hp, flags=flags)
        self.m.write(a + 0xB, bytes([x, y]))
        self.m.write(TILEMAP + 2 * (64 * y + x), bytes([group, self.size[group] - 1]))
        return a

    def var(self, name, value=None):
        a = self.ai['vars'][name]
        if value is None: return struct.unpack('>h', self.m.read(a, 2))[0]
        self.m.write(a, struct.pack('>h', value))

    def actor(self, group, x, y, role=0, mov=6):
        for k, v in (('AG', group), ('AX', x), ('AY', y), ('ROL', role), ('MOV', mov), ('CI', -1), ('RAD', 0),
                     ('HELP', 0), ('MHP', 10), ('GOK', 0)):
            self.var(k, v)

    def reach(self, x, y, ax, ay, cost, occupied=0):
        self.m.write(REACH + 32 * (y - ay + 16) + (x - ax + 16), bytes([(cost + 1) | occupied]))

    def call(self, label, **regs):
        return self.m.call(self.ai[label], **regs)


class Pieces(unittest.TestCase):
    def test_reach_map(self):
        f = Ground()
        f.actor(8, 10, 10, mov=5)
        for x, cost, occupied in ((11, 1, 0), (12, 7, 0), (13, 2, 0x40)):
            f.reach(x, 10, 10, 10, cost, occupied)
        look = lambda x: (f.call('REACH', d1=x, d2=10)['d0'] & 0xFFFF, f.call('REACH', d1=x, d2=10)['d3'] & 0xFFFF)
        self.assertEqual(look(10), (0, 0))
        self.assertEqual(look(11), (1, 1))
        self.assertEqual(look(12), (99, 7))                   # beyond this turn
        self.assertEqual(look(13), (99, 2))                   # somebody stands there
        self.assertEqual(look(14), (99, 99))

    @covers('AI-09')
    def test_only_living_units_on_the_map_are_counted(self):
        f = Ground()
        f.at(8, 2, 2)
        f.at(0, 5, 5)
        f.at(1, 6, 5, flags=2)                                # gone
        f.at(2, 7, 5, hp=0)
        f.at(9, 3, 2)                                         # the actor's own side
        f.actor(8, 2, 2)
        f.call('HOSTILES')
        self.assertEqual(f.var('NHL'), 1)
        self.assertEqual(f.m.read(f.ai['HL'], 4), bytes([5, 5, 0, 0]))

    def roles(self, group, char):
        f = Ground(roles=True)
        f.at(group, 3, 3, char=char)
        f.actor(group, 3, 3)
        f.call('ROLEOF')
        return tuple(f.var(k) for k in ('ROL', 'RAD', 'HX', 'HY', 'HCH'))

    @covers('AI-02')
    def test_roles_come_from_the_scenario(self):
        self.assertEqual(self.roles(8, 20), (1, 4, 5, 5, 0))
        self.assertEqual(self.roles(9, 21), (5, 8, 12, 12, 31))
        self.assertEqual(self.roles(2, 22), (3, 2, 1, 1, 0))
        self.assertEqual(self.roles(8, 99)[0], 0)             # enemies attack
        self.assertEqual(self.roles(2, 99)[0], 2)             # computer allies escort the hero

    @covers('AI-02', missing={'AI-02': 'роли проверены тестом модели; поведение по ролям в прогоне сценариев не проверялось'})
    def test_each_role_fights_only_what_it_should(self):
        ATTACK, DEFEND, ESCORT, FOLLOW, GOTO, HOLD = range(6)

        def may(role, enemy, home=(5, 5), radius=0, hero=None):
            f = Ground()
            f.actor(8, 10, 10, role)
            f.var('HX', home[0]); f.var('HY', home[1]); f.var('RAD', radius)
            if hero:
                f.var('GOK', 1); f.var('GX', hero[0]); f.var('GY', hero[1])
            f.var('CX', enemy[0]); f.var('CY', enemy[1])
            return f.call('ALLOWED')['d0'] & 0xFFFF
        self.assertEqual(may(ATTACK, (22, 22)), 1)
        self.assertEqual(may(FOLLOW, (11, 10)), 1)
        self.assertEqual(may(FOLLOW, (12, 10)), 0)
        self.assertEqual(may(HOLD, (13, 10)), 0)
        self.assertEqual(may(GOTO, (13, 10), home=(20, 20)), 0)
        self.assertEqual(may(GOTO, (13, 10), home=(10, 11), radius=2), 1)     # arrived
        self.assertEqual(may(DEFEND, (5, 8), radius=4), 1)    # near the post
        self.assertEqual(may(DEFEND, (16, 10), radius=4), 1)  # near the defender
        self.assertEqual(may(DEFEND, (20, 20), radius=4), 0)
        self.assertEqual(may(ESCORT, (13, 10), hero=(1, 22)), 1)              # self-defence
        self.assertEqual(may(ESCORT, (20, 10), hero=(20, 12)), 1)             # threatens the hero
        self.assertEqual(may(ESCORT, (20, 2), hero=(1, 22)), 0)

    @covers('AI-08', missing={'AI-08': 'возвращение на пост после помощи в эмуляторе не проверено'})
    def test_a_holder_helps_a_friend_in_trouble(self):
        def help_(hp=10, threat=True, friend_char=30, near_post=False):
            f = Ground()
            holder = f.at(8, 12, 12, char=21, hp=hp)
            f.at(9, 18, 12, char=friend_char)
            if threat: f.at(0, 19, 12)
            if near_post: f.at(1, 13, 14)
            f.actor(8, 12, 12, role=5)
            f.var('RAD', 8); f.var('HX', 12); f.var('HY', 12); f.var('HCH', 31)
            yes = f.call('HELPQ', a3=holder)['d0'] & 0xFFFF
            return yes, f.var('HX'), f.var('HY')
        self.assertEqual(help_(), (1, 18, 12))
        self.assertEqual(help_(hp=7)[0], 0)
        self.assertEqual(help_(threat=False)[0], 0)
        self.assertEqual(help_(friend_char=29)[0], 0)         # it helps only that character
        self.assertEqual(help_(near_post=True)[0], 0)         # an enemy at its own post

    @covers('AI-03')
    def test_the_target_is_chosen_by_path_hp_and_help(self):
        def target(*enemies, friend=None):
            f = Ground()
            f.at(8, 2, 10)
            for k, (x, y, hp) in enumerate(enemies):
                f.at(k, x, y, hp=hp)
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    cost = abs(x + dx - 2) + abs(y + dy - 10)
                    f.reach(x + dx, y + dy, 2, 10, min(cost, 15))
            if friend: f.at(9, *friend)
            f.actor(8, 2, 10)
            f.call('HOSTILES')
            self.assertEqual(f.call('TARGET')['d0'] & 0xFFFF, 1)
            return f.var('GLX'), f.var('GLY')
        self.assertEqual(target((6, 8, 10), (6, 12, 4)), (6, 12))              # the weaker of two equally far
        self.assertEqual(target((6, 8, 10), (9, 12, 9)), (6, 8))               # the nearer one
        self.assertEqual(target((8, 6, 8), (8, 14, 8), friend=(10, 17)), (8, 14))   # strike together

    @covers('AI-04', missing={'AI-04': 'обход большой преграды в самой игре не проверен'})
    def test_the_approach_goes_round_a_wall(self):
        f = Ground()
        a = f.at(8, 2, 5)
        rec = R.u32(0xB620) + 128 * FOOT                      # the class table of the built ROM
        costs = struct.unpack('>32H', R.built()[1][rec + 0x28:rec + 0x68])
        wall = next(i for i, c in enumerate(costs) if c == 0xFFFF)
        ground = next(i for i, c in enumerate(costs) if c == 1)
        cells = bytearray([ground]) * (W * W)
        for y in range(0, 20):                                # a wall between, open at the bottom
            cells[W * y + 8] = wall
        f.m.write(TERRAIN, bytes(cells))
        f.actor(8, 2, 5)
        f.var('GLX', 14); f.var('GLY', 5)
        f.call('BFS', a3=a)
        dist = lambda x, y: f.call('DIST', d1=x, d2=y)['d0'] & 0xFFFF
        self.assertEqual(dist(14, 5), 0)
        self.assertEqual(dist(9, 5), 5)
        self.assertEqual(dist(7, 5), 7 + 2 * 15)              # down to row 20, through, and back up
        self.assertGreater(dist(7, 5), dist(7, 19))           # walking down gets closer

    @covers('AI-06', missing={'AI-06': 'доли 95/85/30% — по таблице; 40 сценариев не прогонялись'})
    def test_who_rests(self):
        def rest(hp, mp=0, heal_spell=-1):
            f = Ground()
            a = f.at(8, 5, 5, hp=hp)
            f.m.write(a + 6, bytes([mp]))
            f.m.write(0xFF9400, struct.pack('>4h', -1, heal_spell, -1, -1))
            return f.call('HEAL', a3=a, a1=0xFF9400)['d0'] & 0xFF
        for hp in range(0, 7):
            self.assertEqual(rest(hp), 1, hp)
        self.assertEqual(rest(10), 0)
        self.assertEqual(rest(2, mp=30, heal_spell=9), 0)     # a healer casts instead
        self.assertEqual(rest(2, mp=0, heal_spell=9), 1)

    @covers('AI-10', 'BAL-08', missing={'AI-10': 'ветеранство и предметы учитывает прогноз движка; в игре не проверено',
                                         'BAL-08': 'решение ИИ «наступать или отдыхать» на S40 проверено только тестом модели'})
    def test_a_boss_rests_only_when_really_hurt(self):
        for hp, want in ((34, 0), (12, 0), (9, 1), (2, 1)):
            f = Ground()
            f.scenario(40)
            a = f.at(8, 5, 5, char=67, hp=hp)                   # the boss with 34 HP
            f.m.write(0xFF9400, struct.pack('>4h', -1, -1, -1, -1))
            self.assertEqual(f.call('HEAL', a3=a, a1=0xFF9400)['d0'] & 0xFF, want, hp)

    @covers('AI-06')
    def test_wounded_soldiers_go_back(self):
        f = Ground()
        for hp, want in ((2, 1), (10, 0)):
            a = f.at(8, 5, 5, hp=hp)
            # the engine branches on the zero flag: jsr SOLDIER / sne d0 / rts
            f.m.write(0xFF0100, bytes.fromhex('4eb9') + struct.pack('>I', f.ai['SOLDIER']) + bytes.fromhex('56c04e75'))
            self.assertEqual(f.m.call(0xFF0100, a0=a)['d0'] & 0xFF, 0xFF if want else 0, hp)

    @covers('AI-07', missing={'AI-07': 'колдовство ИИ в эмуляторе не проверено'})
    def test_spell_aim(self):
        def aim(status, crowd=False, asleep=False, attack_spell=2):
            f = Ground()
            f.at(8, 2, 2)
            f.at(0, 4, 2, flags=0x10 if asleep else 0)
            f.at(1, 6, 2)
            if crowd:
                for x, y in ((4, 3), (5, 2), (3, 2)):
                    f.at(0, x, y)
            f.m.write(0xFFF028, struct.pack('>HH', 2, 2))
            f.m.write(0xFF9400, struct.pack('>4h', attack_spell, -1, 4 if status else 4, 6 if status else -1))
            push = 0x1B7B2 if status else 0x1B87E             # who calls: the status or the attack block
            sp = 0xFFF000 - 8
            f.m.write(sp, struct.pack('>II', push, 0x3FFFF0))
            from unicorn import m68k_const as M
            from .m68k import REGS
            f.m.u.reg_write(M.UC_M68K_REG_A7, sp)
            f.m.u.reg_write(REGS['a1'], 0xFF9400)
            f.m.u.emu_start(f.ai['AIM'], push, count=100000)
            return f.m.u.reg_read(REGS['d1']) & 0xFFFF, f.m.u.reg_read(REGS['d2']) & 0xFFFF
        self.assertEqual(aim(False), (4, 2))
        self.assertEqual(aim(True), (4, 2))
        self.assertEqual(aim(True, asleep=True), (6, 2))      # not a second time
        self.assertNotEqual(aim(True, crowd=True), (4, 2))    # a crowd is for the attack spell

    @covers('AI-09')
    def test_no_forecast_for_an_empty_tile(self):
        f = Ground()
        f.at(8, 2, 2)
        out = f.call('FCGUARD', d0=1, d1=9, d2=9, d3=2, d4=2)
        self.assertEqual((out['d3'] & 0xFFFF, out['d4'] & 0xFFFF), (0xFFFF, 0xFFFF))


if __name__ == '__main__':
    unittest.main()
