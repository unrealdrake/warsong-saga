"""CLS-11, CLS-12: one battle per new class in the emulator.

Test-only patches: enemy group 0 of scenario 1 gets the class under test (the game takes an enemy's class from
the character table, so the class is read from the placement record instead), its troops get a new mercenary
class, and it starts right below Garett, who gets another new class.
    python -m sdd.tests.arena CLASS HERO_CLASS MERC [shots_dir]
"""
import os, sys, json, struct, tempfile
from .emu import debug_build, start
from sdd.build import campaign

GARETT_SLOT = tuple(campaign.content()['scenarios'][0]['deploy'][1])      # Garett takes the second place (Calais the first)


class NearEnemy:
    def __init__(self, cls, merc, at=(GARETT_SLOT[0], GARETT_SLOT[1] + 1)):
        self.cls, self.merc, self.at = cls, merc, at

    def apply(self, b):
        a = enemy_record(b)                             # 15 words: char, class, level, item, x, y, count, 8 x troop class
        struct.pack_into('>H', b.rom, a + 2, self.cls)
        struct.pack_into('>HH', b.rom, a + 8, *self.at)
        struct.pack_into('>H8H', b.rom, a + 12, 6, *[self.merc] * 8)


def enemy_record(b):
    """the first enemy group of scenario 1 in the campaign's tables"""
    table = b.shared['campaign']['tables']['enemy']
    return int.from_bytes(b.rom[table:table + 4], 'big')


def in_combat(path):
    """the combat screen: navy portrait panels along the bottom (the map has its status bar lower); the
    Revenant's storm darkens them"""
    from PIL import Image
    im = Image.open(path).convert('RGB')
    return all(im.getpixel(p) in ((0, 0, 96), (0, 0, 32)) for p in ((60, 135), (150, 135), (260, 135), (100, 215), (220, 215)))


def run(cls, hero_cls, merc, shots=None, aim='DOWN', at=(GARETT_SLOT[0], GARETT_SLOT[1] + 1)):
    """returns {'ok', 'turn', 'combat_frames', 'units'}; ok = a battle was shown and ended, no exception.
    aim: DOWN = Garett attacks the enemy commander, RIGHT = one of his mercenary troops."""
    d = tempfile.mkdtemp(prefix='arena-')
    path = os.path.join(d, 'a.gen')
    with open(path, 'wb') as f:
        f.write(debug_build([NearEnemy(cls, merc, at)]))
    shots = shots or d
    os.makedirs(shots, exist_ok=True)
    h = start(path, 1, {0: hero_cls})
    h.finish_dialogs()
    before = h.units()
    h.tokens(f'C w60 DOWN w30 C w60 {aim} w30 C w60 C w60')       # Garett: attack, towards aim
    combat, n, exc, seen = 0, 0, False, 0
    for _ in range(200):
        h.r.run(30)
        h.protect()
        n += 1
        name = os.path.join(shots, f'{cls}_{n:03d}.png')
        h.shot(name)
        if in_combat(name): combat += 1; seen = n
        if h.exception(): exc = True; break
        if h.in_dialog(): h.r.run(4, 'C'); h.r.run(20)
        if combat and n - seen > 8: break
    enemy = [u for u in before if u['g'] == 8]
    after = h.units()
    return dict(ok=not exc and combat > 3 and n - seen > 8, exc=exc, combat_frames=combat,
                losses=sum(u['hp'] for u in before) - sum(u['hp'] for u in after),
                enemy_class=enemy[0]['cls'] if enemy else None,
                hero_class=[u['cls'] for u in before if u['g'] == 0][0])


if __name__ == '__main__':
    a = sys.argv[1:]
    print(json.dumps(run(int(a[0]), int(a[1]), int(a[2]), a[3] if len(a) > 3 else None)))
