# Start here | The noon handover

You are the shift lead. A manual order normally gets reviewed after 18 hours and escalated after 24. If you escalate at 20 hours instead, how many extra cases will you handle? This lab uses simulated historical orders. It never sends alerts.

## 1. Run the trial

Extract the ZIP first. Open the extracted folder in VS Code. On this Windows PC double-click Run-Lab.cmd or open Terminal > New Terminal and run the following using Python 3.12. No pip packages are needed.

    python lab.py --escalate 20

Read the two actions on each line from left to right. At noon on 15 January 2026 orders 37 and 81 move to Escalate. Order 122 stays in Review. Two extra cases need supervisor time. This measures workload, not delivery improvement.

## 2. Trace one decision

Open practice/orders.csv and find ID 122 in the first column. It arrived on 14 January at 16:01. At noon the next day its wait is 19 hours and 59 minutes. The displayed 19.98 is decimal hours. SQL compares the unrounded wait with the threshold.

    python lab.py --escalate 20 --at 2026-01-15T12:01

Predict the result before you run it. Check practice/handover.csv against practice/baseline.csv. ID 122 now reaches 20 hours. If you raise the limit to 22, which of the three remains escalated?

## 3. Follow the code

1. lab.py reads the options with argparse. A guard rejects reversed thresholds before changing reports.
2. pipeline.py creates a repeatable sample with seed 42. A set remembers IDs, so six duplicates and one reversed timeline go to practice/rejects.csv. The first valid row wins.
3. SQLite loads 600 valid rows in one transaction. metrics.sql groups by route and calculates stage durations. Open practice/dashboard.html for that separate comparison. The dashboard does not change with escalation settings.
4. pipeline.py restores the SQLite backup in memory and compares every row before reporting.
5. handover.py uses a SQL common table expression to find manual orders received but still unapproved at the cutoff. CASE chooses the action. Named parameters bind the limits safely.
6. lab.py compares two queues by ID using dictionaries. Wait means the order is outside that policy's review queue. Each run replaces generated reports in practice and reuses the input CSV.
7. test_lab.py checks the exact decisions, invalid thresholds and a cutoff before any arrival.

## 4. Try a data quality fault

Copy one complete row to the end of practice/orders.csv and save. Rerun step 1. Expect eight rejected rows and still 600 accepted. Rename the edited CSV to my-experiment.csv to regenerate the original on the next run.

    python -m unittest -v

Twelve tests use isolated data. For a further challenge, write a test that verifies ID 122 at 12:01. Read PORTFOLIO.md for the separate approval-time simulation. The optional Oracle drill changes a dedicated lab database and is never run by this launcher.
