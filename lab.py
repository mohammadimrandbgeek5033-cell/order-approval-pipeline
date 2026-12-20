"""Run a repeatable shift simulation. No internet, account or Oracle required."""
import argparse
from datetime import datetime
from pathlib import Path
from handover import export
from pipeline import run

def main():
    # 1. Command-line options let us test a policy without editing source data.
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--review', type=int, default=18, help='hours before review')
    parser.add_argument('--escalate', type=int, default=24, help='hours before supervisor action')
    parser.add_argument('--at', type=datetime.fromisoformat, default='2026-01-15T12:00')
    args = parser.parse_args()
    if args.at.tzinfo or args.at.microsecond:
        parser.error('Use local time to the second, e.g. 2026-01-15T12:00')
    if not 0 <= args.review < args.escalate <= 48:
        parser.error('Choose 0 <= review < escalate <= 48.')

    # 2. Keep learner files separate from the Oracle drill and source code.
    folder = Path(__file__).resolve().parent / 'practice'
    folder.mkdir(exist_ok=True)
    metrics = run(folder)
    print('Accepted orders:', sum(row[1] for row in metrics))

    # 3. Replay two policies on identical inputs. The first is our baseline.
    baseline = export(folder, args.at)
    (folder/'handover.csv').replace(folder/'baseline.csv')
    trial = export(folder, args.at, args.review, args.escalate)

    # 4. A dictionary lets us look up each order's previous action by ID.
    old = {key: action for key, _, action in baseline}
    new = {key: action for key, _, action in trial}
    print('Order | Wait (h) | Baseline -> Trial')
    # Include orders removed from the queue when review is set later.
    for key, hours, _ in trial + [r for r in baseline if r[0] not in new]:
        print(f"{key:5} | {hours:8.2f} | {old.get(key,'Wait')} -> {new.get(key,'Wait')}")
    print('Supervisor escalations:', list(old.values()).count('Escalate'),
          '->', list(new.values()).count('Escalate'))
    print('Reports:', folder)

if __name__ == '__main__':
    main()
