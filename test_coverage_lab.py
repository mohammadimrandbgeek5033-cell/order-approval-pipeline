import sqlite3
import unittest
from coverage_lab import audit

class CoverageTest(unittest.TestCase):
    def test_check_boundaries(self):
        db = sqlite3.connect(':memory:')
        self.addCleanup(db.close)
        db.execute('create table orders(id,route,received,approved)')
        # Due 11:10, closed at 12:00 is missed. Due exactly at 11 is seen.
        for key, minute, end in [(1,'10','12:00'),(2,'00','11:01'),(3,'10','11:10')]:
            db.execute("insert into orders values(?,'Manual',?,?)",
                       (key,'2026-01-01 15:'+minute+':00','2026-01-02 '+end+':00'))
        self.assertEqual([(r[0],r[-1]) for r in audit(db)],[(1,'missed'),(2,'seen')])
        self.assertEqual([r[-1] for r in audit(db, interval=2)], ['missed','missed'])
