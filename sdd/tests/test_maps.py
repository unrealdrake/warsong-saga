"""Specification 07 and CAM-09: the maps as the built ROM holds them."""
import struct, unittest
from collections import deque
from .req import covers
from . import rom as R
from sdd.build import campaign, classes


def u16(rom, a): return struct.unpack('>H', rom[a:a + 2])[0]
def u32(rom, a): return struct.unpack('>I', rom[a:a + 4])[0]


class Map:
    """map and terrain of scenario n (1..40), read from the ROM"""
    def __init__(self, n):
        b, rom = R.built()
        self.rom = rom
        tables = b.shared['campaign']['tables']
        p = u32(rom, tables['map'] + 4 * (n - 1))
        order, self.w, self.h = struct.unpack('>3H', rom[p:p + 6])
        p += 6
        cells = []
        while len(cells) < self.w * self.h:
            v = rom[p]; p += 1
            if v == 0xFE:
                cells += [rom[p + 1]] * rom[p]; p += 2
            else:
                cells.append(v)
        if order != 1:                                  # stored by columns
            cells = [cells[x * self.h + y] for y in range(self.h) for x in range(self.w)]
        tid = u16(rom, tables['tileset'] + 2 * (n - 1))
        entry = u32(rom, 0x8C6C)
        while u16(rom, entry) != tid: entry += 18
        kinds = u32(rom, entry + 10)
        self.terrain = [rom[kinds + (v & 0x7F)] for v in cells]
        self.classes = u32(rom, 0xB620)

    def passable(self, cls, x, y):
        if not (0 <= x < self.w and 0 <= y < self.h): return False
        t = self.terrain[y * self.w + x]
        return struct.unpack('>h', self.rom[self.classes + 128 * cls + 0x28 + 2 * t:][:2])[0] > 0

    def reachable(self, cls, start):
        seen, queue = {start}, deque([start])
        while queue:
            x, y = queue.popleft()
            for q in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                if q not in seen and self.passable(cls, *q):
                    seen.add(q); queue.append(q)
        return seen


def groups(scenario):
    data = campaign.content()
    yield from scenario['enemies']
    yield from scenario['allies']
    for _, ops in scenario['events']:
        for op in ops:
            if op[0] == 'reinf': yield from data['reinforcements'][op[1]]


class Maps(unittest.TestCase):
    @covers('MAP-03', missing={'MAP-03': 'целость мостов, рек и стен не проверяется (карты взяты одобренные)'})
    def test_goals_are_reachable_and_groups_have_room(self):
        bad = []
        for s in campaign.content()['scenarios']:
            m = Map(s['n'])
            for r in groups(s):
                cls, x, y, n, merc = r[1], r[4], r[5], r[6], r[7]    # char, class, level, item, x, y, troops, their class
                if not m.passable(cls, x, y): bad.append((s['n'], 'commander cannot stand', r[0], x, y))
                room = sum(m.passable(merc, x + dx, y + dy) for dx in range(-3, 4) for dy in range(-3, 4)
                           if 0 < abs(dx) + abs(dy) <= 3)
                if room < n: bad.append((s['n'], 'no room for the troops', r[0], room, n))
            # goals a hero must walk to: from the first deployment tile, on foot (the Fighter)
            foot = m.reachable(1, tuple(s['deploy'][0]))
            for (kind, _, *p), ops in s['events']:
                if campaign.CONDITIONS[kind] != 'hero_in' or not any(op[0] == 'win' for op in ops): continue
                area = {(x, y) for x in range(p[0], p[2] + 1) for y in range(p[1], p[3] + 1)}
                if not area & foot: bad.append((s['n'], 'goal area not reachable on foot', p[:4]))
        self.assertEqual(bad, [])

    @covers('MAP-04', missing={'MAP-04': 'в эмуляторе ходы на островах не проверялись'})
    def test_sky_scenarios(self):
        for n in (17, 35):
            s = campaign.content()['scenarios'][n - 1]
            m = Map(n)
            foot = m.reachable(1, tuple(s['deploy'][0]))
            flyer = m.reachable(23, tuple(s['deploy'][0]))           # a dragon rider
            self.assertGreater(len(flyer), len(foot), n)
            self.assertGreater(len(flyer), m.w * m.h * 9 // 10, n)

    @covers('MAP-05', missing={'MAP-05': 'видимость зоны хода на экране не проверялась'})
    def test_the_grey_palette_line_stays_dark(self):
        import base64, json, os
        from sdd.build import core
        with open(os.path.join(core.ROOT, 'sdd', 'assets', 'tilesets.json')) as f:
            palettes = json.load(f)['palettes']
        for tid, blob in palettes.items():
            grey = struct.unpack('>16H', base64.b64decode(blob)[0x60:0x80])
            self.assertTrue(all(max((v >> 1) & 7, (v >> 5) & 7, (v >> 9) & 7) <= 3 for v in grey[1:]), tid)


class Image(unittest.TestCase):
    @covers('CAM-09')
    def test_size_checksum_and_save_memory(self):
        _, rom = R.built()
        self.assertLessEqual(len(rom), 0x200000)
        self.assertEqual(u16(rom, 0x18E), sum(struct.unpack(f'>{(len(rom) - 0x200) // 2}H', rom[0x200:])) & 0xFFFF)
        self.assertEqual(rom[0x1B0:0x1B2], b'RA')
        self.assertEqual(u32(rom, 0x1B4), 0x200001)


if __name__ == '__main__':
    unittest.main()
