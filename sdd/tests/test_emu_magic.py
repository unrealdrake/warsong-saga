"""MAG-04 and ITM-01 in the game itself."""
import os, struct, tempfile, unittest
from concurrent.futures import ProcessPoolExecutor
from .req import covers
from . import arena
from .emu import debug_build, start, SHOTS
from sdd.build import core, magic

GARETT, MAGE, TROOP = 0, 100, 117       # the Archsage has Chain Bolt (3 MP, one spot)
EVIL_AXE = 4


def save(rom, tag):
    path = os.path.join(tempfile.mkdtemp(prefix=tag + '-'), 'a.gen')
    with open(path, 'wb') as f:
        f.write(rom)
    return path


def owners():
    """{new spell: (a class that has it, its place in that class's list)}"""
    out = {}
    for cid, c in sorted(core.data('classes')['class'].items(), key=lambda kv: int(kv[0])):
        for k, sid in enumerate(c.get('spells', [])):
            if sid >= magic.N_ORIG:
                out.setdefault(sid, (int(cid), k))
    return out


def each_spell(sid):
    """Garett, as a class that has the spell, casts it (healing on himself, the rest at the enemy below).
    Returns (spell, MP paid, crashed)."""
    os.environ['RETRO_FAST'] = '1'
    cls, place = owners()[sid]
    path = save(debug_build([arena.NearEnemy(MAGE, TROOP)]), 'spell')
    h = start(path, 1, {GARETT: cls})
    h.finish_dialogs()
    p = h.group_ptr(0) & 0xFFFF
    h.r.poke(0xFF0000 + p + 6, bytes([99]))
    aim = '' if magic.category(magic.spells()[sid]['base']) == magic.HEAL else 'DOWN w30'
    h.tokens('C w60 DOWN w30 DOWN w30 C w60 ' + 'DOWN w30 ' * place + f'C w60 {aim} C w60 C w120')
    os.makedirs(os.path.join(SHOTS, 'spells'), exist_ok=True)
    crashed = False
    for k in range(40):
        h.r.run(20)
        h.protect()
        h.shot(os.path.join(SHOTS, 'spells', f'{sid}_{k:02d}.png'))
        crashed = crashed or bool(h.exception())
    return sid, 99 - h.ram()[p + 6], crashed


def cast(fixed):
    """Garett casts Chain Bolt at an enemy whose group number is marked as killed by a spell earlier.
    Returns (enemy HP, Garett's MP) after the cast; fixed=False puts the original bytes back."""
    os.environ['RETRO_FAST'] = '1'
    rom = bytearray(debug_build([arena.NearEnemy(MAGE, TROOP)]))
    if not fixed:
        rom[0x1C526:0x1C52A] = bytes.fromhex('6600005a')
        rom[0x18E:0x190] = struct.pack('>H', sum(struct.unpack(f'>{(len(rom) - 0x200) // 2}H', rom[0x200:])) & 0xFFFF)
    path = save(rom, 'cast')
    h = start(path, 1, {GARETT: MAGE})
    h.finish_dialogs()
    p = h.group_ptr(0) & 0xFFFF
    h.r.poke(0xFF0000 + p + 6, bytes([56]))            # MP
    h.r.poke(0xFFF12E + 8, bytes([1]))                 # the mark of enemy group 8
    h.tokens('C w60 DOWN w30 DOWN w30 C w60 DOWN w30 C w60 DOWN w30 C w60 C w120')
    for _ in range(20):
        h.r.run(60)
        h.protect()
    return [u['hp'] for u in h.units() if u['g'] == 8][0], h.ram()[p + 6]


def attack_stats(item):
    """(attacker AT, DF) as the battle computes them when Garett carries `item`"""
    os.environ['RETRO_FAST'] = '1'
    path = save(debug_build([arena.NearEnemy(MAGE, TROOP)]), 'item')
    h = start(path, 1, {GARETT: MAGE})
    h.finish_dialogs()
    h.r.poke(0xFF0000 + (h.group_ptr(0) & 0xFFFF) + 4, bytes([item]))
    h.tokens('C w60 DOWN w30 C w60 DOWN w30 C w60 C w60')
    h.r.run(120)
    ram = h.ram()
    return struct.unpack('>hh', ram[0xE3BE:0xE3C2])


class SpellsInGame(unittest.TestCase):
    @covers('MAG-04')
    def test_a_marked_group_still_takes_damage(self):
        with ProcessPoolExecutor(2) as ex:
            (hp, mp), (hp_orig, mp_orig) = ex.map(cast, (True, False))
        self.assertEqual((mp, mp_orig), (53, 53))        # both casts happened and were paid for
        self.assertEqual(hp_orig, 10)                    # the original game: nothing taken off
        self.assertLess(hp, 10)


class ItemsInGame(unittest.TestCase):
    @covers('ITM-01')
    def test_an_item_changes_at_and_df_in_battle(self):
        with ProcessPoolExecutor(2) as ex:
            bare, axe = ex.map(attack_stats, (0, EVIL_AXE))
        self.assertEqual((axe[0] - bare[0], axe[1] - bare[1]), (9, -8))

class EveryNewSpell(unittest.TestCase):
    @covers('MAG-01')
    def test_every_new_spell_can_be_cast(self):
        spells = magic.spells()
        self.assertEqual(set(owners()), set(spells))                    # every new spell belongs to somebody
        with ProcessPoolExecutor(max_workers=min(4, os.cpu_count() or 1)) as ex:
            results = list(ex.map(each_spell, sorted(spells)))
        self.assertEqual([r for r in results if r[1:] != (spells[r[0]]['mp'], False)], [])
