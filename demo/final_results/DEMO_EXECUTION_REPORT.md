# End-to-End Demo Execution Report

- **Executed:** 2026-12-22 07:55:47 UTC
- **Raw Inputs (`Data/Raw/`):** Customers `320`, Accounts `420`, Branches `12`, Transactions `1503`

## Stage Results

| Stage | Module | Status | Key Outcome |
| :--- | :--- | :--- | :--- |
| 1 | Dataset Inspection | Passed | Verified all 4 raw CSV inputs & handover package |
| 2 | Member 1 Master Cleaning | Passed | 320 customers, 418 clean accounts (2 invalid), 12 branches |
| 3 | Member 2 Transaction ETL | Passed | 1,258 accepted, 3 quarantined, 227 inactive/blocked R06 review, reconciliation=`True` |
| 4-5 | Member 3 MySQL & SQL Queries | Skipped (Config Required) | MySQL connection unavailable (root@127.0.0.1:3306): (1045, "Access denied for user 'root'@'localhost' (using password: NO)"). Configure .env from .env.example or start Docker Compose (`docker compose up -d`). |
| 6-7 | Member 4 7-Rule Detection & Risk | Passed | 255 alerts across 76 accounts (`R01`-`R07` evaluated) |
| 8 | Member 5 Dashboard Prep | Passed | 14 Power BI CSV marts generated (High-Risk Accounts: 6) |
| 9 | Summary & Logs | Passed | Saved `demo_execution_summary.json` & `demo/logs/demo_run.log` |
