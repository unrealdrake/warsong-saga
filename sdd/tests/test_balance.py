"""Specification 03: the routines of the built ROM in a 68000 emulator, on a made-up battlefield."""
import struct, unittest
from .req import covers
from . import rom as R
from .m68k import Machine

GROUPS, SIDES, UNITS, CLASSREC, ACC = 0xFF517C, 0xFF5E7C, 0xFF8000, 0xFF9100, 0xFF9200
PLAYER, ENEMY = 0, 2
DEAD = 2


class Field:
    """a battlefield in RAM: groups of unit records"""
    def __init__(self):
        self.b, rom = R.built()
        self.m = Machine(rom)
        self.units = 0
        self.size = {}

    def scenario(self, n):
        self.m.write(0xFFAEAC, struct.pack('>H', n - 1))

    def unit(self, group, cls, char, hp=10, level=1, flags=0, side=None):
        a = UNITS + 32 * self.units
        self.units += 1
        self.m.write(a, bytes([cls, char, flags, hp, 0, 0, 0, 0, level, group]) + bytes(22))
        k = self.size.get(group, 0)
        self.size[group] = k + 1
        self.m.write(GROUPS + 64 * group + 4 * k, struct.pack('>I', a))
        self.m.write(SIDES + 2 * group, struct.pack('>H', (PLAYER if group < 8 else ENEMY) if side is None else side))
        return a

    def hp(self, a):
        return self.m.read(a + 3, 1)[0]


def tier_class(tier):
    """a hero class of the given tier of the class change graph"""
    b, rom = R.built()
    from sdd.build import balance
    return list(balance.hero_tiers(b)).index(tier)


class Experience(unittest.TestCase):
    def kill_xp(self, scenario, party, char=0, victim_xp=10):
        """party: [(tier, level)], the first one strikes"""
        f = Field()
        f.scenario(scenario)
        units = [f.unit(g, tier_class(t), char if g == 0 else g, level=lv) for g, (t, lv) in enumerate(party)]
        f.m.write(CLASSREC + 0x66, struct.pack('>H', victim_xp))
        f.m.write(ACC, b'\0\0')
        f.m.call(f.b.shared['xp_code']['KXP'], a0=CLASSREC, a1=units[0], a3=ACC)
        return struct.unpack('>H', f.m.read(ACC, 2))[0]

    @covers('BAL-01', missing={'BAL-01': 'убийство в самой игре не проверено'})
    def test_scenario_percent(self):
        for n, want in ((1, 10), (10, 10), (11, 11), (20, 11), (21, 13), (40, 13)):
            self.assertEqual(self.kill_xp(n, [(1, 5)]), want, n)

    @covers('BAL-02')
    def test_a_lagging_hero_catches_up(self):
        level = [(1, 5), (1, 5)]                      # nobody behind
        self.assertEqual(self.kill_xp(1, level), 10)
        self.assertEqual(self.kill_xp(1, [(1, 1), (1, 7)]), 15)          # 3 ranks behind the average
        self.assertEqual(self.kill_xp(1, [(1, 1), (1, 5)]), 10)          # 2 ranks: not yet
        self.assertEqual(self.kill_xp(1, [(1, 1), (2, 7)]), 20)          # 8 ranks
        self.assertEqual(self.kill_xp(21, [(1, 1), (2, 7)]), 26)         # on top of the scenario's 130%
        self.assertEqual(self.kill_xp(1, [(1, 1), (2, 7)], char=20), 10) # not one of the player's heroes

    @covers('BAL-03')
    def test_healing_gives_experience_per_unit(self):
        def spell_xp(spell, targets, char=0):
            f = Field()
            f.scenario(1)
            a = f.unit(0, tier_class(1), char)
            f.m.write(0xFFE36E, struct.pack('>H', 2))                  # the engine's own spell experience
            f.m.write(0xFFF120, struct.pack('>H', spell))
            f.m.write(0xFFF326, b''.join(struct.pack('>HH', 1, 1) for _ in range(targets)) + b'\xff\xff')
            f.m.call(f.b.shared['xp_code']['SXP'], a1=a)
            return f.m.read(a + 7, 1)[0]
        for heal in (9, 10, 11, 19, 25):
            self.assertEqual(spell_xp(heal, 4), 2 + 3 * 4, heal)
        for other in (5, 12, 17, 24):
            self.assertEqual(spell_xp(other, 4), 2, other)
        self.assertEqual(spell_xp(9, 4, char=20), 2)


class NewTurn(unittest.TestCase):
    def turn(self, f):
        f.m.write(0xFFAEB2, struct.pack('>H', 5))
        f.m.call(f.b.shared['turn_code'])
        self.assertEqual(f.m.read(0xFFAEB2, 2), struct.pack('>H', 6))       # the turn still counts

    @covers('BAL-05', missing={'BAL-05': 'проверяется отдельным тестом в игре'})
    def test_the_undead_regain_one(self):
        f = Field()
        f.scenario(1)
        ghost = f.unit(8, 116, 30, hp=5)                 # Wraith: troop type 5
        full = f.unit(8, 116, 30, hp=10)
        man = f.unit(9, 117, 31, hp=5)
        gone = f.unit(10, 116, 32, hp=0, flags=DEAD)
        self.turn(f)
        self.assertEqual([f.hp(u) for u in (ghost, full, man, gone)], [6, 10, 5, 0])

    @covers('BAL-06', missing={'BAL-06': 'в игре на S40 не проверено: сценарий появится в M7'})
    def test_great_bosses_and_their_groups_regain_two(self):
        f = Field()
        f.scenario(40)
        boss = f.unit(8, 63, 67, hp=20)                  # Chaos: maximum 34
        troop = f.unit(8, 117, 0xFF, hp=5)
        almost = f.unit(8, 117, 0xFF, hp=9)
        fallen = f.unit(8, 117, 0xFF, hp=0, flags=DEAD)
        other = f.unit(9, 1, 30, hp=5)
        self.turn(f)
        self.assertEqual([f.hp(u) for u in (boss, troop, almost, fallen, other)], [22, 7, 10, 0, 5])
        f.m.write(boss + 3, bytes([33]))
        self.turn(f)
        self.assertEqual(f.hp(boss), 34)                 # never above his maximum
        f.m.write(boss + 2, bytes([DEAD]))
        self.turn(f)
        self.assertEqual(f.hp(troop), 9)                 # a dead boss heals nobody (7 + 2 from the turn before)


class BossHP(unittest.TestCase):
    def boss(self, hp):
        f = Field()
        f.scenario(40)
        a = f.unit(8, 63, 67, hp=hp)
        troop = f.unit(8, 117, 67, hp=hp if hp <= 10 else 10)
        return f, a, troop

    @covers('BAL-07', missing={'BAL-07': 'HP боссу выставляет событие сценария (M7), в игре не проверено'})
    def test_healing_fills_up_to_the_own_maximum(self):
        L = lambda f: f.b.shared['hp_code']
        for hp, want in ((20, 23), (33, 34), (34, 34)):
            f, boss, troop = self.boss(hp)
            self.assertEqual(f.m.call(L(f)['MAXHP'], a0=boss)['d1'], 34)
            self.assertEqual(f.m.call(L(f)['MAXHP'], a0=troop)['d1'] & 0xFFFF, 10)
            f.m.call(L(f)['HCAP'], a2=boss, d1=3)
            self.assertEqual(f.hp(boss), want, hp)
        f, boss, troop = self.boss(8)
        f.m.call(L(f)['HCAP'], a2=troop, d1=3)
        self.assertEqual(f.hp(troop), 10)
        # the three healing spells call it
        for block, _, _ in ((0x1C5A2, 0, 0), (0x1C5F8, 0, 0), (0x1C68C, 0, 0)):
            self.assertEqual(R.u32(block + 2), L(f)['HCAP'], hex(block))

    @covers('BAL-07')
    def test_extra_hp_give_no_extra_strikes(self):
        f = Field()
        call = struct.unpack('>I', R.built()[1][0x15BE:0x15C2])[0]
        for hp, budget in ((34, 10), (11, 10), (10, 10), (7, 8), (1, 5)):
            f.m.write(0xFF2000 + 0x2C, struct.pack('>H', hp))
            self.assertEqual(f.m.call(call, a6=0xFF2000)['d0'] & 0xFFFF, budget, hp)

    @covers('BAL-08', missing={'BAL-08': 'решение ИИ «наступать или отдыхать» на S40 в игре не проверено (M6, M7)'})
    def test_a_boss_is_hurt_only_at_a_third(self):
        for hp, want in ((34, 10), (26, 10), (12, 10), (11, 3), (9, 2), (1, 0)):
            f, boss, _ = self.boss(hp)
            f.m.call(f.b.shared['hp_code']['EHP'], a3=boss)
            self.assertEqual(struct.unpack('>H', f.m.read(f.b.shared['ehp'], 2))[0], want, hp)
        f = Field()                                       # an ordinary commander: his HP as it is
        f.scenario(1)
        a = f.unit(8, 63, 30, hp=7)
        f.m.call(f.b.shared['hp_code']['EHP'], a3=a)
        self.assertEqual(struct.unpack('>H', f.m.read(f.b.shared['ehp'], 2))[0], 7)


class Veterans(unittest.TestCase):
    @covers('BAL-04', missing={'BAL-04': 'в бою S36 не проверено: сценарии 21–40 появятся в M7'})
    def test_enemy_groups_get_the_bonus_of_the_scenario(self):
        def fight(scenario, side_word):
            f = Field()
            f.scenario(scenario)
            f.unit(3, 1, 30, side=side_word)
            f.m.write(0xFFE3E0, struct.pack('>H', 3))                   # side A is group 3
            f.m.write(0xFFE428, struct.pack('>H', 3))                   # and so is side B
            f.m.write(0xFFE3BE, struct.pack('>hh', 30, 20))
            f.m.write(0xFFE406, struct.pack('>hh', 40, 25))
            for label in ('VETA', 'VETB'):
                f.m.call(VETERANS()[label])
            return struct.unpack('>hh', f.m.read(0xFFE3BE, 4)) + struct.unpack('>hh', f.m.read(0xFFE406, 4))
        for n, at, df in ((1, 0, 0), (20, 0, 0), (21, 1, 0), (26, 1, 1), (31, 2, 1), (36, 3, 2), (40, 3, 2)):
            self.assertEqual(fight(n, ENEMY), (30 + at, 20 + df, 40 + at, 25 + df), n)
            self.assertEqual(fight(n, PLAYER), (30, 20, 40, 25), n)     # never the player's side


def VETERANS():
    return R.built()[0].shared['veteran_code']
