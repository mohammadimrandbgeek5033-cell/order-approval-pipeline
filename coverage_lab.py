"""Compare continuous eligibility with checks aligned to the clock hour."""
from datetime import datetime, timedelta
from pathlib import Path
import sqlite3
import csv
from pipeline import run

def audit(db, limit=20, interval=1):
    if interval not in (1, 2): raise ValueError("Choose 1 or 2 hours")
    # Approval ends eligibility immediately. A zero-length interval never opens.
    for key, start, end in db.execute(
        "SELECT id,received,approved FROM orders WHERE route='Manual' ORDER BY id"):
        due = datetime.fromisoformat(start) + timedelta(hours=limit)
        closed = datetime.fromisoformat(end)
        if due >= closed:
            continue
        check = due.replace(minute=0, second=0, microsecond=0)
        if check < due:
            check += timedelta(hours=1)
        if interval == 2 and check.hour % 2:
            check += timedelta(hours=1)
        yield key, due, closed, check, 'seen' if check < closed else 'missed'

if __name__ == '__main__':
    folder = Path(__file__).parent / 'practice'
    folder.mkdir(exist_ok=True)
    run(folder)
    db = sqlite3.connect(folder/'orders.db')
    try:
        cases = [(step,*row) for step in (1,2) for row in audit(db, interval=step)]
    finally:
        db.close()
    with (folder/'coverage.csv').open('w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['hours','id','due','approved','first_check','status'])
        writer.writerows(cases)

    for step in (1,2):
        subset = [row for row in cases if row[0]==step]
        print(step, len(subset), sum(r[-1]=='missed' for r in subset))
