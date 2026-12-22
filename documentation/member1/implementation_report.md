# Member 1 – Implementation Report

**Project:** Banking Transaction Intelligence
**Role:** Member 1 – Master Data Cleaning
**Owner:** Mohammad Siddiq Shaik
**Git Branch:** `day02/siddiq`

---

## 1. Member 1 Responsibilities

Member 1 owns the ingestion inspection, standardization, domain validation, duplicate/conflict resolution, and cross-dataset referential integrity verification of the three core banking master tables before downstream ETL (Member 2), SQL loading (Member 3), anomaly/fraud detection (Member 4), and dashboarding (Member 5):

1. **Customer Master Cleaning (`customer_master.csv`)**
2. **Account Master Cleaning (`account_master.csv`)**
3. **Branch Master Cleaning (`branch_master.csv`)**
4. **Master Data Relationship Integrity (`Customers -> Accounts`, `Accounts -> Branches`)**
5. **Audit Reporting & Record Reconciliation (`data/cleaned/`, `data/invalid/`, `data/reports/`)**

> **Important Status Note:** Actual production/project banking CSV datasets (`customer_master.csv`, `account_master.csv`, `branch_master.csv`) are currently **not available** in `data/raw/`. Real-data cleaning has **not** been executed yet. All implementation logic has been verified using isolated temporary synthetic fixtures under `pytest`.

---

## 2. Python Modules and Functions

All Member 1 source files live in `member1_master_data/`:

- **`config.py`**: Defines default workspace directories (`DEFAULT_RAW_DIR`, `DEFAULT_CLEANED_DIR`, `DEFAULT_INVALID_DIR`, `DEFAULT_REPORTS_DIR`), `MISSING_TOKENS`, `ENCODINGS_TO_TRY`, compiled regexes, `DATE_FORMATS`, canonical domain mappings (`VALID_ACCOUNT_TYPE_MAP`, `VALID_ACCOUNT_STATUS_MAP`, `STATE_ALIAS_MAP`), and immutable `DatasetSpec` definitions (`DATASET_SPECS`, `DATASET_SPEC_MAP`).
- **`validators.py`**:
  - `is_missing_value`, `standardize_whitespace`, `standardize_identifier`, `standardize_person_name`, `standardize_city`, `standardize_state`, `standardize_branch_name`
  - `validate_email`: Normalizes to lowercase and enforces local/domain syntax without consecutive dots or leading/trailing dot/hyphen errors.
  - `validate_phone_number`: Rejects invalid characters, misplaced `+`, all-zero numbers, and lengths outside 10–15 digits while standardizing domestic 10-digit and `+country` formats without inventing digits.
  - `validate_date`: Parses `DATE_FORMATS`, checks `[1900-01-01, max_date]`, and outputs ISO `YYYY-MM-DD`.
  - `validate_account_type`, `validate_account_status`: Standardizes valid values (`Savings`/`Current`, `Active`/`Inactive`/`Blocked`) and rejects unknown categories.
  - `validate_balance`: Parses numeric values (supporting thousand commas and currency prefixes such as `INR`, `$`, `₹`) and assigns negative-balance review flags (`NEGATIVE_BALANCE_OVERDRAFT_REVIEW` for `Current`, `NEGATIVE_BALANCE_REVIEW` for `Savings`/other) without blindly discarding valid overdraft balances.
  - `validate_customer_record`, `validate_account_record`, `validate_branch_record`: Record-level standardization and validation returning `(cleaned_row, reasons[, review_flag])`.
- **`inspect_master_data.py`**:
  - `resolve_dataset_path`, `read_csv_safely`, `build_dataframe_from_rows`, `read_csv_to_dataframe`
  - `validate_schema`, `infer_value_type`, `summarize_column_type`, `inspect_column_quality`, `inspect_duplicates`, `inspect_dataset`, `inspect_all_datasets`
  - `write_csv_report`, `generate_reports`, `print_terminal_summary`, `parse_args`, `main`
- **`clean_master_data.py`**:
  - `clean_customers`, `clean_branches`, `clean_accounts`
  - `_apply_duplicate_and_conflict_checks`, `_prepare_rows`, `_finalize_dataset_frames`, `_build_rule_summary_rows`
  - `write_cleaning_outputs`, `print_cleaning_summary`, `run_master_data_pipeline`, `parse_args`, `main`

---

## 3. Data Validation, Duplicate Handling & Referential Integrity

### Validation & Standardization Rules
- **Required fields:** Every expected column is checked via `is_missing_value`; missing values produce `MISSING_REQUIRED_FIELD:<column>` (or `MISSING_CUSTOMER_ID` for `account_master.customer_id`) rather than inventing data.
- **Whitespace & casing:** Names, cities, states, and branch names collapse repeated whitespace and normalize to Title Case; recognized Indian state/UT abbreviations map to canonical full names via `STATE_ALIAS_MAP`.
- **Negative balances:** Numeric balances `< 0` are retained in `clean_accounts.csv` when all other checks pass and recorded as `REVIEW_REQUIRED` (`NEGATIVE_BALANCE_OVERDRAFT_REVIEW` or `NEGATIVE_BALANCE_REVIEW`) in `master_data_validation_report.csv`.

### Duplicate & Conflicting Key Policy
1. **Exact duplicate rows (`EXACT_DUPLICATE_ROW`):** When multiple rows share identical standardized field values across all expected columns, the first occurrence is kept (if valid) and subsequent copies are routed to `invalid_*.csv` with `source_row_number` traceability.
2. **Conflicting duplicate primary keys (`CONFLICTING_DUPLICATE_CUSTOMER_ID`, `CONFLICTING_DUPLICATE_ACCOUNT_ID`, `CONFLICTING_DUPLICATE_BRANCH_ID`):** When two or more rows share a non-empty primary key with differing attribute values, **all** conflicting rows are rejected to `invalid_*.csv` and logged in `referential_integrity_report.csv`—never arbitrarily selecting one record.
3. **Conflicting / ambiguous branch names (`CONFLICTING_BRANCH_NAME`, `AMBIGUOUS_BRANCH_REFERENCE`):** When distinct `branch_id`s map to the same standardized `branch_name`, all affected branch records are rejected so Account-to-Branch lookups remain unambiguous.

### Cross-Dataset Referential Integrity
- **`Accounts -> Customers`:** Verifies `account.customer_id` against valid cleaned customers (`MISSING_CUSTOMER_REFERENCE`, `REJECTED_CUSTOMER_REFERENCE`, `CONFLICTING_CUSTOMER_REFERENCE`).
- **`Accounts -> Branches`:** Verifies standardized `account.branch_name` against unambiguous cleaned branches (`MISSING_BRANCH_REFERENCE`, `REJECTED_BRANCH_REFERENCE`, `AMBIGUOUS_BRANCH_REFERENCE`).

---

## 4. Output Datasets & Reports

- **Cleaned datasets (`data/cleaned/`):** `clean_customers.csv`, `clean_accounts.csv`, `clean_branches.csv`
- **Rejected datasets (`data/invalid/`):** `invalid_customers.csv`, `invalid_accounts.csv`, `invalid_branches.csv` (each preserving `source_file`, `source_row_number`, `record_key`, `rejection_reasons`, and original raw column values)
- **Reports (`data/reports/`):**
  - `master_data_schema_report.csv`
  - `master_data_quality_report.csv`
  - `master_data_duplicate_report.csv`
  - `master_data_validation_report.csv`
  - `master_data_processing_summary.csv` (includes `reconciliation_diff` and `reconciliation_passed` confirming `raw_rows == clean_rows + invalid_rows`)
  - `referential_integrity_report.csv`

---

## 5. Actual Limitations Due to Missing CSV Files

- `data/raw/customer_master.csv`, `data/raw/account_master.csv`, and `data/raw/branch_master.csv` have not yet been supplied in `data/raw/`.
- Because real datasets are absent, real-data cleaning has **not** been run, and dataset-specific production anomalies (unexpected date conventions, regional city variants, extra columns, or overdraft business thresholds) remain to be validated once real inputs arrive.
