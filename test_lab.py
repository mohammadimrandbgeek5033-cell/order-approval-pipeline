from datetime import datetime
from pathlib import Path
import tempfile
import unittest
from handover import export
from pipeline import run

class PolicyTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.folder = Path(temp.name)
        run(self.folder)
        self.at = datetime(2026,1,15,12)

    def test_trial(self):
        # Order 122 has waited 19h59m, so it stays below the 20h limit.
        rows = export(self.folder, self.at, 18, 20)
        self.assertEqual([(i,a) for i,_,a in rows],
                         [(37,'Escalate'),(81,'Escalate'),(122,'Review')])

    def test_policy_order(self):
        with self.assertRaises(ValueError):
            export(self.folder, self.at, 24, 18)

    def test_before_arrivals(self):
        self.assertEqual(export(self.folder, datetime(2025,12,31),0,20), [])
