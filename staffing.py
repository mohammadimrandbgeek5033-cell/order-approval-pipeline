"""Compare staffing demand at hourly snapshots of a simulated shift."""
import csv
import sqlite3
from datetime import datetime, timedelta
from pathlib import Path
from handover import queue
from pipeline import run

def demand(db, start, hours=9):
    # A supervisor may see one case at several checks. Count that ID only once
    # per policy for shift totals, but keep it in each hourly workload count.
    totals = {24: set(), 20: set()}
    snapshots = []
    for offset in range(hours):
        at = start + timedelta(hours=offset)
        counts = []
        for limit, seen in totals.items():
            active = {key for key, _, action in queue(db, at, 18, limit)
                      if action == 'Escalate'}
            seen.update(active)
            counts.append(len(active))
        snapshots.append((at, *counts))
    return snapshots, totals

if __name__ == '__main__':
    folder = Path(__file__).parent / 'practice'
    folder.mkdir(exist_ok=True)
    run(folder)
    db = sqlite3.connect(folder/'orders.db')
    try:
        checks, unique = demand(db, datetime(2026,1,15,8))
    finally:
        db.close()
    with (folder/'staffing.csv').open('w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['snapshot','baseline_24h','trial_20h'])
        writer.writerows(checks)
    for i, (limit, ids) in enumerate(unique.items(), 1):
        peak = max(checks, key=lambda row: row[i])
        print(f'{limit}h: {len(ids)} distinct cases, peak {peak[i]} at {peak[0]:%H:%M}')
