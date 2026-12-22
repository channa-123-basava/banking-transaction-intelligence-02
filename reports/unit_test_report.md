# Automated Unit Test Report

- **Executed Command:**
  ```powershell
  C:\Users\khamu\AppData\Local\Programs\Python\Python314\python.exe -B -m pytest -v tests/ member1_master_data/tests/ risk_analytics/tests/
  ```
- **Python Environment:** Python `3.14.2`, pytest `9.2.0` (`win32`)
- **Total Suite Result:** **57 collected, 57 passed, 0 failed** (`14.34s`)

## Coverage Breakdown by Functional Suite

### A. Unified System & Dashboard Suite (`tests/` — `20` Tests)

| Test File | Test Function | Functional Module & Scope Verified | Status |
| :--- | :--- | :--- | :--- |
| `tests/test_01_master_data.py` | `test_master_data_cleaning_on_synthetic_fixtures` | Master Data Management: NULL contact retention, overdraft retention, FK rejection | PASSED |
| `tests/test_01_master_data.py` | `test_branch_duplicate_and_bad_customer_email_rejection` | Master Data Management: malformed email & duplicate branch rejection | PASSED |
| `tests/test_01_master_data.py` | `test_canonical_handover_parity` | Master Data Management: exact primary-key parity (`320 / 418 / 12`) | PASSED |
| `tests/test_02_transaction_etl.py` | `test_transaction_etl_edge_cases_on_synthetic_fixtures` | Transaction ETL: dedupe, conflict quarantine, FK checks, reversal triage, inactive hold | PASSED |
| `tests/test_02_transaction_etl.py` | `test_canonical_etl_matches_handover_counts` | Transaction ETL: full reconciliation (`1,503 -> 1,258`) parity | PASSED |
| `tests/test_03_database_sql.py` | `test_mysql_schema_and_indexes_constraints` | Banking Database Management: DDL keys, `CHECK` constraints, indexes | PASSED |
| `tests/test_03_database_sql.py` | `test_all_15_sql_investigation_scripts_exist` | SQL Investigation: all `15` numbered queries verified present | PASSED |
| `tests/test_03_database_sql.py` | `test_null_helper_and_loader_idempotency_with_mocked_pymysql` | Database Loader: SQL `NULL` handling & `ON DUPLICATE KEY UPDATE` idempotency | PASSED |
| `tests/test_04_detection_rules.py` | `test_r01_high_value_and_risk_category` .. `test_r05_failed_then_success_and_r06_inactive_and_r07_debit_spike` | Suspicious Activity Detection: independent verification of rules `R01`–`R07` + `Not Evaluable` geo check | PASSED |
| `tests/test_04_detection_rules.py` | `test_canonical_detection_all_seven_rules_and_disclaimer` | Risk Analysis: all `7` rules firing across streams + investigation disclaimer | PASSED |
| `tests/test_05_dashboard_and_integration.py` | `test_end_to_end_pipeline_and_rerun_recovery` | Full Pipeline Integration: idempotent double-execution recovery | PASSED |
| `tests/test_06_automated_dashboard.py` | `test_dashboard_data_load_and_validations` .. `test_streamlit_app_renders_cleanly_via_apptest` | Interactive Dashboard & Excel Reporting: KPI accuracy (`1,258` vs `227`, `255` vs `286`), missing-file warnings, filtering, Plotly builders, `8`-sheet `.xlsx` generation, and Streamlit `AppTest` UI render (`5` tests) | PASSED |

### B. Master Data Validation Unit Suite (`member1_master_data/tests/test_master_data.py` — `27` Parametrized Tests)
All **27** master validation tests passed (`0` failures).

### C. Risk Analytics Unit Suite (`risk_analytics/tests/test_risk_analytics.py` — `10` Tests)
All **10** risk scoring and rule-classification tests passed (`0` failures).
