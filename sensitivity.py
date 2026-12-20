"""Measure hourly monitoring sensitivity without changing any source records."""
import csv
from datetime import timedelta
from pathlib import Path
import sqlite3
from coverage_lab import audit
from pipeline import run

def scenarios(cases):
    # Keep every eligible order. Cap the time remaining before approval
    # to simulate a faster team. Repeat for every possible minute offset.
    for cap in (60, 30, 15):
        for offset in range(60):
            missed = 0
            for _, due, approved, _, _ in cases:
                end = min(approved, due + timedelta(minutes=cap))
                check = due.replace(minute=offset, second=0, microsecond=0)
                if check < due:
                    check += timedelta(hours=1)
                # Once approved, the order disappears from the supervisor queue.
                missed += check >= end
            yield cap, offset, len(cases), missed

if __name__ == '__main__':
    folder = Path(__file__).parent / 'practice'
    folder.mkdir(exist_ok=True)
    run(folder)
    db = sqlite3.connect(folder/'orders.db')
    try:
        cases = list(audit(db))
    finally:
        db.close()
    with (folder/'sensitivity.csv').open('w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['cap_minutes','check_minute','eligible','missed'])
        writer.writerows(scenarios(cases))
    for cap in (60, 30, 15):
        counts = [n for c, _, _, n in scenarios(cases) if c == cap]
        print(cap, len(cases), counts[0], min(counts), max(counts))
