"""Specification 10: traceability and line endings."""
import glob, os, unittest
from .req import ROOT, covers
from sdd import report


class Quality(unittest.TestCase):
    @covers('NFR-05')
    def test_every_requirement_has_one_id(self):
        ids = [rid for _, rid, _ in report.requirements()]
        self.assertGreater(len(ids), 80)
        self.assertEqual(len(ids), len(set(ids)))

    @covers('NFR-06')
    def test_new_files_end_their_lines_with_lf(self):
        files = [p for e in ('py', 'md', 'toml', 'json') for p in glob.glob(os.path.join(ROOT, 'sdd', '**', '*.' + e), recursive=True)]
        self.assertGreater(len(files), 30)
        self.assertEqual([p for p in files if b'\r\n' in open(p, 'rb').read()], [])


if __name__ == '__main__':
    unittest.main()
