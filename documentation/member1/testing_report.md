# Member 1 – Testing Report

**Project:** Banking Transaction Intelligence
**Test Suite:** `member1_master_data/tests/test_master_data.py`
**Environment:** Python `3.14.2`, Pandas `3.0.2`, pytest `9.2.0`

---

## 1. Testing Methodology

- **Isolation:** Every test uses pytest's `tmp_path` temporary directory fixture (`tmp_path/raw`, `tmp_path/cleaned`, `tmp_path/invalid`, `tmp_path/reports`). No test reads from or writes to repository `data/raw/`, `data/cleaned/`, `data/invalid/`, or `data/reports/`.
- **Synthetic fixtures only:** Minimal synthetic rows are created solely in temporary test directories to exercise validation, conflict, referential-integrity, and error-handling branches without fabricating real bank datasets.
- **Verification command:**
  ```powershell
  C:\Users\khamu\AppData\Local\Programs\Python\Python314\python.exe -B -m pytest -p no:cacheprovider member1_master_data/tests/test_master_data.py -v
  ```

---

## 2. Test Coverage Matrix

| # | Test Function | Requirement Covered | Result |
|---|---------------|---------------------|--------|
| 1 | `test_01_missing_input_files` | Missing raw CSV files handled gracefully; `MISSING_FILE` reports emitted | PASSED |
| 2 | `test_02_empty_csv_files` | 0-byte, blank-line-only (`EMPTY_FILE`), and header-only (`NO_DATA_ROWS`) CSVs | PASSED |
| 3 | `test_03_exact_duplicate_records` | Exact duplicates keep 1st valid row and reject extra copy with row traceability | PASSED |
| 4 | `test_04_conflicting_duplicate_primary_keys` | Conflicting `customer_id`, `account_id`, `branch_id` reject all conflicting copies | PASSED |
| 5 | `test_05_missing_customer_ids` | Missing `customer_id` detected in both Customer Master and Account Master | PASSED |
| 6 | `test_06_invalid_emails` (5 parametrized cases) | Invalid email formats rejected (`INVALID_EMAIL_FORMAT`) | PASSED |
| 7 | `test_07_invalid_phone_numbers` (5 parametrized cases) | Short, alphabetic, all-zero, overlong, and misplaced-`+` phone numbers rejected | PASSED |
| 8 | `test_08_invalid_dates` | Unparseable dates, invalid calendar dates, and future dates rejected | PASSED |
| 9 | `test_09_invalid_account_types` | Values outside `Savings` / `Current` rejected (`INVALID_ACCOUNT_TYPE`) | PASSED |
| 10 | `test_10_invalid_account_status` | Values outside `Active` / `Inactive` / `Blocked` rejected (`INVALID_ACCOUNT_STATUS`) | PASSED |
| 11 | `test_11_invalid_numeric_balances_and_negative_balance_review` | Non-numeric balance rejected; negative `Current` balance retained & flagged for review | PASSED |
| 12 | `test_12_missing_customer_references` | Account referencing absent `customer_id` rejected (`MISSING_CUSTOMER_REFERENCE`) | PASSED |
| 13 | `test_13_missing_branch_references` | Account referencing absent `branch_name` rejected (`MISSING_BRANCH_REFERENCE`) | PASSED |
| 14 | `test_14_conflicting_branch_names` | Distinct `branch_id`s sharing a `branch_name` rejected; dependent accounts flagged `AMBIGUOUS_BRANCH_REFERENCE` | PASSED |
| 15 | `test_15_valid_records_standardization` | Whitespace, Title Case, state aliases, ISO dates, phone, and account domain standardization | PASSED |
| 16 | `test_16_record_count_reconciliation_and_cli_modes` | `raw == clean + invalid`, `--dry-run`, `--inspect-only`, standalone inspector, raw byte immutability | PASSED |
| 17 | `test_17_savings_negative_balance_and_currency_formats` | Negative `Savings` balance flagged `NEGATIVE_BALANCE_REVIEW`; currency/comma balance parsing | PASSED |
| 18 | `test_18_rejected_customer_and_branch_references` | Accounts referencing rejected Customer/Branch rows fail with `REJECTED_*_REFERENCE` | PASSED |
| 19 | `test_19_incorrect_schema_and_ragged_rows_preservation` | Missing header column + ragged CSV row handled cleanly with reconciliation preserved | PASSED |

**Total Automated Result:** **27 passed** (`4.10s`).

---

## 3. Additional CLI & Syntax Checks

- **Syntax compilation (`py_compile`):** All 6 Member 1 `.py` files compiled cleanly with zero syntax errors.
- **CLI dry-run against `data/raw/` (`clean_master_data.py --dry-run`):** Verified missing-file reporting (`MISSING_FILE` for `customer_master.csv`, `account_master.csv`, `branch_master.csv`), `PASS (diff=0)` reconciliation, and zero file writes in `--dry-run` mode.

---

## 4. Testing Limitation

- Real banking CSV datasets are not present in `data/raw/`. Real-data cleaning and validation metrics cannot be measured until the actual project CSV files are provided.
