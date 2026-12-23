"""Specification 04 in the game itself: a battle of Garett against an enemy commander, chances forced."""
import os, struct, unittest
from unittest import mock
from concurrent.futures import ProcessPoolExecutor
from .req import covers
from .arena import NearEnemy
from .emu import debug_build, start, SHOTS
from .test_emu_magic import save
from sdd.build import combat

POPUP_WORD, POPUP_FRAMES, SOUND_LAST, EFFECT, FLASH_ON = 0x0E20, 0x0E28, 0x0E94, 0x0E70, 0x0E86


def battle(job):
    """(tag, chances in permille, Garett's class, the enemy's class) -> what was seen"""
    tag, chances, hero, enemy = job
    os.environ.pop('RETRO_FAST', None)                  # screens must be drawn
    d = combat.rules()
    d['chance'].update({k: [v, 0] for k, v in chances.items()})
    with mock.patch.object(combat, 'rules', lambda: d):
        path = save(debug_build([NearEnemy(enemy, 117)]), tag)
    h = start(path, 1, {0: hero})
    h.finish_dialogs()
    h.tokens('C w60 DOWN w30 C w60 DOWN w30 C w60 C w4')
    words, sounds, kinds, flash, shown, spawns, last = set(), set(), set(), False, 0, 0, 0
    word = lambda a: struct.unpack('>H', h.ram()[a:a + 2])[0]
    os.makedirs(os.path.join(SHOTS, 'combat'), exist_ok=True)
    for i in range(1500):
        h.r.run(2)
        h.protect()
        on = word(POPUP_FRAMES)
        if on:
            words.add(word(POPUP_WORD))
            shown += 1
            if shown % 12 == 6 and shown < 80:
                h.shot(os.path.join(SHOTS, 'combat', f'{tag}_{shown:02d}.png'))
        spawns += bool(on) and not last
        last = on
        sounds.add(word(SOUND_LAST))
        if word(EFFECT):
            kinds.add(word(EFFECT) - 1)
        flash = flash or bool(word(FLASH_ON))
        if h.exception():
            break
        if h.in_dialog():
            h.r.run(4, 'C')
    return dict(words=words, sounds=sounds, kinds=kinds, flash=flash, spawns=spawns, crashed=bool(h.exception()))


NOTHING = dict(critical=0, deadly=0, magic=0)
JOBS = {'critical': ('critical', dict(NOTHING, critical=1000), 100, 93),
        'deadly': ('deadly', dict(NOTHING, deadly=1000), 100, 93),
        'fire': ('fire', dict(NOTHING, magic=1000), 58, 1),           # class 58's first spell is fire; a Fighter has none
        'king': ('king', NOTHING, 92, 93),                            # no chance at all: the High King still strikes
        'quiet': ('quiet', NOTHING, 93, 93)}


class Battles(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with ProcessPoolExecutor(4) as ex:
            cls.seen = dict(zip(JOBS, ex.map(battle, JOBS.values())))

    def check(self, name, word, sound):
        r = self.seen[name]
        self.assertFalse(r['crashed'])
        self.assertEqual(r['words'], {word})
        self.assertIn(sound, r['sounds'])

    @covers('CMB-01', 'CMB-04', 'CMB-05', missing={'CMB-04': 'лимит спрайтов на строку проверен только построением: '
                                                             'не больше 4 букв в спрайте'})
    def test_critical_and_deadly(self):
        self.check('critical', combat.W_CRIT, 0x3B)
        self.check('deadly', combat.W_DEADLY, 0x23)
        self.assertTrue(self.seen['critical']['flash'])
        self.assertTrue(self.seen['deadly']['flash'])

    @covers('CMB-03')
    def test_magic_strike_once_a_battle(self):
        r = self.seen['fire']
        self.assertEqual(r['words'], {combat.W_MAGIC})
        self.assertEqual(r['kinds'], {combat.KINDS.index('fire')})
        self.assertEqual(r['spawns'], 1)

    @covers('CMB-08')
    def test_the_high_king_always_strikes(self):
        r = self.seen['king']
        self.assertEqual((r['words'], r['kinds'], r['spawns']), ({combat.W_MAGIC}, {combat.KINDS.index('bolt')}, 1))
        self.assertNotIn(0x39, r['sounds'])                           # lightning: thunder only

    @covers('CMB-01')
    def test_nothing_without_chance(self):
        r = self.seen['quiet']
        self.assertEqual((r['words'], r['kinds'], r['flash'], r['crashed']), (set(), set(), False, False))


# state words of the combat objects: the Star Ranger's tongues of fire, a caster (bolts, beam, the giant's
# storm), the pose script, the giant's own frame routine
FLAME, CASTER, SCRIPT = 0x2442, 0x24FE, 0x24F8
ATTACKS = {94: FLAME, 100: CASTER, 101: CASTER, 104: CASTER, 91: SCRIPT, 110: SCRIPT}


def attack(cls):
    """the enemy commander of class cls fights a melee hero; -> the state words seen on combat objects"""
    os.environ['RETRO_FAST'] = '1'
    d = combat.rules()
    d['chance'].update({k: [0, 0] for k in NOTHING})
    with mock.patch.object(combat, 'rules', lambda: d):
        path = save(debug_build([NearEnemy(cls, 117)]), f'atk{cls}')
    h = start(path, 1, {0: 1})
    h.finish_dialogs()
    h.tokens('C w60 DOWN w30 C w60 DOWN w30 C w60 C w4')
    states = set()
    for _ in range(900):
        h.r.run(2)
        h.protect()
        ram = h.ram()
        for k in range(100):
            states.add(struct.unpack('>H', ram[0x9D12 + 0x4A * k:0x9D12 + 0x4A * k + 2])[0])
        if h.exception() or ATTACKS[cls] in states:
            break
    for _ in range(300):
        h.r.run(2)
        h.protect()
    return cls, ATTACKS[cls] in states, bool(h.exception())


class Attacks(unittest.TestCase):
    @covers('CMB-09', 'CMB-10', 'CMB-11', 'CMB-12', 'CMB-13',
            missing={c: 'тест видит только, что атака запущена без зависания; вид проверен по снимкам эмулятора'
                     for c in ('CMB-09', 'CMB-10', 'CMB-11', 'CMB-12', 'CMB-13')})
    def test_every_bespoke_attack_runs(self):
        with ProcessPoolExecutor(4) as ex:
            for cls, seen, crashed in ex.map(attack, ATTACKS):
                self.assertEqual((seen, crashed), (True, False), cls)
