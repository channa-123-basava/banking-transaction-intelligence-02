# End-to-End Demo Execution Report

- **Executed:** 2026-12-22 11:21:31 UTC
- **Raw Inputs (`Data/Raw/`):** Customers `320`, Accounts `420`, Branches `12`, Transactions `1503`

## Stage Results

| Stage | Module | Status | Key Outcome |
| :--- | :--- | :--- | :--- |
| 1 | Dataset Inspection | Passed | Verified all 4 raw CSV inputs & handover package |
| 2 | Master Data Management | Passed | 320 customers, 418 clean accounts (2 invalid), 12 branches |
| 3 | Transaction Processing and ETL | Passed | 1,258 accepted, 3 quarantined, 227 inactive/blocked R06 review, reconciliation=`True` |
| 4-5 | Banking Database & SQL Investigation | Passed | MySQL schema, data loading, verification, and all 15 SQL queries succeeded. |
| 6-7 | Suspicious Activity Detection & Risk Analysis | Passed | 255 flagged alerts across 76 accounts (`R01`-`R07` evaluated) |
| 8 | Interactive Dashboard & Reporting | Passed | 14 BI CSV marts generated (High-Risk Accounts: 6) |
| 9 | Summary & Logs | Passed | Saved `demo_execution_summary.json` & `demo/logs/demo_run.log` |
