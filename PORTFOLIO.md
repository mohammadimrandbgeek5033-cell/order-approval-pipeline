# Can an approval deadline prevent late shipments?

Independent portfolio lab | Python, SQL, SQLite | Synthetic data

## The decision

Should operations pilot a 24-hour approval deadline before committing to a more demanding 16-hour target? Orders are late when shipping takes more than 48 hours from receipt.

## The experiment

Run python compare.py on the bundled generator's default data. The pipeline accepts 600 orders and flags six duplicate IDs and one impossible timeline. The replay holds the same 290 manual orders and their fulfilment durations fixed. It shortens only approvals above each cap.

| Approval limit | Late shipments | Late share |
|---|---:|---:|
| 36 hours (baseline) | 64 | 22.1% |
| 24 hours | 37 | 12.8% |
| 16 hours | 0 | 0% |
| 12 hours | 0 | 0% |

A 24-hour cap prevents 27 simulated misses. At 16 hours the result is guaranteed by the generator's 32-hour maximum fulfilment time. The model assumes earlier approvals can ship sooner and ignores staffing constraints. No real business savings are claimed.

## Pilot proposal

Start with a 24-hour target. Flag pending approvals at 18 hours for a shift lead and keep human approval for exceptions. Compare randomly assigned eligible orders against the existing process. Track late shipments, errors and staff time per order. Pause expansion if error rates or workload rise. Collect actual fulfilment times before assessing a tighter target.

## Evidence by role

- Digital transformation management - process redesign, exception ownership and pilot decision.
- Business analytics - matched scenarios and sensitivity to assumptions.
- Data engineering - repeatable CSV ingestion, validation, SQL aggregation and automated tests.
- Database operations - SQLite backup, in-memory restore, integrity check and full row reconciliation.

## Oracle DBA | Completed local drill

[Recovery evidence](RECOVERY.md) documents a successful RMAN datafile restore and recovery of a post-backup commit.
