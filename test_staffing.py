import sqlite3
import unittest
from datetime import datetime
from staffing import demand

class StaffingTest(unittest.TestCase):
    def test_repeat_and_approval(self):
        db = sqlite3.connect(':memory:')
        self.addCleanup(db.close)
        db.execute('create table orders(id,route,received,approved)')
        db.execute("insert into orders values(1,'Manual','2026-01-01 12:00:00','2026-01-02 13:00:00')")
        checks, totals = demand(db, datetime(2026,1,2,8),6)
        self.assertEqual([row[1:] for row in checks], [(0,1)]*4+[(1,1),(0,0)])
        self.assertEqual(totals, {24:{1},20:{1}})
