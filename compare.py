"""Replay identical orders under different approval policies."""
from pathlib import Path
from tempfile import TemporaryDirectory
from datetime import datetime, timedelta
import csv
from pipeline import run

def compare(folder):
    run(folder)
    with (folder/'orders.csv').open(newline='') as source:
        header, *rows = csv.reader(source)
    results = []
    for cap in [36,24,16,12]:
        with TemporaryDirectory() as temp:
            path = Path(temp)
            with (path/'orders.csv').open('w',newline='') as f:
                out = csv.writer(f)
                out.writerow(header)
                for key, route, start, approved, shipped in rows:
                    if route == 'Manual':
                        a,b,c = map(datetime.fromisoformat,[start,approved,shipped])
                        # Move shipping earlier by the same amount to hold fulfilment time fixed.
                        shift = max(timedelta(), b-a-timedelta(hours=cap))
                        approved, shipped = b-shift, c-shift
                    out.writerow([key,route,start,approved,shipped])
            manual = next(row for row in run(path) if row[0]=='Manual')
            results.append((cap,manual[1],manual[-1]))
    return results

if __name__ == '__main__':
    print('Approval cap (hours), manual orders, late shipments')
    for row in compare(Path(__file__).parent):
        print(*row)
