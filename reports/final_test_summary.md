# Final Automated Test & Verification Summary

## 1. Execution Command & Summary

```powershell
C:\Users\khamu\AppData\Local\Programs\Python\Python314\python.exe -B -m pytest -v tests/ member1_master_data/tests/
```

| Suite / Area | Collected | Passed | Failed | Skipped | Duration |
| :--- | ---: | ---: | ---: | ---: | ---: |
| `tests/` (Missions 01–05 Unit + E2E Integration) | 15 | 15 | 0 | 0 | Included |
| `member1_master_data/tests/` (Detailed Master Data Validators) | 27 | 27 | 0 | 0 | Included |
| **Combined Pytest Total** | **42** | **42** | **0** | **0** | **4.88s** |

*(1 harmless third-party deprecation warning from `anyio` regarding `_pytest.python.CallSpec2` under pytest 9.2.0.)*

## 2. All 16 Verification Areas Covered

1. Customer data cleaning (`test_01_master_data.py`, `member1_master_data/tests/`)
2. Account data cleaning (`test_01_master_data.py`, `member1_master_data/tests/`)
3. Branch validation (`test_01_master_data.py`, `member1_master_data/tests/`)
4. Transaction ID duplication & conflict quarantine (`test_02_transaction_etl.py`)
5. Missing foreign-key references (`test_01_master_data.py`, `test_02_transaction_etl.py`)
6. Transaction amount validation (`test_02_transaction_etl.py`)
7. Negative transaction handling — overdraft retention + reversal triage (`test_01_master_data.py`, `test_02_transaction_etl.py`)
8. Transaction date and time validation (`test_02_transaction_etl.py`)
9. Failed and pending statuses (`test_02_transaction_etl.py`)
10. MySQL database constraints (`test_03_database_sql.py` — DDL inspection & mocked `pymysql`)
11. Data loading and count reconciliation (`test_03_database_sql.py` — mocked `pymysql` + 15 SQL script checks)
12. All seven detection rules `R01`–`R07` (`test_04_detection_rules.py`)
13. Risk classification (`test_04_detection_rules.py`)
14. Dashboard data generation (`test_05_dashboard_and_integration.py`)
15. Complete pipeline integration (`test_05_dashboard_and_integration.py`, `demo/run_demo.py`)
16. Pipeline rerun and recovery behaviour (`test_05_dashboard_and_integration.py`)

## 3. Pending Live External Environment Checks

- **Live MySQL Execution:** Requires `.env` with valid MySQL credentials or starting `docker compose up -d`. No SQLite fallback or fake SQL query outputs were produced.
- **Power BI `.pbix` File Verification:** Power BI Desktop is not installed on this machine; all 14 source CSVs and DAX formulas are verified programmatically instead.
