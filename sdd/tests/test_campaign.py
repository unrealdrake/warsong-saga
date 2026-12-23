"""Specification 06: the event engine of the built ROM on a made-up battlefield, and the content that went in."""
import struct, unittest
from .req import covers
from . import rom as R
from .m68k import Machine
from .test_balance import Field, GROUPS, DEAD
from sdd.build import campaign

TURN, DEFEATED, FLAGS, FLAGS2 = 0xFFAEB2, 0xFFAEC8, 0xFFE8D4, 0xFFE8DC
CHARS, PARTY, HEROES_PTR, PARKED = 0xFF30DA, 0xFF3004, 0xFF311A, 0xFF309E
OUTCOME_QUEUE, DIALOG = 0x485E, 0xFFE8CE
DESC, QUEUED = 0xFFA000, 0xFFA800


class Battle(Field):
    def __init__(self):
        super().__init__()
        self.code = self.b.shared['campaign']['events'].code
        # the engine's task queue: remember what was asked for instead of running it
        m = self.m
        m.write(OUTCOME_QUEUE, bytes.fromhex('23c0') + struct.pack('>I', QUEUED) + bytes.fromhex('4e75'))
        m.write(QUEUED, b'\0' * 4)

    def show(self, group, char):
        self.m.write(CHARS + 4 * group, struct.pack('>HH', char, 0))

    def at(self, unit, x, y):
        self.m.write(unit + 0xB, bytes([x, y]))

    def word(self, a, v=None):
        if v is None: return struct.unpack('>H', self.m.read(a, 2))[0]
        self.m.write(a, struct.pack('>H', v & 0xFFFF))

    def check(self, kind, *p, bit=3):
        """one evaluation of a condition"""
        p = list(p) + [0] * (5 - len(p))
        self.m.write(DESC, struct.pack('>7H', campaign.CONDITIONS.index(kind), bit, *p))
        return self.m.call(self.code['COND'], a0=DESC)['d0'] & 0xFFFF

    def act(self, *ops):
        out = b''
        for name, *args in ops:
            out += struct.pack('>H', campaign.OPS.index(name)) + b''.join(struct.pack('>H', v & 0xFFFF) for v in args)
        self.m.write(DESC, out + b'\0\0')
        self.m.call(self.code['ACT'], a0=DESC)


class Conditions(unittest.TestCase):
    @covers('CAM-02')
    def test_turns_fire_once(self):
        f = Battle()
        f.word(TURN, 3)
        self.assertEqual(f.check('turn', 4), 0)
        self.assertEqual(f.check('turn', 3), 1)
        self.assertEqual(f.check('turn', 3), 0, 'the same event must not fire twice')
        self.assertEqual(f.check('turn', 3, bit=20), 1)
        self.assertEqual(f.word(FLAGS2), 1 << 4)
        self.assertEqual(f.check('turn_from', 2, bit=5), 1)
        self.assertEqual(f.check('turn_from', 4, bit=6), 0)

    @covers('CAM-02')
    def test_nothing_follows_a_defeat(self):
        f = Battle()
        f.word(TURN, 3)
        f.word(DEFEATED, 1)
        self.assertEqual(f.check('turn', 3), 0)

    @covers('CAM-02', 'CAM-03')
    def test_deaths_and_counts(self):
        f = Battle()
        f.word(TURN, 5)
        a = f.unit(8, 30, 20)
        b = f.unit(9, 30, 21)
        f.show(8, 20), f.show(9, 21)
        self.assertEqual(f.check('char_dead', 20), 0)
        self.assertEqual(f.check('turn_alive', 5, 21, bit=1), 1)
        self.assertEqual(f.check('all_dead', 0, 0), 0)
        self.assertEqual(f.check('enemies_left', 1), 0)
        f.m.write(a + 2, bytes([DEAD]))
        self.assertEqual(f.check('char_dead', 20), 1)
        self.assertEqual(f.check('enemies_left', 1, bit=4), 1)
        f.m.write(b + 2, bytes([DEAD]))
        self.assertEqual(f.check('turn_alive', 5, 21, bit=2), 0, 'a dead traitor cannot betray')
        self.assertEqual(f.check('all_dead', 6, 0, bit=5), 0, 'not before turn 6')
        self.assertEqual(f.check('all_dead', 0, 5, bit=6), 0, 'only before turn 5')
        self.assertEqual(f.check('all_dead', 0, 0, bit=7), 1)

    @covers('CAM-05')
    def test_a_fallen_hero(self):
        f = Battle()
        a = f.unit(1, 10, 1)
        f.m.write(HEROES_PTR + 4, struct.pack('>I', a))
        self.assertEqual(f.check('hero_dead', 1), 0)
        f.m.write(a + 2, bytes([4]))                                     # stone counts for Garett only
        self.assertEqual(f.check('hero_dead', 1), 0)
        f.m.write(a + 2, bytes([DEAD]))
        self.assertEqual(f.check('hero_dead', 1), 1)
        self.assertEqual(f.m.read(0xFFE8DF, 1)[0], 1, 'his group speaks the last words')

    @covers('CAM-02')
    def test_places(self):
        f = Battle()
        hero, guest, foe = f.unit(0, 10, 0), f.unit(1, 10, 30, flags=0x80), f.unit(8, 30, 20)
        f.show(0, 0), f.show(8, 20)
        f.at(hero, 1, 1), f.at(guest, 5, 5), f.at(foe, 9, 9)
        self.assertEqual(f.check('hero_in', 4, 4, 6, 6), 0, 'a guest does not count')
        self.assertEqual(f.check('hero_in', 0, 0, 2, 2, bit=4), 1)
        self.assertEqual(f.check('enemy_in', 8, 8, 10, 10, bit=5), 1)
        self.assertEqual(f.check('char_in', 20, 0, 0, 2, 2, bit=6), 0)
        self.assertEqual(f.check('char_in', 20, 9, 9, 9, 9, bit=7), 1)


class Actions(unittest.TestCase):
    @covers('CAM-02')
    def test_party_and_items(self):
        f = Battle()
        a = f.unit(1, 10, 1)
        f.m.write(HEROES_PTR + 4, struct.pack('>I', a))
        f.word(PARTY + 2 * 3, 5)
        f.act(('setclass', 3, 42), ('item', 0x0008))
        self.assertEqual(f.word(PARTY + 6), 42)
        self.assertEqual(f.word(0xFF3156), 8)
        f.act(('remove', 1))
        self.assertEqual(f.word(PARTY + 2), 0xFFFF)
        self.assertEqual(f.m.read(a + 1, 2), bytes([0x4C, DEAD]))

    @covers('CAM-02')
    def test_victory_and_defeat_are_queued(self):
        for op, routine in (('win', 0x179DA), ('lose', 0x18C8A)):
            f = Battle()
            f.act((op,))
            self.assertEqual(struct.unpack('>I', f.m.read(QUEUED, 4))[0], routine, op)
            self.assertEqual(f.word(DEFEATED), 1 if op == 'lose' else 0)

    @covers('CAM-05')
    def test_defeat_only_in_the_named_scenarios(self):
        for n, lost in ((5, True), (6, False), (33, True), (48, True)):
            f = Battle()
            f.scenario(n)
            mask = sum(1 << (k - 1) for k in (5, 33, 48))
            f.act(('losein', *[(mask >> (16 * w)) & 0xFFFF for w in range(3)]))
            self.assertEqual(f.word(DEFEATED) == 1, lost, n)

    @covers('CAM-02', 'CAM-04', 'CAM-08')
    def test_units(self):
        f = Battle()
        mine = [f.unit(0, 10, 7, hp=3), f.unit(0, 113, 0, hp=4, flags=4)]
        boss = f.unit(8, 30, 20, hp=2)
        f.show(0, 7), f.show(8, 20)
        f.act(('sethp', 20, 24))
        self.assertEqual(f.hp(boss), 24)
        f.act(('unpetrify',))
        self.assertEqual(f.m.read(mine[1] + 2, 1)[0], 0)
        self.assertEqual(f.word(0xFFE8E0), 1)
        f.act(('clear', 7))
        self.assertEqual([f.m.read(a + 2, 1)[0] & DEAD for a in mine], [DEAD, DEAD])
        self.assertEqual(f.m.read(boss + 2, 1)[0] & DEAD, 0)

    @covers('CAM-02', 'CAM-04')
    def test_extra_data_of_an_operation_is_not_encoded(self):
        f = Battle()
        events = f.b.shared['campaign']['events']
        stub = events.action([('revive', 1), ('item', 4)])
        a = struct.unpack_from('>I', f.b.rom, stub + 2)[0]        # written after the machine was loaded
        self.assertEqual(struct.unpack_from('>4H', f.b.rom, a),
                         (campaign.OPS.index('revive'), campaign.OPS.index('item'), 4, 0))

    @covers('CAM-08')
    def test_sethp_keeps_the_dialogue(self):
        f = Battle()
        f.unit(8, 30, 20)
        f.show(8, 20)
        f.m.write(DESC, struct.pack('>HIHHHH', campaign.OPS.index('dialog'), 0x123456,
                                    campaign.OPS.index('sethp'), 20, 24, 0))
        f.m.call(f.code['ACT'], a0=DESC)
        self.assertEqual(struct.unpack('>I', f.m.read(DIALOG, 4))[0], 0x123456)


class Joining(unittest.TestCase):
    """CAM-05, CAM-08: the party table after a victory"""
    def setUp(self):
        self.b, self.rom = R.built()
        self.m = Machine(self.rom)
        self.join = struct.unpack('>I', self.rom[0x1971A + 2:0x1971A + 6])[0]
        self.after_six = struct.unpack('>I', self.rom[0x19732 + 2:0x19732 + 6])[0]
        self.ally = struct.unpack('>I', self.rom[0x1493C + 2:0x1493C + 6])[0]

    def word(self, a):
        return struct.unpack('>H', self.m.read(a, 2))[0]

    def joined(self, char, cls):
        self.m.write(0xFFA000, struct.pack('>2H', char, cls & 0xFFFF))
        self.m.call(self.join, a1=0xFFA000, d1=0)
        return self.word(PARTY + 2 * char)

    @covers('CAM-08')
    def test_a_class_earned_as_an_ally_stays(self):
        change = struct.unpack('>I', self.rom[0xD422:0xD426])[0]
        base = 25                                                       # Calais joins as a Warlock
        earned = struct.unpack('>h', self.rom[change + 4 * base:change + 4 * base + 2])[0]
        self.assertGreater(earned, 0)
        self.m.write(PARTY + 4, struct.pack('>H', earned))
        self.m.write(PARTY + 10, struct.pack('>H', 3))
        self.m.call(self.after_six)
        self.assertEqual(self.word(PARTY + 4), earned)
        self.assertEqual(self.word(PARTY + 10), 21)

    @covers('CAM-05')
    def test_a_guest_is_parked_and_comes_back_with_his_class(self):
        self.m.write(PARTY + 2 * 9, struct.pack('>H', 33))
        self.assertEqual(self.joined(9, 0xFFFE), 0xFFFF)
        self.m.write(0xFFA000, struct.pack('>2H', 9, 5))                 # the scenario's ally record: class 5
        r = self.m.call(self.ally, a1=0xFFA000, a6=0xFFB000, d1=18)
        self.assertEqual(r['d5'] & 0xFFFF, 33)
        self.assertEqual(self.word(0xFFB000 + 18), 33)


class Content(unittest.TestCase):
    """what went into the ROM"""
    def setUp(self):
        self.b, self.rom = R.built()
        self.tables = self.b.shared['campaign']['tables']
        self.data = campaign.content()

    def long(self, a):
        return struct.unpack('>I', self.rom[a:a + 4])[0]

    @covers('CAM-01', missing={'CAM-01': 'прогон S1→S40 одной игрой — отдельно (sdd/tools/playthrough.py), победы в нём приближаются подменой состояния'})
    def test_forty_scenarios(self):
        self.assertEqual(len(self.data['scenarios']), 40)
        self.assertEqual(self.rom[0x7090:0x7092], b'\0\x28')
        for s in self.data['scenarios']:
            k = s['n'] - 1
            n = struct.unpack('>H', self.rom[self.tables['enemy_n'] + 2 * k:][:2])[0]
            self.assertEqual(n, len(s['enemies']), s['n'])
            a = self.long(self.tables['enemy'] + 4 * k)
            self.assertEqual(self.rom[a:a + 30 * n], campaign.records(s['enemies']), s['n'])
            self.assertLessEqual(len(s['events']), 16, s['n'])

    @covers('CAM-06')
    def test_part_two_is_filled_up_with_groups(self):
        for s in self.data['scenarios'][20:]:
            arriving = {op[1] for _, ops in s['events'] for op in ops if op[0] == 'reinf'}
            groups = self.data['reinforcements']
            enemy = len(s['enemies']) + sum(len(groups[g]) for g in arriving if groups[g][0][0] >= 15)
            enemy += sum(op[0] == 'betray' for _, ops in s['events'] for op in ops)
            self.assertLessEqual(enemy, 8, s['n'])

    @covers('CAM-07', 'RU-03', missing={'CAM-07': 'что говорящий существует на поле, линт не проверяет'})
    def test_every_line_fits_its_box(self):
        said = 0
        for s in self.data['scenarios']:
            campaign.title(s['n'], s['title']), campaign.narration(s['narration']), campaign.objective(s['objective'])
            for _, ops in s['events']:
                for op in ops:
                    if op[0] != 'dialog': continue
                    for speaker, text in op[1]:
                        self.assertTrue(speaker < 0xB0 or 0x100 <= speaker < 0x1A0 or speaker == 0x1F4, (s['n'], speaker))
                        for box in campaign.boxes(campaign.translate(text, speaker)):
                            self.assertLessEqual(len(box), 4)
                            self.assertTrue(all(len(row) <= 22 for row in box), box)
                        said += 1
        self.assertGreater(said, 400)

    @covers('MAP-01', 'MAP-02', missing={'MAP-02': 'типы местности наследуются записью тайлсета, ходы не измерялись'})
    def test_maps_and_tilesets(self):
        import base64
        a = self.long(0x8C6C)
        known = {struct.unpack('>H', self.rom[a + 18 * k:][:2])[0] for k in range(campaign.ORIGINAL_TILESETS + 18)}
        for s in self.data['scenarios']:
            k = s['n'] - 1
            blob = base64.b64decode(s['map'])
            at = self.long(self.tables['map'] + 4 * k)
            self.assertEqual(self.rom[at:at + len(blob)], blob, s['n'])
            self.assertIn(s['tileset'], known, s['n'])


if __name__ == '__main__':
    unittest.main()
