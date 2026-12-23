"""Specification 08 against the built ROM: the approved pixels arrive unchanged."""
import unittest
from .req import covers
from . import rom as R
from sdd.build import art, characters

SIX_POSES = {91, 93, 95, 96, 97, 98, 99, 102, 103, 105, 106, 107, 108, 109, 110, 111, 112}
BIG3 = {92, 94, 100, 101, 115, 118, 121, 123, 124}
SMALL = {113, 114, 116, 117, 119, 120, 122}


def sprite(cid):
    return R.resource(R.u16(R.u32(0xB7DA) + 2 * cid))


class Art(unittest.TestCase):
    @covers('ART-01')
    def test_frames_arrive_pixel_for_pixel(self):
        for cid, u in art.assets().items():
            t = sprite(cid)
            walk = art.tiles(u['walk'][0]) + art.tiles(u['walk'][1])
            self.assertEqual(t[:len(walk)], walk, cid)
            self.assertEqual(t[8 * 32:10 * 32], art.tiles(u['proj']) if cid != art.GIANT else t[8 * 32:10 * 32], cid)
            if cid != art.GIANT:
                self.assertEqual(t[10 * 32:], b''.join(art.tiles(f) for f in u['battle']), cid)

    @covers('ART-02', 'CMB-12', 'CMB-16',
            missing={'CMB-12': 'вид атаки и смерти гиганта проверен по снимкам эмулятора'})
    def test_sizes(self):
        self.assertEqual(len(sprite(art.GIANT)) // 32, 178)         # map frames, shot and the 48x80 body
        for cid in art.assets():
            if cid == art.GIANT: continue
            n = len(sprite(cid)) // 32
            want = 64 if cid in SIX_POSES else 37 if cid in BIG3 else 22 if cid in SMALL else None
            self.assertEqual(n, want, cid)
        self.assertEqual(SIX_POSES | BIG3 | SMALL | {104}, set(range(91, 125)))

    @covers('CLS-14')
    def test_portraits(self):
        for c, (tiles, palette) in characters.approved_portraits().items():
            a = 0x2AC8C + 6 * c
            self.assertEqual(R.resource(R.u16(a)), tiles, c)
            pa = R.u32(a + 2)
            self.assertEqual(R.built()[1][pa:pa + 32], palette, c)
        self.assertEqual(R.built()[1][0x2AC8C + 6 * 29:0x2AC8C + 6 * 30], R.built()[0].orig[0x2AC8C + 6 * 60:0x2AC8C + 6 * 61])
