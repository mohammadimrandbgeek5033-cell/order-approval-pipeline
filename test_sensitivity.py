import unittest
from datetime import datetime, timedelta
from sensitivity import scenarios

class SensitivityTest(unittest.TestCase):
    def test_midnight_and_boundary(self):
        due = datetime(2026,1,1,23,45)
        rows = list(scenarios([(1,due,due+timedelta(hours=2),None,None)]))
        self.assertEqual(len(rows),180)
        self.assertIn((15,0,1,1),rows)  # Approval exactly at midnight.
        self.assertIn((15,45,1,0),rows)
        self.assertEqual(sum(r[3] for r in rows if r[0]==30),30)
    def test_preserve_short_window(self):
        due = datetime(2026,1,1,10,5)
        rows = list(scenarios([(1,due,due+timedelta(minutes=1),None,None)]))
        self.assertEqual(sum(r[3] for r in rows),177)
