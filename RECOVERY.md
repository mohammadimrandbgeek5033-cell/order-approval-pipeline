# Oracle datafile recovery | 15 December 2026

Oracle Database Free under Podman in WSL Ubuntu. Oracle RMAN backed up a dedicated datafile with 599 synthetic orders. One more order was committed before taking only the lab tablespace offline normally. RMAN restored the backup to a new file, switched the datafile mapping and applied redo. The original file was retained.

## Verified result

- All 600 rows matched SQLite in order, including IDs, approval routes and all three timestamps. No missing or changed records.
- Oracle counted 64 shipments beyond 48 hours, matching the original dashboard.
- 5.1 seconds elapsed from launching the restore command through bringing the tablespace online, including process startup. Verification followed this interval.

This was a controlled single-datafile test in the same instance and storage volume. It does not measure a server outage, a full database recovery or a production recovery target.

## Repeat in the dedicated lab only

Run python pipeline.py in the extracted folder on Windows with Python 3.12. Confirm the order-lab container in WSL Ubuntu is healthy, FREEPDB1 is writable and ARCHIVELOG is enabled. Run python drill.py from Windows. It uses local SYSDBA privileges, a fresh random schema with no login and a new 16 MB tablespace. Each run retains the schema, backup, original file, restored file and local log. Do not run against production.
