# Automated Unit Test Report

- **Executed Command:**
  ```powershell
  C:\Users\khamu\AppData\Local\Programs\Python\Python314\python.exe -B -m pytest -v tests/ member1_master_data/tests/
  ```
- **Python Environment:** Python `3.14.2`, pytest `9.2.0` (`win32`)
- **Total Suite Result:** **42 collected, 42 passed, 0 failed** (`4.88s`)

## Unit Test Coverage Breakdown

### A. Root Automated Suite (`tests/` — 15 Tests)

| Test File | Test Function | Scope Verified | Status |
| :--- | :--- | :--- | :--- |
| `tests/test_01_master_data.py` | `test_master_data_cleaning_on_synthetic_fixtures` | Blank NULL email/phone retention, overdraft `SYN_A002` retained, FK rejection `SYN_A999`/`SYN_A998` | PASSED |
| `tests/test_01_master_data.py` | `test_branch_duplicate_and_bad_customer_email_rejection` | Malformed email rejection & duplicate branch ID separation | PASSED |
| `tests/test_01_master_data.py` | `test_canonical_handover_parity` | Re-run on `Data/Raw/` matches `final_handover/` PKs (`320 / 418 / 12`, `2` invalid) | PASSED |
| `tests/test_02_transaction_etl.py` | `test_transaction_etl_edge_cases_on_synthetic_fixtures` | Exact dedupe, conflicting duplicate quarantine (`SYN_T012`), bad FK (`SYN_T011`), negative credit reversal note (`SYN_T013`), bad time (`SYN_T014`), inactive/blocked hold, failed & pending preservation | PASSED |
| `tests/test_02_transaction_etl.py` | `test_canonical_etl_matches_handover_counts` | Canonical ETL (`1,503 -> 1,258` accepted, `3` quarantined, `227` inactive/blocked) exact TXN parity | PASSED |
| `tests/test_03_database_sql.py` | `test_mysql_schema_and_indexes_constraints` | Verifies `Banking_Transaction_System` DDL PKs, FKs, `CHECK (transaction_amount > 0)`, nullable email/phone, and indexes | PASSED |
| `tests/test_03_database_sql.py` | `test_all_15_sql_investigation_scripts_exist` | Verifies all 15 SQL investigation scripts (`01`..`15`) exist and contain executable SQL statements | PASSED |
| `tests/test_03_database_sql.py` | `test_null_helper_and_loader_idempotency_with_mocked_pymysql` | Tests SQL `NULL` mapping, `ON DUPLICATE KEY UPDATE` idempotent SQL generation, and verification CSV with mocked `pymysql` | PASSED |
| `tests/test_04_detection_rules.py` | `test_r01_high_value_and_risk_category` | High-value threshold (`R01`) & risk band assignment | PASSED |
| `tests/test_04_detection_rules.py` | `test_r02_rapid_transactions` | Consecutive transactions within 10-minute interval (`R02`) | PASSED |
| `tests/test_04_detection_rules.py` | `test_r03_high_daily_frequency` | Account exceeding 10 daily transactions (`R03`) | PASSED |
| `tests/test_04_detection_rules.py` | `test_r04_geographical_anomaly_and_not_evaluable_missing_coords` | Impossible travel (`R04`) + explicit `Not Evaluable` tracking for unmapped locations | PASSED |
| `tests/test_04_detection_rules.py` | `test_r05_failed_then_success_and_r06_inactive_and_r07_debit_spike` | Independent verification of `R05`, `R06`, and `R07` | PASSED |
| `tests/test_04_detection_rules.py` | `test_canonical_detection_all_seven_rules_and_disclaimer` | Confirms `R01`-`R07` fire on canonical streams & carry `NOT proof of fraud` disclaimer | PASSED |

### B. Existing Member 1 Master Data Suite (`member1_master_data/tests/test_master_data.py` — 27 Parametrized Cases)

All **27** pre-existing tests (`test_01_missing_input_files` through `test_19_incorrect_schema_and_ragged_rows_preservation`, including 5 invalid-email cases and 5 invalid-phone cases) **PASSED**.

## Honest Testing Boundaries

- Live MySQL server execution (`Banking_Transaction_System`) was **not** covered in automated pytest because local `MySQL80` password credentials (`.env`) and Docker Desktop Engine were unavailable during the test run; `test_03_database_sql.py` tested DDL constraints, SQL file completeness, NULL serialization, and UPSERT idempotency using `unittest.mock` over `pymysql.connect`.
