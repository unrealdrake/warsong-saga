"""Specification 01 against the built ROM."""
import json, os, struct, unittest
from .req import covers
from . import rom as R
from sdd.build import russian
from sdd.build import core, classes as C

ORACLE = json.load(open(os.path.join(os.path.dirname(__file__), 'oracle.json')))


def effective(cid):
    return {k: R.class_field(cid, off) for k, off in C.FIELDS.items()}


def change_pairs():
    a = R.u32(0xD422)
    return [(p, c) for p in range(1, C.N) for c in (R.s16(a + 4 * p), R.s16(a + 4 * p + 2)) if 0 < c < C.N and c != p and p != 127]


class Classes(unittest.TestCase):
    @covers('CLS-01', 'CLS-02', 'CLS-03', 'CLS-09', 'MAG-05', 'BAL-09')
    def test_records_hold_the_data(self):
        for cid, c in C.new_classes().items():
            eff = effective(cid)
            for k in C.FIELDS:
                if k in c: self.assertEqual(eff[k], c[k], (cid, k))
            if 'spells' in c:
                self.assertEqual([R.class_field(cid, C.SPELLS + 2 * i) for i in range(4)], c['spells'], cid)
        self.assertGreater(effective(63)['at'], effective(60)['at'])
        self.assertGreater(effective(63)['df'], effective(60)['df'])
        self.assertEqual((effective(86)['df'], effective(60)['mp']), (34, 24))
        self.assertEqual((effective(110)['at'], effective(110)['df']), (31, 22))

    @covers('CLS-04', missing={'CLS-04': 'выбор класса у King 10 ур. в эмуляторе не проверен'})
    def test_change_table(self):
        d = core.data('class_change')['change']
        a = R.u32(0xD422)
        for c, row in d.items():
            self.assertEqual([R.s16(a + 4 * int(c)), R.s16(a + 4 * int(c) + 2)], row, c)

    @covers('CLS-05')
    def test_a_class_change_never_lowers(self):
        for p, c in change_pairs():
            for k in ('at', 'df', 'mv', 'mp', 'cmd', 'cmd_at', 'cmd_df'):
                self.assertGreaterEqual(effective(c)[k], effective(p)[k], f'{p} -> {c}: {k}')

    @covers('CLS-06')
    def test_tier3_auras_grow(self):
        for p, c in change_pairs():
            if 91 <= c <= 103:
                for k in ('cmd_at', 'cmd_df'):
                    self.assertGreaterEqual(effective(c)[k], min(11, effective(p)[k] + 3), f'{p} -> {c}: {k}')

    @covers('CLS-08')
    def test_the_last_tier_is_clearly_stronger(self):
        best = {}
        for p, c in change_pairs():
            if 91 <= c <= 103:
                for k in ('at', 'df'):
                    best[c, k] = max(best.get((c, k), 0), effective(p)[k])
        for (c, k), v in best.items():
            self.assertGreaterEqual(effective(c)[k], v + 2, f'{c} {k}')

    @covers('CLS-10')
    def test_hire_lists(self):
        a = R.u32(0x13D8E)
        for c, lst in core.data('hire')['hire'].items():
            menu = [R.s16(a + 32 * int(c) + 2 * i) for i in range(8)]
            self.assertEqual([x for x in menu if x != -1], lst)
            self.assertLessEqual(len(lst), 3)
            self.assertNotIn(73, lst)                                    # Royal Soldier

    @covers('CLS-01', 'CLS-04', 'CLS-10')
    def test_tables_equal_the_approved_build(self):
        for name, site, size in (('class_records', 0xB620, 128), ('class_change', 0xD422, 4), ('hire', 0x13D8E, 32)):
            a = R.u32(site)
            got = R.built()[1][a:a + 128 * size]
            want = bytes.fromhex(ORACLE[name])
            diff = [i for i in range(128) if got[size * i:size * (i + 1)] != want[size * i:size * (i + 1)]]
            self.assertEqual(diff, [], f'{name}: rows differ from the approved build')

    @covers('CLS-13')
    def test_character_names(self):
        for c, name in core.data('characters')['name'].items():
            a = 0x2B33A + 16 * int(c)
            self.assertEqual(R.built()[1][a:a + 15], russian.encode(russian.names()[name].ljust(15)), name)
