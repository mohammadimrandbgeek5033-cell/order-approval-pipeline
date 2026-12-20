# Order review | Approval and shipping delays

Which stage should an operations team investigate before digitising approvals? This independent simulation connects Python ingestion, SQL analysis and SQLite recovery practice. The optional Oracle RMAN recovery drill uses the same simulated orders. See [the case study](PORTFOLIO.md) and [the beginner walkthrough](START-HERE.md).

## Dashboard preview | Simulated orders

| Approval route | Orders | Mean approval | Mean fulfilment | Shipped after 48 h |
|---|---:|---:|---:|---:|
| Manual | 290 | 19.9 h | 18.3 h | 64 (22.1%) |
| Digital | 310 | 6.4 h | 18.4 h | 0 (0%) |

The generator caps digital orders at 44 hours. To separate that assumption from the policy decision, the [case study](PORTFOLIO.md) replays the same 290 manual orders under four approval deadlines.

## Run locally

Use Python 3.12 with SQLite 3.38 or newer. No packages required. Open this directory in VS Code and run in the terminal:

    python pipeline.py
    python -m unittest -v

Open dashboard.html in a browser. Use a disposable folder. Each run replaces the local demo database contents, backup and reports.

## Data flow

- pipeline.py generates orders.csv if missing (seed 42). Each row contains an ID, route and three timestamps in the same time zone.
- Validation keeps the first valid order per ID. rejects.csv records input line numbers and reasons. A transaction refreshes orders.db.
- metrics.sql calculates mean hours per stage and counts orders taking strictly more than 48 hours from receipt to shipment.
- SQLite copies the database to backup.db and restores it into memory. Both integrity and all ordered rows must match before report generation.
- test_pipeline.py checks repeatability, invalid input and the deadline boundary.

## Decision and limitations

64 of 290 manual orders missed the target versus 0 of 310 digital orders. The generator caps digital approval at 12 hours and fulfilment at 32 hours, making digital misses impossible by design. This is a scenario, not evidence of savings.

Try changing the digital cap to 24 hours in a fresh copy without orders.csv. Predict the result before rerunning. For a real pilot, randomly assign comparable eligible orders, measure late shipments and approval errors, and retain manual review for exceptions.

## Review draft

Commit: Add reproducible order pipeline, stage metrics and verified SQLite restore

PR: Compare simulated approval routes in an offline dashboard. Review the rejection rules and 48-hour threshold, then run the test suite. Exclude generated databases and input files from Git.

## Matched policy experiment

Run python compare.py with the original generated sample. See [the case study](PORTFOLIO.md) for results. The dashboard compares routes. The separate replay compares the same manual orders under four deadlines.
See [Oracle recovery drill](RECOVERY.md) for the separate Oracle lab and results.

## Shift handover | From report to action

Run python handover.py to rebuild the sample and generate handover.csv. At noon on 15 January 2026, three simulated manual orders (37, 81 and 122) were awaiting approval for 18 hours or more. The oldest appears first. At 24 hours the action changes from Review to Escalate. No messages are sent and no order is approved automatically.

A shift lead can review exceptions before the shipping deadline. This is a historical replay using completed records. A live deployment would need pending events and a record of prior escalations to avoid duplicate alerts.

GitHub Actions runs tests and both simulation scripts on pushes and pull requests. The Oracle drill stays local.

## Staffing exercise

Run python staffing.py with Python 3.12. Open practice/staffing.csv. At nine hourly checks on 15 January, the 20-hour trial records 16 appearances but only three distinct orders. The 24-hour baseline records four appearances across two orders. Each SQL snapshot supplies IDs to a Python set. Compare peak counts for coverage and unique IDs for case ownership. Orders resolved between checks can be missed. These counts do not measure staff hours.

Commit draft - Compare supervisor workload across hourly order snapshots

PR draft - Add staffing.py and test_staffing.py. Verify that repeated IDs count once per policy and approval removes orders at the exact cutoff. Run python -m unittest -v.

## Escalation coverage

Run python coverage_lab.py with Python 3.12 in a clean extracted folder. Open practice/coverage.csv. For each manual order still waiting after 20 hours, compare its first scheduled check with its actual approval. Checks run around the clock, hourly or on even hours. Approval at the check instant closes the case. The generator uses whole-hour delays, so the hourly result is optimistic. Count missed rows by interval. Run python -m unittest -v for boundary tests.

Commit draft - Audit escalation coverage at two polling intervals

PR draft - Add coverage_lab.py and test_coverage_lab.py. Compare full order histories with scheduled checks. Verify exact cutoff, short waits and even-hour alignment.

## Can hourly checks miss short events?

Run python sensitivity.py with Python 3.12 from a fresh extracted copy. Open practice/sensitivity.csv and filter check_minute to 0. SQL supplies the manual order history via coverage_lab.audit. Python caps the time from escalation eligibility to approval at 60, 30 or 15 minutes. It checks all 60 possible whole-minute offsets for each cap. The 141 cases remain identical across simulations. An approval at the check instant removes the case.

At the top of the hour the respective missed counts are 0, 68 and 95. These are missed observations of orders that subsequently cleared. They are not failed shipments. If the goal is a complete audit trail, test recording each transition and reconcile it with scheduled snapshots.

Commit draft - Measure hourly monitoring sensitivity across 180 timing scenarios

PR draft - Add sensitivity.py and test_sensitivity.py. Verify midnight rollover, simultaneous approvals and preservation of short intervals with python -m unittest -v.
