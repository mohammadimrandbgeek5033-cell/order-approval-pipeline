import unittest, tempfile
from pathlib import Path
from pipeline import run, validate

class TestPipeline(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)

    def test_repeat_and_restore(self):
        rows = run(self.root)
        self.assertEqual(rows,run(self.root))
        self.assertEqual(sum(r[1] for r in rows),600)
        self.assertEqual(len((self.root/'rejects.csv').read_text().splitlines()),8)

    def test_threshold(self):
        (self.root/'orders.csv').write_text('id,route,received,approved,shipped\n'+''.join(
            f'{i},Manual,2026-01-01 00:00:00,2026-01-01 01:00:00,2026-01-03 00:00:0{i}\n' for i in range(2)))
        self.assertEqual(run(self.root)[0][-1],1)

    def test_invalid(self):
        self.assertEqual(validate([['1','Digital','bad','bad','bad']])[0],[])

    def test_policy_replay(self):
        from compare import compare
        self.assertEqual(compare(self.root), [(36,290,64),(24,290,37),(16,290,0),(12,290,0)])
