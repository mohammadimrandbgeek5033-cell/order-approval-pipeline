import sqlite3
import unittest
from datetime import datetime
from handover import queue

class HandoverTest(unittest.TestCase):
    def test_boundaries_and_exclusions(self):
        db = sqlite3.connect(':memory:')
        self.addCleanup(db.close)
        db.execute('create table orders(id, route, received, approved)')
        at = datetime(2026,1,2)
        for i, hour in enumerate([0,6,7,1,2]):
            db.execute('insert into orders values(?,?,?,?)',
                (i, 'Digital' if i==3 else 'Manual',
                 f'2026-01-01 {hour:02}:00:00',
                 '2026-01-02 00:00:00' if i==4 else '2026-01-02 01:00:00'))
        self.assertEqual(queue(db, at), [(0,24,'Escalate'),(1,18,'Review')])
