"""Replay a supervisor's shift using a historical CSV. All times use one clock."""
import csv
from datetime import datetime
import sqlite3

def queue(db, cutoff, review=18, escalate=24):
    """Return pending manual orders, oldest first. Both limits are in hours."""
    if not 0 <= review < escalate <= 48:
        raise ValueError("Choose 0 <= review < escalate <= 48.")

    # Bind values by name. This keeps user input separate from the SQL syntax.
    params = {"at": cutoff.isoformat(" "), "review": review, "urgent": escalate}
    # Reconstruct the queue as it looked at the cutoff. Approval exactly at
    # cutoff counts as done. Future arrivals must never appear in the queue.
    return db.execute("""
        WITH pending AS (
            SELECT id, (unixepoch(:at)-unixepoch(received))/3600.0 AS hours
            FROM orders
            WHERE route='Manual' AND received<=:at AND approved>:at
        )
        SELECT id, hours,
               CASE WHEN hours>=:urgent THEN 'Escalate' ELSE 'Review' END
        FROM pending WHERE hours>=:review
        ORDER BY hours DESC, id
    """, params).fetchall()

def export(folder, cutoff, review=18, escalate=24):
    # Read-only mode prevents a typo from silently creating an empty database.
    uri = (folder/'orders.db').resolve().as_uri()+'?mode=ro'
    db = sqlite3.connect(uri, uri=True)
    try:
        rows = queue(db, cutoff, review, escalate)
    finally:
        db.close()

    # Classify using full precision. Only round for display in the report.
    with (folder/'handover.csv').open('w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['order_id','waiting_hours','action'])
        for key, hours, action in rows:
            writer.writerow([key, round(hours, 2), action])
    return rows

if __name__ == '__main__':
    from pathlib import Path
    from pipeline import run
    folder = Path(__file__).parent
    run(folder)
    print(export(folder, datetime(2026,1,15,12)))
